# v192: الكود الحقيقي في core_v192.py، والملف ده بيعيد تصدير كل الأسماء زي ما هي
import core_v192 as _impl
for _k in dir(_impl):
    if not _k.startswith("__"):
        globals()[_k] = getattr(_impl, _k)
try:
    del _k
except NameError:
    pass

# v192: نقل السجلات مرة واحدة لجدول user_logs. بيتنادى جوه logs_load، وبيتأكد الأول
# إن الجدول فاضي، ولو فيه صفوف أو الحزمة مفيهاش سجلات مبيعملش حاجة.
_load_orig = _impl.logs_load

def logs_load(url, key, token):
    got, err = _load_orig(url, key, token)
    try:
        if not any((got or {}).get(p) is not None for p in LOGS_PARTS):
            import migrate_logs as _mig
            _mig.migrate_if_needed(url, key, token)
    except Exception:
        pass
    return got, err
