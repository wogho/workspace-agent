"""ss-tick(상주 서비스, 2026-12-03 Z617 사용자 '매분 새로 띄우는 작은 작업을 상주형으로'): 자주 도는 Django 작업을 매번 새 프로세스로 띄우지 않는다.

예전: 타이머가 1·5·10분마다 `python manage.py …`를 새로 띄움 → 회차마다 Django 준비에 CPU 약 0.5초(주당 약 1만 4천 번).
지금: 이 프로세스가 Django를 한 번만 준비해 두고, 정해진 시각마다 fork(복제)한 자식에서 명령을 돌린다.
  - 자식은 매 회차 새로 갈라지므로 회차 사이에 상태·메모리가 쌓이지 않는다(예전 타이머와 같음).
  - 회차가 아직 돌고 있으면 그 회차는 건너뛴다(타이머도 실행 중이면 다시 띄우지 않았다).
  - 명령이 실패하면 같은 묶음의 다음 명령은 돌리지 않는다(예전 ExecStart 줄 순서와 같음). 시간 제한을 넘으면 그 회차 프로세스 묶음을 끝낸다.
  - 코드(web/backend *.py·bin/ss-margin)가 바뀌면 돌고 있는 회차가 없을 때 스스로 다시 시작한다(옛 코드로 계속 도는 것 방지).
  - 상태: state/tick.json(작업별 마지막 시작·끝·결과·연속 실패) — ops_watchdog tick_issues가 멈춤·연속 실패를 알린다.
"""
import json
import os
import signal
import sys
import time
import traceback
from pathlib import Path

from django.core.management import BaseCommand, call_command, get_commands, load_command_class
from django.db import connections

STATE = Path.home() / "state/tick.json"
BACKEND = Path(__file__).resolve().parents[3]
# 이름: (간격 초, 시작 어긋남 초, 시간 제한 초, nice, [명령…]) — 예전 타이머·서비스 값 그대로
JOBS = {
    "hub-proc": (60, 0, 90, 10, [["hub_proc_sample"]]),                                     # ss-hub-proc.timer 1분, TimeoutStartSec=90, Nice=10
    "cto-intake": (300, 0, 300, 0, [["cto_intake"], ["cto_drill", "--auto"]]),               # ss-cto-intake.timer *:0/5, TimeoutStartSec=300
    "web-import": (600, 180, 1800, 0, [["sync_policy"], ["import_observations"],            # ss-web-import.timer 10분
                                       ["sync_search_evidence"], ["sync_price_audits"]]),
}
KILL_GRACE = 30


def code_stamp():
    """코드 바뀜 감지용 — web/backend의 .py(시험·백업 제외)와 ss-margin 중 가장 늦은 수정 시각."""
    newest = 0.0
    for root, dirs, files in os.walk(BACKEND):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", "tests", "media", "staticfiles", "node_modules")]
        for f in files:
            if f.endswith(".py"):
                try:
                    newest = max(newest, os.stat(os.path.join(root, f)).st_mtime)
                except OSError:
                    pass
    try:
        newest = max(newest, (BACKEND.parents[1] / "bin/ss-margin").stat().st_mtime)
    except OSError:
        pass
    return newest


def next_due(now, every, offset):
    return ((int(now) - offset) // every + 1) * every + offset


class Command(BaseCommand):
    help = "자주 도는 Django 작업 상주 실행기(ss-tick, Z617)"

    def add_arguments(self, ap):
        ap.add_argument("--once", help="작업 하나를 지금 한 번만(시험용)")

    def log(self, msg):
        self.stdout.write(f"[tick] {msg}")
        self.stdout.flush()

    def save(self):
        try:
            STATE.parent.mkdir(parents=True, exist_ok=True)
            tmp = STATE.with_suffix(".tmp")
            tmp.write_text(json.dumps({"pid": os.getpid(), "since": self.since, "at": time.time(), "jobs": self.state}, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, STATE)
        except OSError as e:
            self.log(f"상태 저장 실패: {e}")

    def preload(self):
        """명령 모듈을 미리 불러 둔다 — 자식이 fork 뒤 다시 불러오지 않게."""
        apps = get_commands()
        for _every, _off, _lim, _nice, cmds in JOBS.values():
            for c in cmds:
                try:
                    load_command_class(apps[c[0]], c[0])
                except Exception as e:  # noqa: BLE001 — 자식에서 다시 시도된다
                    self.log(f"미리 불러오기 실패 {c[0]}: {e}")

    def spawn(self, name):
        _every, _off, _lim, nice, cmds = JOBS[name]
        connections.close_all()   # 부모의 DB 연결을 자식과 나눠 쓰지 않는다
        sys.stdout.flush()
        sys.stderr.flush()
        pid = os.fork()
        if pid:
            return pid
        code = 1
        try:
            os.setpgid(0, 0)   # 시간 제한·회차 끝에 그 회차가 띄운 프로세스까지 함께 정리
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
            signal.signal(signal.SIGINT, signal.SIG_DFL)
            if nice:
                os.nice(nice)
            for c in cmds:
                call_command(*c)
            code = 0
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        except BaseException:  # noqa: BLE001
            traceback.print_exc()
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os._exit(code)

    def finish(self, name, status):
        st = self.state.setdefault(name, {})
        rc = os.waitstatus_to_exitcode(status)
        st.update(end=time.time(), rc=rc, dur=round(time.time() - st.get("start", time.time()), 1))
        if rc == 0:
            st["ok"] = st["end"]
            st["fails"] = 0
        else:
            st["fails"] = st.get("fails", 0) + 1
            self.log(f"{name} 실패(코드 {rc}, 연속 {st['fails']}번)")
        try:
            os.killpg(self.running[name][0], signal.SIGTERM)   # oneshot 타이머처럼 회차가 남긴 프로세스 정리
        except (ProcessLookupError, PermissionError):
            pass
        self.running.pop(name, None)
        self.save()

    def handle(self, *a, **o):
        if o.get("once"):
            name = o["once"]
            for c in JOBS[name][4]:
                call_command(*c)
            return
        try:
            self.state = (json.loads(STATE.read_text(encoding="utf-8")).get("jobs") or {})
        except (OSError, ValueError):
            self.state = {}
        self.running = {}   # 이름 → (pid, 시작 시각, 종료 신호 보낸 시각)
        self.since = time.time()
        stop = {"flag": False}
        signal.signal(signal.SIGTERM, lambda *_: stop.update(flag=True))
        signal.signal(signal.SIGINT, lambda *_: stop.update(flag=True))
        self.preload()
        stamp, stamp_checked = code_stamp(), time.time()
        now = time.time()
        due = {n: next_due(now, j[0], j[1]) for n, j in JOBS.items()}
        self.log(f"시작 pid {os.getpid()} — " + ", ".join(f"{n} {j[0]}초" for n, j in JOBS.items()))
        self.save()
        while not stop["flag"]:
            now = time.time()
            # 끝난 회차 거두기
            for name, (pid, _t0, _term) in list(self.running.items()):
                try:
                    done, status = os.waitpid(pid, os.WNOHANG)
                except ChildProcessError:
                    done, status = pid, 1 << 8
                if done:
                    self.finish(name, status)
            # 시간 제한
            for name, (pid, t0, term) in list(self.running.items()):
                lim = JOBS[name][2]
                if not term and now - t0 > lim:
                    self.log(f"{name} 시간 제한 {lim}초 초과 — 끝냄")
                    try:
                        os.killpg(pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                    self.running[name] = (pid, t0, now)
                elif term and now - term > KILL_GRACE:
                    try:
                        os.killpg(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            # 정해진 시각
            for name, (every, off, _lim, _nice, _cmds) in JOBS.items():
                if now < due[name]:
                    continue
                due[name] = next_due(now, every, off)
                if name in self.running:
                    self.log(f"{name} 이전 회차가 아직 실행 중 — 이번 회차 건너뜀")
                    self.state.setdefault(name, {})["skipped"] = self.state.get(name, {}).get("skipped", 0) + 1
                    continue
                pid = self.spawn(name)
                self.running[name] = (pid, now, 0)
                self.state.setdefault(name, {})["start"] = now
                self.save()
            # 코드 바뀜 → 쉬는 틈에 다시 시작(execv: 같은 PID라 systemd는 그대로)
            if now - stamp_checked >= 60:
                stamp_checked = now
                if code_stamp() > stamp + 1 and not self.running:
                    self.log("코드가 바뀌어 다시 시작합니다")
                    self.save()
                    sys.stdout.flush()
                    os.execv(sys.executable, [sys.executable, str(BACKEND / "manage.py"), "tick"])
            time.sleep(1)
        # 정지: 돌고 있는 회차는 끝까지 기다렸다가(systemd가 TimeoutStopSec 뒤 강제 종료)
        for name, (pid, _t0, _term) in list(self.running.items()):
            try:
                _p, status = os.waitpid(pid, 0)
                self.finish(name, status)
            except ChildProcessError:
                pass
        self.log("정지")
