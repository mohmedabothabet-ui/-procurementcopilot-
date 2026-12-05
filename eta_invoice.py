# -*- coding: utf-8 -*-
"""v192 · بند 5 (جزء الفاتورة الإلكترونية): بناء مستند فاتورة بصيغة منظومة الفاتورة
الإلكترونية المصرية (ETA) الإصدار 1.0، والتحقق منه قبل أي إرسال.

المرجع: https://sdk.invoicing.eta.gov.eg/documents/invoice-v1-0/
البنية: document فيه issuer/receiver/documentType/documentTypeVersion/dateTimeIssued/
taxpayerActivityCode/internalId/invoiceLines[]/totalDiscount/totalSalesAmount/netAmount/
totalAmount/taxTotals[].

قاعدة: مفيش تخمين. أي حقل مطلوب مش موجود بيتسجل في problems ومش بيتحط له قيمة مخترعة.
الإرسال للمنظومة مش هنا: محتاج تسجيله الضريبي وتوكن الختم، فده بره نطاق الملف ده.
"""
from __future__ import annotations
import datetime
import math

DOC_TYPE = "i"
DOC_VERSION = "1.0"
CURRENCY = "EGP"
ROUND = 5

REQUIRED_ISSUER = ("type", "id", "name")
REQUIRED_ISSUER_ADDRESS = ("branchId", "country", "governate", "regionCity", "street", "buildingNumber")
REQUIRED_LINE = ("description", "itemType", "itemCode", "unitType", "quantity", "unitValue", "salesTotal", "netTotal", "total")
VALID_ITEM_TYPES = ("GS1", "EGS")
VALID_UNITS = ("EA", "KG", "GR", "LT", "MT", "CM", "MM", "KWH", "MON", "DAY", "HUR", "MIN", "CEN", "TON", "MTR", "INH", "FOT", "YRD", "MGM", "KGM", "PCE", "BX", "PK", "CT", "PF", "SET", "BG", "BO", "CQ")


def _r(v):
    try:
        return round(float(v), ROUND)
    except Exception:
        return None


def _line(row, item_map, tax_cfg, problems, idx):
    """سطر فاتورة واحدة من صف مبيعات. item_map: {الصنف: {"itemCode","itemType","unitType","taxRate","taxType"}}"""
    name = str(row.get("الصنف") or "").strip()
    qty = _r(row.get("الكمية"))
    price = _r(row.get("سعر البيع"))
    disc_rate = _r(row.get("الخصم %")) or 0.0
    meta = (item_map or {}).get(name) or {}
    item_code = str(meta.get("itemCode") or "").strip()
    item_type = str(meta.get("itemType") or "").strip()
    unit_type = str(meta.get("unitType") or "").strip()
    tax_rate = _r(meta.get("taxRate")) or 0.0
    tax_type = str(meta.get("taxType") or "").strip()

    if not name:
        problems.append("سطر %d: الصنف فاضي" % idx)
    if qty is None or qty <= 0:
        problems.append("سطر %d (%s): الكمية مش رقم موجب" % (idx, name or "?"))
        qty = 0.0
    if price is None or price < 0:
        problems.append("سطر %d (%s): سعر البيع مش رقم صحيح" % (idx, name or "?"))
        price = 0.0
    if not item_code:
        problems.append("سطر %d (%s): مفيش كود صنف (GS1/EGS) — مطلوب من المنظومة" % (idx, name or "?"))
    elif item_type and item_type not in VALID_ITEM_TYPES:
        problems.append("سطر %d (%s): نوع الكود %s مش من المسموح %s" % (idx, name or "?", item_type, VALID_ITEM_TYPES))
    if not unit_type:
        problems.append("سطر %d (%s): مفيش كود وحدة (unitType) — مطلوب من المنظومة" % (idx, name or "?"))
    elif unit_type not in VALID_UNITS:
        problems.append("سطر %d (%s): كود الوحدة %s مش في جدول الوحدات" % (idx, name or "?", unit_type))
    if tax_rate and not tax_type:
        problems.append("سطر %d (%s): فيه نسبة ضريبة %.2f%% من غير نوع ضريبة (taxType)" % (idx, name or "?", tax_rate))

    sales_total = _r(qty * price)
    disc_amount = _r(sales_total * disc_rate / 100.0)
    net_total = _r(sales_total - disc_amount)
    tax_amount = _r(net_total * tax_rate / 100.0) if tax_rate else 0.0
    total = _r(net_total + tax_amount)
    line = {
        "description": name,
        "itemType": item_type,
        "itemCode": item_code,
        "unitType": unit_type,
        "quantity": qty,
        "unitValue": {"currencySold": CURRENCY, "amountEGP": price},
        "salesTotal": sales_total,
        "discount": {"rate": disc_rate, "amount": disc_amount},
        "netTotal": net_total,
        "totalTaxableFees": 0.0,
        "itemsDiscount": 0.0,
        "total": total,
    }
    if tax_rate:
        line["taxableItems"] = [{"taxType": tax_type, "amount": tax_amount, "rate": tax_rate}]
    return line


def build(invoice_number, date_value, receiver, lines_df, issuer, item_map=None, activity_code="", channel=""):
    """يبني مستند ETA Invoice v1.0 من صفوف فاتورة بيع. بيرجّع (doc, problems)."""
    problems = []
    iss = dict(issuer or {})
    addr = dict(iss.get("address") or {})
    for k in REQUIRED_ISSUER:
        if not str(iss.get(k) or "").strip():
            problems.append("بيانات المُصدر: %s ناقص" % k)
    for k in REQUIRED_ISSUER_ADDRESS:
        if not str(addr.get(k) or "").strip():
            problems.append("عنوان المُصدر: %s ناقص" % k)
    if not str(activity_code or "").strip():
        problems.append("taxpayerActivityCode ناقص (كود النشاط الضريبي)")
    rec = dict(receiver or {})
    if not str(rec.get("id") or "").strip() and str(rec.get("type") or "P") == "B":
        problems.append("بيانات المستلم: id ناقص (رقم تسجيل المنشأة)")

    try:
        if isinstance(date_value, (datetime.date, datetime.datetime)):
            dt = date_value
        else:
            dt = datetime.datetime.fromisoformat(str(date_value).strip())
        if not isinstance(dt, datetime.datetime):
            dt = datetime.datetime(dt.year, dt.month, dt.day)
        issued = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception:
        problems.append("تاريخ الفاتورة مش مقروء: %r" % (date_value,))
        issued = ""

    lines = []
    df = lines_df
    if df is None or not hasattr(df, "to_dict"):
        problems.append("مفيش سطور فاتورة")
    else:
        for i, (_, row) in enumerate(df.iterrows(), start=1):
            lines.append(_line(row.to_dict() if hasattr(row, "to_dict") else row, item_map, None, problems, i))
    if not lines:
        problems.append("الفاتورة من غير سطور")

    total_sales = _r(sum(l.get("salesTotal") or 0 for l in lines))
    total_disc = _r(sum((l.get("discount") or {}).get("amount") or 0 for l in lines))
    net = _r(sum(l.get("netTotal") or 0 for l in lines))
    taxes = {}
    for l in lines:
        for t in (l.get("taxableItems") or []):
            taxes[t["taxType"]] = _r((taxes.get(t["taxType"]) or 0) + (t.get("amount") or 0))
    total_amount = _r(net + sum(taxes.values()))

    doc = {
        "issuer": {
            "type": str(iss.get("type") or "B"),
            "id": str(iss.get("id") or ""),
            "name": str(iss.get("name") or ""),
            "address": {k: str(addr.get(k) or "") for k in ("branchId", "country", "governate", "regionCity", "street", "buildingNumber")},
        },
        "receiver": {
            "type": str(rec.get("type") or "P"),
            "id": str(rec.get("id") or ""),
            "name": str(rec.get("name") or ""),
            "address": {k: str((rec.get("address") or {}).get(k) or "") for k in ("country", "governate", "regionCity", "street", "buildingNumber")},
        },
        "documentType": DOC_TYPE,
        "documentTypeVersion": DOC_VERSION,
        "dateTimeIssued": issued,
        "taxpayerActivityCode": str(activity_code or ""),
        "internalId": str(invoice_number or ""),
        "invoiceLines": lines,
        "totalDiscount": total_disc,
        "totalSalesAmount": total_sales,
        "netAmount": net,
        "totalAmount": total_amount,
        "taxTotals": [{"taxType": k, "amount": v} for k, v in sorted(taxes.items())],
    }
    if not str(invoice_number or "").strip():
        problems.append("رقم الفاتورة (internalId) ناقص")
    if not str(rec.get("name") or "").strip():
        problems.append("اسم المستلم ناقص")
    return doc, problems


def validate(doc):
    """يفحص المستند قبل أي إرسال. بيرجّع ليست مشاكل (فاضية = سليم بنيويًا)."""
    p = []
    if not isinstance(doc, dict):
        return ["المستند مش dict"]
    if doc.get("documentType") != DOC_TYPE:
        p.append("documentType لازم يكون 'i'")
    if str(doc.get("documentTypeVersion")) != DOC_VERSION:
        p.append("documentTypeVersion لازم يكون '1.0'")
    issued = str(doc.get("dateTimeIssued") or "")
    if not issued.endswith("Z"):
        p.append("dateTimeIssued لازم UTC وينتهي بـ Z")
    else:
        try:
            dt = datetime.datetime.strptime(issued, "%Y-%m-%dT%H:%M:%SZ")
            if dt > datetime.datetime.utcnow() + datetime.timedelta(minutes=5):
                p.append("dateTimeIssued في المستقبل")
        except Exception:
            p.append("dateTimeIssued مش بالصيغة yyyy-mm-ddThh:mm:ssZ")
    if not str(doc.get("taxpayerActivityCode") or "").strip():
        p.append("taxpayerActivityCode ناقص")
    if not str(doc.get("internalId") or "").strip():
        p.append("internalId ناقص")
    iss = doc.get("issuer") or {}
    if not str(iss.get("id") or "").strip():
        p.append("issuer.id ناقص")
    if not str((iss.get("address") or {}).get("branchId") or "").strip():
        p.append("issuer.address.branchId ناقص")
    lines = doc.get("invoiceLines") or []
    if not lines:
        p.append("مفيش invoiceLines")
    for i, l in enumerate(lines, start=1):
        for k in REQUIRED_LINE:
            if l.get(k) in (None, "", {}):
                p.append("سطر %d: %s ناقص" % (i, k))
        if l.get("itemType") and l.get("itemType") not in VALID_ITEM_TYPES:
            p.append("سطر %d: itemType مش GS1/EGS" % i)
        if l.get("unitType") and l.get("unitType") not in VALID_UNITS:
            p.append("سطر %d: unitType مش في الجدول" % i)
        uv = l.get("unitValue") or {}
        if str(uv.get("currencySold") or "") != CURRENCY:
            p.append("سطر %d: currencySold لازم EGP" % i)
        q, up = l.get("quantity") or 0, uv.get("amountEGP") or 0
        if _r(q * up) != _r(l.get("salesTotal")):
            p.append("سطر %d: salesTotal مش مطابق للكمية×السعر" % i)
        disc = (l.get("discount") or {}).get("amount") or 0
        if _r((l.get("salesTotal") or 0) - disc) != _r(l.get("netTotal")):
            p.append("سطر %d: netTotal مش مطابق للصافي بعد الخصم" % i)
    if lines:
        want = _r(sum(l.get("salesTotal") or 0 for l in lines))
        if _r(doc.get("totalSalesAmount")) != want:
            p.append("totalSalesAmount مش مطابق لمجموع السطور")
        want_net = _r(sum(l.get("netTotal") or 0 for l in lines))
        if _r(doc.get("netAmount")) != want_net:
            p.append("netAmount مش مطابق لمجموع السطور")
        tax_sum = _r(sum((t.get("amount") or 0) for t in (doc.get("taxTotals") or [])))
        if _r((doc.get("netAmount") or 0) + tax_sum) != _r(doc.get("totalAmount")):
            p.append("totalAmount مش مطابق للصافي + الضرايب")
    return p


# ---------------- فرز الفواتير: مين يتحوّل فاتورة إلكترونية ومين لأ ----------------
# القنوات في التطبيق: بالمنطقة، بالمندوب، نقدي، آجل (SALE_CHANNELS في core.py).
# الفاتورة الإلكترونية (B2B) للمستلم اللي ليه رقم تسجيل. بيع عابر أو نقدي مش هيتحوّل
# فاتورة من غير ما يتقال: بيتشال ويتحسب ويتشرح سببه.
B2B_CHANNELS = ("بالمندوب", "بالمنطقة", "آجل")
CASH_CHANNELS = ("نقدي",)

REASON_NO_CUSTOMER = "مفيش اسم عميل (بيع عابر) — الفاتورة الإلكترونية لازم مستلم مسجل"
REASON_CASH = "قناة نقدي — بيع نقدي، بيتحوّل فاتورة بس لو اخترت كده بنفسك"
REASON_MIXED_CUSTOMER = "الفاتورة فيها أكتر من عميل — مش هتتحوّل، راجع السطور"
REASON_MIXED_CHANNEL = "الفاتورة فيها أكتر من قناة — مش هتتحوّل، راجع السطور"
REASON_UNKNOWN_CHANNEL = "قناة مش معروفة: %s"
REASON_NO_LINES = "كل السطور بكمية صفر أو سالبة"


def split_invoices(sales_df, include_cash=False):
    """يقسّم سطور فواتير البيع لمجموعات. بيرجّع (invoices, excluded).

    invoices: [{"invoice","date","customer","channel","rows"(DataFrame),"lines"(int),"gross"(float)}]
    excluded: [{"invoice","customer","channel","lines","gross","reason"}]
    """
    invoices, excluded = [], []
    if sales_df is None or not hasattr(sales_df, "columns") or len(sales_df) == 0:
        return invoices, excluded
    df = sales_df.copy()
    for c in ("رقم الفاتورة", "العميل", "القناة", "الصنف", "التاريخ"):
        if c not in df.columns:
            df[c] = ""
    df["رقم الفاتورة"] = df["رقم الفاتورة"].astype(str).str.strip()
    df["العميل"] = df["العميل"].astype(str).str.strip()
    df["القناة"] = df["القناة"].astype(str).str.strip()

    def _num(v):
        try:
            return float(v)
        except Exception:
            return 0.0

    for inv_no, grp in df.groupby("رقم الفاتورة", sort=True):
        customers = [c for c in dict.fromkeys(grp["العميل"].tolist()) if c]
        channels = [c for c in dict.fromkeys(grp["القناة"].tolist()) if c]
        gross = _r(sum(_num(r.get("الكمية")) * _num(r.get("سعر البيع")) for _, r in grp.iterrows()))
        live = grp[[_num(r.get("الكمية")) > 0 and _num(r.get("سعر البيع")) >= 0 for _, r in grp.iterrows()]]
        base = {"invoice": inv_no or "(بدون رقم)", "customer": customers[0] if customers else "",
                "channel": channels[0] if channels else "", "lines": int(len(grp)), "gross": gross}
        reason = ""
        if not inv_no:
            reason = "الفاتورة من غير رقم"
        elif not customers:
            reason = REASON_NO_CUSTOMER
        elif len(customers) > 1:
            reason = REASON_MIXED_CUSTOMER
        elif len(channels) > 1:
            reason = REASON_MIXED_CHANNEL
        elif channels[0] not in B2B_CHANNELS + CASH_CHANNELS:
            reason = REASON_UNKNOWN_CHANNEL % channels[0]
        elif channels[0] in CASH_CHANNELS and not include_cash:
            reason = REASON_CASH
        elif len(live) == 0:
            reason = REASON_NO_LINES
        if reason:
            excluded.append(dict(base, reason=reason))
        else:
            invoices.append(dict(base, date=str(grp["التاريخ"].iloc[0] or "").strip(), rows=live))
    return invoices, excluded


def exclusion_summary(excluded):
    """ملخص المستبعد: صف لكل سبب مع عدد الفواتير وعدد السطور والقيمة."""
    rows = {}
    for e in excluded or []:
        r = rows.setdefault(e["reason"], {"السبب": e["reason"], "فواتير": 0, "سطور": 0, "القيمة": 0.0})
        r["فواتير"] += 1
        r["سطور"] += e["lines"]
        r["القيمة"] = _r(r["القيمة"] + (e.get("gross") or 0))
    return list(rows.values())


# ---------------- إعداداته: بتتحفظ في إعدادات التطبيق زي باقي الإعدادات ----------------
CFG_KEY = "eta_cfg_json"
ISSUER_ADDR_FIELDS = ("branchId", "country", "governate", "regionCity", "street", "buildingNumber")


def get_cfg(settings):
    """إعدادات الفاتورة الإلكترونية من إعدادات التطبيق (JSON). فاضي لو مفيش."""
    raw = (settings or {}).get(CFG_KEY)
    cfg = {}
    if isinstance(raw, dict):
        cfg = dict(raw)
    elif isinstance(raw, str) and raw.strip():
        try:
            import json as _j
            v = _j.loads(raw)
            if isinstance(v, dict):
                cfg = v
        except Exception:
            cfg = {}
    iss = dict(cfg.get("issuer") or {})
    iss["address"] = {k: str((iss.get("address") or {}).get(k) or "") for k in ISSUER_ADDR_FIELDS}
    return {
        "issuer": iss,
        "activity_code": str(cfg.get("activity_code") or "").strip(),
        "items": {str(k): dict(v or {}) for k, v in (cfg.get("items") or {}).items()},
        "customers": {str(k): dict(v or {}) for k, v in (cfg.get("customers") or {}).items()},
        "include_cash": bool(cfg.get("include_cash")),
    }


def save_cfg(settings, cfg):
    """نسخة جديدة من الإعدادات فيها إعدادات الفاتورة الإلكترونية."""
    import json as _j
    out = dict(settings or {})
    out[CFG_KEY] = _j.dumps(get_cfg({CFG_KEY: cfg or {}}), ensure_ascii=False)
    return out


def setup_problems(cfg):
    """اللي ناقص في إعداده العام (المُصدر وكود النشاط) قبل أي فاتورة."""
    p = []
    iss = (cfg or {}).get("issuer") or {}
    for k in REQUIRED_ISSUER:
        if not str(iss.get(k) or "").strip():
            p.append("بيانات المُصدر: %s ناقص" % k)
    for k in ISSUER_ADDR_FIELDS:
        if not str((iss.get("address") or {}).get(k) or "").strip():
            p.append("عنوان المُصدر: %s ناقص" % k)
    if not str((cfg or {}).get("activity_code") or "").strip():
        p.append("كود النشاط الضريبي (taxpayerActivityCode) ناقص")
    return p


def missing_items(sales_df, cfg):
    """أصناف في فواتيره ملهاش كود صنف/وحدة في الإعدادات — لازم يعرّفها الأول."""
    names = []
    if sales_df is not None and hasattr(sales_df, "columns") and "الصنف" in sales_df.columns:
        for n in dict.fromkeys(str(x).strip() for x in sales_df["الصنف"].tolist()):
            if not n:
                continue
            meta = ((cfg or {}).get("items") or {}).get(n) or {}
            if not str(meta.get("itemCode") or "").strip() or not str(meta.get("unitType") or "").strip():
                names.append(n)
    return names


def build_invoice(inv, cfg):
    """يبني مستند فاتورة واحدة من مجموعة خرجت من split_invoices. بيرجّع (doc, problems)."""
    cfg = cfg or {}
    cust = ((cfg.get("customers") or {}).get(inv.get("customer") or "") or {})
    receiver = {"type": "B", "id": str(cust.get("id") or ""), "name": inv.get("customer") or "",
                "address": dict(cust.get("address") or {})}
    date_value = inv.get("date") or datetime.date.today().isoformat()
    return build(inv.get("invoice"), date_value, receiver, inv.get("rows"), cfg.get("issuer") or {},
                 cfg.get("items") or {}, cfg.get("activity_code") or "", inv.get("channel") or "")


def prepare_all(sales_df, cfg, include_cash=None):
    """كل حاجة مرة واحدة: الفواتير الجاهزة، الموقوفة بسبابها، والمستبعدة بسببه."""
    cfg = cfg or {}
    if include_cash is None:
        include_cash = bool(cfg.get("include_cash"))
    invs, excluded = split_invoices(sales_df, include_cash=include_cash)
    ready, blocked = [], []
    for inv in invs:
        doc, probs = build_invoice(inv, cfg)
        if probs:
            blocked.append({"invoice": inv["invoice"], "customer": inv["customer"],
                            "channel": inv["channel"], "problems": probs})
        else:
            ready.append({"invoice": inv["invoice"], "customer": inv["customer"], "doc": doc,
                          "problems": validate(doc)})
    return {"ready": ready, "blocked": blocked, "excluded": excluded,
            "summary": exclusion_summary(excluded), "setup": setup_problems(cfg),
            "missing_items": missing_items(sales_df, cfg)}


# ---------------- الشاشة: كل حاجة جوه الملف ده عشان تعديل app.py يبقى سطرين ----------------
ADDR_LABELS = {"branchId": "رقم الفرع (branchId)", "country": "الدولة (كود حرفين)",
               "governate": "المحافظة", "regionCity": "المدينة", "street": "الشارع",
               "buildingNumber": "رقم المبنى"}
CUST_ADDR_FIELDS = ("country", "governate", "regionCity", "street", "buildingNumber")


def _item_names(sales_df, cfg):
    names = []
    if sales_df is not None and hasattr(sales_df, "columns") and "الصنف" in sales_df.columns:
        names += [str(x).strip() for x in sales_df["الصنف"].tolist() if str(x).strip()]
    names += [str(k).strip() for k in ((cfg or {}).get("items") or {}) if str(k).strip()]
    return list(dict.fromkeys(names))


def _customer_names(sales_df, cfg):
    names = []
    if sales_df is not None and hasattr(sales_df, "columns") and "العميل" in sales_df.columns:
        for _, r in sales_df.iterrows():
            nm = str(r.get("العميل") or "").strip()
            ch = str(r.get("القناة") or "").strip()
            if nm and ch in B2B_CHANNELS:
                names.append(nm)
    names += [str(k).strip() for k in ((cfg or {}).get("customers") or {}) if str(k).strip()]
    return list(dict.fromkeys(names))


def render_sales_eta(st, settings, sales_df, save_settings):
    """قسم الفاتورة الإلكترونية في صفحة البيع. save_settings(settings) بتحفظ الإعدادات."""
    import pandas as pd
    cfg = get_cfg(settings)
    prep = prepare_all(sales_df, cfg)

    st.subheader("🧾 الفاتورة الإلكترونية (منظومة الضرايب المصرية)")
    st.caption("بتحوّل فواتير البيع بالجملة لمستند بصيغة منظومة الفاتورة الإلكترونية إصدار 1.0. "
               "مفيش رقم بيتخمّن: أي حقل ناقص بيظهر باسمه بدل ما يتحوّل. "
               "الإرسال للمنظومة محتاج تسجيلك وتوكن الختم، وده بره التطبيق.")

    _m1, _m2, _m3 = st.columns(3)
    _m1.metric("فواتير جاهزة", len(prep["ready"]))
    _m2.metric("فواتير موقوفة", len(prep["blocked"]))
    _m3.metric("فواتير مستبعدة", sum(int(x["فواتير"]) for x in prep["summary"]))

    if prep["summary"]:
        st.caption("اللي اتشال من الفواتير وسببه — مفيش فاتورة بتتحوّل من غير ما تعرف ليه:")
        st.dataframe(pd.DataFrame(prep["summary"]), use_container_width=True, hide_index=True)
        if cfg["include_cash"]:
            if st.button("↩️ رجّع بيع النقدي برّه الفواتير", key="eta_cash_off",
                         help="الافتراضي إن بيع النقدي مش فاتورة إلكترونية. لو شغّلته بيرجع يتشال."):
                save_settings(save_cfg(settings, dict(cfg, include_cash=False)))
                st.rerun()
        else:
            if st.button("➕ خلّي بيع النقدي يتحوّل فاتورة كمان", key="eta_cash_on",
                         help="شغّله بس لو بيعك النقدي لمستلم مسجل بيه رقم تسجيل."):
                save_settings(save_cfg(settings, dict(cfg, include_cash=True)))
                st.rerun()

    # ---------- 1) بيانات المُصدر ----------
    with st.expander("⚙️ بياناتك الضريبية (بتتسجل في ملف بياناتي عندك)", expanded=bool(prep["setup"])):
        if prep["setup"]:
            st.warning("ناقص: " + " · ".join(prep["setup"][:8]) +
                       (" وكمان " + str(len(prep["setup"]) - 8) + " حقل" if len(prep["setup"]) > 8 else ""))
        _iss = cfg["issuer"] or {}
        _iaddr = _iss.get("address") or {}
        with st.form("eta_issuer_form"):
            _c1, _c2 = st.columns(2)
            _ty = _c1.selectbox("نوع المُصدر", ["B", "P"], index=0 if str(_iss.get("type") or "B") != "P" else 1,
                                help="B منشأة مسجلة، P شخص. صيدلية = B.")
            _id = _c2.text_input("رقم التسجيل الضريبي", value=str(_iss.get("id") or ""),
                                 help="رقمك في مصلحة الضرايب (الملف الضريبي) بالشكل اللي في شهادة التسجيل.")
            _nm = st.text_input("الاسم المسجل", value=str(_iss.get("name") or ""),
                                help="الاسم اللي على شهادة التسجيل الضريبي بالحرف.")
            _ac1, _ac2, _ac3 = st.columns(3)
            _vals = {}
            _vals["branchId"] = _ac1.text_input(ADDR_LABELS["branchId"], value=str(_iaddr.get("branchId") or "0"),
                                                help="رقم الفرع في منظومة الضرايب. أول فرع = 0.")
            _vals["country"] = _ac2.text_input(ADDR_LABELS["country"], value=str(_iaddr.get("country") or "EG"),
                                               help="كود الدولة بحرفين. مصر = EG.")
            _vals["governate"] = _ac3.text_input(ADDR_LABELS["governate"], value=str(_iaddr.get("governate") or ""),
                                                 help="المحافظة زي ما هي في شهادة التسجيل.")
            _ac4, _ac5, _ac6 = st.columns(3)
            _vals["regionCity"] = _ac4.text_input(ADDR_LABELS["regionCity"], value=str(_iaddr.get("regionCity") or ""),
                                                  help="المدينة أو المركز.")
            _vals["street"] = _ac5.text_input(ADDR_LABELS["street"], value=str(_iaddr.get("street") or ""),
                                              help="اسم الشارع.")
            _vals["buildingNumber"] = _ac6.text_input(ADDR_LABELS["buildingNumber"], value=str(_iaddr.get("buildingNumber") or ""),
                                                      help="رقم المبنى أو العلامة المميزة.")
            _act = st.text_input("كود النشاط الضريبي", value=str(cfg.get("activity_code") or ""),
                                 help="كود النشاط من جدول المنظومة (مثال نشاط صيدلية). لازم يكون من الجدول الرسمي.")
            if st.form_submit_button("💾 احفظ بياناتي الضريبية", use_container_width=True):
                _new = dict(cfg)
                _new["issuer"] = {"type": _ty, "id": _id.strip(), "name": _nm.strip(), "address": _vals}
                _new["activity_code"] = _act.strip()
                save_settings(save_cfg(settings, _new))
                st.rerun()

    # ---------- 2) أكواد الأصناف ----------
    _items = _item_names(sales_df, cfg)
    with st.expander("🔢 أكواد الأصناف والوحدات", expanded=bool(prep["missing_items"])):
        st.caption("كل صنف لازم كود GS1 أو EGS وكود وحدة من جدول المنظومة، ونسبة الضريبة بتاعته. "
                   "الصنف اللي مش متعرّف مش هيتحوّل فاتورة.")
        if prep["missing_items"]:
            st.warning("أصناف ناقصة التعريف: " + " · ".join(prep["missing_items"][:6]) +
                       (" وكمان " + str(len(prep["missing_items"]) - 6) if len(prep["missing_items"]) > 6 else ""))
        if not _items:
            st.info("مفيش أصناف في فواتيرك لسه — سجّل فاتورة بيع الأول.")
        else:
            with st.form("eta_items_form"):
                for _i, _name in enumerate(_items[:40]):
                    _meta = (cfg["items"] or {}).get(_name) or {}
                    st.markdown("**" + _name + "**")
                    _r1 = st.columns([2, 1, 1, 1, 1])
                    _code = _r1[0].text_input("كود الصنف", value=str(_meta.get("itemCode") or ""), key="eta_it_code_%d" % _i,
                                              help="كود GS1 (باركود دولي) أو EGS (كود المنظومة الداخلي) للصنف ده.")
                    _itype = _r1[1].selectbox("نوع الكود", list(VALID_ITEM_TYPES),
                                              index=0 if str(_meta.get("itemType") or "GS1") != "EGS" else 1,
                                              key="eta_it_type_%d" % _i, help="GS1 للباركود الدولي، EGS للكود الداخلي للمنظومة.")
                    _unit = _r1[2].selectbox("الوحدة", list(VALID_UNITS),
                                             index=list(VALID_UNITS).index(str(_meta.get("unitType"))) if str(_meta.get("unitType")) in VALID_UNITS else 0,
                                             key="eta_it_unit_%d" % _i, help="كود الوحدة من جدول المنظومة. EA = عبوة/قطعة.")
                    _trate = _r1[3].number_input("الضريبة %", min_value=0.0, max_value=100.0, step=0.5,
                                                 value=float(_meta.get("taxRate") or 0.0), key="eta_it_tax_%d" % _i,
                                                 help="نسبة ض.ق.م للصنف. صفر لو معفى — وسيب نوع الضريبة فاضي لو معفى.")
                    _ttype = _r1[4].text_input("نوع الضريبة", value=str(_meta.get("taxType") or ""), key="eta_it_tt_%d" % _i,
                                               help="كود نوع الضريبة من المنظومة (مثال T1 لض.ق.م). مطلوب لو النسبة أكبر من صفر.")
                if len(_items) > 40:
                    st.caption("بيظهر أول 40 صنف. باقي الأصناف بتظهر لما تخلص دول.")
                if st.form_submit_button("💾 احفظ أكواد الأصناف", use_container_width=True):
                    _new = dict(cfg)
                    _its = dict(cfg["items"] or {})
                    for _i, _name in enumerate(_items[:40]):
                        _its[_name] = {"itemCode": st.session_state.get("eta_it_code_%d" % _i, "").strip(),
                                       "itemType": st.session_state.get("eta_it_type_%d" % _i, "GS1"),
                                       "unitType": st.session_state.get("eta_it_unit_%d" % _i, "EA"),
                                       "taxRate": float(st.session_state.get("eta_it_tax_%d" % _i, 0.0) or 0.0),
                                       "taxType": st.session_state.get("eta_it_tt_%d" % _i, "").strip()}
                    _new["items"] = _its
                    save_settings(save_cfg(settings, _new))
                    st.rerun()

    # ---------- 3) أرقام تسجيل العملاء ----------
    _custs = _customer_names(sales_df, cfg)
    with st.expander("🏢 أرقام تسجيل العملاء"):
        st.caption("الفاتورة الإلكترونية لازم مستلم مسجل برقم تسجيل. العميل اللي ملوش رقم هنا مش هيتحوّل، وهيتقال لك.")
        if not _custs:
            st.info("مفيش عملاء بيع جملة في فواتيرك لسه.")
        else:
            with st.form("eta_cust_form"):
                for _i, _name in enumerate(_custs[:40]):
                    _c = (cfg["customers"] or {}).get(_name) or {}
                    _ca = _c.get("address") or {}
                    st.markdown("**" + _name + "**")
                    _cc = st.columns([2, 1, 1])
                    _cid = _cc[0].text_input("رقم التسجيل الضريبي", value=str(_c.get("id") or ""), key="eta_cu_id_%d" % _i,
                                             help="الرقم الضريبي للمستلم زي ما هو في شهادته. مفيش رقم = مفيش فاتورة إلكترونية.")
                    _cgov = _cc[1].text_input("المحافظة", value=str(_ca.get("governate") or ""), key="eta_cu_gov_%d" % _i,
                                              help="محافظة المستلم.")
                    _ccity = _cc[2].text_input("المدينة", value=str(_ca.get("regionCity") or ""), key="eta_cu_city_%d" % _i,
                                               help="مدينة المستلم.")
                    _cd = st.columns([2, 1, 1])
                    _cst = _cd[0].text_input("الشارع", value=str(_ca.get("street") or ""), key="eta_cu_st_%d" % _i,
                                             help="شارع المستلم.")
                    _cb = _cd[1].text_input("رقم المبنى", value=str(_ca.get("buildingNumber") or ""), key="eta_cu_bn_%d" % _i,
                                            help="رقم مبنى المستلم.")
                    _cco = _cd[2].text_input("الدولة", value=str(_ca.get("country") or "EG"), key="eta_cu_co_%d" % _i,
                                             help="كود الدولة بحرفين. مصر = EG.")
                if st.form_submit_button("💾 احفظ أرقام العملاء", use_container_width=True):
                    _new = dict(cfg)
                    _cs = dict(cfg["customers"] or {})
                    for _i, _name in enumerate(_custs[:40]):
                        _cs[_name] = {"id": st.session_state.get("eta_cu_id_%d" % _i, "").strip(),
                                      "address": {"country": st.session_state.get("eta_cu_co_%d" % _i, "EG").strip() or "EG",
                                                  "governate": st.session_state.get("eta_cu_gov_%d" % _i, "").strip(),
                                                  "regionCity": st.session_state.get("eta_cu_city_%d" % _i, "").strip(),
                                                  "street": st.session_state.get("eta_cu_st_%d" % _i, "").strip(),
                                                  "buildingNumber": st.session_state.get("eta_cu_bn_%d" % _i, "").strip()}}
                    _new["customers"] = _cs
                    save_settings(save_cfg(settings, _new))
                    st.rerun()

    # ---------- 4) المستند ----------
    st.markdown("**المستند**")
    if not prep["ready"] and not prep["blocked"]:
        st.info("مفيش فاتورة جملة جاهزة تتحوّل لسه. سجّل فاتورة بيع بالعميل والقناة (بالمندوب أو بالمنطقة أو آجل) الأول.")
        return
    _opts = ["%s — %s" % (x["invoice"], x["customer"]) for x in prep["ready"]] + \
            ["%s — %s (موقوفة)" % (x["invoice"], x["customer"]) for x in prep["blocked"]]
    _pick = st.selectbox("اختار الفاتورة", _opts, key="eta_pick", help="كل فاتورة بتتحوّل مستند لوحدها.")
    _idx = _opts.index(_pick)
    if _idx < len(prep["ready"]):
        _rec = prep["ready"][_idx]
        _doc = _rec["doc"]
        _a1, _a2, _a3 = st.columns(3)
        _a1.metric("الصافي", f"{_doc['netAmount']:,.2f} ج.م")
        _a2.metric("الضريبة", f"{sum(t['amount'] for t in _doc['taxTotals']):,.2f} ج.م")
        _a3.metric("الإجمالي", f"{_doc['totalAmount']:,.2f} ج.م")
        if _rec["problems"]:
            st.error("المستند فيه مشاكل: " + " · ".join(_rec["problems"][:8]))
        else:
            st.success("المستند سليم بنيويًا وحسابيًا. نزّله واحفظه، أو ارفعه على بوابة المنظومة بنفسك.")
        _payload = __import__("json").dumps(_doc, ensure_ascii=False, indent=2)
        st.download_button("⬇️ نزّل مستند الفاتورة (JSON)", data=_payload.encode("utf-8"),
                           file_name="ETA-%s.json" % _doc["internalId"], mime="application/json",
                           key="eta_dl", help="الملف بصيغة المنظومة. الإرسال نفسه بيتم من بوابة المنظومة بحسابك.")
        with st.expander("👁️ المستند كامل"):
            st.code(_payload, language="json")
    else:
        _rec = prep["blocked"][_idx - len(prep["ready"])]
        st.error("الفاتورة دي مش هتتحوّل لحد ما الحقول دي تتظبط:")
        for _p in _rec["problems"]:
            st.markdown("• " + _p)
