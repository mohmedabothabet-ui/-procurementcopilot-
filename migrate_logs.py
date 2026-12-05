# -*- coding: utf-8 -*-
"""v196: نقل السجلات مرة واحدة، آمن للتكرار وللانقطاع.

- حارس تشغيل (_RUNNING) بيتحط قبل أي قراءة بتمر على الدالة الملفوفة، فمفيش إعادة دخول.
- الحارس النهائي (_DONE) بيتحط لما النقل يكتمل أو لما يبقى مفيش حاجة تتنقل.
- كل جزء بيتنقل لوحده: الجزء اللي اتحفظ قبل كده بيتخطى، فالتشغيل الناقص بيكمل من مكانه.
- الحزمة مبتتلمسش غير لما كل الأجزاء تبقى في الجدول فعلًا (بعد قراءة تحقق).
"""
import base64
import core as _c

_DONE = False
_RUNNING = False


def _no(reason, rows=None):
    return {"done": False, "reason": reason, "rows": rows or {}}


def _raw_logs_load(url, key, token):
    fn = getattr(_c, "logs_load_raw", None) or _c.logs_load
    return fn(url, key, token)


def migrate_if_needed(url, key, token):
    global _RUNNING
    if _DONE:
        return _no("already ran in this process")
    if _RUNNING:
        return _no("migration already running")
    _RUNNING = True
    try:
        return _run(url, key, token)
    finally:
        _RUNNING = False


def _run(url, key, token):
    global _DONE
    try:
        row, _e = _c.user_data_load(url, key, token)
    except Exception as ex:
        return _no("load failed: %s" % ex)
    if not row or not row.get("data"):
        _DONE = True
        return _no("no record")
    data = str(row.get("data") or "")
    if not data.startswith(_c.PACK_MAGIC):
        _DONE = True
        return _no("record is not a pack")
    try:
        frames = _c.unpack_frames(base64.b64decode(data[len(_c.PACK_MAGIC):]))
    except Exception as ex:
        return _no("unpack failed: %s" % ex)
    present = {p: frames.get(p) for p in _c.LOGS_PARTS
               if frames.get(p) is not None and hasattr(frames.get(p), "__len__")}
    if not present:
        _DONE = True
        return _no("pack carries no logs")
    try:
        have, _e2 = _raw_logs_load(url, key, token)
    except Exception as ex:
        return _no("table read failed: %s" % ex)
    have = have or {}
    rows = {}
    payload = {}
    for p in present:
        try:
            payload[p] = _c.logs_to_chunks(present[p])
        except Exception as ex:
            return _no("chunks %s failed: %s" % (p, ex), rows)
    # الجزء الفاضي (صفر صفوف) مالوش حاجة تتنقل، ومش بنطلبه في التحقق
    todo = [p for p in _c.LOGS_PARTS if p in present and payload.get(p) and have.get(p) is None]
    for part in todo:
        df = present[part]
        try:
            ok, err = _c.logs_save(url, key, token, part, payload[part])
        except Exception as ex:
            return _no("save %s failed: %s" % (part, ex), rows)
        if not ok:
            return _no("save %s: %s" % (part, err), rows)
        rows[part] = len(df)
    try:
        now, _e3 = _raw_logs_load(url, key, token)
    except Exception as ex:
        return _no("verify read failed: %s" % ex, rows)
    now = now or {}
    missing = [p for p in present if payload.get(p) and now.get(p) is None]
    if missing:
        return _no("still missing after save: %s" % ",".join(missing), rows)
    rec = {k: v for k, v in frames.items() if k not in _c.LOGS_PARTS}
    st = rec.get("settings")
    if not isinstance(st, dict):
        st = {}
    st["cloud_save"] = "on"
    rec["settings"] = st
    try:
        pack = _c.PACK_MAGIC + base64.b64encode(_c.pack_frames(rec)).decode()
        ts = str(row.get("updated_at") or "")
        saved, err2, _nts, _cf = _c.cloud_save_checked(url, key, token, pack, ts)
    except Exception as ex:
        return _no("record save failed: %s" % ex, rows)
    if not saved:
        return _no("record save: %s" % err2, rows)
    _DONE = True
    reason = "moved" if len(todo) == len(present) else "resumed"
    return {"done": True, "reason": reason, "rows": rows, "cloud_save": "on"}
