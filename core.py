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


# v197 · بند 34: تحصين مساعد الأدمن — أي رقم في الرد لازم يكون له أصل في مخرجات الأدوات.
# مش بنلطّف الرد: لو رقم مش متأسس، الرد بيتحبس ويرجع سبب بدل نص مخترع.
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def _admin_nums(text):
    """كل الأرقام في نص (عربي أو إنجليزي) كأرقام عشرية، من غير ترقيم القوائم."""
    t = str(text or "").translate(_AR_DIGITS)
    out = []
    for line in t.splitlines():
        line = re.sub(r"^\s*\d{1,2}\s*[.)\-:]\s*(?=[^\s\d])", " ", line)
        line = re.sub(r"(?<=[.،:؟!])\s\d{1,2}\s*[.)]\s*(?=[^\s\d])", " ", line)
        for m in re.finditer(r"(?<![\w])\d+(?:\.\d+)?(?![\w])", line):
            try:
                v = float(m.group(0))
            except ValueError:
                continue
            if v not in out:
                out.append(v)
    return out


def admin_numbers_ungrounded(answer, evidence):
    """أرقام في الرد مالهاش أصل في المخرجات. قائمة فاضية = كل رقم متأسس."""
    ev = set(_admin_nums(evidence))
    return [n for n in _admin_nums(answer) if n not in ev]


def _fmt_nums(nums):
    return "، ".join((str(int(n)) if float(n).is_integer() else str(n)) for n in nums)


_EVID = []
_run_tool_orig = _impl._admin_run_tool
_agent_orig = _impl.admin_agent_ask


def _admin_run_tool(name, ins, store, today):
    """نفس أداة القراءة، بس بنسجّل مخرجاتها كدليل للأرقام."""
    out = _run_tool_orig(name, ins, store, today)
    try:
        _EVID.append(str(out))
    except Exception:
        pass
    return out


_impl._admin_run_tool = _admin_run_tool


def admin_agent_ask(ins, store, question, api_key, today=None, model=GROQ_MODEL, max_steps=4, history=None):
    """حلقة الأدوات زي ما هي، وبعدها تحقق أرقام. فشل التحقق = الرد محبوس."""
    try:
        _ctx = _impl.admin_ai_context(ins)
    except Exception:
        _ctx = None
    _EVID[:] = [str(_ctx)] if _ctx else []
    try:
        ok, rep, used = _agent_orig(ins, store, question, api_key, today=today,
                                    model=model, max_steps=max_steps, history=history)
    except TypeError:
        ok, rep, used = _agent_orig(ins, store, question, api_key, today=today,
                                    model=model, max_steps=max_steps)
    if ok:
        bad = admin_numbers_ungrounded(rep, "\n".join(_EVID))
        if bad:
            return False, ("الرد اتحبس: فيه أرقام مش موجودة في نتائج الأدوات (" + _fmt_nums(bad) +
                           "). مش هعرضه لحد ما يتقال رقم صح."), used
    return ok, rep, used
