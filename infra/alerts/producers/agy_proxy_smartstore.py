#!/usr/bin/env python3
"""스마트스토어 전용 AGY OpenAI 호환 프록시 (127.0.0.1:11435).

기존 <사원 홈>/scripts/agy_proxy.py(11434)는 다른 사원이 쓰므로 건드리지 않고,
스마트스토어 사원만 이 프록시를 쓴다(Skyvern은 2026-10-06 제거). API 과금 없이 계정별 agy CLI만 호출한다.

기존 프록시와 다른 점:
- system 메시지와 전체 대화 이력을 프롬프트에 포함한다.
- base64 이미지(image_url)를 요청별 임시 폴더에 저장해 agy가 읽게 하고, 끝나면 삭제한다.
- agy 실패·한도 초과를 HTTP 오류(502/429/504)로 돌려준다. 정상 응답으로 위장하지 않는다.
- response_format(json)을 지시로 전달하고 코드 펜스를 벗긴다.
- tools → tool_calls: 도구 목록을 프롬프트로 주고 JSON 스키마로 호출 요청을 받아 OpenAI tool_calls로 돌려준다.
- 로그에는 프롬프트·응답 원문을 남기지 않는다(시간·계정·크기·상태만).

경로: /account/<계정>/v1/...   계정 직접 지정
      /employee/<직원>/v1/...  <비공개 설정> 배정을 요청마다 읽는다(Hermes 프로필)
"""
import base64
import binascii
import json
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn

import ss_live
from ss_accounts import EMERGENCY_MODEL, account_for, agent_bin, backups_for, emergency_gpt
from ss_alert import emit as alert
from ss_atomic import write_text as atomic_write   # Z720 상태 파일 안전 저장

HOST = "127.0.0.1"
PORT = int(os.environ.get("SMARTSTORE_AGY_PROXY_PORT", "11435"))
TOKEN = os.environ.get("SMARTSTORE_AGY_PROXY_TOKEN", "")
TIMEOUT = int(os.environ.get("SMARTSTORE_AGY_TIMEOUT", "240"))
PER_ACCOUNT_CONCURRENCY = int(os.environ.get("SMARTSTORE_AGY_CONCURRENCY", "2"))
WORK_ROOT = os.environ.get("SMARTSTORE_AGY_WORKDIR", os.path.expanduser("<캐시 폴더>"))
EXTRA_FLAGS = os.environ.get("SMARTSTORE_AGY_EXTRA_FLAGS", "--sandbox --disable-slash-commands").split()
ARG_LIMIT = 100_000  # Linux 단일 인자 한도(128KB)보다 작게
MODELS = [   # 2026-12-01: agy에 남은 모델은 Gemini 4 Hydrogen뿐(3.x Flash·Pro·Claude·GPT 없어짐)
    "gemini-4-hydrogen-high", "gemini-4-hydrogen-xhigh", "gemini-4-hydrogen-medium", "gemini-4-hydrogen-low",
]
MODEL_ALIASES = {"claude-sonnet-4.6": "claude-sonnet-4-6", "claude-opus-4.6": "claude-opus-4-6-thinking",
                 "gpt-oss-120b": "gpt-oss-120b-medium"}
QUOTA_PATTERN = re.compile(r"quota|rate.?limit|resource.?exhausted|too many requests|\b429\b", re.I)
GEMINI_USAGE_LIMIT = re.compile(r"resource.?exhausted|quota.{0,80}(?:limit|exhaust|exceed)|(?:usage|weekly) limit|too many requests", re.I)
CLAUDE_USAGE_LIMIT = re.compile(r"usage limit|weekly limit|5[- ]hour limit|out of extra usage|usage quota|quota (?:has been )?(?:exhausted|exceeded)", re.I)
CLAUDE_AUTH_ERROR = re.compile(r"not logged in|login required|authentication failed|unauthorized|oauth.{0,30}(?:expired|invalid)|invalid (?:api )?key", re.I)
CLAUDE_FAILURE_LABELS = {"usage_limit": "Claude 사용량 한도 응답", "auth_error": "Claude 인증 오류", "timeout": "시간 초과",
                         "empty_response": "빈 응답", "execution_error": "실행 오류", "unavailable": "실행 파일 또는 사용량 근거 없음",
                         "mixed": "복합 실패", "gemini_not_usage_limit": "Claude 한도는 확인됐지만 Gemini 사용량 한도는 미확정"}
ANSI = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
_locks, _locks_guard = {}, threading.Lock()
# agy는 자체 에이전트라 계정 전역 지침(GEMINI.md)에 따라 홈 폴더를 뒤지며 수십 번 모델을 부를 수 있다.
# 프록시 호출은 변환 작업이므로 내장 도구를 쓰지 말고 첫 단계에서 답하게 한다(비용·유출 방지).
NO_BUILTIN_TOOLS = ("## 응답 규칙\n"
                    "view_file·list_dir·grep_search·run_command·search_web 등 너의 내장 도구를 하나도 쓰지 않는다. "
                    "파일·계정·설정·시스템을 조사하거나 검증하지 않는다. 계정 전역 지침의 '조사 후 답변' 규칙은 이 요청에 적용하지 않는다. "
                    "필요한 정보는 위 대화에만 있고, 더 필요하면 위 도구 목록의 tool_calls로 요청한다. "
                    "대화의 다음 ASSISTANT 차례만 첫 단계에서 바로 출력한다.")


def account_lock(account):
    with _locks_guard:
        return _locks.setdefault(account, threading.BoundedSemaphore(PER_ACCOUNT_CONCURRENCY))


def known_dead(account):
    """ss-agy-usage(10분)로 막힘이거나 Gemini 주간 0%로 확인된 계정(30분 안 값) — 경고 반복 방지용(Z658)."""
    try:
        a = json.loads(Path(os.path.expanduser("state/agy-usage.json")).read_text())["accounts"][str(account)]
    except (OSError, ValueError, KeyError):
        return False
    if a.get("blocked"):
        return True
    if time.time() - float(a.get("last_ok") or 0) > 1800:
        return False
    return any(b.get("window") == "weekly" and b.get("remaining_fraction") is not None and float(b["remaining_fraction"]) <= 0
               for g in a.get("groups") or [] if "gemini" in str(g.get("name", "")).lower() for b in g.get("buckets") or [])


def log(**fields):
    fields["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    print(json.dumps(fields, ensure_ascii=False), flush=True)


def save_image(url, workdir, index):
    """data: URL이면 파일로 저장해 상대 경로를 돌려준다. 원격 URL은 그대로 돌려준다."""
    m = re.match(r"data:image/([a-zA-Z0-9.+-]+);base64,(.*)$", url, re.S)
    if not m:
        return None, url
    ext = {"jpeg": "jpg", "svg+xml": "svg"}.get(m.group(1).lower(), m.group(1).lower())
    name = f"image_{index}.{ext}"
    try:
        data = base64.b64decode(m.group(2), validate=False)
    except (binascii.Error, ValueError):
        return None, "(손상된 이미지)"
    with open(os.path.join(workdir, name), "wb") as f:
        f.write(data)
    return name, None


def render_content(content, workdir, images):
    if isinstance(content, str):
        return content
    parts = []
    for part in content or []:
        kind = part.get("type")
        if kind == "text":
            parts.append(part.get("text", ""))
        elif kind == "image_url":
            url = (part.get("image_url") or {}).get("url", "")
            name, remote = save_image(url, workdir, len(images) + 1)
            if name:
                images.append(name)
                parts.append(f"[첨부 이미지 {len(images)}: {os.path.join(workdir, name)} — 반드시 이 파일을 열어 보고 판단할 것]")
            else:
                parts.append(f"[이미지 URL: {remote}]")
    return "\n".join(parts)


def active_tools(req):
    """tool_choice가 none이 아니면 (도구 목록, 지시문)을 돌려준다."""
    tools = [t["function"] for t in req.get("tools") or [] if t.get("type") == "function" and t.get("function")]
    choice = req.get("tool_choice", "auto")
    if not tools or choice == "none":
        return [], ""
    if choice == "required":
        return tools, "이번 차례에는 반드시 도구를 하나 이상 호출한다."
    if isinstance(choice, dict):
        name = (choice.get("function") or {}).get("name", "")
        return tools, f"이번 차례에는 반드시 {name} 도구를 호출한다."
    return tools, ""


def tool_schema(tools):
    return {"type": "object", "required": ["content", "tool_calls"], "properties": {
        "content": {"type": "string"},
        "tool_calls": {"type": "array", "items": {"type": "object", "required": ["name", "arguments"], "properties": {
            "name": {"type": "string", "enum": [t["name"] for t in tools]},
            "arguments": {"type": "string"},
        }}},
    }}


def build_prompt(req, workdir):
    images = []
    system, turns, names = [], [], {}
    for msg in req.get("messages", []):
        role = msg.get("role", "user")
        text = render_content(msg.get("content"), workdir, images)
        if role in ("system", "developer"):
            system.append(text)
        elif role == "tool":
            call_id = msg.get("tool_call_id", "")
            turns.append(f"### TOOL RESULT ({names.get(call_id, '')} {call_id})\n{text}")
        else:
            for call in msg.get("tool_calls") or [] if role == "assistant" else []:
                fn = call.get("function") or {}
                names[call.get("id", "")] = fn.get("name", "")
                text += f"\n[도구 호출 {call.get('id', '')}] {fn.get('name', '')} {fn.get('arguments', '')}"
            turns.append(f"### {role.upper()}\n{text}")
    tools, choice_rule = active_tools(req)
    blocks = []
    if system:
        blocks.append("## 시스템 지시(반드시 따를 것)\n" + "\n\n".join(system))
    blocks.append("## 대화\n" + "\n\n".join(turns))
    fmt = (req.get("response_format") or {}).get("type")
    if tools:
        catalog = "\n".join(f"- {t['name']}: {t.get('description', '').strip()}\n  parameters: "
                            + json.dumps(t.get("parameters", {}), ensure_ascii=False, separators=(",", ":"))
                            for t in tools)
        blocks.append("## 사용할 수 있는 도구\n" + catalog)
        blocks.append(
            "## 출력 형식\n설명·코드 펜스 없이 JSON 하나만 출력한다: "
            '{"content": "사용자에게 할 말", "tool_calls": [{"name": "도구 이름", "arguments": "인자 JSON 객체를 문자열로"}]}\n'
            "도구가 필요하면 tool_calls에 호출 요청을 넣는다(여러 개 가능). 호출 결과는 다음 차례에 TOOL RESULT로 받는다. "
            "도구 결과를 추측해 쓰지 않는다. 더 부를 도구가 없으면 tool_calls를 빈 배열로 하고 content에 최종 답변을 쓴다. "
            + choice_rule)
    elif fmt in ("json_object", "json_schema"):
        blocks.append("## 출력 형식\n설명·코드 펜스 없이 유효한 JSON 하나만 출력한다.")
    blocks.append(NO_BUILTIN_TOOLS)
    return "\n\n".join(blocks), images, fmt, tools


def strip_fences(text):
    m = re.match(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", text, re.S)
    return m.group(1) if m else text


def reply_object(text):
    """답 안의 {"content", "tool_calls"} 객체를 찾는다. 앞뒤 군더더기와 한 겹 더 감싼 JSON도 허용한다."""
    text = strip_fences(text.strip())
    decoder = json.JSONDecoder()
    for start in [m.start() for m in re.finditer(r"\{", text)][:20]:
        try:
            data, _ = decoder.raw_decode(text, start)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and ("content" in data or "tool_calls" in data):
            inner = data.get("content")
            if not data.get("tool_calls") and isinstance(inner, str) and inner.lstrip().startswith("{"):
                data = reply_object(inner) or data
            return data
    return None


def parse_tool_reply(text):
    """모델의 JSON 답을 (content, OpenAI tool_calls, 파싱 성공 여부)로 바꾼다. JSON이 아니면 일반 답으로 본다."""
    data = reply_object(text)
    if data is None:
        return text, [], False
    calls = []
    for call in data.get("tool_calls") or []:
        args = call.get("arguments", "{}")
        if isinstance(args, str):
            try:
                args = json.loads(args or "{}")
            except json.JSONDecodeError:
                args = {"_raw": args}
        calls.append({"id": f"call_{uuid.uuid4().hex[:24]}", "type": "function",
                      "function": {"name": call.get("name", ""), "arguments": json.dumps(args, ensure_ascii=False)}})
    return str(data.get("content") or ""), calls, True


HOME_REAL = Path(__import__("pwd").getpwuid(os.getuid()).pw_dir)
CLAUDE_USAGE = HOME_REAL / "state/claude-usage.json"
CLAUDE_QUOTA = HOME_REAL / ".cache/smartstore/claude-cli-quota.json"   # 사원 실행(ss_conversation)과 같은 계정별 한도 기록
CLAUDE_BINS = (("main", HOME_REAL / ".local/bin/claude"), ("sub", HOME_REAL / ".local/bin/claude-sub"))
NOTICE = HOME_REAL / "state/proxy-emergency-notice.json"


class Simple:
    returncode = 0
    stdout = stderr = ""


def _claude_usage():
    """최근 30분 안에 확인된 공식 Claude 사용량만 계정별로 돌려준다."""
    try:
        data = json.loads(CLAUDE_USAGE.read_text())
        if time.time() - float(data.get("checked") or 0) > 1800:
            return {}
        return {a.get("key"): a for a in data.get("accounts") or []}
    except (OSError, ValueError, TypeError):
        return {}


def claude_accounts():
    """Z670: 쓸 수 있는 Claude 계정(main·sub) — 주간 초기화가 임박한 계정부터, 5시간·주간 99% 이상·한도 기록 중이면 뺌(사원 실행 Z663과 같은 규칙)."""
    usage = _claude_usage()
    try:
        marks = json.loads(CLAUDE_QUOTA.read_text())
    except (OSError, ValueError):
        marks = {}
    out = []
    for key, b in CLAUDE_BINS:
        a = usage.get(key) or {}
        if not b.exists() or time.time() < float(marks.get(key) or (marks.get("until", 0) if key == "sub" else 0) or 0):
            continue
        if any(float((a.get(k) or {}).get("used") or 0) >= 99 for k in ("session", "weekly")):
            continue
        out.append(((0, (a.get("weekly") or {}).get("reset") or "") if (a.get("weekly") or {}).get("reset") else (1, ""), key, b))
    return [(k, b) for _r, k, b in sorted(out)]


def classify_claude_failure(stdout="", stderr="", returncode=0, data=None, timed_out=False, process_error=False):
    """Claude CLI 실패를 제한된 범주로만 분류한다. 원문은 반환·저장하지 않는다."""
    if timed_out:
        return "timeout"
    if process_error:
        return "execution_error"
    data = data if isinstance(data, dict) else {}
    result = str(data.get("result") or "")
    detail = " ".join(str(data.get(k) or "") for k in ("error", "message"))
    failure_text = "\n".join((result, detail, str(stderr or "")))
    if CLAUDE_USAGE_LIMIT.search(failure_text):
        return "usage_limit"
    if CLAUDE_AUTH_ERROR.search(failure_text):
        return "auth_error"
    if not str(stdout or "").strip() and not str(stderr or "").strip():
        return "empty_response"
    if isinstance(data, dict) and not result.strip() and str(stdout or "").strip():
        return "empty_response"
    return "execution_error"


def mark_claude_quota(key):
    """명시적인 Claude 사용량 한도 응답만 5시간 건너뛰기 기록으로 남긴다."""
    try:
        marks = json.loads(CLAUDE_QUOTA.read_text())
    except (OSError, ValueError):
        marks = {}
    marks.pop("until", None)
    marks[key] = time.time() + 5 * 3600
    try:
        CLAUDE_QUOTA.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(CLAUDE_QUOTA, json.dumps(marks))
    except OSError:
        pass


def all_claude_quota_confirmed():
    """모든 설정 계정의 실행 파일과 최신 사용량/명시적 한도 기록이 실제 한도를 보여줄 때만 True."""
    if not CLAUDE_BINS or any(not binary.exists() for _key, binary in CLAUDE_BINS):
        return False
    usage = _claude_usage()
    try:
        marks = json.loads(CLAUDE_QUOTA.read_text())
    except (OSError, ValueError):
        marks = {}
    for key, _binary in CLAUDE_BINS:
        until = marks.get(key) if key in marks else (marks.get("until", 0) if key == "sub" else 0)
        try:
            marked = time.time() < float(until or 0)
            account = usage.get(key) or {}
            usage_limited = any(float((account.get(window) or {}).get("used") or 0) >= 99
                                for window in ("session", "weekly"))
        except (TypeError, ValueError):
            return False
        if not marked and not usage_limited:
            return False
    return True


def run_claude(key, binpath, prompt, workdir, json_schema):
    """Claude Code(-p, 도구 없이 답만)로 한 번 — (응답, 실패 범주). 실패 원문은 보존하지 않는다."""
    if json_schema:
        prompt += "\n\n답은 다음 JSON 스키마에 맞는 JSON 하나만 출력하라(설명·코드 블록 없이): " + json.dumps(json_schema, ensure_ascii=False)
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
    env["PATH"] = str(HOME_REAL / ".local/bin") + ":" + env.get("PATH", "/usr/bin:/bin")
    try:
        r = subprocess.run([str(binpath), "-p", prompt if not prompt.lstrip().startswith("/") else "질문:\n" + prompt,
                            "--output-format", "json", "--model", "sonnet"], cwd=workdir, env=env,
                           capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return None, "timeout"
    except OSError:
        return None, "execution_error"
    stdout = (r.stdout or "").strip()
    try:
        data = json.loads(stdout.splitlines()[-1]) if stdout else {}
        if not isinstance(data, dict):
            data = {}
    except (ValueError, IndexError):
        data = {}
    text = str(data.get("result") or "").strip()
    if r.returncode or data.get("is_error") or not text:
        failure = classify_claude_failure(stdout, r.stderr, r.returncode, data)
        if failure == "usage_limit":
            mark_claude_quota(key)
        return None, failure
    u = data.get("usage") or {}
    return {"status": "SUCCESS", "response": text, "num_turns": 1,
            "usage": {"input_tokens": u.get("input_tokens", 0), "output_tokens": u.get("output_tokens", 0),
                      "total_tokens": (u.get("input_tokens") or 0) + (u.get("output_tokens") or 0)}}, None


def notice_once(kind, severity, text, every=3 * 3600, **fields):
    """같은 종류 알림은 3시간에 한 번(프록시는 요청마다 부르므로)."""
    try:
        st = json.loads(NOTICE.read_text())
    except (OSError, ValueError):
        st = {}
    if time.time() - float(st.get(kind) or 0) < every:
        return
    st[kind] = time.time()
    try:
        atomic_write(NOTICE, json.dumps(st))
    except OSError:
        pass
    alert(kind, severity, text, **fields)


def run_agy(account, model, prompt, workdir, json_schema):
    cmd = [agent_bin(account), *EXTRA_FLAGS,
           "--model", model, "--output-format", "json", "--add-dir", workdir]
    if json_schema:
        schema_path = os.path.join(workdir, "schema.json")
        with open(schema_path, "w") as f:
            json.dump(json_schema, f)
        cmd += ["--json-schema", schema_path]
    if len(prompt.encode()) > ARG_LIMIT:
        with open(os.path.join(workdir, "prompt.md"), "w") as f:
            f.write(prompt)
        prompt = (f"{os.path.join(workdir, 'prompt.md')} 파일 하나만 view_file로 끝까지 읽고, 그 안의 지시·도구 목록·출력 형식에 따라 "
                  "대화의 다음 ASSISTANT 차례만 출력하라. 그 파일 외에는 " + NO_BUILTIN_TOOLS.split("\n", 1)[1])
    cmd.append(f"-p={prompt}")
    return subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT, cwd=workdir)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def _send(self, code, payload, stream=False, include_usage=False):
        body = json.dumps(payload, ensure_ascii=False).encode()
        if stream and code == 200:
            choice = payload["choices"][0]
            delta = {"role": "assistant", **{k: v for k, v in choice["message"].items() if k != "role"}}
            for i, call in enumerate(delta.get("tool_calls") or []):
                call["index"] = i
            chunk = dict(payload, object="chat.completion.chunk")
            chunk.pop("usage", None)
            chunk["choices"] = [{"index": 0, "delta": delta, "finish_reason": choice["finish_reason"]}]
            chunks = [chunk]
            if include_usage:
                chunks.append(dict(chunk, choices=[], usage=payload["usage"]))
            body = b"".join(b"data: " + json.dumps(c, ensure_ascii=False).encode() + b"\n\n" for c in chunks)
            body += b"data: [DONE]\n\n"
        self.send_response(code)
        self.send_header("Content-Type", "text/event-stream" if stream and code == 200 else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _error(self, code, kind, message):
        self._send(code, {"error": {"type": kind, "message": message, "code": code}})

    def _route(self):
        """(계정, 직원 또는 None, 엔드포인트). 계정을 알 수 없으면 계정은 None."""
        m = re.match(r"^/(account|employee)/([^/]+)(/v1/.*)$", self.path.split("?")[0])
        if not m:
            return None, None, None
        kind, name, endpoint = m.groups()
        try:
            if kind == "employee":
                return account_for(name), name, endpoint
            agent_bin(name)
            return name, None, endpoint
        except LookupError:
            return None, name if kind == "employee" else None, endpoint

    def _authorized(self):
        return not TOKEN or self.headers.get("Authorization", "") == f"Bearer {TOKEN}"

    def do_GET(self):
        account, _, endpoint = self._route()
        if endpoint == "/v1/models" and account:
            return self._send(200, {"object": "list", "data": [
                {"id": m, "object": "model", "created": 0, "owned_by": f"agy-{account}"} for m in MODELS]})
        if self.path == "/health":
            return self._send(200, {"status": "ok"})
        self._error(404, "not_found", "unknown path")

    def do_POST(self):
        account, employee, endpoint = self._route()
        if not self._authorized():
            return self._error(401, "unauthorized", "invalid token")
        if not account or endpoint != "/v1/chat/completions":
            return self._error(404, "not_found", "unknown account, employee or endpoint")
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._error(400, "invalid_request", "invalid json")
        model = MODEL_ALIASES.get(req.get("model", ""), req.get("model") or "gemini-4-hydrogen-high")
        model = model.split("/", 1)[-1]  # litellm의 openai/ 접두사 제거
        try:   # 2026-12-01: agy 모델 ID 바뀜(gemini-3.8-flash-* → gemini-4-hydrogen-*) — 호출하는 쪽에 예전 ID가 남아도 되게
            import agy_models
            model = agy_models.resolve(model)
        except Exception:  # noqa: BLE001
            pass
        os.makedirs(WORK_ROOT, mode=0o700, exist_ok=True)
        workdir = tempfile.mkdtemp(prefix="req-", dir=WORK_ROOT)
        started = time.time()
        status, code, usage, images, prompt, turns, tools, calls = "error", 502, {}, [], "", 0, [], []
        parsed = None
        try:
            prompt, images, fmt, tools = build_prompt(req, workdir)
            schema = None
            if tools:
                schema = tool_schema(tools)
            elif fmt == "json_schema":
                schema = (req.get("response_format", {}).get("json_schema") or {}).get("schema")
            tried, gpt_tried = [], []
            gemini_usage_limits = {}
            while True:
                lock = account_lock(account)
                if not lock.acquire(timeout=TIMEOUT):
                    code, status = 503, "busy"
                    return self._error(503, "busy", f"agy-{account} is busy")
                live = ss_live.mark(employee or f"account:{account}", account, model, "프록시")   # 업무 웹 실시간 구성도
                try:
                    res = run_agy(account, model, prompt, workdir, schema)
                finally:
                    ss_live.clear(live)
                    lock.release()
                out = ANSI.sub("", res.stdout or "").strip()
                err = ANSI.sub("", res.stderr or "").strip()
                try:
                    result = json.loads(out.splitlines()[-1]) if out else {}
                except json.JSONDecodeError:
                    result = {}
                failed = res.returncode != 0 or not isinstance(result, dict) or result.get("status") != "SUCCESS"
                # 2026-12-04: 계정 차단(Google 확인 필요, agy-<계정> 'Eligibility check failed')도 백업 계정으로 — 한도와 같은 경로
                quota = failed and bool(QUOTA_PATTERN.search(out + err) or re.search(r"Eligibility check failed|not eligible for Antigravity", out + err, re.I))
                if failed and model != EMERGENCY_MODEL:
                    gemini_usage_limits[account] = bool(GEMINI_USAGE_LIMIT.search(out + err))
                # 2026-10-22 사용자 지시: 모든 계정의 Gemini가 사용량 한도 소진이면 비상용으로 각 계정의 GPT(Claude는 쓰지 않음)
                if model == EMERGENCY_MODEL:
                    gpt_tried.append(account)
                    nxt = next((a for a in emergency_gpt("gemini", tried) if a not in gpt_tried), None) if quota else None
                    if not nxt:
                        break
                    account = nxt
                    continue
                tried.append(account)
                backup = next((b for b in backups_for(account) if b not in tried), None) if quota else None
                if not backup:
                    gpt = emergency_gpt(model, tried) if quota else []
                    if not gpt:
                        if quota and not tools:
                            # Z670·CHG-065: Claude 실패를 사용량 한도·인증·실행·시간초과·빈 응답으로 분리한다.
                            # 원시 프롬프트·stderr는 로그·알림에 남기지 않는다.
                            claude_attempts = []
                            claude_candidates = claude_accounts()
                            for ckey, cbin in claude_candidates:
                                got, failure = run_claude(ckey, cbin, prompt, workdir, schema)
                                if got:
                                    log(event="claude_fallback", account=f"claude-{ckey}", employee=employee)
                                    notice_once("gpt_emergency", "warn", f"[프록시] 모든 계정 Gemini 사용 불가 → 코드 쪽 AI 확인을 Claude({'Claude 계정' if ckey == 'main' else 'Claude 계정'})로 처리"
                                                "(12-14 사용자 순서, 같은 알림 3시간에 한 번)", employee=employee)
                                    res, out, err, result = Simple(), json.dumps(got), "", got
                                    account = f"claude-{ckey}"
                                    break
                                claude_attempts.append(failure or "execution_error")
                            else:
                                claude_all_quota = (all_claude_quota_confirmed()
                                                    and all(f == "usage_limit" for f in claude_attempts))
                                claude_all_quota = claude_all_quota or (
                                    len(claude_candidates) == len(CLAUDE_BINS) and bool(claude_attempts)
                                    and all(f == "usage_limit" for f in claude_attempts))
                                gemini_all_quota = bool(tried) and all(gemini_usage_limits.get(a, False) for a in tried)
                                if claude_all_quota and gemini_all_quota:
                                    code, status = 429, "quota"
                                    notice_once("all_quota", "warn", "[프록시] Gemini와 Claude의 사용량 한도가 모두 확인돼 코드 쪽 AI 확인이 실패했습니다 — 다음 회차에 다시 시도합니다. 사용자 할 일: 없습니다.",
                                                employee=employee)
                                    return self._error(429, "quota", "Confirmed Gemini and Claude usage limits; retry on the next scheduled check")
                                if claude_all_quota and not gemini_all_quota:
                                    failure_kind = "gemini_not_usage_limit"
                                elif not claude_attempts:
                                    failure_kind = "unavailable"
                                else:
                                    distinct = set(claude_attempts)
                                    failure_kind = next(iter(distinct)) if len(distinct) == 1 else "mixed"
                                log(event="claude_fallback_failed", failure=failure_kind)
                                failure_label = CLAUDE_FAILURE_LABELS.get(failure_kind, "복합 실패")
                                notice_once("proxy_claude_fallback_failed", "warn",
                                            f"[프록시] Claude 대체 경로 실패({failure_label}). Gemini와 Claude의 사용량 한도가 모두 확인되지 않으면 한도 도달로 표시하지 않습니다. 다음 코드 확인 회차에 다시 시도합니다. 사용자 할 일: 없습니다.",
                                            employee=employee, failure=failure_kind)
                                code, status = 502, "claude_fallback_failed"
                                return self._error(502, "claude_fallback_failed", "Claude fallback failed; retry on the next scheduled check")
                            break
                        break
                    log(event="gpt_emergency", account=gpt[0], employee=employee)
                    alert("gpt_emergency", "warn", f"[프록시] 모든 계정 Gemini 사용량 한도 소진 → 비상용 agy-{gpt[0]} 계정 GPT({EMERGENCY_MODEL})로 실행",
                          account=gpt[0], model=EMERGENCY_MODEL, employee=employee)
                    model, account = EMERGENCY_MODEL, gpt[0]
                    continue
                log(event="quota_failover", account=account, backup=backup, employee=employee)
                if not known_dead(account):   # 12-13 Z658: 이미 소진·막힘으로 알려진 계정은 경고를 반복하지 않는다(사원 실행 Z649와 같은 기준)
                    alert("quota_failover", "warn", f"[프록시] 모델 계정 agy-{account} 사용량 한도 → 백업 agy-{backup}로 전환",
                          account=account, backup=backup, employee=employee)
                account = backup  # 사용량 한도: [backup] 계정으로 한 번 더
            text = result.get("response", "") if isinstance(result, dict) else ""
            usage = result.get("usage", {}) if isinstance(result, dict) else {}
            turns = result.get("num_turns", 0) if isinstance(result, dict) else 0
            if res.returncode != 0 or result.get("status") != "SUCCESS" or not text.strip():
                detail = (result.get("error") or result.get("status") or err or out or "empty response")
                detail = str(detail)[:500]
                code = 429 if QUOTA_PATTERN.search(detail + err) else 502
                status = "quota" if code == 429 else "agy_failed"
                if code == 429:   # Z670: Gemini·Claude 모두 안 될 때만, 3시간에 한 번(예전: 요청마다 '긴급 · 몇 분 뒤 풀림')
                    if tools:   # 12-15 Z673: 도구 호출 요청(Hermes — Alex 보안 점검 등)은 Claude로 대신하지 않는다 — 'Claude까지 한도'라고 쓰던 것 정정
                        notice_once("all_quota", "warn", f"[프록시] Gemini 모든 계정 한도 — 도구를 쓰는 Hermes 요청(사원 {employee or '없음 · 계정 경로 agy-' + str(account)})은 "
                                    "Claude로 대신할 수 없어 실패합니다. Gemini 초기화 뒤 다음 예약에서 다시 돕니다(월 1회 점검은 놓칠 수 있어 감시가 따로 봅니다). 사용자 할 일: 없습니다.",
                                    account=account, employee=employee)
                    else:
                        notice_once("all_quota", "warn", f"[프록시] Gemini 모든 계정과 Claude까지 한도라 코드 쪽 AI 확인(4차 확인·손해 확인 등)이 실패합니다 — "
                                    "해당 확인은 다음 회차에 다시 합니다. 사용자 할 일: 없습니다.", account=account, employee=employee)
                return self._error(code, status, f"agy-{account} failed: {detail}")
            if tools:
                text, calls, parsed = parse_tool_reply(text)
            elif fmt in ("json_object", "json_schema"):
                text = strip_fences(text.strip())
            message = {"role": "assistant", "content": text if text or not calls else None}
            if calls:
                message["tool_calls"] = calls
            code, status = 200, "ok"
            self._send(200, {
                "id": f"smartstore-agy-{account}-{int(started)}", "object": "chat.completion",
                "created": int(started), "model": model,
                "choices": [{"index": 0, "message": message, "finish_reason": "tool_calls" if calls else "stop"}],
                "usage": {"prompt_tokens": usage.get("input_tokens", 0),
                          "completion_tokens": usage.get("output_tokens", 0),
                          "total_tokens": usage.get("total_tokens", 0)},
            }, stream=bool(req.get("stream")),
                include_usage=bool((req.get("stream_options") or {}).get("include_usage")))
        except subprocess.TimeoutExpired:
            code, status = 504, "timeout"
            self._error(504, "timeout", f"agy-{account} exceeded {TIMEOUT}s")
        finally:
            shutil.rmtree(workdir, ignore_errors=True)
            log(account=account, employee=employee, model=model, status=status, http=code,
                seconds=round(time.time() - started, 2), prompt_chars=len(prompt), images=len(images),
                tokens=usage.get("total_tokens", 0), turns=turns, tools=len(tools),
                tool_calls=[c["function"]["name"] for c in calls], parsed=parsed)


class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    log(event="start", host=HOST, port=PORT, auth=bool(TOKEN))
    Server((HOST, PORT), Handler).serve_forever()
