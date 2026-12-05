# ---------------- v192: سجل الأسعار وسجل العروض والتشغيلات في جدول لوحدهم ----------------
# التلاتة دول كانوا بيتحطّوا جوه الحزمة السحابية، والحزمة ليها سقف حجم. بقى ليهم جدول
# user_logs على السيرفر، والوصول ليه بس من الدوال اللي بتتحقق من التوكن.
LOGS_PARTS = ("history", "offer_log", "batches")
LOGS_CHUNK_CHARS = 600000


def _log_cell(v):
    """خلية → قيمة JSON آمنة: None للناقص، نص للتاريخ، رقم للنص الرقمي."""
    import datetime as _dtm
    if v is None:
        return None
    if isinstance(v, bool):
        return bool(v)
    if isinstance(v, int):
        return int(v)
    if isinstance(v, float):
        return None if pd.isna(v) else float(v)
    if isinstance(v, (_dtm.datetime, _dtm.date, _dtm.time)):
        return v.isoformat()
    if hasattr(v, "item"):
        try:
            return v.item()
        except Exception:
            pass
    try:
        if pd.isna(v):
            return None
    except Exception:
        pass
    return str(v)


def logs_to_chunks(df):
    """إطار → شرائح جاهزة للـRPC. كل شريحة فيها الأعمدة وأنواعها وصفوفها، والتقسيم
    بالحجم مش بالعدد عشان كل طلب يفضل صغير."""
    import json as _js
    if df is None or not hasattr(df, "columns") or len(df) == 0:
        return []
    cols = [str(c) for c in df.columns]
    if len(set(cols)) != len(cols):  # أعمدة مكررة: نسميها باسم فريد بدل ما نضيع عمود
        _seen = {}
        cols = []
        for c in [str(c) for c in df.columns]:
            _seen[c] = _seen.get(c, 0) + 1
            cols.append(c if _seen[c] == 1 else "%s (%d)" % (c, _seen[c]))
    dtypes = [str(t) for t in df.dtypes]
    chunks, cur, size = [], [], 0
    for row_vals in df.values.tolist():
        row = {c: _log_cell(v) for c, v in zip(cols, row_vals)}
        cur.append(row)
        size += len(_js.dumps(row, ensure_ascii=False, default=str)) + 2
        if size >= LOGS_CHUNK_CHARS:
            chunks.append(cur)
            cur, size = [], 0
    if cur:
        chunks.append(cur)
    return [{"chunk": i, "rows": len(c), "cols": cols, "dtypes": dtypes, "data": c}
            for i, c in enumerate(chunks)]


def chunks_to_frames(payload):
    """ردّ app_logs_load → {جزء: DataFrame}. مبيرفعش استثناء على جزء مش مفهوم."""
    out = {}
    if not isinstance(payload, dict):
        return out
    for part, chunks in payload.items():
        if part not in LOGS_PARTS or not isinstance(chunks, list) or not chunks:
            continue
        cols, dtypes, rows = [], [], []
        for ch in sorted([c for c in chunks if isinstance(c, dict)],
                         key=lambda x: int((x or {}).get("chunk") or 0)):
            if not cols and ch.get("cols"):
                cols = [str(c) for c in ch["cols"]]
            if not dtypes and ch.get("dtypes"):
                dtypes = [str(t) for t in ch["dtypes"]]
            for r in (ch.get("data") or []):
                if isinstance(r, dict):
                    rows.append(r)
        if not rows:
            continue
        try:
            df = pd.DataFrame([{c: r.get(c) for c in cols} for r in rows], columns=cols) if cols else pd.DataFrame(rows)
        except Exception:
            continue
        for col, dtp in zip(list(df.columns), dtypes):
            try:
                df[col] = df[col].astype(dtp)
            except Exception:
                pass
        out[part] = df
    return out


def logs_fingerprint(chunks):
    """بصمة محتوى جزء عشان نرفع اللي اتغير بس."""
    import hashlib as _hl, json as _js
    return _hl.sha256(_js.dumps(chunks or [], ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def split_logs(frames):
    """يفصل السجلات التلاتة عن باقي الإطارات: (الباقي, السجلات)."""
    rest, logs = {}, {}
    for k, v in (frames or {}).items():
        (logs if k in LOGS_PARTS else rest)[k] = v
    return rest, logs


def logs_save(url, key, token, part, chunks):
    """يحفظ جزء واحد بس. بيرجّع (True, None) أو (False, سبب عربي)."""
    if part not in LOGS_PARTS:
        return False, "جزء غير معروف."
    r, e = _rpc(url, key, "logs_save", {"p_tok": token or "", "p_part": part,
                                        "p_chunks": chunks if isinstance(chunks, list) else []}, timeout=120)
    return (r is not None), (None if r is not None else (e or "حفظ السجل ماتمش."))


def logs_load(url, key, token):
    """يقرا السجلات التلاتة مرة واحدة. بيرجّع ({جزء: DataFrame}, None) أو (None, سبب)."""
    r, e = _rpc(url, key, "logs_load", {"p_tok": token or "", "p_part": None}, timeout=120)
    if e:
        return None, e
    return chunks_to_frames(r), None


def logs_clear(url, key, token, part=None):
    r, e = _rpc(url, key, "logs_clear", {"p_tok": token or "", "p_part": part}, timeout=60)
    return (r is not None), (None if r is not None else (e or "المسح ماتمش."))
