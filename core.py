# -*- coding: utf-8 -*-
# v196: الكود الحقيقي في core_v192.py، والملف ده بيعيد تصدير كل الأسماء زي ما هي
import core_v192 as _impl
for _k in dir(_impl):
    if not _k.startswith("__"):
        globals()[_k] = getattr(_impl, _k)
try:
    del _k
except NameError:
    pass

# v196: قراءة السجلات الخام (من غير اللف) — بيستخدمها محرك النقل عشان مفيش إعادة دخول.
_load_orig = _impl.logs_load
logs_load_raw = _impl.logs_load

# v196: النقل مرة واحدة. الحارس بيتحط قبل أي قراءة بتمر على الدالة الملفوفة،
# والقيمة اللي بترجع للتطبيق هي حالة ما بعد النقل مش اللي قبلها.
_MIGRATING = False
_ATTEMPTS = 0
_MAX_ATTEMPTS = 3


def logs_load(url, key, token):
    global _MIGRATING, _ATTEMPTS
    got, err = _load_orig(url, key, token)
    if _MIGRATING:
        return got, err
    try:
        missing = [p for p in LOGS_PARTS if (got or {}).get(p) is None]
        if missing and _ATTEMPTS < _MAX_ATTEMPTS:
            _MIGRATING = True
            try:
                _ATTEMPTS += 1
                import migrate_logs as _mig
                res = _mig.migrate_if_needed(url, key, token)
            finally:
                _MIGRATING = False
            if isinstance(res, dict) and (res.get("done") or res.get("rows")):
                after, err2 = _load_orig(url, key, token)
                if after is not None:
                    got, err = after, err2
    except Exception:
        pass
    return got, err


# v193 · بند 5: قسم الفاتورة الإلكترونية في صفحة البيع.
def eta_section(st, settings):
    try:
        import eta_invoice as _eta
        _eta.render_sales_eta(st, settings or {}, st.session_state.get("mydata_sales_inv"),
                              lambda _s: st.session_state.__setitem__("mydata_settings", _s))
    except Exception as _e:
        try:
            st.caption("قسم الفاتورة الإلكترونية مش متاح دلوقتي: " + str(_e)[:140])
        except Exception:
            pass


# v193 · بند 10: أنواع العملاء
import segments as _seg
CUST_TYPES = _seg.CUST_TYPES
CUST_TYPES_HELP = _seg.CUST_TYPES_HELP
get_customers = _seg.get_customers
save_customer = _seg.save_customer


def cust_types_section(st, settings):
    try:
        import segments as _seg
        _seg.render(st, settings or {}, lambda _s: st.session_state.__setitem__("mydata_settings", _s))
    except Exception as _e:
        try:
            st.caption("قسم أنواع العملاء مش متاح دلوقتي: " + str(_e)[:140])
        except Exception:
            pass
