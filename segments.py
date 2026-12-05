# -*- coding: utf-8 -*-
"""v193 · بند 10: أنواع العملاء — صيدلية، موزع، مصنع، متجر صغير، أخرى.

القائمة مقفولة على اللي في البند. بند 11 (قطاعات تانية) لسه فكرة، فمفيش إضافة هنا
لحد ما يطلبها. النوع بيتحفظ جوه نفس سجل العميل في customers_json كحقل type،
وأي عميل قديم بيتقرأ «صيدلية» افتراضيًا. مفيش أي تغيير في سعر أو حد ائتمان:
النوع بيوصف العميل بس، واللي هيستخدمه في التسعير هيبقى بند لوحده.
"""
from __future__ import annotations

CUST_TYPES = ["صيدلية", "موزع", "مصنع", "متجر صغير", "أخرى"]
DEFAULT_CUST_TYPE = "صيدلية"
CUST_TYPES_HELP = {
    "صيدلية": "عميل صيدلية — البيع بالتجزئة أو الجملة الصغيرة.",
    "موزع": "موزع بيشتري بكميات ويعيد التوزيع.",
    "مصنع": "مصنع أو شركة بتشتري منك مباشرة.",
    "متجر صغير": "متجر أو كشك صغير.",
    "أخرى": "أي نوع تاني مش في القائمة.",
}

try:
    from core_v192 import SALE_CHANNELS
except Exception:  # في الاختبار المحلي من غير core_v192
    SALE_CHANNELS = ["بالمنطقة", "بالمندوب", "نقدي", "آجل"]


def _json_get(settings, key, default):
    import json
    raw = (settings or {}).get(key)
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str) and raw.strip():
        try:
            v = json.loads(raw)
            return v if isinstance(v, dict) else default
        except Exception:
            return default
    return default


def get_customers(settings):
    """نفس سجل العملاء القديم، ومعاه نوع لكل عميل. القديم = صيدلية."""
    v = _json_get(settings, "customers_json", {})
    out = {}
    for k, rec in (v or {}).items():
        r = dict(rec or {})
        if str(r.get("type") or "").strip() not in CUST_TYPES:
            r["type"] = DEFAULT_CUST_TYPE
        out[str(k)] = r
    return out


def save_customer(settings, name, channel="نقدي", credit_limit=0.0, ctype=DEFAULT_CUST_TYPE):
    """يضيف أو يعدل عميل بنوعه. نفس التوقيع القديم + ctype اختياري في الآخر."""
    import json as _j
    out = dict(settings or {})
    cust = get_customers(out)
    nm = str(name or "").strip()
    if not nm:
        return out
    try:
        cl = max(float(credit_limit or 0), 0.0)
    except (TypeError, ValueError):
        cl = 0.0
    t = str(ctype or "").strip()
    if t not in CUST_TYPES:
        t = DEFAULT_CUST_TYPE
    cust[nm] = {"channel": channel if channel in SALE_CHANNELS else "نقدي",
                "credit_limit": cl, "type": t}
    out["customers_json"] = _j.dumps(cust, ensure_ascii=False)
    return out


def type_counts(customers):
    """عدد العملاء لكل نوع — للعرض المجمع، مش تخمين."""
    counts = {t: 0 for t in CUST_TYPES}
    for rec in (customers or {}).values():
        t = str((rec or {}).get("type") or DEFAULT_CUST_TYPE)
        counts[t] = counts.get(t, 0) + 1
    return {t: n for t, n in counts.items() if n}


def render(st, settings, save_settings):
    """قسم أنواع العملاء في صفحة البيع. بيحفظ على طول لما تدوس حفظ."""
    cust = get_customers(settings)
    st.subheader("👥 نوع العميل")
    st.caption("ده نوع العميل اللي بتبيع له — صيدلية، موزع، مصنع، متجر صغير، أو أخرى. "
               "مش نوع نشاطك إنت (اللي في الرئيسية)، والنوع وصف بس: مش بيغير أي سعر ولا حد ائتمان.")
    if not cust:
        st.info("لسه مفيش عملاء مسجلين. سجّل عميل من قسم «العملاء وحدود الائتمان» فوق، وبعدها تحدّد نوعه هنا.")
        return
    with st.form("cust_types_form"):
        picks = {}
        for i, (name, rec) in enumerate(sorted(cust.items())):
            c1, c2 = st.columns([3, 2])
            c1.markdown("**" + name + "**  \n" + "قناة: " + str(rec.get("channel") or "—") +
                        " · حد الائتمان: " + str(rec.get("credit_limit") or 0))
            cur = str(rec.get("type") or DEFAULT_CUST_TYPE)
            idx = CUST_TYPES.index(cur) if cur in CUST_TYPES else 0
            picks[name] = c2.selectbox("نوع العميل", CUST_TYPES, index=idx, key="ctype_%d" % i,
                                       help=CUST_TYPES_HELP.get(cur, "نوع العميل اللي بتبيع له."))
        if st.form_submit_button("💾 احفظ أنواع العملاء", use_container_width=True):
            new = dict(settings or {})
            data = {}
            for name, rec in cust.items():
                r = dict(rec)
                r["type"] = picks.get(name, r.get("type") or DEFAULT_CUST_TYPE)
                data[name] = r
            import json as _j
            new["customers_json"] = _j.dumps(data, ensure_ascii=False)
            save_settings(new)
            st.rerun()
    counts = type_counts(cust)
    if counts:
        st.caption("التوزيع الحالي: " + " · ".join("%s %d" % (t, n) for t, n in counts.items()))
