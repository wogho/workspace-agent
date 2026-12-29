from django.apps import AppConfig


def _fast_json_fields():
    """2026-12-03 Z617(사용자 'JSON 읽기 부품만 Rust로'): 장부 JSONField(관측 data 등)를 DB에서 읽을 때 json.loads 대신 orjson(Rust).
    감시기 1회에 24만 번 불려 9.5초 — 같은 결과를 3~6배 빨리. 디코더를 따로 지정한 필드·orjson이 못 읽는 값(64비트 넘는 정수 등)은
    원래 Django 방식 그대로(결과 동일)."""
    try:
        import orjson
        from ss_fast import has_digit_run   # 자체 Rust 부품(native/ss_fast, 설치 ss-native-build)
    except ImportError:
        return   # 느릴 뿐 결과는 같다. 정규식 검사 + orjson은 순정 json.loads보다 느려서(2만 줄 1.5초 대 0.9초) 대체로 쓰지 않는다
    from django.db.models import JSONField
    from django.db.models.fields.json import KeyTransform
    if getattr(JSONField.from_db_value, "_orjson", False):
        return
    orig = JSONField.from_db_value
    # orjson은 64비트 넘는 정수를 소수로 읽는다 → 숫자가 19개 이상 이어지면 원래 방식.
    # 2026-12-23 Z719: 이 검사(정규식)가 읽기 시간의 2/3였다 → Rust로 2만 줄 1.10초 → 0.02초, 검사+읽기 전체 1.5초 → 0.5초

    def from_db_value(self, value, expression, connection):
        if value is None or self.decoder is not None or not isinstance(value, (str, bytes)) \
                or (isinstance(expression, KeyTransform) and not isinstance(value, str)) \
                or has_digit_run(value if isinstance(value, str) else value.decode("utf-8", "replace"), 19):
            return orig(self, value, expression, connection)
        try:
            return orjson.loads(value)
        except orjson.JSONDecodeError:
            return orig(self, value, expression, connection)
    from_db_value._orjson = True
    JSONField.from_db_value = from_db_value


class LedgerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ledger'

    def ready(self):
        _fast_json_fields()
