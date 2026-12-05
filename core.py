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


# v193 · بند 5: قسم الفاتورة الإلكترونية في صفحة البيع. الشاشة كلها في eta_invoice.py،
# والملف ده بيديها سطر واحد يتنادى من app.py. أي خطأ بيظهر كسطر صغير ومش بيوقف الصفحة.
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

# v193 · بند 10: أنواع العملاء (صيدلية، موزع، مصنع، متجر صغير، أخرى).
# البند 11 (قطاعات تانية) لسه فكرة، فالقائمة مقفولة على اللي اتطلب.
import segments as _seg
CUST_TYPES = _seg.CUST_TYPES
CUST_TYPES_HELP = _seg.CUST_TYPES_HELP
get_customers = _seg.get_customers
save_customer = _seg.save_customer

# v193 · بند 10: قسم أنواع العملاء في صفحة البيع (الشاشة في segments.py)
def cust_types_section(st, settings):
    try:
        import segments as _seg
        _seg.render(st, settings or {}, lambda _s: st.session_state.__setitem__("mydata_settings", _s))
    except Exception as _e:
        try:
            st.caption("قسم أنواع العملاء مش متاح دلوقتي: " + str(_e)[:140])
        except Exception:
            pass
