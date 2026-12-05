"""상품별 최신 관측만 읽기(2026-11-06 사용자 승인 Z440 ④ — 판매 중 1,000개 대비).

전에는 대상 고르기·장부 계산이 부를 때마다 모든 관측(11-06 22,907줄·원본 68.8MB)을 읽어 상품별 마지막 것만 남겼다 —
관측이 쌓일수록 느려져 정기 업무 넣기 120초를 넘긴다(Z411·Z438). 여기서는 상품마다 필요한 최신 몇 줄만 DB가 골라 준다
(상품·종류·관측 시각 색인). 고르는 규칙은 예전 반복문과 같다: 관측 시각 최신 → 같은 시각이면 나중에 들어온 줄.
"""
from django.db.models import Count, Max, OuterRef, Subquery

from ledger.models import Observation, Product

# 종류: (record_type, 걸러 낼 조건)
KINDS = {
    "offer": ("offer", {}, {}),                                  # 1차 최신(실패 포함 — sales_due 반복문과 같음)
    "offer_ok": ("offer", {}, {"quality": "FAILED"}),            # 1차 최신(실패 제외 — 장부 계산 assess)
    "market": ("market", {}, {}),                                # 2차 최신(실패 포함)
    "market_ok": ("market", {}, {"quality": "FAILED"}),          # 2차 최신(실패 제외)
    "market_ok_sp": ("market", {}, {"quality": "FAILED", "second_pass": ""}),   # 2차 판정이 적힌 최신(assess 10일 대체 비교)
    "market_failed": ("market", {"quality": "FAILED"}, {}),      # 실패한 2차 최신(재검색 간격)
    "market_user": ("market", {"observer": "user-report"}, {}),  # 사용자 오탐 신고 정정 최신(suspect.user_confirmed_many, Z617)
}


def _ids(products):
    return [p if isinstance(p, int) else p.pk for p in products]


def latest(products, kinds, select_offer=False):
    """{상품 id: {종류: Observation}} — 종류마다 상품당 한 줄(질의 한 번)."""
    ids = _ids(products)
    out = {pid: {} for pid in ids}
    if not ids:
        return out
    picked = {}
    for kind in kinds:
        rt, inc, exc = KINDS[kind]
        sub = Observation.objects.filter(product=OuterRef("pk"), record_type=rt, **inc)
        for k, v in exc.items():
            sub = sub.exclude(**{k: v})
        sub = sub.order_by("-observed_at", "-id").values("id")[:1]
        for pid, oid in Product.objects.filter(pk__in=ids).annotate(_o=Subquery(sub)).values_list("pk", "_o"):
            if oid:
                picked.setdefault(oid, []).append((pid, kind))
    qs = Observation.objects.filter(pk__in=list(picked))
    if select_offer:
        qs = qs.select_related("offer")
    for ob in qs:
        for pid, kind in picked[ob.pk]:
            out[pid][kind] = ob
    return out


def markets_by_offer(offer_ids):
    """{1차 관측 id: 그 1차에 붙은 실패 아닌 2차 최신} — assess의 '이 원가에 대한 비교'."""
    offer_ids = [i for i in offer_ids if i]
    if not offer_ids:
        return {}
    sub = (Observation.objects.filter(offer_id=OuterRef("pk"), record_type="market").exclude(quality="FAILED")
           .order_by("-observed_at", "-id").values("id")[:1])
    pairs = dict(Observation.objects.filter(pk__in=offer_ids).annotate(_m=Subquery(sub)).values_list("pk", "_m"))
    obs = Observation.objects.in_bulk([m for m in pairs.values() if m])
    return {o: obs[m] for o, m in pairs.items() if m in obs}


def counts(products):
    """{상품 id: (관측 수, 마지막 관측 시각)} — 화면의 관측 수·최근 확인."""
    rows = (Observation.objects.filter(product_id__in=_ids(products)).values("product_id")
            .annotate(n=Count("id"), last=Max("observed_at")).values_list("product_id", "n", "last"))
    return {pid: (n, last) for pid, n, last in rows}


def last_map(products, market="market", select_offer=False):
    """sales_due 반복문 대체: {상품 id: {"offer": 1차 최신, "market": 2차 최신}} (없는 종류는 빠짐).
    market="market"(실패 포함) 또는 "market_ok"(실패 제외)."""
    got = latest(products, ("offer", market), select_offer=select_offer)
    out = {}
    for pid, d in got.items():
        m = {}
        if "offer" in d:
            m["offer"] = d["offer"]
        if market in d:
            m["market"] = d[market]
        if m:
            out[pid] = m
    return out
