# -*- coding: utf-8 -*-
"""v192: نقل مرة واحدة. السجلات التلاتة (سجل الأسعار، سجل العروض، التشغيلات) كانت جوه الحزمة
السحابية؛ الدالة دي بتنقلها لجدول user_logs وتشغّل الحفظ التلقائي، مرة واحدة بس.
آمنة إنها تتنادى كل تسجيل دخول: مفيش صفوف في الجدول + الحزمة فيها سجلات = تنقل، غير كده متعملش حاجة.
"""
import base64
import core as _c

_DONE = False

def _no(reason):
    return {"done": False, "reason": reason, "rows": {}}

def migrate_if_needed(url, key, token):
    """ترجّع {"done": bool, "reason": str, "rows": {part: n}, "cloud_save": str}"""
    global _DONE
    if _DONE:
        return _no("already ran in this process")
    try:
        row, _e = _c.user_data_load(url, key, token)
    except Exception as ex:
        return _no("load failed: %s" % ex)
    if not row or not row.get("data"):
        return _no("no record")
    data = str(row.get("data") or "")
    if not data.startswith(_c.PACK_MAGIC):
        return _no("record is not a pack")
    try:
        frames = _c.unpack_frames(base64.b64decode(data[len(_c.PACK_MAGIC):]))
    except Exception as ex:
        return _no("unpack failed: %s" % ex)
    present = {p: frames.get(p) for p in _c.LOGS_PARTS
               if frames.get(p) is not None and hasattr(frames.get(p), "__len__")}
    if not present:
        return _no("pack carries no logs")
    try:
        have, _e2 = _c.logs_load(url, key, token)
    except Exception as ex:
        return _no("table read failed: %s" % ex)
    if any((have or {}).get(p) is not None for p in _c.LOGS_PARTS):
        return _no("table already has rows")
    rows = {}
    for part, df in present.items():
        try:
            ch = _c.logs_to_chunks(df)
            ok, err = _c.logs_save(url, key, token, part, ch)
        except Exception as ex:
            return {"done": False, "reason": "save %s failed: %s" % (part, ex), "rows": rows}
        if not ok:
            return {"done": False, "reason": "save %s: %s" % (part, err), "rows": rows}
        rows[part] = len(df)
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
        return {"done": False, "reason": "record save failed: %s" % ex, "rows": rows}
    if not saved:
        return {"done": False, "reason": "record save: %s" % err2, "rows": rows}
    _DONE = True
    return {"done": True, "reason": "moved", "rows": rows, "cloud_save": "on"}
