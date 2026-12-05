import re, io, difflib
import pandas as pd

AR = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")
def norm(s): return str(s).translate(AR).strip()
_AR_NUM = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬", "01234567890123456789.,")
def _pn(x, *a, **k):
    """v152: pd.to_numeric that also reads Arabic-Indic digits and their separators
    (٤ -> 4, ٣٫٥ -> 3.5, ١٬٢٥٠ -> 1250). Everything else behaves exactly like pd.to_numeric."""
    def _fix(v):
        if isinstance(v, str):
            t = v.translate(_AR_NUM).strip()
            # v153: one number followed only by unit text ("4 علب", "12 ج", "30 قرص") reads as that number.
            # Two numbers or an operator ("10+2", "3 x 8", "5-7") stay unread: ambiguous, never guessed.
            _m = re.fullmatch(r"([-+]?\d[\d,]*\.?\d*)\s*[^\d\s+*/x\u00d7\-.,:][^\d+*/\u00d7=]*", t)
            if _m: t = _m.group(1)
            return t.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", t) else t
        return v
    try:
        if isinstance(x, pd.Series):
            if x.dtype == object: x = x.map(_fix)
        elif isinstance(x, str): x = _fix(x)
    except Exception:
        pass
    return pd.to_numeric(x, *a, **k)

def num(s):
    if s is None or (isinstance(s, float) and pd.isna(s)): return None
    if isinstance(s, (int, float)): return float(s)
    t = norm(s)
    m = re.search(r"\d[\d.,]*", t)
    if not m: return None
    tok = m.group().strip(".,")
    if "," in tok and "." in tok:
        if tok.rfind(",") > tok.rfind("."): tok = tok.replace(".", "").replace(",", ".")
        else: tok = tok.replace(",", "")
    elif "," in tok:
        parts = tok.split(",")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) <= 3):
            tok = tok.replace(",", "")
        else:
            tok = tok.replace(",", ".")
    try:
        return float(tok)
    except ValueError:
        return None

# ---------- name matching (Arabic/English) ----------
def _fold(t):
    return (t.replace("\u0623", "\u0627").replace("\u0625", "\u0627").replace("\u0622", "\u0627").replace("\u0671", "\u0627")
             .replace("\u0649", "\u064a").replace("\u0626", "\u064a").replace("\u0624", "\u0648").replace("\u0629", "\u0647"))

_FORM = """mg mcg ml gm g iu tab tabs tablet tablets cap caps capsule capsules strip strips
amp amps ampoule ampoules syrup cream ointment drops spray supp sachet sachets vial
inhaler inhalers gel lotion shampoo solution suspension emulsion patch patches
fc ec sc cr sr xl xr im iv inf susp soln dose doses turbuhaler evohaler diskus respimat
nebules pen pens prefilled cartridge cartridges powder infusion for
film coated enteric soft hard nasal
دوسي دوسيس توربوهالير تيربوهالر جرعه جرعات قلم اقلام انبوله
مجم ملجم جم جرام مل قرص أقراص كبسولة كبسولات شريط شرائط أمبول امبولات شراب نقط قطرة
كريم مرهم بخاخ لبوس تحاميل فيال زجاجة"""
FORM_WORDS = set(_fold(w) for w in _FORM.split()) | {"سعر", "س", "ج"}

# canonical English key -> common Arabic name. Covers the common Egyptian pharmacy
# brands; the manual linking panel + روابط.xlsx file cover anything missing from it.
_ALIAS_AR = {
    "panadol": "بانادول", "panadol extra": "بانادول اكسترا", "brufen": "بروفين",
    "cataflam": "كاتافلام", "voltaren": "فولتارين", "aspirin": "اسبرين",
    "aspocid": "اسبوكسيد", "cetal": "سيتال", "solpadeine": "سولبادين",
    "ketofan": "كيتوفان", "mobic": "موبيك", "celebrex": "سيليبريكس",
    "arcoxia": "اركوكسيا", "diclac": "ديكلاك", "rapidus": "رابيدوس",
    "paracetamol": "باراسيتامول", "ibuprofen": "ايبوبروفين", "diclofenac": "ديكلوفيناك",
    "augmentin": "اوجمنتين", "zithromax": "زيثروماكس", "ciprocin": "سيبروسين",
    "flagyl": "فلاجيل", "amoxil": "اموكسيل", "amoxicillin": "اموكسيسيلين",
    "klacid": "كلاسيد", "suprax": "سوبراكس", "unasyn": "يوناسين",
    "vibramycin": "فيبراميسين", "erythrocin": "اريثروميسين", "hi-biotic": "هاي بيوتك",
    "megamox": "ميجاموكس", "tarivid": "تاريفيد", "rocephin": "روسيفين",
    "keflex": "كيفلكس", "zinnat": "زينات", "dalacin": "دالاسين",
    "amrizole": "امريزول", "metronidazole": "ميترونيدازول",
    "nexium": "نيكسيوم", "zantac": "زانتاك", "losec": "لوزيك",
    "pantoloc": "بانتولوك", "controloc": "كونترولوك", "omeprazole": "اوميبرازول",
    "motilium": "موتيليوم", "imodium": "ايموديوم", "smecta": "سميكتا",
    "buscopan": "باسكوبان", "librax": "ليبراكس", "colona": "كولونا",
    "dicetel": "دايسيتيل", "duphalac": "دوفالاك", "gaviscon": "جافيسكون",
    "famotidine": "فاموتيدين", "coloverin": "كولوفيرين", "antinal": "انتينال",
    "entocid": "انتوسيد", "forlax": "فورلاكس", "enterol": "انتيرول",
    "linex": "لينكس",
    "concor": "كونكور", "amlor": "املور", "norvasc": "نورفاسك",
    "coversyl": "كوفرسيل", "zestril": "زيستريل", "capoten": "كابوتين",
    "diovan": "ديوفان", "atacand": "اتاكاند", "micardis": "ميكارديس",
    "losartan": "لوزارتان", "plavix": "بلافيكس", "brilinta": "بريلينتا",
    "cordarone": "كوردارون", "isoptin": "ايزوبتين", "inderal": "اندرال",
    "tenormin": "تينورمين", "tritace": "تريتاس", "lasix": "لازيكس",
    "aldactone": "الداكتون", "natrilix": "ناتريليكس", "cardura": "كارديورا",
    "isoket": "ايزوكيت", "lanoxin": "لانوكسين",
    "lipitor": "ليبيتور", "zocor": "زوكور", "crestor": "كريستور",
    "atorvastatin": "اتورفاستاتين",
    "glucophage": "جلوكوفاج", "metformin": "ميتفورمين", "amaryl": "اماريل",
    "diamicron": "دياميكرون", "januvia": "جانوفيا", "galvus": "جالفوس",
    "trajenta": "تراجينتا", "forxiga": "فوركسيجا", "jardiance": "جارديانس",
    "mixtard": "ميكستارد", "lantus": "لانتوس", "humalog": "هيومالوج",
    "novorapid": "نوفورابيد", "actrapid": "اكترابيد", "insulatard": "انسولاتارد",
    "humulin": "هيومولين", "levemir": "ليفيمير", "insulin": "انسولين",
    "ventolin": "فنتولين", "pulmicort": "بولميكورت", "symbicort": "سيمبيكورت",
    "seretide": "سيريتايد", "singulair": "سينجولير", "montel": "مونتيل",
    "telfast": "تلفاست", "zyrtec": "زيرتيك", "claritine": "كلاريتين",
    "aerius": "ايريوس", "xyzal": "زيزال", "mucosolvan": "ميوكوسولفان",
    "bisolvon": "بيسولفون", "atrovent": "اتروفنت", "spiriva": "سبيريفا",
    "bricanyl": "بريكانيل", "flixotide": "فليكسوتايد",
    "fucidin": "فيوسيدين", "bactroban": "باكتروبان", "dermovate": "ديرموفيت",
    "betnovate": "بيتنوفيت", "elocon": "الوكون", "bepanthen": "بيبانثين",
    "canesten": "كانستين", "daktarin": "داكتارين", "lamisil": "لاميسيل",
    "zovirax": "زوفيراكس",
    "centrum": "سنتروم", "seven seas": "سفن سيز", "feroglobin": "فيروجلوبين",
    "neurobion": "نيوروبيون", "osteocare": "اوستيوكير", "ferose": "فيروز",
    "folic acid": "فوليك اسيد",
    "seroxat": "زيروكسات", "prozac": "بروزاك", "zoloft": "زولوفت",
    "cipralex": "سيبرالكس", "xanax": "زاناكس", "valium": "فاليوم",
    "dogmatil": "دوجماتيل", "stilnox": "ستيلنوكس", "melatonin": "ميلاتونين",
    "viagra": "فياجرا", "cialis": "سياليس", "omnic": "اومنيك",
    "rowatinex": "رواتينكس",
    "tobrex": "توبريكس", "vigamox": "فيجاموكس",
    "primolut nor": "بريمولوت نور", "duphaston": "ديوفاستون", "clomid": "كلوميد",
    "diane": "ديان", "yasmin": "ياسمين", "gynera": "جينيرا",
    "marevan": "ماريفان", "clexane": "كليكسان", "xarelto": "زيرالتو",
    "eliquis": "اليكويس",
    "eltroxin": "التروكسين", "euthyrox": "يوثيروكس", "neomercazole": "نيوميركازول",
    "medrol": "ميدرول", "celestone": "سيليستون", "zyloric": "زايلوريك",
    "myonal": "ميونال", "sirdalud": "سيردالود", "moov": "موف",
    "fastum": "فاستم", "fenistil": "فينيستيل",
    "congestal": "كونجستال", "comtrex": "كومتركس", "strepsils": "ستربسيلز",
    "betadine": "بيتادين", "vermox": "فيرموكس", "zentel": "زينتيل",
    "nasonex": "نازونكس", "avamys": "افاميس", "flixonase": "فليكسونيز",
    "otrivin": "اوتريفين",
}
ALIASES = {c: [c, a] for c, a in _ALIAS_AR.items()}
ALIASES["nexium"].append("نكسيوم")
ALIASES["mixtard"] += ["انسولين ميكستارد", "مكستارد"]
ALIASES["lantus"].append("انسولين لانتوس")
ALIASES["hi-biotic"] += ["hi biotic", "hibiotic"]
ALIASES["folic acid"].append("حمض الفوليك")
ALIASES["betnovate"].append("بيتنوفات")

_FORMS = (("liquid", ("شراب", "معلق", "syrup", "susp", "elixir", "محلول للشرب")),
          ("inj", ("حقن", "امبول", "أمبول", "فيال", "vial", "inj", "amp ")),
          ("topical", ("كريم", "مرهم", "جل ", "cream", "gel", "oint", "لوشن", "lotion")),
          ("drops", ("نقط", "قطره", "قطرة", "drops", "drop")),
          ("supp", ("لبوس", "تحاميل", "supp")),
          ("spray", ("بخاخ", "spray", "inhaler", "استنشاق")),
          ("solid", ("قرص", "اقراص", "أقراص", "كبسول", "tab", "cap", "كبسوله", "sachet", "اكياس", "فوار")))
def dose_form(s):
    """v152: coarse dosage-form class of an item name (liquid / inj / topical / drops / supp / spray / solid),
    or None when the name does not say. Two items of the same drug with different known forms are different items."""
    t = " " + _fold(norm(str(s)).lower()) + " "
    for k, ws in _FORMS:
        if any(_fold(w.lower()) in t for w in ws): return k
    return None
def forms_ok(a, b):
    fa, fb = dose_form(a), dose_form(b)
    return fa is None or fb is None or fa == fb

def _key(s):
    if s is None: return ""
    t = _fold(norm(s).lower())
    t = re.sub(r"\d+(?:[.,]\d+)?", " ", t)
    t = re.sub(r"[^\w\s]", " ", t)
    return " ".join(w for w in t.split() if w not in FORM_WORDS and len(w) > 1)

ALIAS_LOOKUP = {}
for _can, _vars in ALIASES.items():
    for _v in _vars + [_can]:
        ALIAS_LOOKUP[_key(_v)] = _can

def extend_aliases(df):
    """Merge a big name dictionary (columns: en, ar) into ALIAS_LOOKUP. Each row's
    canonical is the cleaned English name; both its Arabic and English spellings map
    to it, so any side of a file can be in either language. Returns rows merged."""
    n = 0
    for _, r in df.iterrows():
        c = _key(r.get("en"))
        if not c: continue
        ka = _key(r.get("ar"))
        ALIAS_LOOKUP[c] = c
        if ka and ka not in ALIAS_LOOKUP: ALIAS_LOOKUP[ka] = c  # first wins: oral forms before powder/IV
        n += 1
    return n

# ---------------- v118: Excel formula-injection guard (every xlsx we write) ----------------
_XL_DANGER = ("=", "+", "-", "@", "\t", "\r")
def _xl_cell(v):
    if isinstance(v, str) and v and v[0] in _XL_DANGER:
        try:
            float(v.replace(",", "")); return v          # a plain signed number stays a number-like text
        except ValueError:
            return "'" + v
    return v
def _xl_safe(df):
    """Prefix a single quote on text cells/headers that start with = + - @ so Excel never runs them as formulas
    (OWASP CSV/formula-injection rule). Idempotent: an already-prefixed cell starts with a quote and is left alone."""
    d = df.copy()
    d.columns = [_xl_cell(c) if isinstance(c, str) else c for c in d.columns]
    for col in d.columns:
        if d[col].dtype == object:
            d[col] = d[col].map(_xl_cell)
    return d
if not getattr(pd.DataFrame.to_excel, "_xl_guarded", False):
    _orig_to_excel = pd.DataFrame.to_excel
    def _guarded_to_excel(self, *a, **k):
        return _orig_to_excel(_xl_safe(self), *a, **k)
    _guarded_to_excel._xl_guarded = True
    pd.DataFrame.to_excel = _guarded_to_excel

def _xl_unquote(v):
    if isinstance(v, str) and len(v) > 1 and v[0] == "'" and v[1] in ("=", "+", "-", "@"):
        return v[1:]
    return v
if not getattr(pd.read_excel, "_xl_guarded", False):
    _orig_read_excel = pd.read_excel
    def _guarded_read_excel(*a, **k):
        r = _orig_read_excel(*a, **k)
        def fix(d):
            if isinstance(d, pd.DataFrame):
                d = d.copy()
                d.columns = [_xl_unquote(x) if isinstance(x, str) else x for x in d.columns]
                for col in d.columns:
                    if d[col].dtype == object: d[col] = d[col].map(_xl_unquote)
            return d
        return {k2: fix(v2) for k2, v2 in r.items()} if isinstance(r, dict) else fix(r)
    _guarded_read_excel._xl_guarded = True
    pd.read_excel = _guarded_read_excel
_AR2EN = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬،", "0123456789.,,")
def _tonum(s):
    """v117: numeric parse that reads Arabic-Indic digits and separators (٣٫٥ -> 3.5, ١٢٬٥٠٠ -> 12500). Bad text -> NaN."""
    ser = s if isinstance(s, pd.Series) else pd.Series(s)
    t = ser.map(lambda x: x if (x is None or isinstance(x, (int, float))) else str(x).translate(_AR2EN).replace(",", "").strip())
    return _pn(t, errors="coerce")

def _pdt(s):
    """v116: date parser that never swaps day and month on ISO strings (YYYY-MM-DD is read as year-month-day);
    other text is read day-first (Egypt). pandas' dayfirst=True alone swaps ISO dates and can invent wrong dates."""
    scalar = not isinstance(s, (pd.Series, pd.Index, list, tuple))
    ser = pd.Series([s]) if scalar else pd.Series(s)
    txt = ser.astype(str).str.strip()
    iso = txt.str.match(r"^\d{4}-\d{1,2}-\d{1,2}")
    out = pd.Series(pd.NaT, index=ser.index, dtype="datetime64[ns]")
    if iso.any():
        out[iso] = pd.to_datetime(txt[iso].str.extract(r"^(\d{4}-\d{1,2}-\d{1,2})")[0], format="%Y-%m-%d", errors="coerce")
    rest = ~iso
    if rest.any():
        out[rest] = pd.to_datetime(ser[rest], errors="coerce", dayfirst=True, format="mixed")
    return out.iloc[0] if scalar else out

def canon(s):
    """Canonical name key: folded spelling, no strengths/forms/packs, alias-resolved.
    A high-cutoff same-language fuzzy pass against the dictionary catches small
    spelling differences (جارديانس/جارديانسي) without cross-language guessing."""
    k = _key(s)
    if k in ALIAS_LOOKUP: return ALIAS_LOOKUP[k]
    # perf: results are cached per key, and the fuzzy pass only looks at dictionary keys whose
    # length can reach ratio >= 0.85 (min/max length >= 0.739). Same answer as the full scan.
    global _CANON_N, _CANON_CACHE, _CANON_BUCKETS
    if _CANON_N != len(ALIAS_LOOKUP):
        _CANON_N = len(ALIAS_LOOKUP); _CANON_CACHE = {}; _CANON_BUCKETS = {}
        for _kk in ALIAS_LOOKUP:
            _CANON_BUCKETS.setdefault(len(_kk), []).append(_kk)
    if k in _CANON_CACHE: return _CANON_CACHE[k]
    L = len(k)
    cand = []
    for _l in range(max(1, int(L * 0.73)), int(L / 0.73) + 2):
        cand.extend(_CANON_BUCKETS.get(_l, ()))
    m = difflib.get_close_matches(k, cand, n=1, cutoff=0.85)
    r = ALIAS_LOOKUP[m[0]] if m else k
    _CANON_CACHE[k] = r
    return r

_CANON_N = -1
_CANON_CACHE = {}
_CANON_BUCKETS = {}

LINK_COLS = ["اسم الصنف في العرض", "اسمه في ملف المخزون"]

def links_to_df(mapping):
    """Manual offer->stock links as a small DataFrame the user downloads and re-uploads."""
    return pd.DataFrame([{LINK_COLS[0]: k, LINK_COLS[1]: v} for k, v in (mapping or {}).items()], columns=LINK_COLS)

def df_to_links(df):
    """Parse a links file back into a mapping. Uses the named columns when present,
    otherwise the first two columns. Empty rows are skipped."""
    if df is None or df.empty: return {}
    if all(c in df.columns for c in LINK_COLS):
        a, b = LINK_COLS
    else:
        a, b = list(df.columns)[:2]
    out = {}
    for _, r in df.iterrows():
        x, y = r[a], r[b]
        if pd.isna(x) or pd.isna(y): continue
        x, y = str(x).strip(), str(y).strip()
        if x and y: out[x] = y
    return out

_STR_UNITS = r"(?:mg|mcg|ml|gm|g|iu|جم|مجم|ملجم|مل|وحده|وحدة|%)"

def strength(s):
    """Strength key for a name: unit-tagged numbers (500mg, 1جم) joined by /, else the
    first bare number (كونكور 5 -> '5'). Empty when the name carries no number."""
    if s is None: return ""
    t = _fold(norm(s).lower())
    nums = re.findall(r"(\d+(?:[.,]\d+)?)\s*" + _STR_UNITS, t)
    if nums: return "/".join(x.replace(",", ".") for x in nums)
    m = re.search(r"\d+(?:[.,]\d+)?(?:/\d+(?:[.,]\d+)?)+", t)  # combined strength: 50/250
    if m: return m.group().replace(",", ".")
    # bare-number fallback: a number straight before a pack word is a pack count
    # (24 قرص, 6 امبول), not a strength - skip it so it never poisons the match key
    for m in re.finditer(r"\d+(?:[.,]\d+)?", t):
        after = t[m.end():].lstrip()
        before = t[:m.start()].rstrip()
        # sheet artifacts: (72) is a row code, and a number after سعر is a price
        if before.endswith("(") and after.startswith(")"):
            continue
        if before.endswith("سعر") or before.endswith("س."):
            continue
        if re.match(r"^(?:قرص|اقراص|أقراص|كبسول|كبسولة|كبسولات|اقماع|أقماع|قمع|برطمان|عبوة|علبة|شريط|كيس|اكياس|أكياس|زجاجة|فيال|لبوس|تحاميل)\b", after):
            continue
        return m.group().replace(",", ".")
    return ""


def _letter_tokens(s):
    """Standalone one-letter tokens in a name (فيتامين ج / ب / د, دواء أ). canon() drops them, so two
    different products could collapse into one key. Spelling variants are folded (أ إ آ -> ا, ه ـ -> ه)."""
    t = re.sub(r"[ـ]", "", str(s or ""))
    t = t.translate(str.maketrans("أإآة", "اااه"))
    return frozenset(x for x in re.findall(r"(?<![\w])([^\W\d_])(?![\w])", t) if "\u0621" <= x <= "\u064a")


def letters_ok(a, b):
    """False when the two names carry different standalone letters (v102 safety: ج vs ب). Fail-closed."""
    return _letter_tokens(a) == _letter_tokens(b)


def _strength_ok(s, name):
    """False when both the wanted strength and the candidate's strength exist and differ."""
    t = strength(name)
    return not (s and t and s != t)


def approx_ok(a, b):
    """Safety gate for ANY fuzzy (approximate) name match. Fail-closed: two names that both carry a
    strength must carry the SAME strength, and their first words must be close (a spelling variant,
    not a different drug). Found on a real 10k-item stock file: 'سيفوتاكس 1 جم' was linked to the 500مجم pack."""
    try:
        sa, sb = strength(a), strength(b)
        if sa and sb and sa != sb:
            return False
        if not letters_ok(a, b):
            return False
        wa, wb = canon(a).split(), canon(b).split()
        if not wa or not wb:
            return False
        return difflib.SequenceMatcher(None, wa[0], wb[0]).ratio() >= 0.75
    except Exception:
        return False


def suggest_match(offer_item, stock_items):
    """Best stock-item guess for an unmatched offer item (manual mapping UI)."""
    stock_items = [str(s) for s in stock_items]
    c = canon(offer_item)
    for s in stock_items:
        if canon(s) == c and letters_ok(offer_item, s): return s
    cans = [canon(s) for s in stock_items]
    k = difflib.get_close_matches(c, cans, n=1, cutoff=0.6)
    if k and approx_ok(offer_item, stock_items[cans.index(k[0])]): return stock_items[cans.index(k[0])]
    kmap = {_key(s): s for s in stock_items}
    k = difflib.get_close_matches(_key(offer_item), list(kmap), n=1, cutoff=0.7)
    if k and approx_ok(offer_item, kmap[k[0]]): return kmap[k[0]]
    # اسم مقطوع آخره في المخزون: نفس أول كلمة (٤+ حروف) ونفس التركيز لو موجود
    w = c.split()
    if w and len(w[0]) >= 4:
        s_off = strength(offer_item)
        pref = [s for s in stock_items if canon(s).split() and canon(s).split()[0] == w[0]]
        same = [s for s in pref if strength(s) == s_off]
        if len(same) == 1: return same[0]
        if len(pref) == 1: return pref[0]
    return None

import datetime as dt
def parse_exp(s):
    """returns first-of-month-end date or None. Accepts MM/YYYY, YYYY-MM(-DD), DD/MM/YYYY, Excel dates and serials."""
    if s is None or (isinstance(s, float) and pd.isna(s)): return None
    if isinstance(s, (pd.Timestamp, dt.datetime, dt.date)): return pd.Timestamp(s).date()
    if isinstance(s, (int, float)):
        if 20000 <= float(s) <= 80000: return dt.date(1899, 12, 30) + dt.timedelta(days=int(s))
        return None
    t = norm(s)
    m = re.search(r"(\d{1,2})[/\-.](\d{4})\b", t)
    if m and 1 <= int(m.group(1)) <= 12: return dt.date(int(m.group(2)), int(m.group(1)), 28)
    # v152: pharma-standard MM/YY (03/27, 3-27, 03.27). 2-digit year only when it is a plausible
    # expiry year (2020..2049) and the first part is a month; anything else stays unknown (never guessed).
    m = re.fullmatch(r"\D*?(\d{1,2})\s*[/\-.]\s*(\d{2})\D*", t)
    if m and 1 <= int(m.group(1)) <= 12 and 20 <= int(m.group(2)) <= 49:
        return dt.date(2000 + int(m.group(2)), int(m.group(1)), 28)
    _mn = {"jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,"jul":7,"aug":8,"sep":9,"oct":10,"nov":11,"dec":12,
           "يناير":1,"فبراير":2,"مارس":3,"ابريل":4,"أبريل":4,"مايو":5,"يونيو":6,"يوليو":7,"اغسطس":8,"أغسطس":8,"سبتمبر":9,"اكتوبر":10,"أكتوبر":10,"نوفمبر":11,"ديسمبر":12}
    m = re.search(r"([A-Za-z\u0621-\u064a]{3,})\s*[-/ .]?\s*(\d{4}|\d{2})\b", t)
    if m:
        mo = _mn.get(m.group(1).lower()[:3]) or _mn.get(m.group(1))
        y = int(m.group(2)); y = y + 2000 if y < 100 else y
        if mo and 2020 <= y <= 2049: return dt.date(y, mo, 28)
    m = re.search(r"(\d{4})[/\-.](\d{1,2})(?:[/\-.](\d{1,2}))?", t)
    if m and 1 <= int(m.group(2)) <= 12: return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3) or 28))
    m = re.search(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})", t)
    if m and 1 <= int(m.group(2)) <= 12: return dt.date(int(m.group(3)), int(m.group(2)), min(int(m.group(1)), 28))
    return None

def guess_supplier_name(f, fallback=""):
    """Peek at the first rows of an Excel file for a company title line (شركة/مؤسسة/...)
    to pre-fill the supplier name. Falls back to the given fallback (file name)."""
    try:
        pos = f.tell()
        head = pd.read_excel(f, header=None, nrows=6)
        f.seek(pos)
    except Exception:
        try: f.seek(0)
        except Exception: pass
        return fallback
    for _, row in head.iterrows():
        for v in row:
            t = norm(v) if isinstance(v, str) else ""
            if re.search(r"(شرك|مؤسس|للأدوي|للمستلزم|pharma|medical|trading|trade)", t, re.I):
                t = re.split(r"[-–—:|]", t)[0].strip()
                if t: return t
    return fallback

def parse_excel(f, supplier):
    df, m, sheet, nsheets = read_excel_smart(f, ["item", "price"])
    # v186: قوايم «نقدي» بتكتب سعر الجمهور والخصم بدل سعر المورد (زي ملفات شركة العمودى).
    # بنقراها: السعر = سعر الجمهور، والخصم هو خصم المورد منه. لو مفيش عمودين واضحين زي كده بنرفض زي الأول.
    _pub_c = _dsc_c = None
    if "item" in m and "price" not in m:
        _pub_c = next((c for c in df.columns if re.search(r"جمهور|retail|public", str(c))), None)
        _dsc_c = next((c for c in df.columns if re.search(r"خصم|discount", str(c))), None)
        if _pub_c is not None and _dsc_c is not None and _pub_c != _dsc_c:
            m = dict(m)
            m["price"] = _pub_c
    if "item" not in m or "price" not in m: return []
    ci, cp = m["item"], m["price"]
    g = guess_columns(list(df.columns), ["discount", "min_qty", "expiry", "batch", "bonus"])
    cd, cm, ce, cb = g.get("discount"), g.get("min_qty"), g.get("expiry"), g.get("batch")
    if _dsc_c is not None:
        cd = _dsc_c   # v186: خصم المورد من سعر الجمهور
    # v150: a column named "السعر بعد الخصم" / "صافي السعر" holds the NET PRICE, not a discount.
    # Keep it out of the discount slot and turn it into a discount % against the list price.
    _net_re = re.compile(r"بعد\s*(ال)?خصم|صافي|الصافي|\bnet\b", re.I)
    cnet = next((c for c in df.columns if c != cp and c != ci and _net_re.search(norm(str(c)))
                 and "%" not in str(c) and "نسبة" not in str(c)), None)
    if cnet is not None and cd == cnet: cd = None
    if cd is None and cnet is None:
        # Some supplier sheets label the discount column oddly (القائمة / شركات / المرجح /
        # جملة / مندوب). Fail-safe fallback: an unmapped column whose values are all a
        # plausible discount percent (0 < v <= 70) is treated as the discount column.
        _skip = ("كود", "رقم", "code", "id", "سعر", "price", "صنف", "name", "كمية", "qty", "barcode", "باركود")
        _used = {ci, cp, cm, ce, cb}
        for c in df.columns:
            if c in _used or any(x in norm(str(c)).lower() for x in _skip): continue
            vals = _pn(df[c], errors="coerce").dropna()
            if len(vals) >= 10 and (vals > 0).mean() >= 0.8 and (vals <= 95).all() and vals.quantile(0.95) <= 70:
                cd = c
                break
    # v152: a percent-formatted Excel cell reads as a fraction (15% -> 0.15). When the whole column
    # is fractions in (0,1], read it as percent; a mixed column is left as typed.
    _dscale = 1.0
    if cd is not None:
        _dv = [x for x in (num(v) for v in df[cd]) if x is not None and x > 0]
        if len(_dv) >= 3 and all(x <= 1 for x in _dv): _dscale = 100.0
    rows = []
    for _, r in df.iterrows():
        p = num(r[cp])
        if pd.isna(r[ci]) or p is None or p <= 0: continue
        _disc = (num(r[cd]) or 0) * _dscale if cd else 0
        if not (0 <= _disc < 100): _disc = 0
        if cnet is not None and cd is None:
            _nv = num(r[cnet])
            _disc = round((1 - _nv / p) * 100, 4) if (_nv and p and 0 < _nv <= p) else 0
        rows.append(dict(item=str(r[ci]).strip(), supplier=supplier, price=p,
            discount=_disc, min_qty=(num(r[cm]) or 0) if cm else 0,
            expiry=parse_exp(r[ce]) if ce else None,
            expiry_unread=bool(ce and not pd.isna(r[ce]) and str(r[ce]).strip() not in ("", "-", "nan") and parse_exp(r[ce]) is None),
            batch=(str(r[cb]).strip() if cb and not pd.isna(r[cb]) else ""),
            bonus=(str(r[g["bonus"]]).strip() if g.get("bonus") and not pd.isna(r[g["bonus"]]) else "")))
    return rows


def parse_pdf(f, supplier):
    import pdfplumber
    rows = []
    with pdfplumber.open(f) as pdf:
        for pg in pdf.pages:
            for t in pg.extract_tables():
                if not t: continue
                h = [str(x or "") for x in t[0]]
                def ix(*ws): return next((i for i, x in enumerate(h) if any(w in x.lower() for w in ws)), None)
                i_i, i_p, i_d, i_m = ix("صنف", "اسم", "منتج", "دواء", "item", "product"), ix("سعر", "تكلفة", "price"), ix("خصم", "discount", "disc"), ix("حد", "كمية", "min", "moq")
                i_e, i_b = ix("صلاحية", "انتهاء", "expiry"), ix("تشغيلة", "باتش", "batch")
                for r in t[1:]:
                    if i_i is None or i_p is None: continue
                    p = num(r[i_p] or "")
                    if p is None: continue
                    rows.append(dict(item=str(r[i_i]).strip(), supplier=supplier, price=p,
                        discount=(num(r[i_d] or "") or 0) if i_d is not None else 0,
                        min_qty=(num(r[i_m] or "") or 0) if i_m is not None else 0,
                        expiry=parse_exp(r[i_e]) if i_e is not None else None,
                        batch=str(r[i_b] or "").strip() if i_b is not None else ""))
    return rows

_WA_TS_RE = re.compile(
    r"^\[?\s*"
    r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2,4})"
    r"\s*[,،]?\s+"
    r"\d{1,2}:\d{2}(?::\d{2})?"
    r"(?:\s*(?:[APap][Mm]|صباحًا|صباحاً|مساءً|[صم]))?"
    r"\s*\]?\s*(?:[-–]\s*)?")
_SENDER_RE = re.compile(r"^([^:]{1,40}):\s+")


def _wa_date(m):
    day, mo, yr = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if yr < 100: yr += 2000
    if 1 <= mo <= 12 and 1 <= day <= 31:
        return dt.date(yr, mo, day)
    return None


def split_whatsapp_messages(text):
    """Split a WhatsApp export (Android or iPhone) into (date, sender, body) messages.
    Covers both layouts ([d/m/y, h:mm:ss AM] vs d/m/y, h:mm -), 12/24h clocks, Arabic
    AM/PM markers (ص/م/صباحًا/مساءً) and Arabic-Indic digits. Lines without a timestamp
    join the message above them; when the text has no timestamps at all (a plain pasted
    price list) every line is its own message."""
    msgs = []
    seen_ts = False
    for raw in str(text).splitlines():
        line = norm(raw)
        if not line:
            continue
        m = _WA_TS_RE.match(line)
        if m:
            seen_ts = True
            rest = line[m.end():]
            sender = ""
            sm = _SENDER_RE.match(rest)
            if sm:
                sender, rest = sm.group(1).strip(), rest[sm.end():]
            msgs.append([_wa_date(m), sender, [rest] if rest else []])
        elif seen_ts and msgs:
            msgs[-1][2].append(line)
        else:
            msgs.append([None, "", [line]])
    return [(d, s, "\n".join(ls)) for d, s, ls in msgs if any(x.strip() for x in ls)]


def _price_row_from_line(line, supplier):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:جنيه|ج\b|EGP)", line)
    item = None
    price = None
    if m:
        item = line[:m.start()].strip(" -–:،")
        price = float(m.group(1).replace(",", "."))
    else:
        # v75: عروض واتس كتير بتكتب السعر من غير كلمة جنيه: «صنف - سعر 55 - خصم 14%» أو «صنف - 55 - 14%»
        ms = re.search(r"سعر\s*(\d+(?:[.,]\d+)?)", line)
        if ms:
            item = line[:ms.start()].strip(" -–:،")
            price = float(ms.group(1).replace(",", "."))
        else:
            segs = [s.strip() for s in re.split(r"[-–]", line) if s.strip()]
            if len(segs) >= 2:
                last = segs[-1]
                mp = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*%?", last)
                if mp and not re.search(r"(?:مجم|مل|جم|كبسولة|كبسول|قرص|اقراص|أقراص|وحدة|علبة|شرائط|شريط|امبول|امبولة)\s*$", last):
                    if last.endswith("%"):
                        if len(segs) >= 3 and re.fullmatch(r"\d+(?:[.,]\d+)?", segs[-2]):
                            item = " - ".join(segs[:-2]).strip(" -–:،")
                            price = float(segs[-2].replace(",", "."))
                    else:
                        item = " - ".join(segs[:-1]).strip(" -–:،")
                        price = float(mp.group(1).replace(",", "."))
        if item is not None:
            item = re.sub(r"^(سعر|عرض)\s*", "", item).strip(" -–:،")
        if item and price is not None:
            m = None
        elif item is None or price is None:
            return None
    if m is None and price is None: return None
    if not item: return None
    d = re.search(r"خصم\s*(\d+(?:[.,]\d+)?)", line)
    if not d:
        d = re.search(r"(\d+(?:[.,]\d+)?)\s*%\s*$", line)
    q = re.search(r"(?:أقل كمية|اقل كمية|الحد الأدنى|الحد الادنى)\s*(\d+)", line)
    e = re.search(r"(?:صلاحية|انتهاء|تاريخ الصلاحية)\s*:?\s*([\d/\-.]+)", line)
    b = re.search(r"(?:تشغيلة|باتش|batch)\s*:?\s*([A-Za-z0-9\-]+)", line, re.I)
    if m is not None: price = float(m.group(1).replace(",", "."))
    return dict(item=item, supplier=supplier, price=price,
        expiry=parse_exp(e.group(1)) if e else None, batch=b.group(1) if b else "",
        discount=float(d.group(1).replace(",", ".")) if d else 0, min_qty=int(q.group(1)) if q else 0)


def parse_whatsapp(text, supplier):
    rows = []
    for _d, _s, body in split_whatsapp_messages(text):
        for line in body.splitlines():
            r = _price_row_from_line(norm(line), supplier)
            if r: rows.append(r)
    return rows

def fix_stock(stock):
    g = guess_columns(list(stock.columns), ["item", "monthly_sales", "stock"])
    stock = stock.rename(columns={v: k for k, v in g.items()})
    for k in ["item", "stock", "monthly_sales"]:
        if k not in stock.columns: raise ValueError("عمود ناقص في ملف المخزون: " + k)
    for k in ["stock", "monthly_sales"]:
        stock[k] = stock[k].map(num)
    # Same item on several rows (batches, merged cells): merge into one row, summing
    # stock and sales, keeping the first written name. Different strengths of one brand
    # are different items and stay separate.
    stock = stock[["item", "stock", "monthly_sales"]].copy()
    stock["_c"] = stock["item"].map(lambda x: canon(x) + "#" + strength(x) + "#" + str(dose_form(x)))
    stock["_s"] = stock["stock"].fillna(0)
    stock["_m"] = stock["monthly_sales"].fillna(0)
    stock = (stock.groupby("_c", sort=False)
             .agg(item=("item", "first"), stock=("_s", "sum"), monthly_sales=("_m", "sum"))
             .reset_index(drop=True))
    return stock

def compare(offers, stock, cover_days=45, min_months=6, today=None, manual=None):
    manual = manual or {}
    today = today or dt.date.today()
    stock = fix_stock(stock)
    st = {str(r["item"]).strip(): r for _, r in stock.iterrows()}
    base = {}
    strong = {}
    for nm in st:
        c, s = canon(nm), strength(nm)
        base.setdefault(c, []).append(nm)
        strong.setdefault((c, s), nm)
    _cur = [""]
    def pick(c, s):
        """Best stock name for canonical c, preferring the same strength when given."""
        if s and (c, s) in strong and letters_ok(_cur[0], strong[(c, s)]) and forms_ok(_cur[0], strong[(c, s)]): return strong[(c, s)]
        cands = [x for x in (base.get(c) or []) if letters_ok(_cur[0], x) and forms_ok(_cur[0], x)]
        if not cands: return None
        if len(cands) == 1: return cands[0] if _strength_ok(s, cands[0]) else None
        for nm in cands:
            if not strength(nm): return nm
        return cands[0] if _strength_ok(s, cands[0]) else None
    # v65: فهرس توكنز للترشيح السريع — نفس نتيجة المسح الكامل من غير 0.12 ثانية للصنف
    _tok_idx = {}
    for _cc in base:
        for _t in set(_canon_tokens(_cc)):
            _tok_idx.setdefault(_t, set()).add(_cc)
    def shortlist(c):
        cand = set()
        for _t in set(_canon_tokens(c)):
            cand |= _tok_idx.get(_t, set())
        return list(cand) if cand else list(base)
    out, unmatched = [], []
    _kmap = {_key(x): x for x in st}
    _kl = list(_kmap)
    _memo = {}
    for o in offers:
        if o["item"] in manual and manual[o["item"]] in st:
            k = [manual[o["item"]]]
        elif o["item"] in _memo:
            k = list(_memo[o["item"]])
        else:
            c, s = canon(o["item"]), strength(o["item"])
            _cur[0] = o["item"]
            hit = pick(c, s)
            if hit and not letters_ok(o["item"], hit): hit = None
            if not hit:
                kk = difflib.get_close_matches(c, shortlist(c), n=1, cutoff=0.6)
                if kk:
                    _h = pick(kk[0], s)
                    if _h and approx_ok(o["item"], _h): hit = _h
            if not hit:
                # last resort: same-language fuzzy on stripped keys (no numbers,
                # no forms) so a shared strength like "400" cannot fake a match
                kmap = _kmap
                m2 = difflib.get_close_matches(_key(o["item"]), _kl, n=1, cutoff=0.7)
                if m2 and approx_ok(o["item"], kmap[m2[0]]): hit = kmap[m2[0]]
            k = [hit] if hit else []
            _memo[o["item"]] = tuple(k)
        if k:
            # v152: same drug but a different pack count (24 tab vs 12 tab) is not the same item to price against.
            _po, _ps = pack_size(o["item"]), pack_size(k[0])
            if _po and _ps and _po != _ps: k = []
            elif not forms_ok(o["item"], k[0]): k = []
        if not k: unmatched.append(o); continue
        o = dict(o, item=k[0], orig_item=o["item"], pack=pack_size(o["item"])); o["net"] = round(o["price"] * (1 - o["discount"] / 100), 2)
        _bn = parse_bonus(o.get("bonus"))
        if _bn != (0, 0, 0):
            o["net"] = round(o["net"] * _bonus_factor(_bn), 2)
            o["bonus_applied"] = str(o.get("bonus") or "")
        e = o.get("expiry")
        o["months_left"] = round((e - today).days / 30.4, 1) if e else None
        o["short_dated"] = bool(e and o["months_left"] < min_months)
        out.append(o)
    df = pd.DataFrame(out)
    if df.empty: return df, pd.DataFrame(), pd.DataFrame(unmatched)
    rows = []
    for item, g in df.groupby("item"):
        g = g.sort_values("net"); ok = g[~g.short_dated]
        best = (ok if len(ok) else g).iloc[0]; worst = g.iloc[-1]
        note = "" if len(ok) else "كل العروض قريبة الانتهاء"
        if "expiry_unread" in g.columns and bool(g.loc[g.index == best.name, "expiry_unread"].fillna(False).astype(bool).any()):
            note = (note + " | " if note else "") + "صلاحية العرض الأرخص مكتوبة بصيغة مش مفهومة، راجعها"
        _pks = {x for x in g["pack"].tolist() if x == x and x} if "pack" in g.columns else set()
        if len(_pks) > 1: note = (note + " | " if note else "") + "عروض بعبوات مختلفة (" + "، ".join(str(int(x)) for x in sorted(_pks)) + ") راجع العبوة قبل المقارنة"
        s = st[item]; need = max(0, round(s["monthly_sales"] * cover_days / 30 - s["stock"]))
        rows.append({"الصنف": item, "أرخص مورد": best.supplier, "السعر بعد الخصم": best.net,
            "أغلى سعر": worst.net, "التوفير %": round((1 - best.net / worst.net) * 100, 1) if worst.net else 0,
            "البونص": getattr(best, "bonus_applied", "") or (best.get("bonus") if hasattr(best, "get") else ""), "الكمية المقترحة": need, "حد أدنى عند الأرخص": best.min_qty, "التكلفة": round(need * best.net, 2),
            "الصلاحية": best.expiry if best.expiry else "", "الأشهر المتبقية": best.months_left, "التشغيلة": best.batch,
            "تنبيه": " | ".join(x for x in ["الكمية أقل من الحد الأدنى" if 0 < need < best.min_qty else "",
                note, f"{int((g.short_dated).sum())} عرض اتستبعد لقرب الانتهاء" if len(ok) and g.short_dated.any() else ""] if x)})
    return df, pd.DataFrame(rows), pd.DataFrame(unmatched)


def reorder_alert(stock, lead_days=7, safety_days=7, cover_days=45):
    """Per item: days of stock left, reorder date, urgency, suggested qty. Works from the stock file alone."""
    stock = fix_stock(stock)
    rows = []
    for _, r in stock.iterrows():
        s, m = num(r["stock"]) or 0, num(r["monthly_sales"]) or 0
        daily = m / 30
        left = round(s / daily, 1) if daily > 0 else None
        need = max(0, round(m * cover_days / 30 - s))
        if left is None: status = "لا مبيعات"
        elif left <= lead_days: status = "عاجل: اطلب النهارده"
        elif left <= lead_days + safety_days: status = "اطلب قريب"
        else: status = "كافي"
        rows.append({"الصنف": r["item"], "المخزون": s, "مبيعات الشهر": m, "أيام متبقية": left,
            "تاريخ النفاد": (dt.date.today() + dt.timedelta(days=int(left))) if left is not None else "",
            "الحالة": status, "الكمية المقترحة": need if status.startswith(("عاجل", "اطلب")) else 0})
    order = {"عاجل: اطلب النهارده": 0, "اطلب قريب": 1, "كافي": 2, "لا مبيعات": 3}
    df = pd.DataFrame(rows)
    return df.sort_values("الحالة", key=lambda s: s.map(order)).reset_index(drop=True)


def build_request_message(ra, supplier="", buyer="", reply_by="", with_expiry=True, min_months=6):
    """Ready-to-send Arabic price request (WhatsApp/email) for the items the reorder alert says to order."""
    df = ra[ra["الكمية المقترحة"] > 0]
    if df.empty: return ""
    lines = [("السلام عليكم" + (" أستاذ/ " + supplier if supplier else "")) + "،", "",
             "محتاجين عرض سعر للأصناف دي:", ""]
    for i, (_, r) in enumerate(df.iterrows(), 1):
        lines.append(f"{i}. {r['الصنف']} - الكمية: {int(r['الكمية المقترحة'])}")
    lines += ["", "لو سمحت وضّح لكل صنف: السعر، الخصم، أقل كمية، وتاريخ التوريد."]
    if with_expiry: lines.append(f"والصلاحية المتبقية لا تقل عن {min_months} شهور، مع رقم التشغيلة.")
    if reply_by: lines.append(f"محتاجين الرد قبل {reply_by}.")
    lines += ["", "شكرًا" + (" - " + buyer if buyer else "")]
    return "\n".join(lines)


def build_order_messages(cmp_df, buyer=""):
    """Final per-supplier order drafts from the comparison table. Draft only: the user
    reviews and sends himself. Items with suggested qty 0 are skipped; a line below the
    supplier's minimum is marked, never silently changed. Returns list of dicts."""
    df = cmp_df[cmp_df["الكمية المقترحة"] > 0]
    out = []
    for sup, g in df.groupby("أرخص مورد", sort=False):
        lines = ["السلام عليكم" + (" أستاذ/ " + str(sup) if sup else "") + "،", "",
                 "نرجو تجهيز الطلب ده:"]
        total = 0
        for _, r in g.iterrows():
            item, qty, price = r["الصنف"], int(r["الكمية المقترحة"]), float(r["السعر بعد الخصم"])
            minq = r.get("حد أدنى عند الأرخص")
            lt = round(qty * price, 2)
            total += lt
            note = "  (أقل من حد الأدنى للمورد: " + str(int(minq)) + ")" if minq and qty < minq else ""
            lines.append(f"- {item}: {qty} × {price:,.2f} = {lt:,.2f} جنيه{note}")
        lines += ["", f"إجمالي الطلب: {total:,.2f} جنيه", "نرجو تأكيد الطلب وموعد التسليم.",
                  "شكرًا" + (" - " + buyer if buyer else "")]
        out.append({"supplier": sup, "message": "\n".join(lines), "total": round(total, 2), "items": len(g)})
    return out





_AR_DIG = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
def parse_bonus(text):
    """Parse a bonus cell in either Egyptian form: units «10+2» (10 paid + 2 free) or
    percent «5%» (extra discount). Returns (bonus_get, bonus_free, bonus_pct).
    Unknown text -> (0, 0, 0) so the net price is never silently changed."""
    if text is None: return (0, 0, 0)
    s = str(text).translate(_AR_DIG).strip()
    if not s or s.lower() in ("none", "nan", "-"): return (0, 0, 0)
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:\+|/|\u0648)\s*(\d+(?:\.\d+)?)", s)
    if m: return (float(m.group(1)), float(m.group(2)), 0.0)
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", s)
    if m: return (0, 0, float(m.group(1)))
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    if m: return (0, 0, float(m.group(1)))
    return (0, 0, 0)

def _bonus_factor(bonus):
    bg, bf, bp = bonus
    f = bg / (bg + bf) if bg > 0 else 1.0
    return f * (1 - bp / 100)

def net_unit_cost(price, bonus_get=0, bonus_free=0, base_pct=0, cash_pct=0,
                  tax_egp=0, tax_pct=0, margin_egp=0, bonus_pct=0):
    """True net unit cost from the producer/distributor pricing structure:
    list price -> base discount (أساسي) -> cash discount (خصم نقدي) -> + item tax
    (fixed EGP and/or % of the discounted price) -> - per-unit margin/support
    (هامش ربح) -> bonus «10+2» spreads the paid cost over the received units.
    Every step is returned so the user can verify the arithmetic himself."""
    p = float(price or 0)
    _c = lambda v: min(100.0, max(0.0, float(v or 0)))
    base_pct, cash_pct, bonus_pct = _c(base_pct), _c(cash_pct), _c(bonus_pct)
    after_base = p * (1 - float(base_pct or 0) / 100)
    after_cash = after_base * (1 - float(cash_pct or 0) / 100)
    tax = float(tax_egp or 0) + after_cash * float(tax_pct or 0) / 100
    after_tax = after_cash + tax
    after_margin = after_tax - float(margin_egp or 0)
    bg, bf = float(bonus_get or 0), float(bonus_free or 0)
    factor = bg / (bg + bf) if bg > 0 and bf >= 0 else 1.0
    factor = factor * (1 - float(bonus_pct or 0) / 100)
    final = after_margin * factor
    return {"السعر": round(p, 2), "بعد الأساسي": round(after_base, 2),
        "بعد الخصم النقدي": round(after_cash, 2), "الضريبة": round(tax, 2),
        "بعد الضريبة": round(after_tax, 2), "بعد هامش الربح": round(after_margin, 2),
        "معامل البونص": round(factor, 4), "صافي الوحدة": round(final, 2),
        "الخصم الفعلي الكلي %": round((1 - final / p) * 100, 1) if p else 0}

# ---------------- per-item producer discounts (خصومات الأصناف) ----------------

DISCOUNT_COLS = ["الصنف", "الشركة", "أساسي %", "هامش جنيه", "ملاحظة"]

def fix_discounts(df):
    """Normalize a خصومات الأصناف sheet: fixed columns, numeric base/margin, no empty
    rows. Never raises; unknown extra columns are dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=DISCOUNT_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in DISCOUNT_COLS:
        if c not in d.columns: d[c] = ""
    d = d[DISCOUNT_COLS]
    for c in ("الصنف", "الشركة", "ملاحظة"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    for c in ("أساسي %", "هامش جنيه"):
        d[c] = _pn(d[c], errors="coerce")
    return d[d["الصنف"] != ""].reset_index(drop=True)

def find_item_discount(item, discounts):
    """Per-item base discount + margin lookup in the خصومات الأصناف sheet. Matches by
    canonical name + strength: a strength-carrying row only fills the same strength,
    a strength-free row only fills a lone same-name item, never guesses between
    strengths or duplicates (fail-closed). Returns the row as dict or None."""
    if discounts is None or len(discounts) == 0 or not str(item or "").strip():
        return None
    c, st_ = canon(item), strength(item)
    if not c: return None
    exact, lone = [], []
    for _, r in discounts.iterrows():
        if canon(r["الصنف"]) != c: continue
        rs = strength(r["الصنف"])
        if st_ and rs == st_: exact.append(r)
        elif not rs: lone.append(r)
    if len(exact) == 1: return exact[0].to_dict()
    if not exact and len(lone) == 1: return lone[0].to_dict()
    return None

# Regulated distributor+pharmacist discount ceilings (EDA decision 480/2026), used as
# a sanity check on user-entered numbers only, never as pricing data.
def discount_ceiling(imported=False, pack_price=None):
    """Max regulated combined discount (distributor + pharmacist) % of retail price:
    local <500 EGP/pack 35.5%, >=500: 31%; imported 30% / 25.8%. Unknown origin or
    pack price uses the most lenient ceiling to avoid false alarms."""
    try: pp = float(pack_price or 0)
    except (TypeError, ValueError): pp = 0
    if imported: return 25.8 if pp >= 500 else 30.0
    return 31.0 if pp >= 500 else 35.5

def discount_ceiling_warning(base_pct, cash_pct, imported=False, pack_price=None):
    """Warns when أساسي + نقدي exceeds the regulated ceiling: likely a typo to review."""
    total = float(base_pct or 0) + float(cash_pct or 0)
    ceil_ = discount_ceiling(imported, pack_price)
    if total > ceil_ + 0.001:
        return (f"مجموع الأساسي + النقدي ({total:g}%) أعلى من الحد النظامي المعتاد ({ceil_:g}%). "
                "راجع الأرقام. الحد من قرار هيئة الدواء 480/2026 وبيختلف حسب سعر العبوة ومحلي/مستورد.")
    return None

def implied_discount(retail, net_price):
    """Implied total discount % off the official retail price, computed from the user's
    own numbers. An estimate, never a verified figure. Returns rounded pct or None."""
    try:
        r, n = float(retail), float(net_price)
    except (TypeError, ValueError):
        return None
    if r <= 0 or n < 0: return None
    return round((1 - n / r) * 100, 1)

def build_agreed_offers(allo, cmp_df, suppliers):
    """Offer dicts for the items the chosen suppliers won in the comparison, keyed by the
    supplier's own item name (orig_item) so a later invoice written in the supplier's
    wording matches exactly. Used to hand the agreed offers to check_invoice without a
    manual re-upload."""
    won = {}
    for _, r in cmp_df.iterrows():
        won.setdefault(r["أرخص مورد"], set()).add(r["الصنف"])
    out = []
    for _, r in allo.iterrows():
        sup = r["supplier"]
        if sup not in suppliers or r["item"] not in won.get(sup, set()):
            continue
        def _num(x):
            return x if x is not None and not (isinstance(x, float) and pd.isna(x)) else 0
        out.append(dict(item=r["orig_item"] if r.get("orig_item") else r["item"],
            supplier=sup, price=float(r["price"]), discount=float(_num(r.get("discount", 0)) or 0),
            min_qty=_num(r.get("min_qty", 0)) or 0,
            expiry=r["expiry"] if pd.notna(r.get("expiry")) else None,
            batch=str(r.get("batch") or "")))
    return out

def parse_invoice(f):
    """Invoice/receipt Excel: item + unit price required, qty optional."""
    df, m, sheet, nsheets = read_excel_smart(f, ["item", "price"])
    if "item" not in m or "price" not in m: return []
    g = guess_columns(list(df.columns), ["qty"])
    cq = g.get("qty")
    rows = []
    for _, r in df.iterrows():
        p = num(r[m["price"]])
        if pd.isna(r[m["item"]]) or p is None: continue
        rows.append(dict(item=str(r[m["item"]]).strip(), price=p,
                         qty=(num(r[cq]) if cq else None)))
    return rows

_PACK_RE = re.compile(
    r"(\d+)\s*(?:tab|tabs|tablet|tablets|cap|caps|capsule|capsules|amp|amps|ampoule|ampoules"
    r"|sachet|sachets|قرص|اقراص|كبسوله|كبسولات|امبول|امبولات|كيس|اكياس)\b", re.I)

def pack_size(s):
    """Units per pack from a name (Panadol Extra 24 tab -> 24, كونكور 30 قرص -> 30).
    None when the name states no pack count."""
    if s is None: return None
    m = _PACK_RE.search(_fold(norm(str(s)).lower()))
    return int(m.group(1)) if m else None

def _no_pack(s):
    """Name text with the pack-count phrase removed, so strength() never reads a pack
    count as a strength (Panadol Extra 24 tab has strength '', not '24')."""
    return _PACK_RE.sub(" ", _fold(norm(str(s)).lower()))

def _is_strip(s):
    t = _fold(norm(str(s)).lower())
    return "شريط" in t or "strip" in t

def check_invoice(offers, invoice, invoice_vat=False, offer_vat=False, vat_rate=14.0):
    """Compare invoice lines to the agreed offer. Only exact dictionary matches get a
    price verdict. Fuzzy matches, strength conflicts, pack-size conflicts, strip-vs-box
    lines, multi-strength offers and multi-price lines are flagged for manual review
    (fail closed): they are never counted in the over-billing total and never drafted.
    invoice_vat / offer_vat: the side's prices include VAT, stripped at vat_rate before
    comparing so both sides stand on the same tax basis."""
    base = {}
    for o in offers:
        base.setdefault(canon(o["item"]), []).append(o)
    rows = []
    vat_div = 1 + vat_rate / 100

    def onet(o):
        return o["price"] * (1 - o.get("discount", 0) / 100) / (vat_div if offer_vat else 1)

    def out(line, status, o=None, net=None, pct=None, val=None, note="", inet=None):
        rows.append({"الصنف في الفاتورة": line["item"], "الصنف في العرض": (o or {}).get("item", ""),
            "المورد": (o or {}).get("supplier", ""), "سعر العرض بعد الخصم": net,
            "سعر الفاتورة": line["price"], "صافي الفاتورة قبل الضريبة": inet,
            "الفرق %": pct, "الكمية": line.get("qty"),
            "قيمة الفرق": val, "الحالة": status, "ملاحظة": note})

    for line in invoice:
        uprice = round(line["price"] / vat_div, 2) if invoice_vat else None
        cmp_price = uprice if invoice_vat else line["price"]
        c, s = canon(line["item"]), strength(_no_pack(line["item"]))
        cands = base.get(c)
        if not cands:
            kk = difflib.get_close_matches(c, list(base), n=1, cutoff=0.6)
            if kk and approx_ok(line["item"], base[kk[0]][0]["item"]):
                o0 = min(base[kk[0]], key=onet)
                out(line, "تحقق: المطابقة مش مؤكدة", o0, note="اتطابق تقريبي مع: " + o0["item"], inet=uprice)
            else:
                _mq = line.get("qty")
                _mv = round(cmp_price * float(_mq), 2) if (_mq and float(_mq) > 0) else round(cmp_price, 2)
                out(line, "صنف مش في العرض", val=_mv, inet=uprice,
                    note="الصنف مش في عرض السعر: سعره كامل داخل الإجمالي لحد ما تقرر")
            continue
        _fok = [o for o in cands if forms_ok(line["item"], o["item"])]
        if not _fok:
            out(line, "تحقق: الشكل الدوائي مختلف", cands[0],
                note="الفاتورة والعرض بشكلين دوائيين مختلفين (شراب/أقراص/كريم...): مش بيتقارنوا", inet=uprice)
            continue
        cands = _fok
        o_str = {id(o): strength(_no_pack(o["item"])) for o in cands}
        if s:
            same = [o for o in cands if o_str[id(o)] == s]
            nostr = [o for o in cands if not o_str[id(o)]]
            if same:
                cands = same
            elif nostr:
                cands = nostr
            else:
                strengths = sorted({o_str[id(o)] for o in cands})
                out(line, "تحقق: التركيز مختلف", cands[0], note="تركيز العرض: " + "، ".join(strengths), inet=uprice)
                continue
        else:
            nostr = [o for o in cands if not o_str[id(o)]]
            strengths = sorted({o_str[id(o)] for o in cands if o_str[id(o)]})
            if nostr:
                cands = nostr
            elif len(strengths) > 1:
                out(line, "تحقق: التركيز مش محدد في الفاتورة", cands[0],
                    note="تركيزات العرض: " + "، ".join(strengths), inet=uprice)
                continue
        ip = pack_size(line["item"])
        if ip is not None:
            same_p = [o for o in cands if pack_size(o["item"]) == ip]
            if same_p:
                cands = same_p
            else:
                opacks = sorted({pack_size(o["item"]) for o in cands if pack_size(o["item"])})
                if opacks:
                    out(line, "تحقق: حجم العبوة مختلفة", cands[0],
                        note="عبوة العرض: " + "، ".join(str(p) for p in opacks) + f" — عبوة الفاتورة: {ip}", inet=uprice)
                    continue
        elif _is_strip(line["item"]) and not any(_is_strip(o["item"]) for o in cands):
            out(line, "تحقق: الفاتورة بالشريط", cands[0],
                note="الفاتورة مسعّرة بالشريط والعرض بالعلبة أو الوحدة الكاملة", inet=uprice)
            continue
        nets = sorted({round(onet(o), 2) for o in cands})
        if len(nets) > 1:
            out(line, "غامض: أكتر من سعر في العروض", cands[0],
                note="الأسعار: " + "، ".join(f"{x:,.2f}" for x in nets), inet=uprice)
            continue
        net = nets[0]
        o = next(o for o in cands if round(onet(o), 2) == net)
        if net <= 0 or cmp_price <= 0:
            out(line, "تحقق: سعر صفر", o, net, note="سعر الفاتورة أو العرض صفر (بونص مجاني؟): مش بيتحسب فرق", inet=uprice)
            continue
        diff = round(cmp_price - net, 2)
        pct = round((cmp_price / net - 1) * 100, 1) if net else 0
        q = line.get("qty")
        if abs(pct) <= 0.5:
            status = "مطابق"
        elif pct > 0:
            status = f"أعلى من العرض بـ {pct}%"
        else:
            status = f"أقل من العرض بـ {abs(pct)}%"
        note = ""
        if invoice_vat: note += f"اتفكت ضريبة {vat_rate:g}% من سعر الفاتورة. "
        if offer_vat: note += f"سعر العرض بعد فك ضريبة {vat_rate:g}%. "
        _bn = str((o or {}).get("bonus") or "").strip()
        if _bn and _bn.lower() not in ("nan", "none", "0"):
            note += f"العرض فيه بونص ({_bn}): راجع إن البونص اتصرف في الاستلام. "
        out(line, status, o, net, pct, round(diff * q, 2) if q else diff, note.strip(), inet=uprice)
    return pd.DataFrame(rows)

def draft_invoice_dispute(chk, supplier="", buyer=""):
    """Draft-only message to the supplier listing over-billed lines and items missing
    from the offer. Empty string when the invoice is clean."""
    over = chk[chk["الحالة"].str.startswith("أعلى")]
    missing = chk[chk["الحالة"] == "صنف مش في العرض"]
    if over.empty and missing.empty: return ""
    lines = ["السلام عليكم" + (" أستاذ/ " + supplier if supplier else "") + "،", "",
             "راجعنا الفاتورة على عرض السعر المتفق عليه ولقينا الفروق دي:", ""]
    for _, r in over.iterrows():
        lines.append(f"- {r['الصنف في الفاتورة']}: اتسعّر {r['سعر الفاتورة']} والمتفق عليه {r['سعر العرض بعد الخصم']} (فرق {r['الفرق %']}%)")
    if not missing.empty:
        lines += ["", "أصناف في الفاتورة مش موجودة في العرض أصلًا:"]
        for _, r in missing.iterrows():
            lines.append(f"- {r['الصنف في الفاتورة']} بسعر {r['سعر الفاتورة']}")
    lines += ["", "نرجو التصحيح أو توضيح سبب الفرق.", "شكرًا" + (" - " + buyer if buyer else "")]
    return "\n".join(lines)


STYLES = ["ودي", "حازم", "التزام", "سريع"]

def draft_counter(reply_text, competing_net=None, days_left=None, lead_days=7, supplier="", target_discount=None, style="ودي", confirm_price=None, confirm_discount=None):
    """Rule-based Arabic counter-reply draft. Returns (draft, reasons). Never sent by the app."""
    rows = parse_whatsapp(reply_text, supplier) if reply_text else []
    r = rows[0] if rows else None
    reasons = []
    if r is None:
        import re as _re
        m = _re.search(r"(\d+(?:[.,]\d+)?)\s*(?:جنيه|ج\b|EGP|le\b)", reply_text or "", _re.I)
        p = float(m.group(1).replace(",", ".")) if m else None
        if p is None: return "", ["ما قدرتش أقرا سعر من رد المورد. اكتب الرقم مع كلمة جنيه."]
        r = dict(item="", price=p, discount=0, min_qty=0, expiry=None, batch="")
    if not r["price"] or r["price"] <= 0 or not (0 <= (r.get("discount") or 0) < 100):
        return "", ["السعر أو الخصم في الرد مش منطقي. راجع النص."]
    net = r["price"] * (1 - r["discount"] / 100)
    reasons.append(f"سعر المورد بعد الخصم: {net:.2f}")
    if r.get("discount"):
        reasons.append(f"قراءتي للرد: {r['price']:g} هو سعر القايمة وعليه خصم {r['discount']:g}%. لو {r['price']:g} هو السعر بعد الخصم أصلًا، الصافي الحقيقي {r['price']:g} — صححلي في نص الرد (اكتب «بعد الخصم»).")
    if re.search(r"بعد الخصم|بعد خصم|صافي", reply_text or "") and r.get("discount"):
        net = r["price"]
        reasons[-2] = f"سعر المورد بعد الخصم: {net:.2f}"
        reasons[-1] = "الرد بيقول «بعد الخصم» — اعتبرت السعر هو الصافي النهائي من غير خصم تاني."
    urgent = days_left is not None and days_left <= lead_days
    if days_left is not None:
        reasons.append(f"المخزون يكفي {days_left} يوم، ومدة التوريد {lead_days} يوم: " + ("عاجل، مفيش وقت للشد." if urgent else "عندك وقت للتفاوض."))
    gap = None
    if competing_net:
        gap = (net - competing_net) / net * 100
        reasons.append(f"أقل عرض تاني: {competing_net:.2f} (" + (f"أرخص منك بـ {gap:.1f}%" if gap > 0 else f"أغلى منك بـ {-gap:.1f}%") + ")")
    cheaper = gap is not None and gap > 1
    if style == "تلقائي":
        if urgent:
            style = "سريع"
            reasons.append("اقترحنا أسلوب سريع: المخزون أوشك يخلص ومفيش وقت للشد.")
        elif cheaper:
            style = "حازم"
            reasons.append(f"اقترحنا أسلوب حازم: في عرض تاني أرخص بـ {gap:.1f}% وده موقف قوي ليك.")
        elif days_left is not None and days_left >= lead_days + 14:
            style = "التزام"
            reasons.append("اقترحنا أسلوب التزام: المخزون مريح، نقدر نتفاوض على تكرار الطلبات بأفضل سعر.")
        else:
            style = "ودي"
            reasons.append("اقترحنا أسلوب ودي: الموقف متوازن والأفضل نحافظ على العلاقة.")
        reasons.append("تقدر تغيّر الأسلوب من القايمة لو حابب.")
    if style not in STYLES: style = "ودي"
    reasons.append(f"الأسلوب: {style}")
    tgt = None
    if cheaper:
        tgt = target_discount if target_discount else round(min(gap, 10), 1)
    asks = "مدة السداد، ميعاد التوريد، وتاريخ الصلاحية ورقم التشغيلة"
    mq = r.get("min_qty")
    lines = []
    if style == "ودي":
        lines.append("أهلا بحضرتك، شكرًا على العرض وعلى وقتك.")
        if cheaper and urgent:
            lines.append("محتاجين نقفل بسرعة. لو تقدر تقرّب السعر شوية نأكد الطلب النهارده.")
        elif cheaper:
            lines.append(f"في عندنا عرض أقل. لو تقدر تنزل الخصم لحوالي {tgt}% زيادة يبقى ممتاز ونقفل الكمية معاك.")
        elif gap is not None:
            lines.append("السعر مناسب، نتمنى نضبط معاك الشروط بس.")
        else:
            lines.append("هل في خصم ممكن تعمله لنا على الكمية دي؟")
        lines.append(f"ونحتاج نعرف: {asks}.")
        if mq and not urgent: lines.append(f"وأقل كمية عندكم {int(mq)}، ممكن تتخفض شوية؟")
        lines.append("شاكرين ليك.")
    elif style == "حازم":
        lines.append("شكرًا على العرض.")
        if cheaper:
            lines.append(f"السعر ده أعلى من عرض تاني عندنا. محتاجين خصم إضافي حوالي {tgt}% عشان نكمل.")
        elif gap is not None:
            lines.append("السعر مقبول. هنركز على الشروط.")
        else:
            lines.append("محتاجين أفضل سعر عندكم للكمية دي، وخصم أعلى من ده.")
        lines.append(f"أكد لنا: {asks}.")
        if mq and not urgent: lines.append(f"محتاجين تخفضوا أقل كمية ({int(mq)}).")
        lines.append("في انتظار ردك النهارده.")
    elif style == "التزام":
        lines.append("شكرًا على العرض. مهتمين نشتغل معاكم بشكل منتظم.")
        lines.append("لو الطلبات اتكررت أو زودنا الكمية، إيه أفضل سعر وخصم تقدروا تقدموه؟")
        if cheaper:
            lines.append(f"محتاجين نقرّب السعر لحوالي {tgt}% أقل من ده.")
        lines.append(f"ونحتاج نعرف: {asks}.")
        if mq and not urgent: lines.append(f"وممكن نناقش أقل كمية ({int(mq)}) مع جدول توريد متكرر؟")
        lines.append("شكرًا.")
    else:  # سريع
        lines.append("شكرًا على العرض.")
        if cheaper:
            lines.append(f"لو وصلنا لخصم زيادة حوالي {tgt}% نقدر نقرر النهارده.")
        else:
            lines.append("لو وصلنا لأفضل سعر عندكم نقدر نقرر النهارده.")
        lines.append(f"ابعتلنا بسرعة: {asks}.")
        lines.append("شكرًا.")
    if confirm_price or confirm_discount:
        parts = []
        if confirm_price: parts.append(f"السعر {confirm_price:g} جنيه")
        if confirm_discount: parts.append(f"الخصم {confirm_discount:g}%")
        cl = "نأكد الاتفاق: " + " و".join(parts) + ". لو ده متفق عليه، من فضلك أكّد لنا كتابيًا قبل ما نجهّز أي طلب."
        reasons.append("أضفت طلب تأكيد بالسعر/الخصم اللي كتبتهم. ده مش التزام بالطلب.")
    else:
        cl = "قبل أي طلب، محتاجين تأكيد كتابي بالسعر والخصم النهائيين."
        reasons.append("أضفت طلب تأكيد السعر والخصم النهائيين قبل الطلب. ده مش التزام بالطلب.")
    lines.insert(len(lines) - 1, cl)
    reasons.append("المسودة بتتكلم بس عن اللي دخلته: العرض التاني مذكور من غير اسم، ومفيش وعد بكمية معينة. راجع قبل ما تبعت.")
    return "\n".join(l for l in lines if l), reasons


def fix_expiry_stock(stock):
    g = guess_columns(list(stock.columns), ["item", "expiry", "cost", "stock"])
    stock = stock.rename(columns={v: k for k, v in g.items()})
    for k in ["item", "stock", "expiry", "cost"]:
        if k not in stock.columns: raise ValueError("عمود ناقص في ملف الصلاحيات: " + k + " (مطلوب: صنف، كمية، تكلفة، صلاحية)")
    for k in ["stock", "cost"]:
        stock[k] = stock[k].map(num)
    return stock


def expiry_risk(stock, months=3, today=None):
    """Value at risk from expiry: items (rows/batches) expiring within `months`, value = qty * unit cost. Sorted."""
    today = today or dt.date.today()
    stock = fix_expiry_stock(stock)
    rows = []
    for _, r in stock.iterrows():
        item = str(r["item"]).strip()
        if not item or item == "nan": continue
        qty, cost = num(r["stock"]) or 0, num(r["cost"]) or 0
        e = parse_exp(r["expiry"])
        ml = round((e - today).days / 30.4, 1) if e else None
        val = round(qty * cost, 2)
        if ml is None:
            status = "بدون تاريخ صلاحية"
        elif ml < 0:
            status = "منتهي"
        elif ml <= 1:
            status = "عاجل: أقل من شهر"
        elif ml <= months:
            status = "قريب الانتهاء"
        else:
            continue
        rows.append({"الصنف": item, "الكمية": qty, "تكلفة الوحدة": cost,
            "الصلاحية": str(e) if e else "", "الأشهر المتبقية": ml,
            "القيمة المعرضة للخسارة": val if ml is not None else 0,
            "الحالة": status})
    df = pd.DataFrame(rows)
    if df.empty: return df
    rank = {"منتهي": 0, "عاجل: أقل من شهر": 1, "قريب الانتهاء": 2, "بدون تاريخ صلاحية": 3}
    return df.sort_values(["الحالة", "الأشهر المتبقية", "القيمة المعرضة للخسارة"],
        key=lambda s: s.map(rank) if s.name == "الحالة" else s,
        ascending=[True, True, False]).reset_index(drop=True)


def sample_expiry_stock():
    """Invented demo rows so the report can be tried without uploading anything."""
    t = dt.date.today()
    def plus(m): return (t + dt.timedelta(days=int(m * 30.4))).replace(day=1)
    return pd.DataFrame([
        {"item": "أقراص تجريبية أ 500مجم 20قرص", "stock": 120, "cost": 185.0, "expiry": plus(-1)},
        {"item": "أقراص تجريبية ب 250مجم 24قرص", "stock": 300, "cost": 42.5, "expiry": plus(1)},
        {"item": "كبسول تجريبي ج 20قرص", "stock": 200, "cost": 31.0, "expiry": plus(2)},
        {"item": "شراب تجريبي د 120مل", "stock": 450, "cost": 27.0, "expiry": plus(3)},
        {"item": "أقراص تجريبية هـ 30قرص", "stock": 60, "cost": 150.0, "expiry": plus(3)},
        {"item": "كبسول تجريبي و 14قرص", "stock": 90, "cost": 210.0, "expiry": plus(8)},
        {"item": "نقط تجريبية ز 15مل", "stock": 50, "cost": 18.0, "expiry": ""},
    ])


SAMPLE_CHAT = """12/8/2026, 10:15 ص - مورد تجريبي: مستهلَك تجريبي أ - 110 جنيه خصم 3% أقل كمية 100
05/9/2026, 1:20 م - مورد تجريبي: مستهلَك تجريبي أ - 112 جنيه خصم 5%
20/10/2026, 11:05 ص - مورد تجريبي: أقراص تجريبية ب 250مجم 24قرص - 44 جنيه خصم 2%
الصبح بكره التوريد لو حابب
15/11/2026, 9:40 م - مورد تجريبي: مستهلَك تجريبي أ - 115 جنيه خصم 4%
15/11/2026, 9:41 م - مورد تجريبي: أقراص تجريبية ب 250مجم 24قرص - 43.5 جنيه خصم 3%
"""


def parse_whatsapp_dated(text, supplier):
    """parse_whatsapp plus the WhatsApp message date from Android or iPhone exports.
    Every price line inside a dated message gets that message's date, including the
    extra lines of a multi-line message."""
    rows = []
    for d, _s, body in split_whatsapp_messages(text):
        for line in body.splitlines():
            r = _price_row_from_line(norm(line), supplier)
            if r:
                rows.append(dict(r, date=d))
    return rows


def supplier_memory(rows):
    """Per supplier + item: offer count, last price/discount/date, best net price seen, and a note."""
    df = pd.DataFrame(rows)
    if df.empty: return df
    df["net"] = (df.price * (1 - df.discount / 100)).round(2)
    df["date"] = pd.to_datetime(df["date"])
    out = []
    for (sup, item), g in df.groupby(["supplier", "item"]):
        g2 = g.sort_values("date", na_position="first", kind="stable")
        last, best = g2.iloc[-1], g.loc[g.net.idxmin()]
        note = ""
        if best.net < last.net:
            note = f"آخر عرض أعلى من أفضل سعر شفناه بـ {(last.net / best.net - 1) * 100:.1f}%"
        elif last.net == best.net and len(g) > 1:
            note = "آخر عرض هو أفضل سعر شفناه"
        out.append({"المورد": sup, "الصنف": item, "عدد العروض": len(g),
            "آخر سعر": last.price, "آخر خصم %": last.discount, "آخر صافي": last.net,
            "آخر تاريخ": str(last["date"].date()) if pd.notna(last["date"]) else "",
            "أفضل صافي شفناه": best.net,
            "تاريخه": str(best["date"].date()) if pd.notna(best["date"]) else "",
            "ملاحظة": note})
    return pd.DataFrame(out).sort_values(["المورد", "الصنف"]).reset_index(drop=True)


HIST_COLS = ["التاريخ", "المورد", "الصنف", "السعر", "الخصم %", "الصافي"]


def rows_to_history(rows):
    out = []
    for r in rows:
        out.append({"التاريخ": str(r["date"]) if r.get("date") else "",
            "المورد": r["supplier"], "الصنف": r["item"],
            "السعر": r["price"], "الخصم %": r["discount"],
            "الصافي": round(r["price"] * (1 - r["discount"] / 100), 2)})
    return pd.DataFrame(out, columns=HIST_COLS)


def update_price_history(hist, rows):
    """Merge newly parsed offers into the history table; dedupe identical rows; sort by item then date."""
    new = rows_to_history(rows)
    if hist is not None and not hist.empty:
        missing = [c for c in HIST_COLS if c not in hist.columns]
        if missing:
            raise ValueError("عمود ناقص في ملف السجل: " + missing[0] + " (ارفع نفس ملف price_history.xlsx اللي حمّلته من التطبيق)")
        merged = pd.concat([hist[HIST_COLS].astype({"التاريخ": str}), new], ignore_index=True)
    else:
        merged = new
    merged["التاريخ"] = merged["التاريخ"].fillna("").astype(str).replace("nan", "")
    merged = merged.drop_duplicates(subset=HIST_COLS).reset_index(drop=True)
    merged["_d"] = pd.to_datetime(merged["التاريخ"], errors="coerce")
    return merged.sort_values(["الصنف", "_d"], na_position="last").drop(columns="_d").reset_index(drop=True)



def history_price_stats(hist, items):
    """Per stock item: last net price seen and lowest net price seen in the price
    history. Items match by canonical name + strength (كونكور 5 never mixes with
    كونكور 10); a history row with no strength only fills the lone same-name item or
    a strength-free one, never a guess between strengths. Dates compare as strings
    (YYYY-MM-DD sorts right; empty dates count as oldest)."""
    out = {}
    if hist is None or len(hist) == 0:
        return out
    items = [str(x) for x in items]
    bycanon = {}
    for it in items:
        bycanon.setdefault(canon(it), []).append(it)
    for _, r in hist.iterrows():
        nm = str(r["الصنف"])
        net = num(r["الصافي"])
        if net is None:
            continue
        c, s = canon(nm), strength(_no_pack(nm))
        cands = bycanon.get(c)
        if not cands:
            continue
        hits = [it for it in cands if strength(it) == s]
        if not hits and not s:
            nostr = [it for it in cands if not strength(it)]
            hits = nostr if nostr else (cands if len(cands) == 1 else [])
        d = str(r["التاريخ"] or "")
        for it in hits:
            st = out.setdefault(it, {"count": 0, "min": None, "min_date": "", "last": None, "last_date": ""})
            st["count"] += 1
            if st["min"] is None or net < st["min"]:
                st["min"], st["min_date"] = net, d
            if d >= st["last_date"]:
                st["last"], st["last_date"] = net, d
    return out

def price_history_summary(hist):
    """Per supplier + item: last net, change vs previous offer, min/max seen."""
    h = hist.copy()
    h["_d"] = pd.to_datetime(h["التاريخ"], errors="coerce")
    out = []
    for (sup, item), g in h.groupby(["المورد", "الصنف"]):
        g = g.sort_values("_d", na_position="first", kind="stable")
        last = g.iloc[-1]
        prev = g.iloc[-2] if len(g) > 1 else None
        change = None
        if prev is not None and prev["الصافي"]:
            change = round((last["الصافي"] / prev["الصافي"] - 1) * 100, 1)
        trend = "" if change is None else ("↑ زاد" if change > 0 else ("↓ قل" if change < 0 else "ثابت"))
        out.append({"المورد": sup, "الصنف": item, "عدد العروض": len(g),
            "آخر صافي": last["الصافي"], "آخر تاريخ": last["التاريخ"],
            "التغير عن السابق %": change, "الاتجاه": trend,
            "أقل صافي": round(g["الصافي"].min(), 2), "أعلى صافي": round(g["الصافي"].max(), 2)})
    return pd.DataFrame(out).sort_values(["المورد", "الصنف"]).reset_index(drop=True)


COL_SYNS = {
    "item": ["اسم الصنف", "إسم الصنف", "اسم الدواء", "الصنف", "صنف", "بيان", "اسم", "منتج", "دواء", "وصف", "item", "name", "product", "description", "drug", "medicine"],
    "stock": ["مخزون", "رصيد", "كمية", "متاح", "stock", "qty", "quantity", "balance", "on hand", "amount", "units"],
    "monthly_sales": ["مبيعات", "شهري", "معدل", "monthly", "sales", "average", "avg"],
    "expiry": ["صلاحية", "انتهاء", "expiry", "expiration", "exp"],
    "cost": ["تكلفة", "سعر الشراء", "شراء", "cost", "سعر", "price"],
    "price": ["سعر", "تكلفة", "price", "cost"],
    "discount": ["خصم", "discount", "disc"],
    "min_qty": ["حد", "أقل كمية", "اقل كمية", "min", "moq"],
    "batch": ["تشغيلة", "تشغيله", "باتش", "batch", "lot"],
    "qty": ["كمية", "العدد", "عدد", "qty", "quantity", "units"],
    "bonus": ["بونص", "bonus"],
}


def guess_columns(columns, fields):
    """Map canonical field names to actual column labels via normalized substring synonyms.
    Synonyms are tried most-specific first; each column is used at most once."""
    mapping, used = {}, set()
    for f in fields:
        for w in COL_SYNS.get(f, [f]):
            hit = next((c for c in columns if c not in used and w in norm(str(c)).lower()
                        and not (f == "item" and any(x in norm(str(c)).lower() for x in ("رقم", "كود", "code", "id")))
                        and not (f == "monthly_sales" and any(x in norm(str(c)).lower() for x in ("اجمالي", "إجمالي", "total", "مجموع"))
                                 and not any(y in norm(str(c)).lower() for y in ("شهري", "monthly")))), None)
            if hit is not None:
                mapping[f] = hit
                used.add(hit)
                break
    return mapping


OFFERS_AR = {"item": "الصنف", "supplier": "المورد", "price": "السعر", "discount": "الخصم %",
    "min_qty": "أقل كمية", "net": "الصافي", "bonus": "البونص", "expiry": "الصلاحية",
    "months_left": "الأشهر المتبقية", "batch": "التشغيلة"}


def offers_display(allo):
    """Arabic-titled offers table for display and Excel export."""
    df = allo.rename(columns=OFFERS_AR)
    df = df[[c for c in OFFERS_AR.values() if c in df.columns]]
    if "الصلاحية" in df.columns:
        df["الصلاحية"] = df["الصلاحية"].astype(str).replace("None", "")
    return df


def read_excel_smart(f, fields):
    """Read a messy real-world Excel: tries every sheet, sniffs the header row even with
    title rows above, drops blank and totals rows, forward-fills merged item cells.
    Returns (df, mapping, sheet_name, n_sheets): raw-labeled df + field->label guesses."""
    try:
        xls = pd.ExcelFile(f)
        _names = list(xls.sheet_names)
    except Exception:
        _data = f.read() if hasattr(f, "read") else open(f, "rb").read()
        _raw0 = read_biff_old(_data)   # BIFF2/3/4 (تصدير أورجا القديم) مبتتقريش بالمكتبات العادية
        if _raw0 is None:
            raise ValueError("الملف مش بيتقري: الصيغة دي مش مدعومة. احفظه xlsx أو csv وجرّب تاني.")
        _raw0 = _orga_decode_df(_raw0)   # العناوين العربية في BIFF القديم بتيجي بترميز معكوس: صلّحه قبل كشف صف العناوين
        xls = None
        _names = ["Sheet1"]
    best = None
    for sheet in _names:
        raw = (pd.read_excel(xls, sheet_name=sheet, header=None) if xls is not None else _raw0.copy()).dropna(how="all")
        if raw.empty: continue
        hdr_i, hdr_map = None, {}
        for i in range(min(20, len(raw))):
            labels = [norm(str(x)) for x in raw.iloc[i].tolist()]
            m = guess_columns(labels, fields)
            if len(m) > len(hdr_map): hdr_i, hdr_map = i, m
            if len(m) == len(fields): break
        if hdr_i is None or not hdr_map: continue
        df = raw.iloc[hdr_i + 1:].copy()
        _labs = [norm(str(x)) for x in raw.iloc[hdr_i].tolist()]
        # v186: خلايا العنوان الفاضية بتتقري "nan"، ولو اتكررت df[c] بيرجّع DataFrame مش Series
        # (خطأ TypeError: arg must be a list, tuple, 1-d array, or Series على ملفات «مخزن النجوم»).
        _blank = [c in ("", "nan", "none") for c in _labs]
        if any(_blank):
            _keepc = [not (b and df.iloc[:, i].isna().all()) for i, b in enumerate(_blank)]
            if not all(_keepc):
                df = df.iloc[:, [i for i, k in enumerate(_keepc) if k]]
                _labs = [_labs[i] for i, k in enumerate(_keepc) if k]
        if len(set(_labs)) != len(_labs):
            _seen_c = {}
            _uniq = []
            for c in _labs:
                if c in _seen_c:
                    _seen_c[c] += 1
                    _uniq.append("%s#%d" % (c, _seen_c[c]))
                else:
                    _seen_c[c] = 0
                    _uniq.append(c)
            _labs = _uniq
        df.columns = _labs
        df = df.dropna(how="all")
        icol = hdr_map.get("item", df.columns[0])
        df = df[~df[icol].astype(str).str.contains("إجمالي|اجمالي|مجموع|total", case=False, na=False)]
        df[icol] = df[icol].ffill()
        df = df.reset_index(drop=True)
        if df.empty: continue
        if best is None or len(hdr_map) > len(best[1]):
            best = (df, hdr_map, sheet)
        if len(hdr_map) == len(fields): break
    if best is None:
        raise ValueError("ما قدرتش ألاقي صف عناوين فيه الأعمدة المطلوبة في أي sheet من الملف. "
            "اتأكد إن الملف فيه صف عناوين واضح (صنف، كمية، ...) أو جرّب ملف تاني.")
    return best[0], best[1], best[2], len(_names)


# ---------------- unified user data file (بياناتي.xlsx) ----------------

MYDATA_SHEETS = {"links": "روابط", "history": "سجل الأسعار", "suppliers": "الموردين", "settings": "إعدادات", "discounts": "خصومات الأصناف", "public": "أسعار الجمهور", "public_src": "مصدر الأسعار", "item_disc": "أساسي الأصناف", "reference": "أسعار فارما أوفرسيز", "stock": "المخزون", "batches": "التشغيلات", "returns": "مرتجعات ونواقص", "cofix": "تصحيحات الشركات", "approved": "تغييرات معتمدة", "orders": "طلباتي", "announcements": "إعلانات رسمية", "controlled": "سجل مواد مخدرة", "recv": "سجل الاستلام", "ibarc": "باركود داخلي", "reasons": "أسباب القرارات", "offer_log": "سجل العروض", "counts": "فروقات الجرد", "chain": "سلسلة الطلب", "audit": "سجل التدقيق", "holds": "حجز التشغيلات", "salesh": "تاريخ المبيعات", "sales_inv": "فواتير البيع", "trips": "رحلات التوزيع", "routes": "خطوط التوزيع", "storage": "أماكن التخزين", "templog": "سجل الحرارة", "dispatch": "أذون الصرف", "custret": "مرتجعات العملاء", "qrel": "إفراجات الجودة", "offers_arch": "عروض الموردين"}

STOCK_SHEET_COLS = ["الصنف", "الكمية", "باركود", "الكود", "الشركة", "الموقع", "المرجح %", "اخر خصم %", "الصنف في القاموس", "إجمالي التكلفة", "إجمالي الكمية", "رصيد الكوته", "الحد الأدنى", "مبيعات الشهر"]

BATCH_SHEET_COLS = ["الصنف", "الباتش", "تاريخ انتهاء الصلاحية", "الكمية"]

def fix_batch_sheet(df):
    """Normalize a التشغيلات (batch/expiry) sheet. Never raises; dates become
    YYYY-MM-DD strings, missing columns become empty, empty names dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=BATCH_SHEET_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in BATCH_SHEET_COLS:
        if c not in d.columns: d[c] = ""
    d = d[BATCH_SHEET_COLS]
    d["الصنف"] = d["الصنف"].fillna("").astype(str).str.strip()
    d["الباتش"] = d["الباتش"].fillna("").astype(str).str.strip()
    _dt = _pdt(d["تاريخ انتهاء الصلاحية"])
    d["تاريخ انتهاء الصلاحية"] = _dt.dt.strftime("%Y-%m-%d").fillna(d["تاريخ انتهاء الصلاحية"].fillna("").astype(str).str.strip())
    d.loc[d["تاريخ انتهاء الصلاحية"].isin(["nan", "NaT", "None"]), "تاريخ انتهاء الصلاحية"] = ""
    d["الكمية"] = _tonum(d["الكمية"])
    return d[d["الصنف"] != ""].reset_index(drop=True)

RETURNS_SHEET_COLS = ["التاريخ", "الصنف", "المورد", "الكمية", "النوع", "السبب", "الحالة"]

COFIX_COLS = ["الصنف", "الشركة المعتمدة", "ملاحظة"]

def price_trend_flags(history):
    """canon item -> "⬆ زاد" / "⬇ نزل" from the latest recorded change in his own
    offers history (price_history_summary). Latest change per item wins. Never raises."""
    out = {}
    try:
        if history is None or history.empty: return out
        ps = price_history_summary(history)
        if ps.empty or "التغير عن السابق %" not in ps.columns: return out
        if "آخر تاريخ" in ps.columns:
            ps = ps.sort_values("آخر تاريخ")
        for _, r in ps.iterrows():
            dv = r.get("التغير عن السابق %")
            if pd.isna(dv) or dv == 0: continue
            k = _canon_fast(r.get("الصنف", ""))
            if k: out[k] = "⬆ زاد" if dv > 0 else "⬇ نزل"
    except Exception:
        pass
    return out

def fix_cofix(df):
    """Normalize a تصحيحات الشركات sheet (his own approved per-item company decisions).
    Never raises; one row per item (last wins), empty names dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=COFIX_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in COFIX_COLS:
        if c not in d.columns: d[c] = ""
    d = d[COFIX_COLS]
    for c in COFIX_COLS:
        d[c] = d[c].fillna("").astype(str).str.strip()
    d = d[(d["الصنف"] != "") & (d["الشركة المعتمدة"] != "")]
    d = d.drop_duplicates(subset="الصنف", keep="last").reset_index(drop=True)
    return d

def cofix_map(cofix):
    """{canon item name -> approved company} from a تصحيحات الشركات sheet."""
    m = {}
    if cofix is None or cofix.empty: return m
    for _, r in cofix.iterrows():
        k = _canon_fast(r["الصنف"])
        if k: m[k] = str(r["الشركة المعتمدة"]).strip()
    return m

def cofix_upsert(cofix, item, company, note=""):
    """Add or replace one approved-company decision. Returns a fresh fixed sheet."""
    base = fix_cofix(cofix)
    k = _canon_fast(item)
    if len(base):
        base = base[base["الصنف"].map(lambda x: _canon_fast(x) != k)]
    base = pd.concat([base, pd.DataFrame([{"الصنف": str(item).strip(),
        "الشركة المعتمدة": str(company).strip(), "ملاحظة": note}])], ignore_index=True)
    return fix_cofix(base)

def fix_returns_sheet(df):
    """Normalize a مرتجعات ونواقص (returns/shortages log) sheet. Never raises; dates
    become YYYY-MM-DD strings, النوع is مرتجع or ناقص, الحالة defaults to مسودة."""
    if df is None or df.empty:
        return pd.DataFrame(columns=RETURNS_SHEET_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in RETURNS_SHEET_COLS:
        if c not in d.columns: d[c] = ""
    d = d[RETURNS_SHEET_COLS]
    for c in ("الصنف", "المورد", "النوع", "السبب", "الحالة"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    _dt = _pdt(d["التاريخ"])
    d["التاريخ"] = _dt.dt.strftime("%Y-%m-%d").fillna(d["التاريخ"].fillna("").astype(str).str.strip())
    d.loc[d["التاريخ"].isin(["nan", "NaT", "None"]), "التاريخ"] = ""
    d["الكمية"] = _pn(d["الكمية"], errors="coerce")
    _tl = d["النوع"].str.lower()
    d.loc[_tl.str.contains("ناقص|نواقص|نقص|short", regex=True), "النوع"] = "ناقص"
    d.loc[_tl.str.contains("مرتجع|ارتجاع|return", regex=True) & (d["النوع"] != "ناقص"), "النوع"] = "مرتجع"
    d.loc[~d["النوع"].isin(["مرتجع", "ناقص"]), "النوع"] = "مرتجع"
    d.loc[d["الكمية"] <= 0, "الكمية"] = float("nan")
    d.loc[d["الحالة"] == "", "الحالة"] = "مسودة"
    return d[d["الصنف"] != ""].reset_index(drop=True)

def stock_display_names(d):
    """Per-row match/display name for a fixed stock sheet: the pre-matched dictionary
    name (الصنف في القاموس) when present, else the raw الصنف. The raw export's names
    can carry mojibake from the source system; the matched column is the clean bridge."""
    alt = d["الصنف في القاموس"].fillna("").astype(str).str.strip()
    return alt.where(alt != "", d["الصنف"])

def abc_analysis(stock, a_cut=80.0, b_cut=95.0):
    """v159: ABC / turnover analysis from the pharmacy's OWN stock sheet. Never guesses:
    items without a monthly sales number are left out (listed in .attrs['skipped']).
    Basis is sales value (monthly sales x unit cost) when the unit cost is known for the whole
    sheet, otherwise sales units. A = items making the first a_cut% of the basis, B = up to b_cut%, C = the rest.
    Cover days = on-hand / monthly sales x 30 (an estimate from last month's sales, not a forecast)."""
    cols = ["الصنف", "مبيعات الشهر", "تكلفة الوحدة", "الأساس", "النسبة %", "تراكمي %", "الفئة", "أيام التغطية"]
    out0 = pd.DataFrame(columns=cols)
    if stock is None or len(stock) == 0:
        return out0
    try:
        d = fix_stock_sheet(stock)
    except Exception:
        return out0
    if d is None or d.empty or "مبيعات الشهر" not in d.columns:
        return out0
    sales = _pn(d["مبيعات الشهر"], errors="coerce")
    onhand = _pn(d["الكمية"], errors="coerce") if "الكمية" in d.columns else pd.Series(float("nan"), index=d.index)
    tq = _pn(d["إجمالي الكمية"], errors="coerce") if "إجمالي الكمية" in d.columns else pd.Series(float("nan"), index=d.index)
    tc = _pn(d["إجمالي التكلفة"], errors="coerce") if "إجمالي التكلفة" in d.columns else pd.Series(float("nan"), index=d.index)
    cost = (tc / tq.where(tq > 0)).where(tc > 0)
    ok = sales.notna() & (sales > 0) & d["الصنف"].astype(str).str.strip().ne("")
    # same item name on more than one row: sales may be repeated or split, so never guess; leave those rows out
    dup = d["الصنف"].astype(str).str.strip().str.lower().duplicated(keep=False)
    ok = ok & ~dup
    skipped = int((~ok).sum())
    if not ok.any():
        out0.attrs["skipped"] = skipped
        return out0
    x = pd.DataFrame({"الصنف": d["الصنف"].astype(str).str.strip(), "مبيعات الشهر": sales, "تكلفة الوحدة": cost.round(2), "_q": onhand})[ok]
    use_value = bool(x["تكلفة الوحدة"].notna().all())
    x["_b"] = (x["مبيعات الشهر"] * x["تكلفة الوحدة"]) if use_value else x["مبيعات الشهر"]
    x = x.sort_values("_b", ascending=False).reset_index(drop=True)
    tot = float(x["_b"].sum())
    x["النسبة %"] = (x["_b"] / tot * 100).round(2)
    prev = (x["_b"].cumsum() - x["_b"]) / tot * 100
    x["تراكمي %"] = (x["_b"].cumsum() / tot * 100).round(2)
    x["الفئة"] = ["A" if pv < a_cut else ("B" if pv < b_cut else "C") for pv in prev]
    x["الأساس"] = "قيمة المبيعات (تقدير)" if use_value else "وحدات المبيعات"
    x["أيام التغطية"] = (x["_q"] / x["مبيعات الشهر"] * 30).round(0).where(x["_q"].notna() & (x["_q"] >= 0))
    out = x[cols].reset_index(drop=True)
    out.attrs["skipped"] = skipped
    return out

def suggested_order(stock, default_min=5, cover_weeks=2.0):
    """Build the suggested-order table from the بياناتي stock sheet. An item enters
    when on-hand <= its الحد الأدنى (empty min = default_min). Suggested qty is
    max(min x 2 - on_hand, 1), an assumption until real sales data exists. Unit cost
    comes from إجمالي التكلفة / إجمالي الكمية when present. Never raises."""
    cols = ["الصنف", "الشركة", "الكمية الحالية", "الحد الأدنى", "الكمية المقترحة", "أساس الكمية",
            "تكلفة الوحدة", "قيمة مقترحة", "رصيد الكوته", "🔁 كود تاني"]
    if stock is None or stock.empty:
        return pd.DataFrame(columns=cols)
    d = fix_stock_sheet(stock)
    if d.empty:
        return pd.DataFrame(columns=cols)
    onhand = _pn(d["الكمية"], errors="coerce").fillna(0)
    # v109: no invented quantity. A real minimum from the file is the only basis for a suggested qty;
    # without it the qty stays EMPTY (the item still stays in review, the user types the qty).
    mn_raw = _pn(d["الحد الأدنى"], errors="coerce")
    has_min = mn_raw.notna() & (mn_raw > 0)
    mn = mn_raw.where(has_min)
    # v112: monthly sales from the file/import is the second real basis (labeled, weekly cover rule)
    _sales = _pn(d["مبيعات الشهر"], errors="coerce") if "مبيعات الشهر" in d.columns else pd.Series(float("nan"), index=d.index)
    has_sales = _sales.notna() & (_sales > 0) & (~has_min)
    _wk = (_sales / 4.33).where(has_sales)
    try:
        _cw = float(cover_weeks)
        if not (0.5 <= _cw <= 26): _cw = 2.0
    except Exception:
        _cw = 2.0
    # v113: min path keeps x2 (min is the user's own number); sales path uses the adjustable weeks of cover (estimate)
    sug = (mn * 2 - onhand).where(has_min, _wk * _cw - onhand).clip(lower=1)
    _tq = _pn(d["إجمالي الكمية"], errors="coerce")
    cost = _pn(d["إجمالي التكلفة"], errors="coerce") / _tq.where(_tq != 0)
    out = pd.DataFrame({
        "الصنف": stock_display_names(d), "الشركة": d["الشركة"],
        "الكمية الحالية": onhand, "الحد الأدنى": mn,
        "الكمية المقترحة": (-((-(sug - 1e-9)).apply(lambda v: __import__("math").floor(v) if pd.notna(v) else v))),
        "أساس الكمية": ["حد أدنى من ملفك" if h else (f"مبيعات من ملفك: تغطية {_cw:g} أسبوع (تقدير) ناقص الرصيد" if hs else "مفيش حد أدنى ولا مبيعات: اكتب الكمية بنفسك")
                        for h, hs in zip(has_min, has_sales)],
        "تكلفة الوحدة": cost.round(2),
        "قيمة مقترحة": (sug * cost).round(2),
        "رصيد الكوته": _pn(d["رصيد الكوته"], errors="coerce"),
    })
    _q = _pn(d["رصيد الكوته"], errors="coerce")
    out["الكمية المقترحة"] = [min(s, int(q)) if pd.notna(s) and pd.notna(q) and q > 0 else s
                              for s, q in zip(out["الكمية المقترحة"], _q)]
    out["قيمة مقترحة"] = (out["الكمية المقترحة"] * out["تكلفة الوحدة"]).round(2)
    # v101: a zero/low row whose same-name+same-company twin (another code) has stock is flagged, never dropped
    _k = d["الصنف"].astype(str).str.strip() + "|" + d["الشركة"].astype(str).str.strip()
    _tot = onhand.groupby(_k).transform("sum")
    _twin = (_tot - onhand)
    out["🔁 كود تاني"] = [f"عنده رصيد {t:g} بكود تاني - راجع قبل الطلب" if t > 0 else "" for t in _twin]
    _keep = [(bool(h) and o <= m) or ((not h) and bool(hs) and o <= w) or ((not h) and (not hs) and o <= 0)
             for h, hs, o, m, w in zip(has_min, has_sales, onhand, mn_raw.fillna(0), _wk.fillna(0))]
    out = out[_keep]
    return out.sort_values("قيمة مقترحة", ascending=False, na_position="last").reset_index(drop=True)

def fix_stock_sheet(df):
    """Normalize a المخزون balances sheet inside بياناتي.xlsx. Never raises; missing
    columns become empty, unknown extra columns dropped, empty names dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=STOCK_SHEET_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in STOCK_SHEET_COLS:
        if c not in d.columns: d[c] = ""
    d = d[STOCK_SHEET_COLS]
    for c in ("الصنف", "باركود", "الكود", "الشركة", "الموقع", "الصنف في القاموس"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    for c in ("الكمية", "المرجح %", "اخر خصم %", "إجمالي التكلفة", "إجمالي الكمية", "رصيد الكوته", "الحد الأدنى", "مبيعات الشهر"):
        d[c] = _tonum(d[c])
    return d[d["الصنف"] != ""].reset_index(drop=True)

PUBLIC_COLS = ["الصنف", "الاسم الإنجليزي", "الشركة", "سعر الجمهور", "السعر السابق", "المادة الفعالة", "الباركود", "الوحدات", "الفئة", "سعر الصيدلي التقديري (متعلم)", "تخمين تقريبي (متوسط الشركة)"]

def fix_public(df):
    """Normalize a أسعار الجمهور sheet: fixed known columns, numeric prices, no empty
    names. Never raises; missing columns become empty, unknown extra columns dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=PUBLIC_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in PUBLIC_COLS:
        if c not in d.columns: d[c] = ""
    d = d[PUBLIC_COLS]
    for c in ("الصنف", "الاسم الإنجليزي", "الشركة", "المادة الفعالة", "الباركود", "الوحدات", "الفئة"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    for c in ("سعر الجمهور", "السعر السابق", "سعر الصيدلي التقديري (متعلم)", "تخمين تقريبي (متوسط الشركة)"):
        d[c] = _pn(d[c], errors="coerce")
    d.loc[d["الصنف"] == "", "الصنف"] = d.loc[d["الصنف"] == "", "الاسم الإنجليزي"]
    return d[(d["الصنف"] != "") | (d["الاسم الإنجليزي"] != "")].reset_index(drop=True)

def _canon_fast(s):
    """Alias-resolved canonical key without the fuzzy pass; consistent for indexing
    and lookup of the public price list."""
    k = _key(s)
    return ALIAS_LOOKUP.get(k, k)

def public_price_index(public_df):
    """Build a lookup map {(canon, strength): (price, company)} from the أسعار الجمهور
    sheet, indexing both the Arabic and the English name of every row. Conflicting
    prices for the same key are dropped (fail-closed: value None)."""
    m = {}
    if public_df is None or public_df.empty: return m
    for _, r in public_df.iterrows():
        p = r["سعر الجمهور"]
        if p is None or (isinstance(p, float) and pd.isna(p)) or float(p) <= 0: continue
        co = str(r["الشركة"]).strip()
        for nm in (r["الصنف"], r["الاسم الإنجليزي"]):
            c = _canon_fast(nm)
            if not c: continue
            k = (c, strength(nm))
            if k in m:
                if m[k] is not None and m[k][0] != float(p): m[k] = None
            else:
                m[k] = (float(p), co, str(r["الصنف"]).strip())
    return m

def _pub_lookup(item, m):
    """Shared fail-closed lookup over the public price map -> (price, company) or None."""
    if not m or not str(item or "").strip(): return None
    c, st_ = _canon_fast(item), strength(item)
    if not c: return None
    if st_:
        return m.get((c, st_))
    hits = [v for (cc, s), v in m.items() if cc == c and v]
    prices = {p for p, _, _ in hits}
    if len(prices) != 1: return None
    cos = [co for _, co, _ in hits if co]
    disp = next((dn for _, _, dn in hits if dn), "")
    return prices.pop(), (max(set(cos), key=cos.count) if cos else ""), disp

def find_public_price(item, index):
    """Public retail price for an item from the index map, fail-closed: same canonical
    name required; a strength-carrying item only matches the same strength; an
    ambiguous or conflicting hit returns None."""
    hit = _pub_lookup(item, index)
    return hit[0] if hit else None

def find_public_row(item, index):
    """(public price, company, display name) for an item, fail-closed like
    find_public_price."""
    return _pub_lookup(item, index)

# ---------------- learned per-item base discounts (أساسي الأصناف, estimates) ----------------

ITEM_DISC_COLS = ["الصنف", "الشركة", "أساسي % (متعلم)", "عدد العينات", "آخر تحديث"]

def fix_item_learned(df):
    """Normalize an أساسي الأصناف sheet (per-item learned base discounts). Never raises."""
    if df is None or df.empty:
        return pd.DataFrame(columns=ITEM_DISC_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in ITEM_DISC_COLS:
        if c not in d.columns: d[c] = ""
    d = d[ITEM_DISC_COLS]
    for c in ("الصنف", "الشركة", "آخر تحديث"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    d["أساسي % (متعلم)"] = _pn(d["أساسي % (متعلم)"], errors="coerce")
    d["عدد العينات"] = _pn(d["عدد العينات"], errors="coerce").fillna(0).astype(int)
    return d[d["الصنف"] != ""].reset_index(drop=True)

def implied_base_samples(lines, index):
    """From loaded offer/invoice lines ({item, price} = price the pharmacy pays), learn
    the implied base discount % PER ITEM vs the official public price. Fail-closed item
    matching; implausible values (<=0% or >60%) are dropped. Returns
    {(canon, strength): {"name": display, "company": co, "bases": [..]}}."""
    out = {}
    if not index: return out
    for ln in lines or []:
        price = num(ln.get("price"))
        if price is None or price <= 0: continue
        c, st_ = _canon_fast(ln.get("item")), strength(ln.get("item"))
        hit = _pub_lookup(ln.get("item"), index)
        if not hit: continue
        pub, co, disp = hit
        if not pub or price >= pub: continue
        base = (1 - price / pub) * 100
        if not (0 < base <= 60): continue
        key = (c, st_) if st_ else (c, strength(disp))
        e = out.setdefault(key, {"name": disp or str(ln.get("item")).strip(), "company": co, "bases": []})
        e["bases"].append(round(base, 2))
    return out

def merge_item_bases(existing, samples, today=None):
    """Merge new per-item base samples into the أساسي الأصناف sheet. Each new batch
    contributes its median (outlier-safe), weighted with the stored base by sample
    count. Every value is an estimate learned from the user's own files, per item —
    never a company-wide assumption."""
    import datetime as _dt
    today = today or _dt.date.today()
    df = fix_item_learned(existing)
    rows = {(_canon_fast(r["الصنف"]), strength(r["الصنف"])): r for _, r in df.iterrows()}
    for key, e in (samples or {}).items():
        bases = sorted(e["bases"])
        if not bases: continue
        med = bases[len(bases) // 2] if len(bases) % 2 else (bases[len(bases) // 2 - 1] + bases[len(bases) // 2]) / 2
        if key in rows:
            r = rows[key]
            ob, on = r["أساسي % (متعلم)"], int(r["عدد العينات"])
            ob = float(ob) if pd.notna(ob) else med
            nn = on + len(bases)
            nb = round((ob * on + med * len(bases)) / nn, 2)
            rows[key] = pd.Series({"الصنف": r["الصنف"], "الشركة": r["الشركة"], "أساسي % (متعلم)": nb, "عدد العينات": nn, "آخر تحديث": str(today)})
        else:
            rows[key] = pd.Series({"الصنف": e["name"], "الشركة": e["company"], "أساسي % (متعلم)": round(med, 2), "عدد العينات": len(bases), "آخر تحديث": str(today)})
    out = pd.DataFrame(list(rows.values()), columns=ITEM_DISC_COLS)
    return out.sort_values("الصنف").reset_index(drop=True) if len(out) else fix_item_learned(None)

def item_base(item, idf):
    """Stored learned base % for this exact item (canonical name + strength), else None."""
    if idf is None or len(idf) == 0 or not str(item or "").strip(): return None
    c, st_ = _canon_fast(item), strength(item)
    for _, r in idf.iterrows():
        if _canon_fast(r["الصنف"]) != c: continue
        rs = strength(r["الصنف"])
        if st_ and rs == st_:
            v = r["أساسي % (متعلم)"]
            return float(v) if pd.notna(v) else None
    if not st_:
        vals = [r["أساسي % (متعلم)"] for _, r in idf.iterrows() if _canon_fast(r["الصنف"]) == c]
        vals = [float(v) for v in vals if pd.notna(v)]
        if len(vals) == 1: return vals[0]
    return None

def company_median_base(company, idf):
    """Rough guess only: the median of this company's LEARNED per-item bases. Never
    presented as the item's own base; callers must label it as a rough guess."""
    if idf is None or len(idf) == 0 or not str(company or "").strip(): return None
    k = str(company).strip().lower()
    vals = [float(r["أساسي % (متعلم)"]) for _, r in idf.iterrows()
            if str(r["الشركة"]).strip().lower() == k and pd.notna(r["أساسي % (متعلم)"])]
    if not vals: return None
    vals.sort()
    return round(vals[len(vals) // 2] if len(vals) % 2 else (vals[len(vals) // 2 - 1] + vals[len(vals) // 2]) / 2, 2)

def est_pharmacy_price(public_price, base_pct):
    """Estimated pharmacy price = official public price x (1 - base%). Estimate only."""
    if public_price is None or base_pct is None: return None
    if pd.isna(public_price) or pd.isna(base_pct): return None
    return round(float(public_price) * (1 - float(base_pct) / 100), 2)
SUPPLIER_COLS = ["المورد", "مدة التوريد (يوم)"]
OFFER_LOG_COLS = ["التاريخ", "المورد", "عدد الأصناف"]
COUNT_COLS = ["التاريخ", "الصنف", "المسجل", "الفعلي", "الفرق"]

def fix_offer_log(df):
    """Normalize a سجل العروض sheet (one row per supplier offer received). Never raises."""
    if df is None or df.empty:
        return pd.DataFrame(columns=OFFER_LOG_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in OFFER_LOG_COLS:
        if c not in d.columns: d[c] = ""
    d = d[OFFER_LOG_COLS]
    d["التاريخ"] = d["التاريخ"].fillna("").astype(str).str.strip()
    d["المورد"] = d["المورد"].fillna("").astype(str).str.strip()
    d["عدد الأصناف"] = _pn(d["عدد الأصناف"], errors="coerce")
    return d[d["المورد"] != ""].reset_index(drop=True)

def fix_counts(df):
    """Normalize a فروقات الجرد sheet (one row per counted item per session). Never raises."""
    if df is None or df.empty:
        return pd.DataFrame(columns=COUNT_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in COUNT_COLS:
        if c not in d.columns: d[c] = ""
    d = d[COUNT_COLS]
    d["التاريخ"] = d["التاريخ"].fillna("").astype(str).str.strip()
    d["الصنف"] = d["الصنف"].fillna("").astype(str).str.strip()
    for c in ("المسجل", "الفعلي", "الفرق"):
        d[c] = _tonum(d[c])
    return d[d["الصنف"] != ""].reset_index(drop=True)
SETTINGS_COLS = ["الإعداد", "القيمة"]

RECV_COLS = ["التاريخ", "الصنف", "المورد", "كمية الطلب", "الكمية المستلمة", "البونص المستلم", "فرق الكمية", "ملاحظة",
            "حالة الفحص", "درجة الحرارة عند الاستلام", "ملاحظات الفحص"]
INSPECTION_STATUSES = ["لم يُفحص", "مقبول", "مقبول بملاحظات", "حجر", "مرفوض"]
COLD_RANGE = (2.0, 8.0)  # سلسلة التبريد حسب إرشادات WHO GDP للأصناف المبردة
IBARC_COLS = ["الصنف", "الباركود الداخلي"]
REASON_COLS = ["التاريخ", "الصنف", "المورد المتخطى", "صافي الأرخص", "المختار", "السبب"]

def fix_reasons(df):
    """Normalize an أسباب القرارات sheet. Never raises; missing columns become empty,
    unknown extra columns dropped, empty item names dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=REASON_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in REASON_COLS:
        if c not in d.columns: d[c] = ""
    d = d[REASON_COLS]
    for c in ("التاريخ", "الصنف", "المورد المتخطى", "المختار", "السبب"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    d["صافي الأرخص"] = _pn(d["صافي الأرخص"], errors="coerce")
    return d[d["الصنف"] != ""].reset_index(drop=True)

def supplier_skip_stats(reasons):
    """Aggregate أسباب القرارات per skipped supplier (normalized key): count, per-reason
    counts, top reason, and the first-seen display name. Fail-closed: empty in, empty out."""
    out = {}
    if reasons is None or len(reasons) == 0:
        return out
    for _, r in reasons.iterrows():
        disp = str(r.get("المورد المتخطى") or "").strip()
        k = norm(disp)
        if not k: continue
        d = out.setdefault(k, {"name": disp, "count": 0, "reasons": {}})
        d["count"] += 1
        rs = str(r.get("السبب") or "").strip()
        if rs: d["reasons"][rs] = d["reasons"].get(rs, 0) + 1
    for d in out.values():
        d["top"] = max(d["reasons"].items(), key=lambda kv: kv[1])[0] if d["reasons"] else ""
    return out

def cheapest_reason_note(supplier, stats):
    """One-line reminder shown next to the cheapest supplier in the compare table when the
    user skipped that supplier before. Empty when there is nothing to remind (fail-closed)."""
    d = (stats or {}).get(norm(supplier))
    if not d: return ""
    return f"⚠️ خطّيته {d['count']} مرات" + (f" ({d['top']})" if d.get("top") else "")

def fix_recv(df):
    """Normalize a سجل الاستلام sheet. Never raises; missing columns become empty,
    unknown extra columns dropped, empty item names dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=RECV_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in RECV_COLS:
        if c not in d.columns: d[c] = ""
    d = d[RECV_COLS]
    for c in ("التاريخ", "الصنف", "المورد", "ملاحظة", "حالة الفحص", "ملاحظات الفحص"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    for c in ("كمية الطلب", "الكمية المستلمة", "البونص المستلم", "فرق الكمية", "درجة الحرارة عند الاستلام"):
        d[c] = _tonum(d[c])
    d.loc[~d["حالة الفحص"].isin(INSPECTION_STATUSES), "حالة الفحص"] = "لم يُفحص"
    return d[d["الصنف"] != ""].reset_index(drop=True)

# كلمات تدل على صنف مبرد (سلسلة تبريد). قايمة محافظة: المجهول بيرجع None ومش بيتخمّن.
_COLD_KW = ["انسولين", "إنسولين", "insulin", "لقاح", "تطعيم", "vaccin", "انترفيرون", "إنترفيرون",
            "interferon", "انسولينات", "glargine", "جلارجين", "lispro", "ليسبرو", "aspart", "أسبارت",
            "اريثروبويتين", "إريثروبويتين", "epoetin", "أنسجة حيوية", "بيطري مبرد"]

def cold_chain_required(item_name):
    """هل الصنف ده غالبًا مبرد (2-8 درجة)؟ True/False واضحة، None لو مش متأكدين — مش بنخمّن."""
    t = norm(item_name or "").lower()
    if not t:
        return None
    for kw in _COLD_KW:
        if kw.lower() in t:
            return True
    return None

def inspect_decision(temp_c=None, cold_required=None, damaged=False, notes=""):
    """قرار فحص الاستلام. حجر مش رفض: المستخدم هو اللي يقرر النهائي.
    مبرد بدون قراءة حرارة أو حرارة خارج 2-8 → حجر (fail-closed). تلف ظاهر → حجر.
    ملاحظات بدون مشاكل → مقبول بملاحظات. غير كده → مقبول."""
    notes = (notes or "").strip()
    if damaged:
        return "حجر", "فيه تلف ظاهر — الحجر لحد ما تقرر قبول أو رفض أو رجعة للمورد."
    if cold_required is True:
        t = num(temp_c)
        if t is None:
            return "حجر", "صنف مبرد ومفيش قراءة حرارة عند الاستلام — سجّل الحرارة الأول (سلسلة التبريد 2-8 درجة)."
        if not (COLD_RANGE[0] <= t <= COLD_RANGE[1]):
            return "حجر", f"حرارة الاستلام {t:g} درجة خارج نطاق سلسلة التبريد (2-8) — الحجر لحد قرارك."
    if notes:
        return "مقبول بملاحظات", "اتقبل مع تسجيل ملاحظاتك في سجل الاستلام."
    return "مقبول", "الفحص سليم."

def set_recv_inspection(recv, row_idx, status, temp_c=None, notes=""):
    """تحديث حالة الفحص لسطر في سجل الاستلام. يرجع (السجل المحدث، الحالة القديمة).
    سجل الانحراف بيفضل: قراءة الحرارة الأولى المسجلة متتكتبش فوقها، وأي قراءة إعادة فحص
    بتتضاف في ملاحظات الفحص بدل ما تمسح القديم (WHO TRS 1025 Annex 7: قرار الانحراف بيتاخد
    على أساس بيانات ثبات وتقييم جودة موثّق، مش لأن قراءة لاحقة جوه النطاق)."""
    d = fix_recv(recv)
    if row_idx is None or row_idx < 0 or row_idx >= len(d):
        return d, None
    old = d.at[row_idx, "حالة الفحص"]
    d.at[row_idx, "حالة الفحص"] = status if status in INSPECTION_STATUSES else "لم يُفحص"
    t = num(temp_c)
    parts = [p for p in [str(d.at[row_idx, "ملاحظات الفحص"] or "").strip(), (notes or "").strip()] if p]
    if t is not None:
        _oldt = d.at[row_idx, "درجة الحرارة عند الاستلام"]
        if _oldt is None or pd.isna(_oldt) or str(_oldt).strip() in ("", "nan"):
            d.at[row_idx, "درجة الحرارة عند الاستلام"] = t
        else:
            parts.append(f"قراءة إعادة فحص: {t:g}°")
    if parts:
        d.at[row_idx, "ملاحظات الفحص"] = " | ".join(dict.fromkeys(parts))
    return d, old

def apply_inspection_transition(stock, item, qty_total, old_status, new_status):
    """تأثير تغيّر حالة الفحص على رصيد المخزون:
    - دخول حجر/مرفوض: تتشال الكمية من الرصيد (أرضية صفر).
    - خروج من حجر/مرفوض لمقبول: الكمية بترجع.
    يرجع (المخزون الجديد، دلتا الكمية الفعلي، ملاحظة). Fail-closed: صنف مش في المخزون ميتعملوش رصيد جديد."""
    blocked = ("حجر", "مرفوض")
    was = old_status in blocked
    now = new_status in blocked
    if was == now:
        return stock, 0, ""
    if stock is None or stock.empty or "الصنف" not in stock.columns:
        return stock, 0, "مفيش مخزون محمّل — الرصيد مش متأثر."
    d = stock.copy()
    names = d["الصنف"].astype(str).map(norm)
    altn = d["الصنف في القاموس"].astype(str).map(norm) if "الصنف في القاموس" in d.columns else names
    idx = d.index[(names == norm(item)) | (altn == norm(item))]
    if len(idx) == 0:
        return d, 0, "الصنف مش موجود في المخزون — الرصيد مش متأثر (مفيش إنشاء رصيد)."
    i = idx[0]
    cur = _pn(d.at[i, "الكمية"], errors="coerce")
    cur = 0 if pd.isna(cur) else cur
    q = num(qty_total) or 0
    if now:
        removed = min(cur, q)
        d.at[i, "الكمية"] = cur - removed
        return d, -removed, f"اتشال {removed:g} من الرصيد للحجر/الرفض (من {q:g} مستلمة)."
    d.at[i, "الكمية"] = cur + q
    return d, q, f"رجع {q:g} للرصيد بعد القبول."

def fix_ibarc(df):
    """Normalize a باركود داخلي sheet. Never raises."""
    if df is None or df.empty:
        return pd.DataFrame(columns=IBARC_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in IBARC_COLS:
        if c not in d.columns: d[c] = ""
    d = d[IBARC_COLS]
    for c in IBARC_COLS:
        d[c] = d[c].fillna("").astype(str).str.strip()
    return d[d["الصنف"] != ""].reset_index(drop=True)

def next_ibarc(codes):
    """Next internal barcode after the highest PH-NNNNNN in use (PH-000001 first)."""
    mx = 0
    for c in codes or []:
        m = re.match(r"^PH-(\d+)$", str(c).strip())
        if m: mx = max(mx, int(m.group(1)))
    return f"PH-{mx + 1:06d}"

def apply_receiving_to_stock(stock, rows):
    """Add received quantities (الكمية المستلمة + البونص المستلم) to matching stock rows by
    normalized item name (الصنف, or الصنف في القاموس when the sheet has it). Returns
    (new_stock, matched_names, unmatched_names). Fail-closed: an item that is not in the
    stock sheet is reported, never invented as a new balance row."""
    unmatched = [r["الصنف"] for r in rows]
    if stock is None or stock.empty or "الصنف" not in stock.columns:
        return stock, [], unmatched
    d = stock.copy()
    names = d["الصنف"].astype(str).map(norm)
    altn = d["الصنف في القاموس"].astype(str).map(norm) if "الصنف في القاموس" in d.columns else names
    matched, unmatched = [], []
    for r in rows:
        t = norm(r["الصنف"])
        idx = d.index[(names == t) | (altn == t)]
        if len(idx) == 0:
            unmatched.append(r["الصنف"]); continue
        i = idx[0]
        add = (num(r.get("الكمية المستلمة")) or 0) + (num(r.get("البونص المستلم")) or 0)
        cur = _pn(d.at[i, "الكمية"], errors="coerce")
        d.at[i, "الكمية"] = (0 if pd.isna(cur) else cur) + add
        matched.append(r["الصنف"])
    return d, matched, unmatched


def load_my_data(f, only=None):
    """Read the unified بياناتي.xlsx workbook. Returns dict with keys:
    links (offer->stock mapping), history (DataFrame or None), suppliers (DataFrame or
    None), settings (dict of str->value). Missing sheets or an unreadable file give
    empty parts; this never raises."""
    out = {"offers_arch": None, "links": {}, "history": None, "suppliers": None, "settings": {}, "discounts": None, "public": None, "public_src": None, "item_disc": None, "reference": None, "stock": None, "batches": None, "returns": None, "cofix": None, "approved": None, "orders": None, "announcements": None, "controlled": None, "recv": None, "ibarc": None, "reasons": None, "chain": None, "audit": None, "holds": None, "salesh": None, "sales_inv": None, "trips": None, "routes": None, "storage": None, "templog": None, "dispatch": None}
    def _want(k): return only is None or k in only
    if isinstance(f, (bytes, bytearray)):
        f = io.BytesIO(f)
    try:
        xl = pd.ExcelFile(f)
    except Exception:
        return out
    names = set(xl.sheet_names)
    try:
        if MYDATA_SHEETS["links"] in names and _want("links"):
            out["links"] = df_to_links(pd.read_excel(xl, MYDATA_SHEETS["links"]))
        if MYDATA_SHEETS["history"] in names and _want("history"):
            h = pd.read_excel(xl, MYDATA_SHEETS["history"])
            if not h.empty and all(c in h.columns for c in HIST_COLS):
                out["history"] = h[HIST_COLS]
        if MYDATA_SHEETS["discounts"] in names and _want("discounts"):
            dd = pd.read_excel(xl, MYDATA_SHEETS["discounts"])
            dd = fix_discounts(dd)
            if not dd.empty:
                out["discounts"] = dd
        if MYDATA_SHEETS["public"] in names and _want("public"):
            pp = fix_public(pd.read_excel(xl, MYDATA_SHEETS["public"]))
            if not pp.empty:
                out["public"] = pp
        if MYDATA_SHEETS["public_src"] in names and _want("public_src"):
            ps = pd.read_excel(xl, MYDATA_SHEETS["public_src"])
            if not ps.empty:
                out["public_src"] = ps
        if MYDATA_SHEETS["item_disc"] in names and _want("item_disc"):
            idf = fix_item_learned(pd.read_excel(xl, MYDATA_SHEETS["item_disc"]))
            if not idf.empty:
                out["item_disc"] = idf
        if MYDATA_SHEETS["offers_arch"] in names and _want("offers_arch"):
            oa = fix_offers_arch(pd.read_excel(xl, MYDATA_SHEETS["offers_arch"]))
            if not oa.empty:
                out["offers_arch"] = oa
        if MYDATA_SHEETS["stock"] in names and _want("stock"):
            out["stock"] = fix_stock_sheet(pd.read_excel(xl, MYDATA_SHEETS["stock"]))
        if MYDATA_SHEETS["batches"] in names and _want("batches"):
            out["batches"] = fix_batch_sheet(pd.read_excel(xl, MYDATA_SHEETS["batches"]))
        if MYDATA_SHEETS["returns"] in names and _want("returns"):
            out["returns"] = fix_returns_sheet(pd.read_excel(xl, MYDATA_SHEETS["returns"]))
        if MYDATA_SHEETS["cofix"] in names and _want("cofix"):
            cf = fix_cofix(pd.read_excel(xl, MYDATA_SHEETS["cofix"]))
            if not cf.empty:
                out["cofix"] = cf
        if MYDATA_SHEETS["approved"] in names and _want("approved"):
            ap = fix_approved(pd.read_excel(xl, MYDATA_SHEETS["approved"]))
            if not ap.empty:
                out["approved"] = ap
        if MYDATA_SHEETS["orders"] in names and _want("orders"):
            od = fix_orders(pd.read_excel(xl, MYDATA_SHEETS["orders"]))
            if not od.empty:
                out["orders"] = od
        if MYDATA_SHEETS["announcements"] in names and _want("announcements"):
            an = fix_announcements(pd.read_excel(xl, MYDATA_SHEETS["announcements"]))
            if not an.empty:
                out["announcements"] = an
        if MYDATA_SHEETS["controlled"] in names and _want("controlled"):
            cs = fix_controlled(pd.read_excel(xl, MYDATA_SHEETS["controlled"]))
            if not cs.empty:
                out["controlled"] = cs
        if MYDATA_SHEETS["recv"] in names and _want("recv"):
            rv = fix_recv(pd.read_excel(xl, MYDATA_SHEETS["recv"]))
            if not rv.empty:
                out["recv"] = rv
        if MYDATA_SHEETS["ibarc"] in names and _want("ibarc"):
            ib = fix_ibarc(pd.read_excel(xl, MYDATA_SHEETS["ibarc"]))
            if not ib.empty:
                out["ibarc"] = ib
        if MYDATA_SHEETS["reasons"] in names and _want("reasons"):
            rz = fix_reasons(pd.read_excel(xl, MYDATA_SHEETS["reasons"]))
            if not rz.empty:
                out["reasons"] = rz
        if MYDATA_SHEETS["offer_log"] in names and _want("offer_log"):
            ol = fix_offer_log(pd.read_excel(xl, MYDATA_SHEETS["offer_log"]))
            if not ol.empty:
                out["offer_log"] = ol
        if MYDATA_SHEETS["counts"] in names and _want("counts"):
            cn = fix_counts(pd.read_excel(xl, MYDATA_SHEETS["counts"]))
            if not cn.empty:
                out["counts"] = cn
        if MYDATA_SHEETS["chain"] in names and _want("chain"):
            ch = fix_chain(pd.read_excel(xl, MYDATA_SHEETS["chain"]))
            if not ch.empty:
                out["chain"] = ch
        if MYDATA_SHEETS["salesh"] in names and _want("salesh"):
            sh_ = fix_sales_hist(pd.read_excel(xl, MYDATA_SHEETS["salesh"]))
            if not sh_.empty:
                out["salesh"] = sh_
        if MYDATA_SHEETS["sales_inv"] in names and _want("sales_inv"):
            si = fix_sales_inv(pd.read_excel(xl, MYDATA_SHEETS["sales_inv"]))
            if not si.empty:
                out["sales_inv"] = si
        if MYDATA_SHEETS["trips"] in names and _want("trips"):
            tr = fix_trips(pd.read_excel(xl, MYDATA_SHEETS["trips"]))
            if not tr.empty:
                out["trips"] = tr
        if MYDATA_SHEETS["routes"] in names and _want("routes"):
            rt = fix_routes(pd.read_excel(xl, MYDATA_SHEETS["routes"]))
            if not rt.empty:
                out["routes"] = rt
        if MYDATA_SHEETS["storage"] in names and _want("storage"):
            stg = fix_storage(pd.read_excel(xl, MYDATA_SHEETS["storage"]))
            if not stg.empty:
                out["storage"] = stg
        if MYDATA_SHEETS["templog"] in names and _want("templog"):
            tl = fix_templog(pd.read_excel(xl, MYDATA_SHEETS["templog"]))
            if not tl.empty:
                out["templog"] = tl
        if MYDATA_SHEETS["dispatch"] in names and _want("dispatch"):
            dp = fix_dispatch(pd.read_excel(xl, MYDATA_SHEETS["dispatch"]))
            if not dp.empty:
                out["dispatch"] = dp
        if MYDATA_SHEETS["custret"] in names and _want("custret"):
            crd = fix_custreturns(pd.read_excel(xl, MYDATA_SHEETS["custret"]))
            if not crd.empty:
                out["custret"] = crd
        if MYDATA_SHEETS["qrel"] in names and _want("qrel"):
            qr = fix_qrel(pd.read_excel(xl, MYDATA_SHEETS["qrel"]))
            if not qr.empty:
                out["qrel"] = qr
        if MYDATA_SHEETS["holds"] in names and _want("holds"):
            hd = fix_holds(pd.read_excel(xl, MYDATA_SHEETS["holds"]))
            if not hd.empty:
                out["holds"] = hd
        if MYDATA_SHEETS["audit"] in names and _want("audit"):
            au = fix_audit(pd.read_excel(xl, MYDATA_SHEETS["audit"]))
            if not au.empty:
                out["audit"] = au
        if MYDATA_SHEETS["reference"] in names and _want("reference"):
            rf = fix_reference(pd.read_excel(xl, MYDATA_SHEETS["reference"]))
            if not rf.empty:
                out["reference"] = rf
        if MYDATA_SHEETS["suppliers"] in names and _want("suppliers"):
            s = pd.read_excel(xl, MYDATA_SHEETS["suppliers"])
            if not s.empty and len(s.columns) >= 2:
                s = s.iloc[:, :2]
                s.columns = SUPPLIER_COLS
                out["suppliers"] = s.dropna(how="all").reset_index(drop=True)
        if MYDATA_SHEETS["settings"] in names and _want("settings"):
            st_df = pd.read_excel(xl, MYDATA_SHEETS["settings"])
            if len(st_df.columns) >= 2:
                out["settings"] = {str(k).strip(): v for k, v in zip(st_df.iloc[:, 0], st_df.iloc[:, 1])
                                   if pd.notna(k) and str(k).strip()}
    except Exception:
        pass
    return out


def _xlsx_engine():
    """يفضل xlsxwriter (أسرع ~22% في بناء الملف) ويرجع لـ openpyxl لو مش موجود (v179)."""
    try:
        import xlsxwriter  # noqa: F401
        return "xlsxwriter"
    except Exception:
        return "openpyxl"

# ---------------- v186: أرشيف عروض الموردين (بيتحفظ جوه بياناتي.xlsx) ----------------
OFFERS_ARCH_COLS = ["التاريخ", "المورد", "الصنف", "السعر", "الخصم %", "الحد الأدنى", "المصدر"]
# حدود الحفظ السحابي: اتقاست فعليًا على حساب قياس (2026-12-04): 9.5 ميجا base64 نجح،
# 10.5 ميجا رجع 500 (statement timeout). بنحتفظ بهامش: تقصير تلقائي عند 8.8، ومنع الحفظ عند 9.2.
SAVE_SAFE_B64 = int(8.8 * 1024 * 1024)
SAVE_HARD_B64 = int(9.2 * 1024 * 1024)
OFFERS_ARCH_MIN_ROWS = 1000

# ---------------- v187: نقل سحابي مضغوط (حزمة) ----------------
PACK_MAGIC = "PAK1:"

def _need_parquet():
    import pyarrow  # noqa: F401
    return True

def pack_frames(frames):
    """يضغط إطارات بياناتي في حزمة واحدة: zip فيه parquet لكل ورقة + meta.json.
    بيرفع استثناء لو فشل، عشان الحفظ يوقف (فشل مغلق) مش يكتب نسخة ناقصة."""
    import zipfile as _zf, json as _js, io as _io
    _need_parquet()
    buf = _io.BytesIO()
    meta = {"v": 1, "frames": {}}
    with _zf.ZipFile(buf, "w", _zf.ZIP_DEFLATED, compresslevel=6) as z:
        for k, v in (frames or {}).items():
            if v is None:
                continue
            if not isinstance(v, (pd.DataFrame, dict)) and hasattr(v, "materialize"):
                try:
                    v = v.materialize()
                except Exception:
                    continue
            if isinstance(v, pd.DataFrame):
                if len(v) == 0 and len(v.columns) == 0:
                    continue
                b = _io.BytesIO()
                v.to_parquet(b, index=False, compression="zstd")
                z.writestr(k + ".parquet", b.getvalue())
                meta["frames"][k] = {"kind": "df", "rows": int(len(v)),
                                     "cols": [str(c) for c in v.columns],
                                     "dtypes": [str(t) for t in v.dtypes]}
            elif isinstance(v, dict):
                meta["frames"][k] = {"kind": "dict",
                                     "value": {str(x): (None if y is None else str(y)) for x, y in v.items()}}
            else:
                meta["frames"][k] = {"kind": "json", "value": v}
        z.writestr("meta.json", _js.dumps(meta, ensure_ascii=False))
    return buf.getvalue()

def unpack_frames(pack):
    """يفك الحزمة ويرجّع dict الإطارات بنفس الأنواع. بيرفع استثناء لو الحزمة مش سليمة."""
    import zipfile as _zf, json as _js, io as _io
    out = {}
    with _zf.ZipFile(_io.BytesIO(pack)) as z:
        meta = _js.loads(z.read("meta.json").decode("utf-8"))
        for k, info in (meta.get("frames") or {}).items():
            kind = info.get("kind")
            if kind == "df":
                df = pd.read_parquet(_io.BytesIO(z.read(k + ".parquet")))
                for col, dt in zip(list(df.columns), info.get("dtypes") or []):
                    try:
                        df[col] = df[col].astype(dt)
                    except Exception:
                        pass
                out[k] = df
            elif kind == "dict":
                out[k] = dict(info.get("value") or {})
            else:
                out[k] = info.get("value")
    return out

def payload_kind(data):
    """نوع اللي محفوظ في الحساب: حزمة (v187) أو إكسيل base64 (نسخ قديمة)."""
    if not data:
        return "bad"
    return "pack" if str(data).startswith(PACK_MAGIC) else "xlsx"

def payload_row_count(data):
    """عدد صفوف الحمولة المحفوظة (حزمة أو إكسيل) — يستخدمه فتح الحفظ والتقارير."""
    import base64 as _b, io as _io
    if payload_kind(data) == "pack":
        fr = unpack_frames(_b.b64decode(str(data)[len(PACK_MAGIC):], validate=True))
        return sum(len(v) for v in fr.values() if isinstance(v, pd.DataFrame))
    raw = _b.b64decode(str(data), validate=True)
    sh = pd.read_excel(_io.BytesIO(raw), sheet_name=None, dtype=str)
    return sum(len(v) for v in sh.values())


def payload_b64_len(nbytes):
    """طول الـ base64 اللي هيتبعت للسحابة مقابل حجم الملف بالبايت."""
    try:
        return (int(nbytes) + 2) // 3 * 4
    except Exception:
        return 0

def fix_offers_arch(df):
    """ينضّف ورقة أرشيف العروض: أعمدة ثابتة، أسعار أرقام، صفوف فاضية أو بلا سعر بتتشال.
    مبيكسرش ولا بيرمي استثناء لو الورقة شكلها غريب."""
    try:
        if df is None or not hasattr(df, "columns") or df.empty:
            return pd.DataFrame(columns=OFFERS_ARCH_COLS)
        d = df.copy()
        d.columns = [str(c).strip() for c in d.columns]
        for c in OFFERS_ARCH_COLS:
            if c not in d.columns:
                d[c] = ""
        d = d[OFFERS_ARCH_COLS]
        d["الصنف"] = d["الصنف"].astype(str).str.strip()
        d = d[~d["الصنف"].isin(["", "nan", "None"])]
        for c in ("السعر", "الخصم %", "الحد الأدنى"):
            d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
        d = d[d["السعر"] > 0]
        for c in ("التاريخ", "المورد", "المصدر"):
            d[c] = d[c].astype(str).str.strip().replace({"nan": "", "None": ""})
        return d.reset_index(drop=True)
    except Exception:
        return pd.DataFrame(columns=OFFERS_ARCH_COLS)

def merge_offers_arch(old, new_rows, source="", today=None):
    """يدمج عروض جديدة في الأرشيف من غير تكرار (نفس التاريخ والمورد والصنف والسعر والخصم والحد).
    new_rows: DataFrame بأعمدة الورقة أو قايمة dicts (item/price/discount/min_qty).
    يرجّع (df, عدد الصفوف اللي زادت فعلًا)."""
    import datetime as _dt
    src = (source or "رفع").strip()[:60]
    day = today or _dt.date.today().strftime("%Y/%m/%d")
    rows = new_rows.to_dict("records") if isinstance(new_rows, pd.DataFrame) else list(new_rows or [])
    add = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        item = str(r.get("الصنف") or r.get("item") or "").strip()
        if not item or item == "nan":
            continue
        def _f(*keys):
            for k in keys:
                v = r.get(k)
                if v is None or (isinstance(v, float) and pd.isna(v)):
                    continue
                try:
                    return float(v)
                except Exception:
                    continue
            return 0.0
        price = _f("السعر", "price")
        if price <= 0:
            continue
        add.append({"التاريخ": str(r.get("التاريخ") or day),
                    "المورد": str(r.get("المورد") or r.get("supplier") or "").strip(),
                    "الصنف": item, "السعر": price,
                    "الخصم %": _f("الخصم %", "discount"),
                    "الحد الأدنى": _f("الحد الأدنى", "min_qty"),
                    "المصدر": str(r.get("المصدر") or src)})
    base = fix_offers_arch(old)
    if not add:
        return base, 0
    newdf = fix_offers_arch(pd.DataFrame(add))
    if base.empty:
        return newdf, len(newdf)
    allr = pd.concat([base, newdf], ignore_index=True)
    key = ["التاريخ", "المورد", "الصنف", "السعر", "الخصم %", "الحد الأدنى"]
    _base_n = len(base)
    allr = allr.drop_duplicates(subset=key, keep="last").reset_index(drop=True)
    return allr, max(0, len(allr) - _base_n)

def trim_offers_arch(df, keep_rows):
    """يسيب أحدث keep_rows صف (بالتاريخ) ويرجّع (df, عدد اللي اتشال)."""
    d = fix_offers_arch(df)
    keep_rows = int(keep_rows or 0)
    if keep_rows <= 0 or len(d) <= keep_rows:
        return d, 0
    d = d.sort_values("التاريخ", kind="stable").reset_index(drop=True)
    cut = len(d) - keep_rows
    return d.iloc[cut:].reset_index(drop=True), cut

def fit_offers_arch_to_budget(offers_arch, build_fn, safe_b64=None):
    """يقصّر الأرشيف بالتدريج لحد ما الملف يبقى تحت حد الحفظ الآمن.
    build_fn: دالة بتبني بايتات الملف بالأرشيف الجديد.
    يرجّع (df, rows_removed, b64_after, fits)."""
    safe = int(safe_b64 or SAVE_SAFE_B64)
    d = fix_offers_arch(offers_arch)
    removed = 0
    try:
        b64 = payload_b64_len(len(build_fn(d)))
    except Exception:
        return d, 0, 0, False
    if b64 <= safe:
        return d, 0, b64, True
    while b64 > safe and len(d) > OFFERS_ARCH_MIN_ROWS:
        keep = max(OFFERS_ARCH_MIN_ROWS, int(len(d) * 0.75))
        d2, cut = trim_offers_arch(d, keep)
        if cut <= 0:
            break
        d = d2
        removed += cut
        b64 = payload_b64_len(len(build_fn(d)))
    return d, removed, b64, b64 <= safe


def build_my_data(links=None, offers_arch=None, history=None, suppliers=None, settings=None, discounts=None, public=None, public_src=None, item_disc=None, reference=None, stock=None, batches=None, returns=None, cofix=None, approved=None, orders=None, announcements=None, controlled=None, recv=None, ibarc=None, reasons=None, offer_log=None, counts=None, chain=None, audit=None, holds=None, salesh=None, sales_inv=None, trips=None, routes=None, storage=None, templog=None, dispatch=None, custret=None, qrel=None):
    """Serialize the unified workbook to xlsx bytes. Empty parts become header-only
    sheets so the file always has the same five sheets."""
    links_df = links_to_df(links or {})
    hist_df = history if history is not None and not history.empty else pd.DataFrame(columns=HIST_COLS)
    sup_df = suppliers if suppliers is not None and not suppliers.empty else pd.DataFrame(columns=SUPPLIER_COLS)
    set_df = pd.DataFrame([{SETTINGS_COLS[0]: k, SETTINGS_COLS[1]: v} for k, v in (settings or {}).items()],
                          columns=SETTINGS_COLS)
    disc_df = fix_discounts(discounts)
    b = io.BytesIO()
    with pd.ExcelWriter(b, engine=_xlsx_engine()) as w:
        links_df.to_excel(w, sheet_name=MYDATA_SHEETS["links"], index=False)
        hist_df.to_excel(w, sheet_name=MYDATA_SHEETS["history"], index=False)
        sup_df.to_excel(w, sheet_name=MYDATA_SHEETS["suppliers"], index=False)
        set_df.to_excel(w, sheet_name=MYDATA_SHEETS["settings"], index=False)
        disc_df.to_excel(w, sheet_name=MYDATA_SHEETS["discounts"], index=False)
        if public is not None and not public.empty:
            fix_public(public).to_excel(w, sheet_name=MYDATA_SHEETS["public"], index=False)
            if public_src is not None and not public_src.empty:
                public_src.to_excel(w, sheet_name=MYDATA_SHEETS["public_src"], index=False)
        fix_item_learned(item_disc).to_excel(w, sheet_name=MYDATA_SHEETS["item_disc"], index=False)
        if reference is not None and not reference.empty:
            fix_reference(reference).to_excel(w, sheet_name=MYDATA_SHEETS["reference"], index=False)
        if stock is not None and not stock.empty:
            fix_stock_sheet(stock).to_excel(w, sheet_name=MYDATA_SHEETS["stock"], index=False)
        if batches is not None and not batches.empty:
            fix_batch_sheet(batches).to_excel(w, sheet_name=MYDATA_SHEETS["batches"], index=False)
        if returns is not None and not returns.empty:
            fix_returns_sheet(returns).to_excel(w, sheet_name=MYDATA_SHEETS["returns"], index=False)
        if cofix is not None and not cofix.empty:
            fix_cofix(cofix).to_excel(w, sheet_name=MYDATA_SHEETS["cofix"], index=False)
        if approved is not None and not approved.empty:
            fix_approved(approved).to_excel(w, sheet_name=MYDATA_SHEETS["approved"], index=False)
        if orders is not None and not orders.empty:
            fix_orders(orders).to_excel(w, sheet_name=MYDATA_SHEETS["orders"], index=False)
        if announcements is not None and not announcements.empty:
            fix_announcements(announcements).to_excel(w, sheet_name=MYDATA_SHEETS["announcements"], index=False)
        if controlled is not None and not controlled.empty:
            fix_controlled(controlled).to_excel(w, sheet_name=MYDATA_SHEETS["controlled"], index=False)
        fix_recv(recv).to_excel(w, sheet_name=MYDATA_SHEETS["recv"], index=False)
        fix_ibarc(ibarc).to_excel(w, sheet_name=MYDATA_SHEETS["ibarc"], index=False)
        fix_reasons(reasons).to_excel(w, sheet_name=MYDATA_SHEETS["reasons"], index=False)
        fix_offer_log(offer_log).to_excel(w, sheet_name=MYDATA_SHEETS["offer_log"], index=False)
        fix_counts(counts).to_excel(w, sheet_name=MYDATA_SHEETS["counts"], index=False)
        fix_chain(chain).to_excel(w, sheet_name=MYDATA_SHEETS["chain"], index=False)
        fix_audit(audit).to_excel(w, sheet_name=MYDATA_SHEETS["audit"], index=False)
        fix_holds(holds).to_excel(w, sheet_name=MYDATA_SHEETS["holds"], index=False)
        fix_sales_hist(salesh).to_excel(w, sheet_name=MYDATA_SHEETS["salesh"], index=False)
        fix_sales_inv(sales_inv).to_excel(w, sheet_name=MYDATA_SHEETS["sales_inv"], index=False)
        fix_trips(trips).to_excel(w, sheet_name=MYDATA_SHEETS["trips"], index=False)
        fix_routes(routes).to_excel(w, sheet_name=MYDATA_SHEETS["routes"], index=False)
        fix_storage(storage).to_excel(w, sheet_name=MYDATA_SHEETS["storage"], index=False)
        fix_templog(templog).to_excel(w, sheet_name=MYDATA_SHEETS["templog"], index=False)
        fix_dispatch(dispatch).to_excel(w, sheet_name=MYDATA_SHEETS["dispatch"], index=False)
        fix_custreturns(custret).to_excel(w, sheet_name=MYDATA_SHEETS["custret"], index=False)
        fix_qrel(qrel).to_excel(w, sheet_name=MYDATA_SHEETS["qrel"], index=False)
        _oa = fix_offers_arch(offers_arch)
        if not _oa.empty:
            _oa.to_excel(w, sheet_name=MYDATA_SHEETS["offers_arch"], index=False)
    return b.getvalue()


# ---------------- Farma Overseas reference sheet (أسعار فارما أوفرسيز) ----------------

REF_COLS = ["الصنف", "الكود", "الفئة", "الشركة/المورد", "محلي/مستورد (تقديري)",
            "سعر الجمهور", "سعر الصيدلي", "الهامش الكلي جنيه", "الخصم الضمني %",
            "الأساسي %", "ثقة الأساسي", "بديل الأساسي", "الهامش جنيه (بعد الأساسي)",
            "الضريبة (تقديري)", "الأساسي المؤكد (اكتبه هنا)", "الضريبة المؤكدة (اكتبها هنا)",
            "المادة الفعالة", "الاستخدام (معلومة عامة - مش نصيحة طبية)", "باركود"]
REF_NUM = ["سعر الجمهور", "سعر الصيدلي", "الهامش الكلي جنيه", "الخصم الضمني %",
           "الأساسي %", "بديل الأساسي", "الهامش جنيه (بعد الأساسي)",
           "الأساسي المؤكد (اكتبه هنا)", "الضريبة المؤكدة (اكتبها هنا)"]

def fix_reference(df):
    """Normalize an أسعار فارما أوفرسيز reference sheet. Never raises; missing columns
    become empty, unknown extra columns dropped, empty names dropped."""
    if df is None or df.empty:
        return pd.DataFrame(columns=REF_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in REF_COLS:
        if c not in d.columns: d[c] = ""
    d = d[REF_COLS]
    for c in REF_COLS:
        if c not in REF_NUM:
            d[c] = d[c].fillna("").astype(str).str.strip()
    for c in REF_NUM:
        d[c] = _pn(d[c], errors="coerce")
    d["الكود"] = d["الكود"].astype(str).str.strip()
    d["باركود"] = d["باركود"].astype(str).str.strip()
    return d[(d["الصنف"] != "") | (d["الكود"] != "")].reset_index(drop=True)

def reference_index(ref_df):
    """Build {(canon, strength): row-dict} from the reference sheet. Conflicting rows
    for the same key are dropped (fail-closed: value None)."""
    m = {}
    if ref_df is None or ref_df.empty: return m
    for _, r in ref_df.iterrows():
        nm = r["الصنف"]
        c = _canon_fast(nm)
        if not c: continue
        k = (c, strength(nm))
        row = {col: (None if (col in REF_NUM and pd.isna(r[col])) else r[col]) for col in REF_COLS}
        if k in m:
            if m[k] is not None and m[k]["الكود"] != row["الكود"]: m[k] = None
        else:
            m[k] = row
    return m

def find_reference(item, index):
    """Reference row for an item, fail-closed like find_public_price."""
    if not index: return None
    c, st_ = _canon_fast(item), strength(item)
    hit = index.get((c, st_))
    if hit is None and (c, "") in index: hit = index.get((c, ""))
    return hit

def reference_barcode_index(ref_df):
    """Map barcode -> reference row for exact barcode search."""
    m = {}
    if ref_df is None or ref_df.empty: return m
    for _, r in ref_df.iterrows():
        b = str(r["باركود"]).strip()
        if b and b not in m:
            m[b] = {col: (None if (col in REF_NUM and pd.isna(r[col])) else r[col]) for col in REF_COLS}
    return m

def ref_base_confirmed(row):
    """The أساسي to trust for a reference row: his confirmed value if he wrote one,
    else the fitted/site value (always labeled by ثقة الأساسي upstream)."""
    if not row: return None
    v = row.get("الأساسي المؤكد (اكتبه هنا)")
    if v is not None and not (isinstance(v, float) and pd.isna(v)):
        try: return float(v)
        except Exception: pass
    v = row.get("الأساسي %")
    if v is None or (isinstance(v, float) and pd.isna(v)): return None
    return float(v)

def ref_tax_confirmed(row):
    """His confirmed tax % if written, else None (the estimate text stays in its column)."""
    if not row: return None
    v = row.get("الضريبة المؤكدة (اكتبها هنا)")
    if v is None or (isinstance(v, float) and pd.isna(v)): return None
    try: return float(v)
    except Exception: return None

# ---------------- equivalents dictionary (dict_full.csv, public eg-drugs data) ----------------

def _norm_active(a):
    """Normalize an active-ingredient string for grouping: lowercase, split combos,
    sorted, joined. Returns '' when unknown."""
    a = str(a or "").strip().lower()
    if not a or a in ("unknown", "none", "-"): return ""
    parts = re.split(r"[+,/;]|\band\b", a)
    parts = [re.sub(r"\s+", " ", p).strip() for p in parts if p.strip()]
    return "|".join(sorted(set(parts)))

def active_ingredient_index(dict_df):
    """Map normalized active -> list of dict row indices, for the equivalents feature."""
    m = {}
    if dict_df is None or dict_df.empty: return m
    for i, a in enumerate(dict_df["active"]):
        k = _norm_active(a)
        if k: m.setdefault(k, []).append(i)
    return m

def dict_lookup(query, dict_df):
    """Find a dict row for a free-text query: exact canon match first, then a unique
    prefix/contains match, then barcode. Fail-closed: None when ambiguous."""
    if dict_df is None or dict_df.empty: return None
    q = str(query or "").strip()
    if not q: return None
    if q.isdigit() and len(q) >= 8 and "barcode" in dict_df.columns:
        hits = [i for i, b in enumerate(dict_df["barcode"])
                if re.sub(r"\.0$", "", str(b).strip()) == q]
        if hits: return hits[0]
    qc = _canon_fast(q)
    if not qc: return None
    names = dict_df["name"].astype(str)
    qs = strength(q)
    def pick(cands):
        if not cands: return None
        if len(cands) == 1: return cands[0]
        if qs:
            sm = [i for i in cands if strength(names.iloc[i]) == qs]
            if sm: return sm[0]
        return cands[0]
    exact = [i for i, n in enumerate(names) if _canon_fast(n) == qc]
    if exact: return pick(exact)
    ar = dict_df["arabic"].astype(str) if "arabic" in dict_df.columns else None
    if ar is not None:
        fq = " ".join(_fold(q).split())
        def _far(n): return " ".join(_fold(str(n)).split())
        exact_ar = [i for i, n in enumerate(ar) if _far(n).strip() == fq]
        if exact_ar: return pick(exact_ar)
        cont_ar = [i for i, n in enumerate(ar) if fq and fq in _far(n)]
        if cont_ar: return pick(cont_ar)
        # Egyptian spelling varies (كونجيستال/كونجستال): retry with ي/ى squashed
        sq = fq.replace("\u064a", "")
        if sq and sq != fq:
            cont_sq = [i for i, n in enumerate(ar) if sq in _far(n).replace("\u064a", "")]
            if cont_sq: return pick(cont_sq)
        import difflib as _dl
        folded = [_fold(str(n)) for n in ar]
        close = _dl.get_close_matches(fq, [f for f in folded if f], n=6, cutoff=0.72)
        if close:
            cands = [folded.index(c) for c in close]
            return pick(cands)
    pref = [i for i, n in enumerate(names) if _canon_fast(n).startswith(qc)]
    if pref: return pick(pref)
    cont = [i for i, n in enumerate(names) if qc in _canon_fast(n)]
    return pick(cont)

def equivalents_for(dict_row_i, dict_df, aindex, limit=30):
    """Rows (list of dicts) sharing the same normalized active ingredient as dict row i."""
    if dict_row_i is None: return []
    a = _norm_active(dict_df.iloc[dict_row_i]["active"])
    if not a: return []
    out = []
    for i in aindex.get(a, [])[:limit]:
        r = dict_df.iloc[i]
        out.append({"name": str(r["name"]), "arabic": str(r.get("arabic", "")),
                    "company": str(r.get("company", "")), "barcode": str(r.get("barcode", "")),
                    "uses": str(r.get("uses", "")), "same_item": i == dict_row_i})
    return out

def find_reference_loose(query, ref_df, rindex=None):
    """Display-oriented reference search: exact canon+strength via the index first,
    then a case-insensitive substring scan of الصنف preferring a strength match.
    Returns a row dict or None. Never invents data; ambiguity just picks the closest
    display candidate after exact matching fails."""
    if ref_df is None or ref_df.empty: return None
    if rindex:
        hit = find_reference(query, rindex)
        if hit: return hit
    q = str(query or "").strip().lower()
    if not q: return None
    qs = strength(query)
    best = None
    for _, r in ref_df.iterrows():
        nm = str(r["الصنف"]).lower()
        if q in nm or _canon_fast(query) and _canon_fast(query) in _canon_fast(nm):
            row = {col: (None if (col in REF_NUM and pd.isna(r[col])) else r[col]) for col in REF_COLS}
            if qs:
                if strength(r["الصنف"]) == qs: return row
            elif best is None:
                best = row
    return None if qs else best

def reference_search_cache(ref_df):
    """One-time precomputed lists for fast reference search (built per upload)."""
    rows, names, canons, strs = [], [], [], []
    if ref_df is None or ref_df.empty: return ([], [], [], [])
    for _, r in ref_df.iterrows():
        row = {col: (None if (col in REF_NUM and pd.isna(r[col])) else r[col]) for col in REF_COLS}
        nm = str(r["الصنف"])
        rows.append(row); names.append(nm.lower()); canons.append(_canon_fast(nm)); strs.append(strength(nm))
    return (rows, names, canons, strs)

def find_reference_fast(query, cache):
    """find_reference_loose over a prebuilt reference_search_cache: ms per lookup.
    Fail-closed on strength mismatch (never shows another strength's price)."""
    rows, names, canons, strs = cache
    q = str(query or "").strip().lower()
    if not q or not rows: return None
    qc = _canon_fast(query); qs = strength(query)
    best = None
    for i, nm in enumerate(names):
        if q in nm or (qc and qc in canons[i]):
            if qs:
                if strs[i] == qs: return rows[i]
            elif best is None:
                best = rows[i]
    return None if qs else best

def dict_search_cache(dict_df):
    """One-time precomputed lists for fast dictionary search."""
    if dict_df is None or dict_df.empty: return None
    names = dict_df["name"].astype(str).tolist()
    ar = dict_df["arabic"].astype(str).tolist() if "arabic" in dict_df.columns else [""] * len(names)
    canons = [_canon_fast(n) for n in names]
    strs = [strength(n) for n in names]
    far = [" ".join(_fold(n).split()) for n in ar]
    far_sq = [f.replace("ي", "") for f in far]
    barcs = [re.sub(r"\.0$", "", str(b).strip()) for b in (dict_df["barcode"].tolist() if "barcode" in dict_df.columns else [""] * len(names))]
    return {"names": names, "canons": canons, "strs": strs, "far": far, "far_sq": far_sq, "barcs": barcs}

def dict_lookup_fast(query, dict_df, cache):
    """dict_lookup over a prebuilt dict_search_cache. Same matching order:
    barcode, exact canon, exact Arabic, Arabic contains (then ي-squashed), English
    prefix, English contains; strength-preferred within ties. Arabic names in the
    dataset carry the strength, so Arabic candidates match on the Arabic strength."""
    if dict_df is None or dict_df.empty or not cache: return None
    q = str(query or "").strip()
    if not q: return None
    names = cache["names"]
    def pick(cands, qs):
        if not cands: return None
        if len(cands) == 1: return cands[0]
        if qs:
            sm = [i for i in cands if cache["strs"][i] == qs or qs in str(dict_df["arabic"].iloc[i])]
            if sm: return sm[0]
        return cands[0]
    qs = strength(q)
    if q.isdigit() and len(q) >= 8:
        hits = [i for i, b in enumerate(cache["barcs"]) if b == q]
        if hits: return hits[0]
    qc = _canon_fast(q)
    if qc:
        exact = [i for i, c in enumerate(cache["canons"]) if c == qc]
        if exact: return pick(exact, qs)
    fq = " ".join(_fold(q).split())
    if fq and any("\u0600" <= ch <= "\u06ff" for ch in fq):
        ex = [i for i, f in enumerate(cache["far"]) if f == fq]
        if ex: return pick(ex, qs)
        ct = [i for i, f in enumerate(cache["far"]) if fq in f]
        if ct: return pick(ct, qs)
        sq = fq.replace("ي", "")
        if sq and sq != fq:
            ct = [i for i, f in enumerate(cache["far_sq"]) if sq in f]
            if ct: return pick(ct, qs)
    if qc:
        pref = [i for i, c in enumerate(cache["canons"]) if c.startswith(qc)]
        if pref: return pick(pref, qs)
        cont = [i for i, c in enumerate(cache["canons"]) if qc in c]
        if cont: return pick(cont, qs)
        # v142: owner-named brand aliases, then transliteration variants, then close Latin match
        for _v in [BRAND_ALIASES.get(qc)] + sorted(_latin_variants(qc)):
            if not _v: continue
            _vp = [i for i, c in enumerate(cache["canons"]) if c.startswith(_v)]
            if _vp: return pick(_vp, qs)
        import difflib as _dl
        _close = _dl.get_close_matches(qc, [c for c in cache["canons"] if c], n=4, cutoff=0.82)
        if _close:
            _cc = [i for i, c in enumerate(cache["canons"]) if c in _close]
            if _cc: return pick(_cc, qs)
    return None


# v142: brand spellings the owner searched by name (verified against dictionary rows:
# xithrone/Amoun, zithrokan/hikma, tusskan/hikma, aironyl/sedico - same active, barcode present).
BRAND_ALIASES = {
    "zithron": "xithrone",
    "zithrocan": "zithrokan",
    "toscan": "tusskan",
    "eironel": "aironyl",
}

def _latin_variants(qc):
    """Common Egyptian-brand transliteration variants of a canon Latin query."""
    vs = set()
    if not qc:
        return vs
    if qc.endswith("e") and len(qc) > 3:
        vs.add(qc[:-1])
    else:
        vs.add(qc + "e")
    if qc.startswith("x"):
        vs.add("z" + qc[1:])
    if qc.startswith("z"):
        vs.add("x" + qc[1:])
    vs.add(qc.replace("ck", "k"))
    vs.add(re.sub(r"c(?=[aou])", "k", qc))
    vs.add(qc.replace("ph", "f"))
    vs.add(qc.replace("oo", "u"))
    vs.discard(qc)
    return vs

def dict_suggest(query, dict_df, cache, limit=8):
    """Tap-to-load candidates for a short or unmatched query: barcode prefix, Arabic
    contains, canon prefix, alias/variant prefix, then canon contains. Deduped,
    capped at limit. Never auto-picks; the user taps the row they mean."""
    if dict_df is None or dict_df.empty or not cache:
        return []
    q = str(query or "").strip()
    if len(q) < 2:
        return []
    out, seen = [], set()
    def add(idxs):
        for i in idxs:
            if i not in seen:
                seen.add(i)
                out.append(i)
    qc = _canon_fast(q)
    if q.isdigit() and len(q) >= 4:
        add([i for i, b in enumerate(cache["barcs"]) if b.startswith(q)])
    fq = " ".join(_fold(q).split())
    if fq and any("\u0600" <= ch <= "\u06ff" for ch in fq):
        add([i for i, f in enumerate(cache["far"]) if fq in f])
    if qc:
        add([i for i, c in enumerate(cache["canons"]) if c.startswith(qc)])
        for _v in [BRAND_ALIASES.get(qc)] + sorted(_latin_variants(qc)):
            if _v:
                add([i for i, c in enumerate(cache["canons"]) if c.startswith(_v)])
        if len(out) < limit:
            add([i for i, c in enumerate(cache["canons"]) if qc in c])
    return out[:limit]


OPP_COLS = ["الصنف", "المورد", "الصافي", "أساسيك المسجل %", "أساسي العرض %", "الفرق %"]

def weekly_opportunities(allo, idf, pidx, min_gain=1.0):
    """Per-item buying opportunities in the uploaded offers: rows whose implied base
    discount (vs the official public price) beats the user's recorded per-item أساسي
    by at least min_gain percentage points. Strictly per item, never company-wide.
    Items without a recorded أساسي are skipped (not judged)."""
    out = pd.DataFrame(columns=OPP_COLS)
    if allo is None or len(allo) == 0 or not pidx:
        return out
    rows = []
    for _, r in allo.iterrows():
        net = num(r.get("net"))
        if net is None or net <= 0:
            net = num(r.get("price"))
        if net is None or net <= 0:
            continue
        hit = find_public_row(r.get("item"), pidx)
        if not hit:
            continue
        pub, co, disp = hit[0], hit[1], hit[2]
        if not pub or net >= pub:
            continue
        implied = (1 - net / pub) * 100
        if not (0 < implied <= 60):
            continue
        recorded = item_base(disp or r.get("item"), idf)
        if recorded is None:
            continue
        if implied - recorded >= min_gain:
            rows.append({"الصنف": disp or str(r.get("item")).strip(),
                         "المورد": r.get("supplier", ""),
                         "الصافي": round(net, 2),
                         "أساسيك المسجل %": round(recorded, 1),
                         "أساسي العرض %": round(implied, 1),
                         "الفرق %": round(implied - recorded, 1)})
    if rows:
        out = pd.DataFrame(rows, columns=OPP_COLS).sort_values("الفرق %", ascending=False).reset_index(drop=True)
    return out


def supplier_weekly_draft(supplier, order_items, opp_items):
    """WhatsApp-ready DRAFT text for one supplier: suggested-order quantities first,
    then this week's opportunity lines from their own offer. The user reviews and
    sends it himself - never sent automatically."""
    lines = ["السلام عليكم", "معايا طلب لو ينفع:"]
    n = 0
    if order_items is None:
        order_items = pd.DataFrame()
    for _, r in order_items.iterrows():
        n += 1
        qty = r.get("الكمية المقترحة", "")
        try:
            qty = "" if pd.isna(qty) else qty
        except Exception:
            pass
        lines.append(f"{n}) {r.get('الصنف', '')}" + (f" - {qty}" if qty != "" else " - (الكمية: اكتبها)"))
    if opp_items is not None and len(opp_items):
        lines.append("ومهتم بالأصناف دي من عرضك:")
        for _, r in opp_items.iterrows():
            lines.append(f"- {r['الصنف']} (أساسي العرض {r['أساسي العرض %']}%)")
    lines.append("تأكيدك بالأسعار النهائية قبل التوريد لو سمحت.")
    return "\n".join(lines)


MARGIN_COLS = ["الصنف", "الشركة", "الشركة (القاموس)", "ملاحظة الشركة", "سعر الجمهور", "تكلفتك الحقيقية", "هامشك (جنيه)", "هامشك %", "أساسيك الفعلي %", "الحكم"]

def margin_hunter(stock, pidx, thin_pct=20.0, cofix=None):
    """Per-item real margin from the بياناتي stock sheet: selling happens at the
    official public price, so margin = سعر الجمهور - real unit cost (إجمالي التكلفة /
    إجمالي الكمية). أساسيك الفعلي is the base discount his cost implies vs the public
    price. Items without a public price or a cost are skipped, never guessed.
    Worst margins first. Never raises."""
    if stock is None or stock.empty or not pidx:
        return pd.DataFrame(columns=MARGIN_COLS)
    try:
        d = fix_stock_sheet(stock)
        if d.empty:
            return pd.DataFrame(columns=MARGIN_COLS)
        _cfx = cofix_map(cofix)
        _tq = _pn(d["إجمالي الكمية"], errors="coerce")
        cost = _pn(d["إجمالي التكلفة"], errors="coerce") / _tq.where(_tq != 0)
        rows = []
        _names = stock_display_names(d)
        for i in range(len(d)):
            c = cost.iloc[i]
            if pd.isna(c) or c <= 0:
                continue
            hit = find_public_row(_names.iloc[i], pidx)
            if not hit or not hit[0]:
                continue
            pub = float(hit[0])
            margin = pub - c
            pct = margin / pub * 100
            implied = (1 - c / pub) * 100
            if pub < 0.3 * c:
                verdict = "⚠️ المطابقة مشكوك فيها (سعر الجمهور أقل بكتير من تكلفتك) - راجعها يدوي"
            elif margin < 0:
                verdict = "خسارة (تكلفتك فوق سعر الجمهور) - تأكد من سعر القايمة الأول"
            elif pct < thin_pct:
                verdict = "هامش ضعيف"
            else:
                verdict = "كويس"
            _co_note = ""
            _appr = _cfx.get(_canon_fast(d["الصنف"].iloc[i])) or _cfx.get(_canon_fast(_names.iloc[i])) or _cfx.get(_canon_fast(hit[2] or ""))
            if _appr:
                _co_note = f"✅ الشركة مؤكدة منك: {_appr}"
            elif hit[1] and company_conflict(d["الشركة"].iloc[i], hit[1]):
                _co_note = f"⚠ الشركة في شيتك تختلف عن القاموس: {company_ar(hit[1])}"
            rows.append({"الصنف": hit[2] or str(d["الصنف"].iloc[i]).strip(),
                         "الشركة": d["الشركة"].iloc[i],
                         "الشركة (القاموس)": company_ar(hit[1]),
                         "ملاحظة الشركة": _co_note,
                         "سعر الجمهور": round(pub, 2),
                         "تكلفتك الحقيقية": round(c, 2),
                         "هامشك (جنيه)": round(margin, 2),
                         "هامشك %": round(pct, 1),
                         "أساسيك الفعلي %": round(implied, 1),
                         "الحكم": verdict})
        out = pd.DataFrame(rows, columns=MARGIN_COLS)
        if len(out):
            out = out.sort_values("هامشك %", ascending=True).reset_index(drop=True)
        return out
    except Exception:
        return pd.DataFrame(columns=MARGIN_COLS)


_INVOICE_SKIP_RE = re.compile(
    r"إجمالي|اجمالى|اجمالي|صافي|الخصم|الضريبة|ض\.ق\.م|ضريبة|المدفوع|النقدي|آجل|اجل|توقيع|العميل|"
    r"فاتورة|تاريخ|رقم الحساب|رصيد|مبلغ|الشحن|خدمة|total|vat|invoice|cash", re.I)
_NUM_TOKEN_RE = re.compile(r"\d[\d.,]*")


_UNIT_AFTER_RE = re.compile(
    r"^\s*(?:قرص|اقراص|أقراص|قرصين|اقماع|أقماع|قمع|كبسول|كبسولة|كبسولات|شراب|نقط|مل|مجم|جم|"
    r"وحدة|علبة|زجاجة|امبول|أمبول|امبولات|فيال|كيس|اكياس|أكياس|لبوس|كريم|مرهم|جل|"
    r"tab|tabs|cap|caps|ml|mg|amp|amps|vial)\b", re.I)


def parse_invoice_text(text):
    """Invoice lines from OCR/plain text: [{item, price, qty}]. Egyptian invoice rows are
    usually: name ... qty unit total (or name ... qty unit, or name ... price). The unit
    price is picked, never the line total: when the last three numbers satisfy
    qty*unit ~= total the middle one is the price; with two numbers the last is the price
    (the first is qty when it is a plausible integer count); one number is the price.
    Numbers followed by a unit word (24 قرص, 50 مجم) belong to the item name, not the
    columns. Header/footer/total lines and rows with no readable name are skipped - a
    skipped line is safer than a guessed price."""
    rows = []
    for raw in str(text).splitlines():
        line = norm(raw)
        if len(line) < 4 or _INVOICE_SKIP_RE.search(line):
            continue
        toks = [(m.start(), m.end(), num(m.group()))
                for m in _NUM_TOKEN_RE.finditer(line)]
        toks = [x for x in toks if x[2] is not None]
        if not toks:
            continue
        # trailing column cluster: walk left while only spaces/punct separate the
        # numbers and the previous number is not a name number (24 قرص, 50 مجم)
        k = len(toks) - 1
        while k > 0:
            prev_end, cur_start = toks[k - 1][1], toks[k][0]
            if re.search(r"[ء-يA-Za-z]", line[prev_end:cur_start]):
                break
            if _UNIT_AFTER_RE.match(line[prev_end:]):
                break
            k -= 1
        cluster = toks[k:]
        vals = [v for _, _, v in cluster]
        qty, name_end = None, None
        if len(vals) >= 3 and abs(vals[-3] * vals[-2] - vals[-1]) <= max(1.0, vals[-1] * 0.02):
            qty, price, name_end = vals[-3], vals[-2], cluster[-3][0]
        elif len(vals) >= 2:
            price, name_end = vals[-1], cluster[-2][0]
            q = vals[-2]
            if q == int(q) and 0 < q <= 10000:
                qty = q
        else:
            price, name_end = vals[0], cluster[0][0]
        item = line[:name_end].strip(" -–:،.*\u200e\u200f\u061c").strip()
        # leading row index (a bare number followed by Arabic letters) is not the name
        m_idx = re.match(r"^(\d{1,3})\s+(?=\D)", item)
        if m_idx:
            item = item[m_idx.end():]
        if len(item) < 2 or not re.search(r"[ء-يA-Za-z]", item):
            continue
        if not price or price <= 0:
            continue
        rows.append(dict(item=item, price=float(price),
                         qty=float(qty) if qty else None))
    return rows


def ocr_invoice_image(image_bytes, lang="ara+eng"):
    """OCR a supplier-invoice photo to text lines. Returns (rows, raw_text): rows as
    parse_invoice_text dicts and the raw OCR text so the user can eyeball the read.
    Needs pytesseract + a tesseract binary with the ara language (Streamlit: packages.txt)."""
    import io, os as _os
    import pytesseract
    from PIL import Image, ImageOps
    _texe = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "tesseract", "tesseract.exe")
    if _os.path.exists(_texe):
        pytesseract.pytesseract.tesseract_cmd = _texe
        _os.environ.setdefault("TESSDATA_PREFIX", _os.path.join(_os.path.dirname(_texe), "tessdata"))
    img = Image.open(io.BytesIO(image_bytes))
    img = ImageOps.grayscale(img)
    if img.width < 1400:
        img = img.resize((1400, int(img.height * 1400 / img.width)))
    cfg = "--psm 6"
    try:
        text = pytesseract.image_to_string(img, lang=lang, config=cfg)
    except Exception:
        text = pytesseract.image_to_string(img, config=cfg)
    return parse_invoice_text(text), text


# ---------- Company names: canonical Arabic display + conflict detection ----------
# Rule (user directive 27367853): a company name must never be wrong or guessed.
# We only ever DISPLAY a company that came from a real source (dictionary/public list
# = manufacturer of record; stock sheet = his own system) and we LABEL the source.
# The dictionary stores some companies as "manufacturer > originator/importer" chains;
# the first element is the actual manufacturer, the rest is never shown as the company.

_CO_CANON = {
    "eipico": "ايبيكو", "ايبيكو": "ايبيكو", "ابيكو": "ايبيكو",
    "eva pharma": "ايفا فارما", "ايفا": "ايفا فارما", "افا": "ايفا فارما",
    "amoun": "امون", "امون": "امون",
    "global napi pharmaceuticals": "جلوبال نابي", "global napi": "جلوبال نابي", "جلوبال": "جلوبال نابي",
    "marcyrl co.": "ماركيرل", "marcyrl": "ماركيرل", "ماركيرل": "ماركيرل",
    "multi-apex": "مالتي ابيكس", "مالتي ابيكس": "مالتي ابيكس",
    "mash premiere": "ماش بريميير", "ماش": "ماش بريميير",
    "mup": "ميديكال يونيون (mup)", "medical union pharmaceuticals": "ميديكال يونيون (mup)",
    "macro group pharmaceuticals": "ماكرو جروب", "macro group": "ماكرو جروب", "ماكروانترناشونال": "ماكرو جروب", "ماكرو": "ماكرو جروب",
    "chemipharm": "كيما فارم", "كيما فارم": "كيما فارم",
    "delta pharma": "الدلتا فارما", "الدلتا فارم": "الدلتا فارما", "الدلتا": "الدلتا فارما",
    "pharco": "فاركو", "فاركو": "فاركو",
    "pharopharma": "الفرعونية فارما", "الفرعونيه": "الفرعونية فارما",
    "october pharma": "اكتوبر فارما", "اكتوبر فارم": "اكتوبر فارما", "اكتوبر": "اكتوبر فارما",
    "mina pharm": "مينا فارم", "مينا فارم": "مينا فارم",
    "andalous pharma": "الاندلس فارما", "الاندلس": "الاندلس فارما",
    "orchidia pharmaceutical industries": "اوركيديا", "orchidia": "اوركيديا", "اوركدي": "اوركيديا",
    "novartis": "نوفارتس", "نوفارتيس": "نوفارتس",
    "mepaco": "ميباكو", "ميباكو": "ميباكو",
    "hikma pharma": "الحكمة فارما", "hikma": "الحكمة فارما", "الحكمه فارم": "الحكمة فارما", "الحكمه": "الحكمة فارما",
    "kahira": "القاهرة للادوية", "القاهره": "القاهرة للادوية",
    "adwia": "ادويا", "ادوي": "ادويا",
    "al esraa pharmaceutical optima": "الاسراء", "الاسرا": "الاسراء",
    "rameda": "راميدا", "راميدا": "راميدا",
    "sanofi": "سانوفي (افنتيس سابقا)", "سانوفي": "سانوفي (افنتيس سابقا)", "افنتيس": "سانوفي (افنتيس سابقا)", "aventis": "سانوفي (افنتيس سابقا)",
    "egpi": "المجموعة المصرية", "المجموعه المصريه": "المجموعة المصرية",
    "sigma": "سيجما", "سيجما": "سيجما",
    "sedico": "سيديكو", "سيديكو": "سيديكو",
    "alexandria": "الاسكندرية للادوية", "الاسكندريه": "الاسكندرية للادوية",
    "amriya": "العامرية للادوية", "العامريه": "العامرية للادوية",
    "cid": "سيد (cid)", "سيد": "سيد (cid)",
    "borg": "بورج", "بورج": "بورج",
    "unipharma co.": "يوني فارما", "unipharma": "يوني فارما", "يوني فارما": "يوني فارما",
    "zeta pharm": "زيتا فارم", "زيتا فارم": "زيتا فارم",
    "future pharmaceutical industries (fpi)": "اف بي اي (المستقبل)", "fpi": "اف بي اي (المستقبل)", "اف بي اي": "اف بي اي (المستقبل)",
    "future pharmaceutical industries": "اف بي اي (المستقبل)", "fbi": "اف بي اي (المستقبل)", "فيوتشر": "اف بي اي (المستقبل)",
    "medizen": "ميدزين", "medizen pharmaceutical industries": "ميدزين", "ميدزين": "ميدزين",
    "organopharma": "اورجانو فارما", "اورجانو فارم": "اورجانو فارما",
    "arab drug company (adco)": "العربية للادوية (adco)", "adco": "العربية للادوية (adco)", "العربيه": "العربية للادوية (adco)",
    "park view": "بارك فيو", "بارك في": "بارك فيو",
    "globe international pharmaceuticals": "جلوب انترناشيونال", "جلوب انترناشيونال": "جلوب انترناشيونال",
    "sanofi winthrop": "سانوفي (افنتيس سابقا)", "sanofi aventis": "سانوفي (افنتيس سابقا)",
    "apex pharma": "ابيكس فارما", "ابيكس": "ابيكس فارما",
    "global nabi pharmaceuticals": "جلوبال نابي",
    "gsk": "جلاكسو", "glaxosmithkline": "جلاكسو", "glaxo": "جلاكسو", "جلاكسو": "جلاكسو",
    "memphis": "ممفيس", "ممفيس": "ممفيس",
    "acdima": "اكديما", "acdima international trading": "اكديما", "اكديما": "اكديما", "اكديما انترناشيونال": "اكديما",
    "biomed": "بيوميد", "بيوميد": "بيوميد",
    "nile": "النيل فارما", "nile pharma": "النيل فارما", "النيل": "النيل فارما",
    "abbott": "ابوت", "abbott laboratories": "ابوت",
    "western": "ويسترن", "ويسترن": "ويسترن",
}
_CO_JUNK = {"", "company", "nan", "none", "-"}

# User-confirmed company overrides: Mohamed's own direct corrections (Telegram),
# a reliable labeled source that takes precedence over dictionary/public-list company
# names. Add an entry ONLY with his explicit confirmation. Key = normalized item name.
USER_COMPANY_OVERRIDES = {
    "ستيجاميد": {"company": "سيجما", "note": "محمد أكدها بنفسه"},
    "ستيجمايد": {"company": "سيجما", "note": "محمد أكدها بنفسه"},
    "كونتا كوديل": {"company": "سيجما", "note": "محمد أكدها بنفسه"},
    "كونتاكوديل": {"company": "سيجما", "note": "محمد أكدها بنفسه"},
    # 29022163: قال «فيوتشير دى هى fbi بس اختصار» — الاسم الرسمي في القاموس
    # Future Pharmaceutical Industries (FPI) وبيعرض «اف بي اي (المستقبل)»
    "كاندلكان": {"company": "اف بي اي (المستقبل)", "note": "محمد أكدها بنفسه"},
}

def user_company_override(item_name):
    """Return the user-confirmed company for an item (normalized Arabic match on the
    name's first words), or None. Never invents a value."""
    try:
        n = _co_norm(item_name)
        ns = n.replace(" ", "")
        for k, v in USER_COMPANY_OVERRIDES.items():
            kn = _co_norm(k)
            if kn and (kn in n or kn.replace(" ", "") in ns):
                return v
    except Exception:
        pass
    return None

def _co_norm(s):
    import re as _re, unicodedata as _ud
    s = ''.join(c for c in _ud.normalize('NFKD', str(s)) if not _ud.combining(c))
    s = _re.sub(r'[^\w\s؀-ۿ]', ' ', s)
    s = _re.sub(r'\s+', ' ', s).strip().lower()
    for a, b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي')]:
        s = s.replace(a, b)
    for _pre in ("شركه ", "شركة ", "مصنع ", "معامل "):
        if s.startswith(_pre):
            s = s[len(_pre):]
            break
    return s

def _co_lookup(s):
    n = _co_norm(s)
    if n in _CO_JUNK:
        return None
    if n in _CO_CANON:
        return _CO_CANON[n]
    # try progressive trimming for mojibake-truncated Arabic (e.g. "العامري�" loses its tail)
    words = n.split()
    while words:
        cand = ' '.join(words)
        if cand in _CO_CANON:
            return _CO_CANON[cand]
        # prefix match against alias keys (both directions, min 4 chars)
        hits = [v for k, v in _CO_CANON.items() if len(cand) >= 5 and (k.startswith(cand) or cand.startswith(k))]
        if len(set(hits)) == 1:
            return hits[0]
        words = words[:-1]
    return None

def _co_sides(raw):
    """A dict company field can be a 'a > b' chain (direction not guaranteed: sometimes
    manufacturer > originator, sometimes marketer > manufacturer). Returns all usable
    sides; we never pick one side and claim it is the manufacturer."""
    s = str(raw or "").strip()
    if _co_norm(s) in _CO_JUNK:
        return []
    return [p.strip() for p in s.split(">") if _co_norm(p) not in _CO_JUNK]

def company_manufacturer(raw):
    """Single-name company fields only: the name. Chained fields return '' because
    which side manufactures is not reliably encoded."""
    sides = _co_sides(raw)
    return sides[0] if len(sides) == 1 else ""

def company_ar(raw):
    """Canonical Arabic display for a company string from any source, or the cleaned
    raw string when we have no verified alias, or '' when the source has nothing usable.
    Chains display every side (' / ' joined) without claiming which one manufactures.
    Never invents a value."""
    sides = _co_sides(raw)
    if not sides:
        return ""
    return " / ".join(_co_lookup(s) or s for s in sides)

def company_conflict(co_a, co_b):
    """True only when BOTH sides resolve to canonical aliases and share NONE.
    Unknown on either side, or a match on any chain side = no conflict (fail-closed)."""
    sa = {_co_lookup(x) for x in _co_sides(co_a)} - {None}
    sb = {_co_lookup(x) for x in _co_sides(co_b)} - {None}
    return bool(sa and sb and sa.isdisjoint(sb))


def offer_cycle_notes(history):
    """canon item -> short honest note about its recorded price behavior in his own
    offers history: consecutive-offer changes per item (any supplier), counted as
    rises/falls. A description of what already happened, never a forecast. Never raises."""
    out = {}
    try:
        if history is None or history.empty:
            return out
        need = {"الصنف", "الصافي", "التاريخ"}
        if not need.issubset(set(history.columns)):
            return out
        h = history.copy()
        h["_d"] = pd.to_datetime(h["التاريخ"], errors="coerce")
        h["_v"] = _pn(h["الصافي"], errors="coerce")
        for name, g in h.groupby("الصنف"):
            g = g.sort_values("_d", na_position="first", kind="stable")["_v"].dropna()
            if len(g) < 2:
                continue
            dv = g.pct_change().dropna() * 100
            dv = dv[dv != 0]
            if dv.empty:
                continue
            up, dn = int((dv > 0).sum()), int((dv < 0).sum())
            k = _canon_fast(name)
            if not k:
                continue
            if up and dn:
                out[k] = "🔁 سعره بيتحرك (صعود ونزول في سجلك)"
            elif up >= 2:
                out[k] = f"⬆ زاد {up} مرات في سجلك"
            elif up == 1:
                out[k] = "⬆ زاد مرة في سجلك"
            elif dn >= 2:
                out[k] = f"⬇ نزل {dn} مرات في سجلك"
            else:
                out[k] = "⬇ نزل مرة في سجلك"
    except Exception:
        pass
    return out


def expiry_days_map(batches):
    """canon item -> min days to expiry from a تشغيلات/باتشات sheet. Never raises."""
    out = {}
    try:
        if batches is None or batches.empty or "الصنف" not in batches.columns:
            return out
        if "تاريخ انتهاء الصلاحية" not in batches.columns:
            return out
        d = pd.to_datetime(batches["تاريخ انتهاء الصلاحية"], errors="coerce")
        days = (d - pd.Timestamp.now()).dt.days
        for name, dy in zip(batches["الصنف"], days):
            if pd.isna(dy):
                continue
            k = _canon_fast(name)
            if k:
                out[k] = min(out.get(k, 10 ** 9), int(dy))
    except Exception:
        pass
    return out


def smart_priority(so, days_left=None, trend=None, exp_days=None):
    """Add 🎯 أولوية (0-100) + 💡 ليه الأولوية to a suggested-order df, sorted by the
    score. Combines only signals already computed from his own data: days of stock
    left, recorded price direction, nearest expiry, quota cap. Reasons stay
    descriptive (what the numbers say), never stockpiling advice. Never raises."""
    if so is None or so.empty:
        return so
    d = so.copy()
    days_left, trend, exp_days = days_left or {}, trend or {}, exp_days or {}
    scores, whys = [], []
    for _, r in d.iterrows():
        k = _canon_fast(r.get("الصنف", ""))
        s, why = 30, []
        left = days_left.get(k)
        try:
            if left is not None and left == left:
                if left <= 7:
                    s += 35; why.append(f"المخزون يكفي {int(left)} يوم بس")
                elif left <= 14:
                    s += 25; why.append(f"المخزون يكفي حوالي {int(left)} يوم")
                elif left <= 30:
                    s += 10
        except Exception:
            pass
        t = trend.get(k, "")
        if t == "⬆ زاد":
            s += 20; why.append("سعره زاد في آخر عروضك")
        elif t == "⬇ نزل":
            s -= 5; why.append("سعره نزل في آخر عروضك")
        ed = exp_days.get(k)
        try:
            if ed is not None and ed == ed and ed <= 90:
                s -= 20; why.append(f"صلاحيته قريبة ({int(ed)} يوم)")
        except Exception:
            pass
        try:
            q = _pn(r.get("رصيد الكوته"), errors="coerce")
            sq = _pn(r.get("الكمية المقترحة"), errors="coerce")
            if pd.notna(q) and q > 0 and pd.notna(sq) and sq >= q:
                s += 10; why.append("الكوته محدودة - الطلب مقفول على رصيدها")
        except Exception:
            pass
        scores.append(max(0, min(100, int(s))))
        whys.append("، ".join(why) if why else "تحت حده الأدنى")
    d["🎯 أولوية"] = scores
    d["💡 ليه الأولوية"] = whys
    return d.sort_values("🎯 أولوية", ascending=False).reset_index(drop=True)


# ---------- v47: رادار الأسعار + طبقة توقّع أعمق ----------

# مؤشرات عامة مؤرخة: أحداث كلية موثّقة بتاريخها ومصدرها. كل واحد وصف لحدث حصل،
# مش إعلان زيادة ومش توقّع لأي منتج بعينه. ممنوع إضافة رقم مش متأكدين منه.
MACRO_INDICATORS = [
    {
        "date": "2026-09-23",
        "title": "قرار هيئة الدواء 480 لسنة 2026: إطار تسعير جديد",
        "body": "القرار بيدير آلية يقدر صاحب المستحضر يطلب بيها زيادة سعر لو تكلفة الإنتاج أو سعر الصرف اتحركت 10% أو أكتر واستمرت 45 يوم. ده إطار تنظيمي لطلبات الزيادة، مش إعلان زيادة على أي منتج، ومش توقّع إن منتج معين هيغلى.",
        "sources": ["adsero.me: https://adsero.me/eda-decree-no-480-of-2026-a-new-pricing-framework-for-human-pharmaceuticals-in-egypt/",
                    "eastlaws.com: https://www.eastlaws.com/legislation-full-text/en/egypt/23-09-2026/no-480?id=5672457&type=1"],
    },
]

APPROVED_COLS = ["الصنف", "العبوة", "السعر القديم", "السعر الجديد", "تاريخ السريان", "المصدر"]

def fix_approved(df):
    """Normalize a تغييرات معتمدة sheet (approved price changes he records himself,
    each with its source and effective date). Never raises."""
    if df is None or df.empty:
        return pd.DataFrame(columns=APPROVED_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    _ren = {"اسم الصنف": "الصنف", "الصنف / المستحضر": "الصنف", "سعر قديم": "السعر القديم",
            "سعر جديد": "السعر الجديد", "التاريخ": "تاريخ السريان", "تاريخ التفعيل": "تاريخ السريان",
            "مصدر": "المصدر", "مصدر التغيير": "المصدر"}
    d = d.rename(columns={k: v for k, v in _ren.items() if k in d.columns and v not in d.columns})
    for c in APPROVED_COLS:
        if c not in d.columns: d[c] = ""
    d = d[APPROVED_COLS]
    for c in ("الصنف", "العبوة", "تاريخ السريان", "المصدر"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    for c in ("السعر القديم", "السعر الجديد"):
        d[c] = _pn(d[c], errors="coerce")
    return d[d["الصنف"] != ""].reset_index(drop=True)


def anticipation_notes(stock=None, history=None, batches=None, lead_days=7):
    """Deeper تفكر قبلك signals, all computed from his own numbers and phrased as
    honest descriptions (what the numbers say), never buy/stockpile prompts:
    stockout-before-delivery, consecutive recorded rises, quota near-out,
    near-expiry overstock. Returns list of (icon, text). Never raises."""
    out = []
    try:
        if stock is not None and not stock.empty and "الصنف" in stock.columns:
            q = _pn(stock["الكمية"], errors="coerce") if "الكمية" in stock.columns else None
            m = _pn(stock["مبيعات الشهر"], errors="coerce") if "مبيعات الشهر" in stock.columns else None
            qt = _pn(stock["رصيد الكوته"], errors="coerce") if "رصيد الكوته" in stock.columns else None
            for i, nm in enumerate(stock["الصنف"]):
                try:
                    if q is not None and m is not None:
                        qq, mm = q.iloc[i], m.iloc[i]
                        if pd.notna(qq) and pd.notna(mm) and mm > 0:
                            left = qq / mm * 30
                            if left < lead_days:
                                out.append(("🔴", f"«{nm}» مخزونه يكفي حوالي {int(left)} يوم ومدة التوريد {int(lead_days)} يوم — ممكن ينفد قبل ما الطلب يوصل"))
                    if qt is not None and m is not None:
                        qr, mm = qt.iloc[i], m.iloc[i]
                        if pd.notna(qr) and pd.notna(mm) and mm > 0 and qr > 0 and qr <= mm:
                            out.append(("🎯", f"«{nm}» رصيد كوتته ({int(qr)}) قريب من مبيعات شهر أو أقل"))
                except Exception:
                    pass
    except Exception:
        pass
    try:
        cyc = offer_cycle_notes(history)
        rises = [(k, v) for k, v in cyc.items() if v.startswith("⬆ زاد")]
        for k, v in rises[:4]:
            out.append(("📈", f"«{k}»: {v} — وصف للي حصل في سجلك، مش توقّع"))
    except Exception:
        pass
    try:
        if batches is not None and not batches.empty and stock is not None and not stock.empty and "مبيعات الشهر" in stock.columns:
            ed = expiry_days_map(batches)
            bq = {}
            for _, r in batches.iterrows():
                k = _canon_fast(r.get("الصنف", ""))
                qty = _pn(r.get("الكمية"), errors="coerce")
                if k and pd.notna(qty): bq[k] = bq.get(k, 0) + qty
            ms = {}
            for _, r in stock.iterrows():
                k = _canon_fast(r.get("الصنف", ""))
                mm = _pn(r.get("مبيعات الشهر"), errors="coerce")
                if k and pd.notna(mm): ms[k] = mm
            for k, dy in ed.items():
                if dy <= 90 and bq.get(k, 0) > 0 and ms.get(k, 0) > 0 and bq[k] > ms[k]:
                    out.append(("⚠", f"«{k}» عندك {int(bq[k])} قطعة صلاحيتها خلال {int(dy)} يوم وأكتر من مبيعات الشهر ({int(ms[k])})"))
    except Exception:
        pass
    seen, res = set(), []
    for ic, tx in out:
        if tx not in seen:
            seen.add(tx); res.append((ic, tx))
    return res[:8]


# ---------------- My orders tracker (طلباتي) ----------------
ORDER_COLS = ["رقم الطلب", "التاريخ", "عدد الأصناف", "القيمة المقترحة", "الحالة", "الأصناف"]
ORDER_STATUSES = ["قيد الانتظار", "اتبعت", "استلمت", "اتلغى"]

def fix_orders(df):
    """Normalize a طلباتي sheet. Never raises; returns ORDER_COLS columns."""
    if df is None or df.empty:
        return pd.DataFrame(columns=ORDER_COLS)
    out = df.copy()
    for c in ORDER_COLS:
        if c not in out.columns:
            out[c] = ""
    for c in ("رقم الطلب", "التاريخ", "الحالة", "الأصناف"):
        out[c] = out[c].fillna("").astype(str)
    out["عدد الأصناف"] = _pn(out["عدد الأصناف"], errors="coerce")
    out["القيمة المقترحة"] = _pn(out["القيمة المقترحة"], errors="coerce")
    out.loc[~out["الحالة"].isin(ORDER_STATUSES), "الحالة"] = "قيد الانتظار"
    return out[ORDER_COLS]

def add_order(orders, items_lines, total=None, date_str=None):
    """Append one order draft record. items_lines: list of 'صنف × كمية' strings."""
    import datetime as _dt
    df = fix_orders(orders)
    try:
        nums = [int(str(x).replace("طلب-", "").strip()) for x in df["رقم الطلب"] if str(x).strip()]
        nxt = max(nums) + 1 if nums else 1
    except Exception:
        nxt = len(df) + 1
    row = {"رقم الطلب": f"طلب-{nxt}", "التاريخ": date_str or _dt.date.today().isoformat(),
           "عدد الأصناف": len(items_lines), "القيمة المقترحة": total,
           "الحالة": "قيد الانتظار", "الأصناف": "، ".join(items_lines)}
    return pd.concat([df, pd.DataFrame([row])], ignore_index=True)

def set_order_status(orders, order_no, status):
    """Set one order's status (validated against ORDER_STATUSES)."""
    df = fix_orders(orders)
    if status in ORDER_STATUSES:
        df.loc[df["رقم الطلب"] == str(order_no), "الحالة"] = status
    return df

def orders_pending_receipt(orders, days=3, today=None):
    """Orders marked اتبعت more than `days` ago and not yet استلمت/اتلغى."""
    import datetime as _dt
    df = fix_orders(orders)
    if df.empty:
        return df
    t = today or _dt.date.today()
    d = pd.to_datetime(df["التاريخ"], errors="coerce").dt.date
    age = d.map(lambda x: (t - x).days if pd.notna(x) else None)
    return df[(df["الحالة"] == "اتبعت") & (age.map(lambda a: a is not None and a >= days))]


def orders_to_xlsx(orders):
    """Serialize the orders tracker to xlsx bytes for download. Never raises."""
    df = fix_orders(orders)
    b = io.BytesIO()
    with pd.ExcelWriter(b, engine=_xlsx_engine()) as w:
        df.to_excel(w, sheet_name=MYDATA_SHEETS["orders"], index=False)
    return b.getvalue()

def _norm_barcode(x):
    """Normalize a barcode for matching: strip, drop inner spaces, drop a trailing
    .0 from float-read cells, keep leading zeros. Never raises."""
    s = re.sub(r"\s+", "", str(x or "").strip())
    if re.fullmatch(r"\d+\.0", s):
        s = s[:-2]
    return s

def barcode_find(stock, code):
    """Row indices in the بياناتي stock sheet whose باركود matches code exactly.
    Empty df on no match/empty input. Never raises."""
    if stock is None or stock.empty:
        return pd.DataFrame()
    c = _norm_barcode(code)
    if not c:
        return pd.DataFrame()
    d = fix_stock_sheet(stock)
    mask = d["باركود"].map(_norm_barcode) == c
    return d[mask]

def barcode_add(stock, code, qty):
    """Add qty to الكمية of the stock row matching code. Returns (new_stock, n_matches).
    n_matches != 1 -> nothing changed (fail-closed; the UI lists matches instead).
    Quantity only: cost and batch data stay for the stock screen. Never raises."""
    if stock is None or stock.empty:
        return stock, 0
    try:
        q = float(qty)
        if q <= 0:
            return stock, 0
    except Exception:
        return stock, 0
    c = _norm_barcode(code)
    if not c:
        return stock, 0
    d = fix_stock_sheet(stock)
    mask = d["باركود"].map(_norm_barcode) == c
    n = int(mask.sum())
    if n != 1:
        return stock, n
    d.loc[mask, "الكمية"] = _pn(d.loc[mask, "الكمية"], errors="coerce").fillna(0) + q
    return d, 1

def barcode_dict_info(public, code):
    """First row of the أسعار الجمهور dictionary matching code (display only - his
    own uploaded data). None when absent. Never raises."""
    try:
        if public is None or public.empty or "الباركود" not in public.columns:
            return None
        c = _norm_barcode(code)
        if not c:
            return None
        d = public.copy()
        d["الباركود"] = d["الباركود"].map(_norm_barcode)
        hit = d[d["الباركود"] == c]
        if hit.empty:
            return None
        r = hit.iloc[0]
        return {"الصنف": str(r.get("الصنف", "")), "الشركة": str(r.get("الشركة", "")),
                "سعر الجمهور": r.get("سعر الجمهور")}
    except Exception:
        return None


def _safe_sheet_name(name, used):
    """Excel-safe unique sheet name: max 31 chars, no []:*?/\\ . Never raises."""
    n = re.sub(r"[\[\]:*?/\\\\]", " ", str(name or "بدون شركة")).strip() or "بدون شركة"
    n = n[:31]
    base, i = n, 2
    while n in used:
        suffix = f" ({i})"
        n = base[:31 - len(suffix)] + suffix
        i += 1
    used.add(n)
    return n

ORDER_EXPORT_COLS = ["الصنف", "الكمية المقترحة", "تكلفة الوحدة", "قيمة مقترحة"]

def suggested_order_xlsx(so):
    """Suggested order as one xlsx: ملخص sheet (per-supplier totals + grand total)
    then one sheet per supplier. Draft for manual review/sending only - the app never
    sends anything. Returns b"" when there is nothing to export. Never raises."""
    try:
        if so is None or so.empty or "الصنف" not in so.columns:
            return b""
        d = so.copy()
        if "الشركة" not in d.columns:
            d["الشركة"] = ""
        d["الشركة"] = d["الشركة"].fillna("").astype(str).str.strip()
        for c in ("الكمية المقترحة", "تكلفة الوحدة", "قيمة مقترحة"):
            if c not in d.columns:
                d[c] = pd.NA
        b = io.BytesIO()
        used = set()
        with pd.ExcelWriter(b, engine=_xlsx_engine()) as w:
            summ = d.groupby(d["الشركة"].replace("", "بدون شركة"), dropna=False).agg(
                **{"عدد الأصناف": ("الصنف", "count"),
                   "قيمة مقترحة": ("قيمة مقترحة", "sum")}).reset_index().rename(
                columns={"الشركة": "المورد"})
            summ["قيمة مقترحة"] = _pn(summ["قيمة مقترحة"], errors="coerce").round(2)
            total_row = pd.DataFrame([{"المورد": "الإجمالي", "عدد الأصناف": int(summ["عدد الأصناف"].sum()),
                                       "قيمة مقترحة": round(float(summ["قيمة مقترحة"].sum()), 2)}])
            summ = pd.concat([summ, total_row], ignore_index=True)
            summ.to_excel(w, sheet_name=_safe_sheet_name("ملخص", used), index=False)
            for comp, g in d.groupby(d["الشركة"].replace("", "بدون شركة"), dropna=False):
                out = g[ORDER_EXPORT_COLS].copy()
                tot = pd.DataFrame([{"الصنف": "الإجمالي", "قيمة مقترحة": _pn(out["قيمة مقترحة"], errors="coerce").sum(min_count=1)}])
                out = pd.concat([out, tot], ignore_index=True)
                out.to_excel(w, sheet_name=_safe_sheet_name(comp, used), index=False)
        return b.getvalue()
    except Exception:
        return b""


def order_text(order_row):
    """Copyable plain-text draft of one order's items (header + one line per item)."""
    items = [x.strip() for x in str(order_row.get("الأصناف", "")).split("،") if x.strip()]
    head = f"طلب {order_row.get('رقم الطلب', '')} - {order_row.get('التاريخ', '')}"
    return head + "\n" + "\n".join(items)


# ---------------- Supplier analytics (تحليلات الموردين) ----------------
SUP_STATS_COLS = ["المورد", "عدد العروض", "الأصناف المغطاة", "متوسط الخصم %", "أعلى خصم %", "أقل خصم %", "آخر عرض"]

def supplier_stats(history):
    """Descriptive per-supplier stats from the offer history sheet. Never raises;
    returns SUP_STATS_COLS columns, empty when no usable history."""
    if history is None or history.empty or "المورد" not in history.columns:
        return pd.DataFrame(columns=SUP_STATS_COLS)
    try:
        h = history.copy()
        h["المورد"] = h["المورد"].fillna("").astype(str).str.strip()
        h = h[h["المورد"] != ""]
        if h.empty:
            return pd.DataFrame(columns=SUP_STATS_COLS)
        disc = _pn(h.get("الخصم %"), errors="coerce")
        dt = _pdt(h.get("التاريخ"))
        n_items = h.groupby("المورد")["الصنف"].nunique() if "الصنف" in h.columns else h.groupby("المورد").size()
        out = pd.DataFrame({
            "المورد": n_items.index,
            "عدد العروض": h.groupby("المورد").size().values,
            "الأصناف المغطاة": n_items.values,
            "متوسط الخصم %": disc.groupby(h["المورد"]).mean().round(1).values,
            "أعلى خصم %": disc.groupby(h["المورد"]).max().values,
            "أقل خصم %": disc.groupby(h["المورد"]).min().values,
            "آخر عرض": dt.groupby(h["المورد"]).max().dt.date.astype(str).values,
        })
        return out[SUP_STATS_COLS].sort_values("عدد العروض", ascending=False).reset_index(drop=True)
    except Exception:
        return pd.DataFrame(columns=SUP_STATS_COLS)


# ---------------- Official announcements log (إعلانات رسمية) ----------------
ANN_COLS = ["الصنف", "نوع الإعلان", "التاريخ", "رقم القرار/الرابط", "ملاحظة"]
ANN_TYPES = ["سحب تشغيلة", "سحب مستحضر", "إيقاف تداول", "تحذير"]

def fix_announcements(df):
    """Normalize an إعلانات رسمية sheet. Never raises; returns ANN_COLS columns."""
    if df is None or df.empty:
        return pd.DataFrame(columns=ANN_COLS)
    out = df.copy()
    for c in ANN_COLS:
        if c not in out.columns:
            out[c] = ""
    for c in ANN_COLS:
        out[c] = out[c].fillna("").astype(str)
    out.loc[~out["نوع الإعلان"].isin(ANN_TYPES), "نوع الإعلان"] = "تحذير"
    out = out[out["الصنف"].str.strip() != ""]
    return out[ANN_COLS].reset_index(drop=True)

def match_announcements_to_stock(announcements, stock):
    """Stock items whose name contains an announced item's canonical name (or vice versa).
    Returns ANN_COLS + 'صنف المخزون المطابق'. Never raises; fail-closed empty."""
    cols = ANN_COLS + ["صنف المخزون المطابق"]
    ann = fix_announcements(announcements)
    if ann.empty or stock is None or stock.empty or "الصنف" not in stock.columns:
        return pd.DataFrame(columns=cols)
    try:
        stock_names = [str(x) for x in stock["الصنف"].dropna().tolist()]
        rows = []
        for _, r in ann.iterrows():
            ca = _canon_fast(r["الصنف"])
            if not ca:
                continue
            for sn in stock_names:
                cs = _canon_fast(sn)
                if cs and (ca in cs or cs in ca):
                    row = dict(r)
                    row["صنف المخزون المطابق"] = sn
                    rows.append(row)
        return pd.DataFrame(rows, columns=cols) if rows else pd.DataFrame(columns=cols)
    except Exception:
        return pd.DataFrame(columns=cols)


# ---------------- Controlled-substance register (سجل مواد مخدرة) ----------------
CS_COLS = ["الصنف", "التشغيلة", "التاريخ", "واردة", "منصرفة", "ملاحظة"]

def fix_controlled(df):
    """Normalize a سجل مواد مخدرة sheet. Never raises; returns CS_COLS columns."""
    if df is None or df.empty:
        return pd.DataFrame(columns=CS_COLS)
    d = df.copy()
    d.columns = [str(x).strip() for x in d.columns]
    for col in CS_COLS:
        if col not in d.columns:
            d[col] = ""
    d = d[CS_COLS]
    for col in ("الصنف", "التشغيلة", "التاريخ", "ملاحظة"):
        d[col] = d[col].fillna("").astype(str).str.strip()
    for col in ("واردة", "منصرفة"):
        d[col] = _pn(d[col], errors="coerce").fillna(0)
    d = d[(d["الصنف"] != "") & ((d["واردة"] != 0) | (d["منصرفة"] != 0) | (d["ملاحظة"] != ""))]
    return d.reset_index(drop=True)

def controlled_balances(df):
    """Running balance per (الصنف, التشغيلة): واردة minus منصرفة cumulated in date
    order (ties keep entry order). Returns CS_COLS + رصيد, in original entry order.
    Never raises."""
    cols = CS_COLS + ["رصيد"]
    d = fix_controlled(df)
    if d.empty:
        return pd.DataFrame(columns=cols)
    d = d.copy()
    d["_ord"] = range(len(d))
    d["_dt"] = pd.to_datetime(d["التاريخ"], errors="coerce")
    d = d.sort_values(["الصنف", "التشغيلة", "_dt", "_ord"], na_position="last")
    d["رصيد"] = (d["واردة"] - d["منصرفة"]).groupby([d["الصنف"], d["التشغيلة"]]).cumsum()
    d = d.sort_values("_ord").drop(columns=["_ord", "_dt"])
    return d[cols].reset_index(drop=True)

def controlled_vs_stock(register, stock):
    """Register balance per صنف vs the المخزون sheet quantity. Returns
    [الصنف, رصيد السجل, رصيد المخزون, الفرق] for every registered item;
    الفرق = رصيد السجل - رصيد المخزون (0 = متطابق; NaN مخزون = الصنف مش في المخزون).
    Comparison only, never adjusted automatically. Never raises."""
    cols = ["الصنف", "رصيد السجل", "رصيد المخزون", "الفرق"]
    d = fix_controlled(register)
    if d.empty:
        return pd.DataFrame(columns=cols)
    try:
        bal = (d["واردة"] - d["منصرفة"]).groupby(d["الصنف"]).sum().reset_index()
        bal.columns = ["الصنف", "رصيد السجل"]
        st = fix_stock_sheet(stock)
        if st.empty:
            bal["رصيد المخزون"] = float("nan")
        else:
            sq = st.groupby("الصنف")["الكمية"].sum()
            bal["رصيد المخزون"] = bal["الصنف"].map(sq)
        bal["الفرق"] = bal["رصيد السجل"] - bal["رصيد المخزون"]
        return bal[cols].reset_index(drop=True)
    except Exception:
        return pd.DataFrame(columns=cols)


def weekly_summary(stock=None, history=None, batches=None, orders=None,
                   controlled=None, recv=None, reasons=None, today=None):
    """📅️ مولّد الملخص الأسبوعي: نص عربي جاهز للنسخ، كل أرقامه من ملف بياناتي
    نفسه (وصف للي موجود، مش توقع ولا توصية شراء). كل قسم لوحده fail-closed:
    لو حصل خطأ في قسم بيتخطى بهدوء. مبيرفعش ولا يبعت حاجة."""
    today = today or dt.date.today()
    week_ago = today - dt.timedelta(days=7)
    L = []
    L.append("📅️ *ملخص الأسبوع — من ملف بياناتي*")
    L.append(f"الفترة: {week_ago} → {today}")
    L.append("كل الأرقام دي من ملفك إنت: وصف للي موجود، مش توقع ولا توصية شراء.")
    L.append("")

    # 1) أصناف قربت تخلص (نفس حساب التنبيه في التطبيق)
    try:
        if stock is not None and not stock.empty:
            d = fix_stock_sheet(stock)
            if not d.empty and "مبيعات الشهر" in d.columns:
                q = _pn(d["الكمية"], errors="coerce")
                m = _pn(d["مبيعات الشهر"], errors="coerce")
                names = stock_display_names(d)
                rows = []
                for nm, qq, mm in zip(names, q, m):
                    if pd.notna(mm) and mm > 0:
                        left = round((qq or 0) / mm * 30, 1) if pd.notna(qq) else 0
                        if left <= 14:
                            rows.append((nm, left))
                rows.sort(key=lambda x: x[1])
                if rows:
                    L.append(f"📉 *أصناف قربت تخلص ({len(rows)}):*")
                    for nm, left in rows[:5]:
                        L.append(f"• {nm}: يكفي حوالي {int(left)} يوم")
                    if len(rows) > 5:
                        L.append(f"• … و {len(rows)-5} صنف تاني")
                    L.append("")
                top = sorted(((nm, mm) for nm, mm in zip(names, m) if pd.notna(mm) and mm > 0),
                             key=lambda x: -x[1])[:3]
                if top:
                    L.append("📈 *أكتر أصناف بتتحرك (مبيعات الشهر):*")
                    for nm, mm in top:
                        L.append(f"• {nm}: {int(mm)}")
                    L.append("")
    except Exception:
        pass

    # 2) الجديد في سجل الأسعار الأسبوع ده
    try:
        if history is not None and not history.empty and all(c in history.columns for c in ["التاريخ", "المورد"]):
            h = history.copy()
            h["_d"] = _pdt(h["التاريخ"]).dt.date
            w = h[h["_d"].notna() & (h["_d"] >= week_ago) & (h["_d"] <= today)]
            if not w.empty:
                L.append(f"🆕 *سجل الأسعار الأسبوع ده: {len(w)} حركة*")
                for sup, cnt in w.groupby("المورد").size().sort_values(ascending=False).head(5).items():
                    L.append(f"• {sup}: {cnt}")
                L.append("")
    except Exception:
        pass

    # 3) صلاحيات قريبة (90 يوم) من شيت التشغيلات
    try:
        if batches is not None and not batches.empty and "تاريخ انتهاء الصلاحية" in batches.columns:
            b = fix_batch_sheet(batches)
            e = pd.to_datetime(b["تاريخ انتهاء الصلاحية"], errors="coerce").dt.date
            soon = b[e.notna() & (e <= today + dt.timedelta(days=90))]
            if not soon.empty:
                L.append(f"📅 *تشغيلات صلاحيتها خلال 90 يوم: {len(soon)}*")
                es = pd.to_datetime(soon["تاريخ انتهاء الصلاحية"], errors="coerce")
                near = soon.assign(_e=es).sort_values("_e").head(3)
                for _, r in near.iterrows():
                    L.append(f"• {r['الصنف']}: {r['تاريخ انتهاء الصلاحية']}")
                L.append("")
    except Exception:
        pass

    # 4) طلبات اتبعت ولسه ما اتستلمتش
    try:
        if orders is not None and not orders.empty:
            p = orders_pending_receipt(orders, days=3, today=today)
            if not p.empty:
                L.append(f"📦 *طلبات اتبعت من 3 أيام فأكتر ولسه ما اتستلمتش: {len(p)}*")
                for _, r in p.head(3).iterrows():
                    no = r.get("رقم الطلب", "")
                    L.append(f"• طلب {no} ({r.get('التاريخ','')})")
                L.append("")
    except Exception:
        pass

    # 5) فروق سجل المواد المخدرة مقابل المخزون (مقارنة فقط)
    try:
        if controlled is not None and not controlled.empty and stock is not None and not stock.empty:
            mm = controlled_vs_stock(controlled, stock)
            if not mm.empty:
                diff = mm[_pn(mm["الفرق"], errors="coerce").fillna(0) != 0]
                miss = mm[mm["رصيد المخزون"].isna()]
                if not diff.empty or not miss.empty:
                    L.append("💊 *سجل المواد المخدرة — محتاج مراجعة يدوية:*")
                    if not diff.empty:
                        L.append(f"• {len(diff)} صنف في فرق بين السجل والمخزون")
                    if not miss.empty:
                        L.append(f"• {len(miss)} صنف مسجل ومش موجود في المخزون")
                    L.append("(مقارنة فقط — التطبيق مبيعدّلش السجل تلقائي)")
                    L.append("")
    except Exception:
        pass

    # 6) الأسبوع ده مقابل اللي فات (وصف عددي فقط)
    try:
        prev_ago = week_ago - dt.timedelta(days=7)
        cmp_lines = []
        if history is not None and not history.empty and "التاريخ" in history.columns:
            h = history.copy()
            h["_d"] = _pdt(h["التاريخ"]).dt.date
            w1 = int((h["_d"].notna() & (h["_d"] >= week_ago) & (h["_d"] <= today)).sum())
            w0 = int((h["_d"].notna() & (h["_d"] >= prev_ago) & (h["_d"] < week_ago)).sum())
            if w1 or w0:
                cmp_lines.append(f"• سجل الأسعار: {w1} حركة الأسبوع ده مقابل {w0} الأسبوع اللي فات")
        if recv is not None and not recv.empty and "التاريخ" in recv.columns:
            r = recv.copy()
            r["_d"] = _pdt(r["التاريخ"]).dt.date
            r1 = int((r["_d"].notna() & (r["_d"] >= week_ago) & (r["_d"] <= today)).sum())
            r0 = int((r["_d"].notna() & (r["_d"] >= prev_ago) & (r["_d"] < week_ago)).sum())
            if r1 or r0:
                cmp_lines.append(f"• الاستلام: {r1} حركة الأسبوع ده مقابل {r0} اللي فات")
        if reasons is not None and not reasons.empty and "التاريخ" in reasons.columns:
            z = reasons.copy()
            z["_d"] = _pdt(z["التاريخ"]).dt.date
            z1 = int((z["_d"].notna() & (z["_d"] >= week_ago) & (z["_d"] <= today)).sum())
            if z1:
                cmp_lines.append(f"• أسباب قرار اتسجلت الأسبوع ده: {z1}")
        if cmp_lines:
            L.append("📊 *الأسبوع ده مقابل اللي فات:*")
            L.extend(cmp_lines)
            L.append("")
    except Exception:
        pass

    if len(L) <= 4:
        _miss = []
        try:
            _s = stock if stock is not None else pd.DataFrame()
            def _has(df, col):
                return df is not None and len(df) > 0 and col in df.columns and (_pn(df[col], errors="coerce").fillna(0) > 0).any()
            if _s is None or len(_s) == 0:
                _miss.append("شيت المخزون")
            else:
                if not _has(_s, "مبيعات الشهر"): _miss.append("مبيعات الشهر")
                if not _has(_s, "الحد الأدنى"): _miss.append("الحد الأدنى")
            if history is None or len(history) == 0: _miss.append("سجل الأسعار")
            if batches is None or len(batches) == 0: _miss.append("التشغيلات والصلاحيات")
        except Exception:
            pass
        if _miss:
            L.append("مفيش تنبيهات، بس ده مش معناه إن كله تمام: الملخص ملقاش بيانات كفاية.")
            L.append("الناقص في ملفك: " + "، ".join(_miss) + ".")
        else:
            L.append("مفيش تنبيهات الأسبوع ده من بياناتك ✅")
        L.append("")
    L.append("— اتولّد من ملف بياناتي.xlsx على جهازك، من غير ما حاجة تتبعت لحد.")
    return "\n".join(L)


def _offer_nets(rows):
    """Per raw offer row: effective net unit (price after discount, bonus applied
    when parseable) keyed by (canon, strength). Lowest net kept per key."""
    out = {}
    for o in rows:
        p = num(o.get("price"))
        if p is None or p <= 0:
            continue
        item = str(o.get("item", "")).strip()
        if not item:
            continue
        net = round(p * (1 - (num(o.get("discount")) or 0) / 100), 2)
        bn = parse_bonus(o.get("bonus"))
        if bn != (0, 0, 0):
            net = round(net * _bonus_factor(bn), 2)
        key = (canon(item), strength(item), str(dose_form(item)), str(pack_size(item)))
        if key not in out or net < out[key][1]:
            out[key] = (item, net)
    return out


def offer_vs_offer(rows_a, rows_b, name_a="العرض الأول", name_b="العرض الثاني"):
    """⚖️ مقارنة عرض بعرض: صافي سعر الوحدة (بعد الخصم والبونص) للأصناف المشتركة
    بين عرضين، وتغطية كل عرض (الأصناف اللي في واحد بس). مطابقة الأصناف بنفس
    منطق المقارنة (canon + strength، وبعدين canon لوحده لو متفرد). وصف للأرقام،
    مش توصية شراء. Never raises."""
    res = {"جدول": pd.DataFrame(), "أصناف مشتركة": 0, "بس_في_الأول": [], "بس_في_التاني": [],
           "أرخص_الأول": 0, "أرخص_التاني": 0, "متساوي": 0, "متوسط_فرق_%": None}
    try:
        A, B = _offer_nets(rows_a or []), _offer_nets(rows_b or [])
        if not A or not B:
            return res
        # second pass: canon-only match when the canon is unique on both sides
        def _canon_map(d):
            m = {}
            for k4 in d:
                m.setdefault(k4[0], []).append(k4)
            return m
        ca, cb = _canon_map(A), _canon_map(B)
        pairs, used_a, used_b = {}, set(), set()
        for k in A:
            if k in B:
                pairs[k] = k; used_a.add(k); used_b.add(k)
        for k in A:
            if k in used_a:
                continue
            cands = cb.get(k[0], [])
            cands = [k2 for k2 in cands if k2 not in used_b and forms_ok(A[k][0], B[k2][0])
                     and not (pack_size(A[k][0]) and pack_size(B[k2][0]) and pack_size(A[k][0]) != pack_size(B[k2][0]))]
            if len(cands) == 1:
                pairs[k] = cands[0]; used_a.add(k); used_b.add(cands[0])
        rows = []
        for ka, kb in sorted(pairs.items(), key=lambda kv: A[kv[0]][0]):
            ia, na = A[ka]; ib, nb = B[kb]
            diff = round(na - nb, 2)
            if abs(diff) < 0.005:
                winner = "نفس السعر"
            elif diff < 0:
                winner = name_a
            else:
                winner = name_b
            pct = round(abs(nb / na - 1) * 100, 1) if na else None
            rows.append({"الصنف": ia, f"صافي {name_a}": na, f"صافي {name_b}": nb,
                         "الفرق بالجنيه": abs(diff), "فرق %": pct, "الأرخص": winner})
        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.sort_values(["الأرخص", "الفرق بالجنيه"], ascending=[True, False]).reset_index(drop=True)
            res["جدول"] = df
            res["أصناف مشتركة"] = len(df)
            res["أرخص_الأول"] = int((df["الأرخص"] == name_a).sum())
            res["أرخص_التاني"] = int((df["الأرخص"] == name_b).sum())
            res["متساوي"] = int((df["الأرخص"] == "نفس السعر").sum())
            _nz = df[df["فرق %"].notna() & (df["الأرخص"] != "نفس السعر")]
            if len(_nz):
                res["متوسط_فرق_%"] = round(float(_nz["فرق %"].mean()), 1)
        res["بس_في_الأول"] = sorted(A[k][0] for k in A if k not in used_a)
        res["بس_في_التاني"] = sorted(B[k][0] for k in B if k not in used_b)
        return res
    except Exception:
        return res


# ---------- اسأل التطبيق بالعربي (v61) ----------
ASK_EXAMPLES = [
    "أرخص مورد عندي لـ«اسم الصنف»؟",
    "آخر سعر اشتريت بيه «اسم الصنف»؟",
    "رصيد «اسم الصنف» عندي كام؟",
    "ليه خطّيت «اسم المورد»؟",
    "إيه آخر حاجة استلمتها؟",
    "أساسي «اسم الصنف» كام؟",
]

_ASK_STOP = set(_fold(w) for w in """مورد موردين المورد الموردين سعر اسعار بكام بكم كام عندي عندك في من لي ليه
ايه اخر ارخص احسن رصيد نواقص ناقص خصم اساسي استلام استلمت وصل ده دي بتاع بتاعة عن لو عايز هو هي لل ال انا انت
قولي هاتلي عايز اعرف عرفني ممكن لو سمحت فيه فيها عند جنيه""".split())


def parse_ask(q):
    """Classify a free-text Egyptian-Arabic question into (intent, question). Intents:
    cheapest / last_price / stock / skip_reasons / last_recv / discount; "" when nothing
    matches (fail-closed: the UI then shows the example questions)."""
    t = _fold(norm(q).lower())
    t = re.sub(r"[\u064B-\u0652\u0670]", "", t)  # strip Arabic diacritics (shadda etc.)
    if not t:
        return ("", q)
    if re.search(r"(اخر|احدث).{0,12}(استلام|وصل)|ايه اللي وصل|وصل ايه|استلمت|وصلني ايه", t):
        return ("last_recv", q)
    if re.search(r"خطيت|متخطي|رفضت|مجبتش|مش بجيب|مش بطلب|تخطيت", t):
        return ("skip_reasons", q)
    if re.search(r"قارن|مقارنه|اخر .{0,7}اسعار|اخر .{0,7}سعرين|تطور السعر|السعر (عمال|بيزيد|بيقل)", t):
        return ("price_trend", q)
    if re.search(r"اساسي|نسبه الخصم|خصم .*كام|كام .*خصم", t) and not re.search(r"ارخص|احسن سعر", t):
        return ("discount", q)
    if re.search(r"رصيد|باقي كام|عندي كام|عندك كام|ناقص|نواقص|خلص|مخزون|كميه|كمية", t):
        return ("stock", q)
    if re.search(r"ارخص|احسن سعر|اقل سعر|اقل صافي|احسن صافي", t):
        return ("cheapest", q)
    if re.search(r"سعر|بكام|بكم|صافي|واقف بكام|تكلفه|تكلفة", t):
        return ("last_price", q)
    return ("", q)


def _ask_find_name(q, names):
    """Best known name (item or supplier) inside a free-text question: token overlap on
    folded keys after dropping question stop-words. Needs at least one token hit and a
    balanced score; returns the display name or "" (fail-closed)."""
    qn = [_fold(w) for w in norm(q).lower().replace("«", " ").replace("»", " ").replace("؟", " ").split()]
    qn = [w for w in qn if w and w not in _ASK_STOP and len(w) > 1]
    if not qn:
        return ""
    qs = set(qn)
    best, best_score = "", -1.0
    for n in names or []:
        nk = _key(n)
        if not nk:
            continue
        toks = nk.split()
        hit = 0
        for qt in qs:
            for tt in toks:
                if qt == tt or (len(qt) >= 3 and tt.startswith(qt)) or (len(tt) >= 3 and qt.startswith(tt)):
                    hit += 1
                    break
        if not hit:
            continue
        cover = hit / len(qs)
        name_cover = hit / max(len(toks), 1)
        score = cover + name_cover + hit * 0.01
        if score > best_score:
            best, best_score = str(n), score
    return best if best_score >= 1.0 else ""


def _ask_item_rows(df, item, col="الصنف"):
    """Rows of df whose item canonical-matches the chosen item (containment fallback)."""
    if df is None or len(df) == 0 or not item or col not in df.columns:
        return df.iloc[0:0] if df is not None else pd.DataFrame()
    # v74: لو الاسم مطابق حرفيًا لسطر بالظبط، رجّعه هو بس — مطابقة canon بتشيل التركيز
    # والحروف المميزة، فبتجمع أصناف مختلفة ليها نفس الاسم العام (السؤال كان عن صنف محدد).
    full = _fold(norm(item).lower())
    keys_full = df[col].astype(str).map(lambda s: _fold(norm(s).lower()))
    out = df[keys_full == full]
    if len(out):
        return out
    c = canon(item)
    keys = df[col].astype(str).map(canon)
    out = df[keys == c]
    if len(out) == 0:
        k = full
        out = df[df[col].astype(str).map(lambda s: k in _fold(norm(s).lower()) or _fold(norm(s).lower()) in k)]
    return out


def answer_ask(intent, q, stock=None, history=None, reasons=None, recv=None, item_disc=None):
    """Answer a parsed question strictly from the user's own loaded sheets. Every answer
    names its source sheet; a miss says exactly what was not found instead of guessing."""
    if not intent:
        return ("مش فاهم السؤال ده — جرّب واحد من الأمثلة تحت، أو اكتب اسم الصنف زي ما هو في ملفك.", [])
    if intent == "last_recv":
        if recv is None or len(recv) == 0:
            return ("مفيش سجل استلام في الملف المرفوع — سجّل أول استلام من صفحة 📥 استلام سريع.", [])
        d = recv.copy()
        d["_d"] = _pdt(d["التاريخ"])
        d = d.sort_values("_d", ascending=False).head(3)
        lines = []
        for _, r in d.iterrows():
            qty = r.get("الكمية المستلمة")
            qty_s = f"{int(qty)}" if pd.notna(qty) else "؟"
            sup = str(r.get("المورد") or "").strip()
            lines.append(f"• {r['الصنف']} — {qty_s} قطعة" + (f" من {sup}" if sup else "") + f" ({r.get('التاريخ', '')})")
        return ("آخر استلام مسجل عندك (من شيت سجل الاستلام):", lines)
    if intent == "skip_reasons":
        if reasons is None or len(reasons) == 0:
            return ("مفيش أسباب مسجلة لسه — الأسباب بتتسجل بعد ما تعتمد طلب ويكون في مورد أرخص اتخطّى.", [])
        sup = _ask_find_name(q, sorted(set(reasons["المورد المتخطى"].astype(str)) - {""}))
        stats = supplier_skip_stats(reasons)
        if sup:
            d = stats.get(norm(sup))
            if not d:
                return (f"مفيش أسباب مسجلة لمورد اسمه «{sup}» في شيت أسباب القرارات.", [])
            lines = [f"• {r} ({c} مرة)" for r, c in sorted(d["reasons"].items(), key=lambda kv: -kv[1])]
            return (f"خطّيت «{d['name']}» {d['count']} مرات. الأسباب المسجلة (من شيت أسباب القرارات):", lines)
        top = sorted(stats.values(), key=lambda d: -d["count"])[:3]
        if not top:
            return ("مفيش أسباب مسجلة لسه.", [])
        lines = [f"• {d['name']}: {d['count']} مرات" + (f" — أكتر سبب: {d['top']}" if d.get("top") else "") for d in top]
        return ("أكتر موردين خطّيتهم (من شيت أسباب القرارات) — اسأل باسم مورد معين عشان التفاصيل:", lines)
    if intent == "stock":
        if stock is None or len(stock) == 0:
            return ("مفيش شيت مخزون في الملف المرفوع.", [])
        item = _ask_find_name(q, list(stock["الصنف"].astype(str)))
        if not item:
            return ("مش لاقي اسم الصنف في سؤالك — اكتبه زي ما هو في شيت المخزون (أو جزء واضح منه).", [])
        rows = _ask_item_rows(stock, item)
        if len(rows) == 0:
            return (f"مش لاقي «{item}» في شيت المخزون المرفوع.", [])
        lines = []
        for _, r in rows.head(5).iterrows():
            qty = r.get("الكمية")
            mn = r.get("الحد الأدنى")
            ms = r.get("مبيعات الشهر")
            s = f"• {r['الصنف']}: رصيد " + (f"{int(qty)}" if pd.notna(qty) else "غير مسجل")
            if pd.notna(mn):
                s += f" — الحد الأدنى {int(mn)}"
            if pd.notna(ms):
                s += f" — بيبيع حوالي {int(ms)} في الشهر"
            lines.append(s)
        more = f" (+{len(rows) - 5} سطر تاني بنفس الاسم)" if len(rows) > 5 else ""
        return (f"من شيت المخزون المرفوع{more}:", lines)
    if intent == "discount":
        if item_disc is None or len(item_disc) == 0:
            return ("مفيش شيت أساسي الأصناف في الملف المرفوع — بيتعلّم من عروضك وفواتيرك.", [])
        item = _ask_find_name(q, list(item_disc["الصنف"].astype(str)))
        if not item:
            return ("مش لاقي اسم الصنف في سؤالك — اكتبه زي ما هو في شيت أساسي الأصناف.", [])
        rows = _ask_item_rows(item_disc, item)
        if len(rows) == 0:
            return (f"مفيش أساسي متعلم لـ«{item}» لسه (بيتعلّم من العروض والفواتير).", [])
        r = rows.iloc[0]
        pct = r.get("أساسي % (متعلم)")
        n = r.get("عدد العينات")
        pct_s = f"{pct:.1f}%" if pd.notna(pct) else "غير مسجل"
        return (f"أساسي «{r['الصنف']}» المتعلم: {pct_s}" + (f" (من {int(n)} عينة" + (f"، آخر تحديث {r.get('آخر تحديث', '')}" if r.get("آخر تحديث") else "") + ")" if n else "") + " — من شيت أساسي الأصناف، تقدير متعلم مش رقم رسمي.", [])
    if intent == "price_trend":
        if history is None or len(history) == 0:
            return ("مفيش سجل أسعار في الملف المرفوع — بيتبني من العروض اللي بتعتمدها.", [])
        item = _ask_find_name(q, list(history["الصنف"].astype(str)))
        if not item:
            return ("مش لاقي اسم الصنف في سؤالك — اكتبه زي ما هو في سجل الأسعار (أو جزء واضح منه).", [])
        rows = _ask_item_rows(history, item)
        if len(rows) == 0:
            return (f"مفيش سعر مسجل لـ«{item}» في سجل الأسعار.", [])
        d = rows.copy()
        d["_net"] = _pn(d["الصافي"], errors="coerce")
        d["_dt"] = _pdt(d["التاريخ"])
        d = d.sort_values("_dt", ascending=False).head(3)
        lines = []
        for _, r in d.iterrows():
            net = r.get("_net")
            net_s = f"{net:.2f}" if pd.notna(net) else "؟"
            lines.append(f"• {r.get('التاريخ', '')}: صافي {net_s} من «{r.get('المورد', '')}»")
        more = " (آخر 3 حركات)" if len(rows) > 3 else ""
        return (f"آخر أسعار مسجلة لـ«{item}»{more} — من سجل الأسعار، وصف للمسجل مش توصية:", lines)
    if intent in ("cheapest", "last_price"):
        if history is None or len(history) == 0:
            return ("مفيش سجل أسعار في الملف المرفوع — سجل الأسعار بيتبني من العروض اللي بترفعها وتعتمدها.", [])
        item = _ask_find_name(q, list(history["الصنف"].astype(str)))
        if not item:
            return ("مش لاقي اسم الصنف في سؤالك — اكتبه زي ما هو في سجل الأسعار (أو جزء واضح منه).", [])
        rows = _ask_item_rows(history, item)
        if len(rows) == 0:
            return (f"مفيش سعر مسجل لـ«{item}» في سجل الأسعار.", [])
        d = rows.copy()
        d["_net"] = _pn(d["الصافي"], errors="coerce")
        d["_dt"] = _pdt(d["التاريخ"])
        if intent == "cheapest":
            d2 = d.dropna(subset=["_net"])
            if len(d2) == 0:
                return (f"مسجل {len(d)} سطر لـ«{item}» في سجل الأسعار بس مفيش صافي محسوب فيهم.", [])
            i = d2["_net"].idxmin()
            r = d2.loc[i]
            n_sup = d2["المورد"].astype(str).nunique()
            return (f"أرخص صافي مسجل لـ«{item}»: {r['_net']:.2f} جنيه من «{r['المورد']}» (بتاريخ {r.get('التاريخ', '')}) — من سجل الأسعار عندك، متسجل من {n_sup} مورد. ده وصف للمسجل، مش توصية شراء.", [])
        d2 = d.sort_values("_dt", ascending=False)
        r = d2.iloc[0]
        pr = _pn(pd.Series([r.get("السعر")]), errors="coerce").iloc[0]
        nt = r.get("_net")
        parts = [f"آخر سعر مسجل لـ«{item}»:"]
        if pd.notna(pr):
            parts.append(f"سعر {pr:.2f}")
        if pd.notna(nt):
            parts.append(f"صافي {float(nt):.2f}")
        parts.append(f"من «{r.get('المورد', '')}»")
        if r.get("التاريخ"):
            parts.append(f"بتاريخ {r['التاريخ']}")
        return (" ".join(parts) + " — من سجل الأسعار.", [])
    return ("مش فاهم السؤال ده — جرّب واحد من الأمثلة تحت.", [])


# ---------- v62: مقارنة أسبوع بأسبوع + بطاقات أسئلة أغنى ----------
def ask_next_suggestion(intent, found=True):
    """Suggested follow-up question shown after each ask answer (fail-closed generic)."""
    if not intent or not found:
        return "جرّب: «رصيد اسم الصنف عندي كام؟»"
    return {"cheapest": "اسأل كمان: «آخر سعر اشتريت بيه نفس الصنف؟»",
            "last_price": "اسأل كمان: «قارن آخر 3 أسعار لنفس الصنف»",
            "price_trend": "اسأل كمان: «أرخص مورد لنفس الصنف؟»",
            "stock": "اسأل كمان: «أرخص مورد لنفس الصنف؟»",
            "skip_reasons": "اسأل باسم مورد معين: «ليه خطّيت اسم المورد؟»",
            "last_recv": "اسأل كمان: «رصيد صنف من اللي وصلوا عندي كام؟»",
            "discount": "اسأل كمان: «آخر سعر لنفس الصنف؟»"}.get(intent, "")


def ask_card(intent, q, stock=None, history=None, reasons=None, recv=None, item_disc=None):
    """v62 richer ask answer: (head, lines, suggestion). The base answer plus one-card
    supplements for item questions — current stock balance and last receiving of the
    same item — each labeled with its source sheet. Fail-closed like answer_ask."""
    head, lines = answer_ask(intent, q, stock=stock, history=history, reasons=reasons,
                             recv=recv, item_disc=item_disc)
    item = ""
    for df_ in (history, stock):
        if df_ is not None and len(df_) and "الصنف" in df_.columns:
            item = _ask_find_name(q, list(df_["الصنف"].astype(str)))
            if item:
                break
    extra = []
    if item and intent in ("cheapest", "last_price", "price_trend") and stock is not None and len(stock):
        rows = _ask_item_rows(stock, item)
        if len(rows):
            qq = _pn(rows["الكمية"], errors="coerce").fillna(0).sum()
            extra.append(f"📦 رصيدك منه دلوقتي: {int(qq)} (من شيت المخزون)")
    if item and intent in ("cheapest", "last_price", "price_trend", "stock") and recv is not None and len(recv):
        rr = _ask_item_rows(recv, item)
        if len(rr):
            d = rr.copy()
            d["_d"] = _pdt(d["التاريخ"])
            d = d.sort_values("_d", ascending=False).iloc[0]
            qtyv = d.get("الكمية المستلمة")
            qty_s = f"{int(qtyv)}" if pd.notna(qtyv) else "؟"
            extra.append(f"📥 آخر استلام منه: {qty_s} ({d.get('التاريخ', '')}) — من سجل الاستلام")
    return head, lines + extra, ask_next_suggestion(intent, bool(item))
# ---------- v63: حسابات واشتراكات (طبقة محلية، تتبدل بـ Supabase لما يتربط) ----------
# أسماء الحقول محايدة القطاع: username/name/sector/plan — القطاع مجرد قيمة، مش عمود دوائي.
import json as _json, os as _os, hmac as _hmac, hashlib as _hashlib, secrets as _secrets

SECTORS = {"pharma": "صيدلية/أدوية", "general": "توريدات عامة", "logistics": "لوجستيات"}
PLANS = {"free": "مجاني", "paid": "مدفوع"}

def _hash_pw(password, salt=None, strong=False):
    # v114: iterations follow the salt length (32 hex = legacy 60k, 64 hex = 310k), so old accounts keep verifying.
    # strong=True (new local accounts only) makes a 64-hex salt; the cloud signup path stays on the legacy salt (not verified live).
    salt = salt or _secrets.token_hex(32 if strong else 16)
    _it = 310000 if len(salt) >= 64 else 60000
    dk = _hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), _it)
    return salt, dk.hex()

def accounts_new_store():
    return {"users": {}, "reset_requests": []}

def accounts_load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            d = _json.load(f)
        if "users" in d:
            return d
    except Exception:
        pass
    return accounts_new_store()

def accounts_save(store, path):
    try:
        with open(path, "w", encoding="utf-8") as f:
            _json.dump(store, f, ensure_ascii=False)
        return True
    except Exception:
        return False

def _today_str(today=None):
    return (today or dt.date.today()).isoformat()

# ---------------- v189: V2.1 سياسة قوة كلمة السر ----------------
# الطول 12 حرف على الأقل، ومنع الكلمات الشائعة والمتسلسلة، ومنع كلمة السر = اسم المستخدم،
# وقبول الطويل (لحد 128) عشان مديري كلمات السر يقدروا يولّدوا.
_COMMON_PW = set("""
123456789012 1234567890123 12345678901234 123456789012345 0123456789012 01234567890123
987654321098 111111111111 000000000000 123123123123 121212121212 1234567890ab
abc123456789 password1234 password12345 password123456 passw0rd1234 p@ssw0rd1234
p@ssword1234 qwerty123456 qwertyuiop12 qwertyuiop123 1q2w3e4r5t6y q1w2e3r4t5y6
zaq12wsxcde3 iloveyou1234 admin1234567 administrator1 welcome12345 letmein12345
monkey123456 dragon123456 football1234 baseball1234 superman1234 batman123456
matkhau123456 matkhau12345 mohamed123456 mohamed12345 ahmed12345678 egypt12345678
cairo12345678 كلمةالسر123 كلمةالسر1234 كلمهالسر1234 123456كلمةالسر
""".split())
_SEQ_PW = "0123456789" * 3 + "abcdefghijklmnopqrstuvwxyz" * 2

def password_policy(password, username=""):
    """v189: سياسة موحّدة لكلمة السر. يرجّع (True, "") أو (False, سبب عربي للمستخدم)."""
    pw = password or ""
    if len(pw) < 12:
        return False, "كلمة السر لازم 12 حرف على الأقل — الطول هو أقوى حاجة فيها."
    if len(pw) > 128:
        return False, "كلمة السر طويلة أوي — 128 حرف كحد أقصى."
    low = pw.strip().lower()
    if low in _COMMON_PW:
        return False, "كلمة السر دي من أشهر الكلمات المسرّبة على الإنترنت — اختار غيرها."
    if low in _SEQ_PW or low in _SEQ_PW[::-1]:
        return False, "كلمة السر دي سلسلة متسلسلة — اختار كلمة مش متوقعة."
    if len(set(low)) == 1:
        return False, "كلمة السر مش حرف واحد مكرر."
    if username and low == (username or "").strip().lower():
        return False, "كلمة السر مش تكون نفس اسم المستخدم."
    return True, ""

def create_user(store, username, name, password, sector="pharma", plan="free", days=None, today=None):
    """ينشئ حساب. يرجع (True, رسالة) أو (False, سبب الرفض) — fail-closed."""
    u = (username or "").strip().lower()
    if not u or " " in u or len(u) < 3:
        return False, "اسم المستخدم لازم 3 حروف على الأقل من غير مسافات."
    if u in store["users"]:
        return False, "اسم المستخدم ده موجود قبل كده."
    if not (name or "").strip():
        return False, "اكتب اسم العميل."
    _pw_ok, _pw_why = password_policy(password, u)
    if not _pw_ok:
        return False, _pw_why
    salt, h = _hash_pw(password, strong=True)
    exp = None
    if days:
        exp = (dt.date.fromisoformat(_today_str(today)) + dt.timedelta(days=int(days))).isoformat()
    store["users"][u] = {
        "name": name.strip(), "salt": salt, "hash": h,
        "sector": sector if sector in SECTORS else "pharma",
        "plan": plan if plan in PLANS else "free",
        "expires": exp, "enabled": True,
        "created": _today_str(today), "last_login": None}
    return True, f"اتعمل حساب لـ«{name.strip()}» (@{u})."

def verify_login(store, username, password, today=None):
    """يرجع (True, user_dict) أو (False, سبب). يحدّث آخر دخول عند النجاح."""
    u = (username or "").strip().lower()
    rec = store["users"].get(u)
    if rec is None:
        return False, "اسم المستخدم أو كلمة السر غلط."
    salt = rec["salt"]
    _, h = _hash_pw(password or "", salt)
    if not _hmac.compare_digest(h, rec["hash"]):
        return False, "اسم المستخدم أو كلمة السر غلط."
    if not rec.get("enabled"):
        return False, "الحساب ده متوقف — كلم الأدمن."
    exp = rec.get("expires")
    if exp and exp < _today_str(today):
        return False, f"الاشتراك خلص في {exp} — كلم الأدمن للتجديد."
    rec["last_login"] = _today_str(today)
    return True, rec

def set_enabled(store, username, enabled):
    rec = store["users"].get((username or "").strip().lower())
    if rec is None: return False
    rec["enabled"] = bool(enabled)
    return True

def reset_password(store, username, new_password):
    rec = store["users"].get((username or "").strip().lower())
    if rec is None: return False, "الحساب مش موجود."
    _pw_ok, _pw_why = password_policy(new_password, username)
    if not _pw_ok:
        return False, _pw_why
    salt, h = _hash_pw(new_password, strong=True)
    rec["salt"], rec["hash"] = salt, h
    # أي طلب إعادة تعيين مفتوح لنفس الحساب يتقفل
    store["reset_requests"] = [r for r in store.get("reset_requests", []) if r.get("username") != (username or "").strip().lower()]
    return True, "اتغيّرت كلمة السر."

def set_plan(store, username, plan):
    rec = store["users"].get((username or "").strip().lower())
    if rec is None or plan not in PLANS: return False
    rec["plan"] = plan
    return True

def set_expiry(store, username, days=None, today=None):
    """days=None يشيل تاريخ الانتهاء (اشتراك مفتوح)."""
    rec = store["users"].get((username or "").strip().lower())
    if rec is None: return False
    rec["expires"] = None if not days else (dt.date.fromisoformat(_today_str(today)) + dt.timedelta(days=int(days))).isoformat()
    return True

def request_password_reset(store, username, today=None):
    """«نسيت كلمة السر»: بيسجّل طلب يظهر للأدمن (مفيش إيميل لحد ما السحابة تتربط)."""
    u = (username or "").strip().lower()
    if u not in store["users"]:
        return False  # fail-closed: منقولش الحساب موجود ولا لأ
    if not any(r.get("username") == u for r in store.get("reset_requests", [])):
        store.setdefault("reset_requests", []).append({"username": u, "date": _today_str(today)})
    return True

def list_users(store, today=None):
    """قايمة للعرض — من غير أي hash أو salt."""
    out = []
    t = _today_str(today)
    for u, rec in sorted(store["users"].items()):
        exp = rec.get("expires")
        status = "شغال ✅" if rec.get("enabled") else "متوقف ⛔"
        if rec.get("enabled") and exp and exp < t:
            status = "انتهى ⏰"
        out.append({"المستخدم": u, "الاسم": rec.get("name", ""),
                    "القطاع": SECTORS.get(rec.get("sector"), rec.get("sector", "")),
                    "الباقة": PLANS.get(rec.get("plan"), rec.get("plan", "")),
                    "ينتهي": exp or "مفتوح", "الحالة": status,
                    "آخر دخول": rec.get("last_login") or "—"})
    return out

# ---------- v64: ربط الحسابات بـ Supabase + الوضع العام (Groq) ----------
# المفاتيح بتيجي من st.secrets بس — ممنوع تتكتب في الكود أو الريبو.
# كل الدوال fail-closed: أي خطأ شبكة/خدمة يرجع سبب عربي واضح، مبترفعش استثناء.
import requests as _req

def sb_config(secrets_get):
    """secrets_get: callable مثل st.secrets.get. يرجع (url, key) أو (None, None)."""
    try:
        url = (secrets_get("SUPABASE_URL") or "").strip().rstrip("/")
        key = (secrets_get("SUPABASE_KEY") or "").strip()
        if url.startswith("https://") and key:
            return url, key
    except Exception:
        pass
    return None, None

RPC_PREFIX = ""   # للاختبار فقط: "tst_" بيشغّل نفس الدوال على جداول اختبار منفصلة

# ---------------- v189: V7.1 أكواد أخطاء آمنة ----------------
# التفاصيل التقنية تروح لسجل السيرفر بس؛ اللي بيشوفه المستخدم كود قصير + خطوة عملية.
def _log_tech(code, detail):
    """تسجيل التفاصيل التقنية في سجل السيرفر (stderr) — مش بتظهر للمستخدم."""
    try:
        import sys as _sys_
        print("[" + str(code) + "] " + str(detail)[:400], file=_sys_.stderr, flush=True)
    except Exception:
        pass

def _safe_err(code, detail=None):
    """رسالة آمنة للمستخدم بكود، والتفاصيل التقنية للسجل فقط."""
    if detail is not None:
        _log_tech(code, detail)
    return "حصلت مشكلة مؤقتة (" + str(code) + ") — جرّب تاني بعد شوية، ولو اتكررت ابعت الكود ده."

def _sb_headers(key):
    return {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"}

def _rpc(url, key, fn, args, timeout=30):
    """ينادي دالة RPC. يرجّع (النتيجة, None) أو (None, سبب عربي). المفتاح هنا anon بس —
    مفيش وصول مباشر للجداول، والدوال بتتحقق من التوكن جوه قاعدة البيانات."""
    try:
        r = _req.post(url + "/rest/v1/rpc/" + RPC_PREFIX + "app_" + fn, headers=_sb_headers(key),
                      json=args, timeout=timeout)
        if r.status_code == 200:
            return r.json(), None
        try:
            msg = (r.json() or {}).get("message", "")
        except Exception:
            msg = ""
        if "unauthorized" in msg:
            return None, "الجلسة انتهت أو مش مسموح — سجّل دخول تاني."
        if "locked" in msg:
            return None, "محاولات كتير غلط — استنى شوية وجرّب تاني."
        if "empty" in msg:
            return None, "النسخة فاضية أو صغيرة جدًا — مارفعناش حاجة عشان منبوّظش نسختك المحفوظة."
        return None, _safe_err("PA-DB-01", "status=" + str(r.status_code) + " msg=" + str(msg)[:200])
    except Exception as _exc_:
        return None, _safe_err("PA-DB-02", _exc_)

def admin_hash(password):
    """هاش كلمة سر الأدمن (بيتبعت للدوال بدل الكلمة نفسها)."""
    return _hashlib.sha256(("pharma-admin:" + (password or "")).encode("utf-8")).hexdigest()

def rpc_ping(url, key):
    r, e = _rpc(url, key, "get_salt", {"p_user": "ping"}, timeout=15)
    return r is not None

def rpc_login(url, key, username, password):
    """يرجّع (info dict فيه token/name/username, None) أو (None, سبب عربي)."""
    u = (username or "").strip().lower()
    if not u or not password:
        return None, "اسم المستخدم أو كلمة السر غلط."
    salt, e = _rpc(url, key, "get_salt", {"p_user": u})
    if salt is None:
        return None, e
    _, h = _hash_pw(password, salt)
    res, e = _rpc(url, key, "login", {"p_user": u, "p_hash": h})
    if res is None:
        return None, e
    if res.get("ok"):
        return res, None
    why = res.get("reason")
    if why == "locked":
        return None, "محاولات كتير غلط — استنى 15 دقيقة وجرّب تاني."
    if why == "disabled":
        return None, "الحساب ده متوقف — كلم الأدمن."
    if why == "expired":
        return None, f"الاشتراك خلص في {res.get('exp')} — كلم الأدمن للتجديد."
    return None, "اسم المستخدم أو كلمة السر غلط."

def rpc_signup(url, key, username, name, password):
    """يرجّع (True, رسالة) أو (False, سبب). الهاش بيتحسب عندنا والسيرفر مبيشوفش كلمة السر."""
    u = (username or "").strip().lower()
    if len(u) < 3 or any(c.isspace() for c in u):
        return False, "اسم المستخدم لازم 3 حروف على الأقل من غير مسافات."
    _pw_ok, _pw_why = password_policy(password, u)
    if not _pw_ok:
        return False, _pw_why
    salt, h = _hash_pw(password)
    res, e = _rpc(url, key, "signup", {"p_user": u, "p_name": (name or "").strip(), "p_salt": salt, "p_hash": h})
    if res is None:
        return False, e
    if res == "ok":
        return True, "اتعمل الحساب ✅"
    if res == "exists":
        return False, "اسم المستخدم ده موجود قبل كده — اختار غيره."
    if res == "busy":
        return False, "طلبات كتير دلوقتي — جرّب بعد شوية."
    return False, "البيانات مش مظبوطة — راجع الاسم وكلمة السر."

def rpc_request_reset(url, key, username):
    r, e = _rpc(url, key, "request_reset", {"p_user": username or ""})
    return (r is not None), e

def rpc_find_by_name(url, key, name):
    r, e = _rpc(url, key, "find_by_name", {"p_name": name or ""})
    return r, e

def rpc_logout(url, key, token):
    if token:
        _rpc(url, key, "logout", {"p_tok": token}, timeout=10)

SB_DATA_TABLE = "user_data"

def user_data_load(url, key, token):
    """يسحب نسخة صاحب التوكن بس. يرجّع (row أو None, سبب أو None)."""
    r, e = _rpc(url, key, "load", {"p_tok": token or ""}, timeout=60)
    if e:
        return None, e
    return r, None



# ---------------- v165: البيع والتوزيع (أنواع النشاط وسياسة التسعير وإعدادات التوزيع) ----------------
BIZ_PROFILES = {
    "صيدلية": {"customer": "صيدلية", "batches": True, "public_price": True,
        "channels": ["بالمنطقة", "بالمندوب", "نقدي"],
        "guide": "ابدأ بالمخزون والصلاحيات، وبعدها قارن عروض الموردين وطابق الفاتورة.",
        "links": [("📦 المخزون", "stock"), ("💰 العروض", "offers"), ("📄 الفاتورة", "invoice")]},
    "سلسلة صيدليات": {"customer": "صيدلية", "batches": True, "public_price": True,
        "channels": ["بالمنطقة", "بالمندوب", "نقدي", "آجل"],
        "guide": "ابدأ بالمخزون والصلاحيات، وقارن العروض، وسجّل مبيعات كل فرع كفواتير بيع لما تتاح.",
        "links": [("📦 المخزون", "stock"), ("💰 العروض", "offers"), ("💸 البيع", "sales")]},
    "مخزن قطاعي صغير": {"customer": "عميل", "batches": True, "public_price": False,
        "channels": ["بالمنطقة", "نقدي"],
        "guide": "ابدأ بالمخزون والتشغيلات، وسجّل مبيعاتك القطاعي، وتابع سجل الأسعار.",
        "links": [("📦 المخزون", "stock"), ("💸 البيع", "sales"), ("📜 سجل الأسعار", "tools")]},
    "مخزن قطاعي كبير": {"customer": "عميل", "batches": True, "public_price": False,
        "channels": ["بالمنطقة", "بالمندوب", "نقدي", "آجل"],
        "guide": "ابدأ بالمخزون والتشغيلات، وقارن عروض الموردين، وسجّل مبيعاتك القطاعي.",
        "links": [("📦 المخزون", "stock"), ("💰 العروض", "offers"), ("💸 البيع", "sales")]},
    "مخزن جملة": {"customer": "عميل جملة", "batches": True, "public_price": False,
        "channels": ["بالمنطقة", "بالمندوب", "نقدي", "آجل"],
        "guide": "ابدأ بفواتير البيع بالجملة، وقارن عروض الشركات، وتابع رحلات التوزيع.",
        "links": [("💸 البيع", "sales"), ("💰 العروض", "offers"), ("🚚 التوزيع", "dist")]},
    "جملة الجملة": {"customer": "موزع جملة", "batches": True, "public_price": False,
        "channels": ["بالمندوب", "نقدي", "آجل"],
        "guide": "ابدأ بفواتير البيع لموزعي الجملة، وتابع رحلات التوزيع، وراقب سجل الأسعار.",
        "links": [("💸 البيع", "sales"), ("🚚 التوزيع", "dist"), ("📜 سجل الأسعار", "tools")]},
    "مخزن نقدي": {"customer": "عميل نقدي", "batches": True, "public_price": False,
        "channels": ["نقدي"],
        "guide": "شغلك نقدي: سجّل البيع النقدي، وتابع سجل الأسعار والمخزون.",
        "links": [("💸 البيع", "sales"), ("📜 سجل الأسعار", "tools"), ("📦 المخزون", "stock")]},
    "بضاعة في بضاعة": {"customer": "عميل", "batches": True, "public_price": False,
        "channels": ["بالمنطقة", "بالمندوب"],
        "guide": "ابدأ بمقارنة العروض، وسجّل مقايضات البضاعة كفواتير بيع بقيمتها، وتابع سجل الأسعار.",
        "links": [("💰 العروض", "offers"), ("💸 البيع", "sales"), ("📜 سجل الأسعار", "tools")]},
    "شركة توزيع": {"customer": "عميل", "batches": True, "public_price": False,
        "channels": ["بالمنطقة", "بالمندوب", "نقدي", "آجل"],
        "guide": "ابدأ بخطوط التوزيع وحاسبة الرحلات، وسجّل فواتير البيع، وقارن عروض الشركات.",
        "links": [("🚚 التوزيع", "dist"), ("💸 البيع", "sales"), ("💰 العروض", "offers")]},
    "شركة مصنعة": {"customer": "عميل", "batches": True, "public_price": False,
        "channels": ["بالمندوب", "آجل"],
        "guide": "ابدأ بالاستلام بالتشغيلة والصلاحية للخامات، وسجّل مبيعات منتجك، وتابع المخزون.",
        "links": [("⚡ استلام سريع", "receive"), ("💸 البيع", "sales"), ("📦 المخزون", "stock")]},
}
BIZ_LEGACY = {"موزع": "شركة توزيع", "مصنع": "شركة مصنعة", "محل صغير": "مخزن قطاعي صغير"}

def canon_biz(name):
    """يرجع اسم النشاط المعتمد: الأسماء القديمة بتتحول لأقرب نشاط جديد، والمجهول يرجع صيدلية."""
    if name in BIZ_PROFILES:
        return name
    if name in BIZ_LEGACY:
        return BIZ_LEGACY[name]
    return "صيدلية"

DEFAULT_PRICE_POLICY = {"قطاعي": 15.0, "جملة": 7.0, "جملة الجملة": 4.0, "نقدي": 5.0, "round_to": 0.25}
PRICE_TIERS = ["قطاعي", "جملة", "جملة الجملة", "نقدي"]
ROUND_STEPS = [0.05, 0.1, 0.25, 0.5, 1.0]

def _round_up_to(x, step):
    """تقريب لأعلى لأقرب خطوة (مثلا 111.1 بخطوة 0.25 = 111.25)."""
    try:
        import math
        step = float(step)
        if step <= 0:
            return round(float(x), 2)
        return math.ceil(float(x) / step - 1e-9) * step
    except Exception:
        return None

def tier_prices(cost, policy=None):
    """أسعار فئات البيع من التكلفة وسياسة النسب. تكلفة صفر أو سالبة → قاموس فاضي (مفيش تخمين).
    كل نسبة بتتثبت بين 0 و 100. الناتج تقدير من سياسة المستخدم نفسه."""
    try:
        c = float(cost)
    except (TypeError, ValueError):
        return {}
    if not (c > 0):
        return {}
    pol = dict(DEFAULT_PRICE_POLICY)
    if isinstance(policy, dict):
        pol.update({k: v for k, v in policy.items() if k in pol})
    step = pol.get("round_to") if pol.get("round_to") in ROUND_STEPS else 0.25
    out = {}
    for t in PRICE_TIERS:
        pct = pol.get(t)
        try:
            pct = min(max(float(pct), 0.0), 100.0)
        except (TypeError, ValueError):
            pct = DEFAULT_PRICE_POLICY[t]
        out[t] = round(_round_up_to(c * (1 + pct / 100.0), step), 2)
    return out

def _json_get(settings, key, default):
    """يقرا قيمة JSON محفوظة في الإعدادات، وأي تلف يرجع الافتراضي."""
    import json as _j
    try:
        v = (settings or {}).get(key)
        if v in (None, ""):
            return default
        return _j.loads(v)
    except Exception:
        return default

def get_sales_policy(settings):
    """سياسة التسعير من الإعدادات مع دمج الافتراضيات."""
    pol = dict(DEFAULT_PRICE_POLICY)
    saved = _json_get(settings, "price_policy_json", {})
    if isinstance(saved, dict):
        for k in PRICE_TIERS:
            try:
                pol[k] = min(max(float(saved.get(k, pol[k])), 0.0), 100.0)
            except (TypeError, ValueError):
                pass
        if saved.get("round_to") in ROUND_STEPS:
            pol["round_to"] = saved["round_to"]
    return pol

def save_sales_policy(settings, policy):
    """يحفظ سياسة التسعير في نسخة جديدة من الإعدادات (JSON)."""
    import json as _j
    out = dict(settings or {})
    pol = get_sales_policy({})
    if isinstance(policy, dict):
        for k in PRICE_TIERS:
            try:
                pol[k] = min(max(float(policy.get(k, pol[k])), 0.0), 100.0)
            except (TypeError, ValueError):
                pass
        if policy.get("round_to") in ROUND_STEPS:
            pol["round_to"] = policy["round_to"]
    out["price_policy_json"] = _j.dumps(pol, ensure_ascii=False)
    return out

DEFAULT_VEHICLES = [{"name": "عربية", "cost_km": 5.0}]
DEFAULT_PLACES = {"الزقازيق": 10.0, "بنها": 45.0, "شبرا الخيمة": 65.0, "القاهرة": 80.0,
                  "طنطا": 70.0, "المنصورة": 75.0, "الإسماعيلية": 60.0, "السويس": 110.0,
                  "بورسعيد": 110.0, "دمياط": 120.0, "الإسكندرية": 180.0}

def get_vehicles(settings):
    """وسائل النقل من الإعدادات. أول مرة: الافتراضي (تقدير)."""
    v = _json_get(settings, "vehicles_json", None)
    if isinstance(v, list) and v and all(isinstance(x, dict) and x.get("name") for x in v):
        return v
    return list(DEFAULT_VEHICLES)

def save_vehicles(settings, vehicles):
    import json as _j
    out = dict(settings or {})
    clean = []
    for x in (vehicles or []):
        try:
            nm = str(x.get("name") or "").strip()
            ck = float(x.get("cost_km"))
            if nm and 0 <= ck <= 1000:
                rec = {"name": nm, "cost_km": ck}
                vt = str(x.get("vtype") or "").strip()
                if vt in VEHICLE_COST_PROFILES:
                    rec["vtype"] = vt
                clean.append(rec)
        except (TypeError, ValueError, AttributeError):
            pass
    out["vehicles_json"] = _j.dumps(clean or list(DEFAULT_VEHICLES), ensure_ascii=False)
    return out

def get_places(settings):
    """الأماكن والمسافات من الإعدادات. أول مرة: بذور تقريبية من منطقة منيا القمح (تقدير)."""
    v = _json_get(settings, "places_json", None)
    if isinstance(v, dict) and v:
        return {str(k): float(x) for k, x in v.items() if _ok_km(x)}
    return dict(DEFAULT_PLACES)

def _ok_km(x):
    try:
        return 0 < float(x) <= 2000
    except (TypeError, ValueError):
        return False

def save_places(settings, places):
    import json as _j
    out = dict(settings or {})
    clean = {str(k).strip(): float(x) for k, x in (places or {}).items() if str(k).strip() and _ok_km(x)}
    out["places_json"] = _j.dumps(clean or dict(DEFAULT_PLACES), ensure_ascii=False)
    return out



# ---------------- v166: فواتير البيع ----------------
SALE_CHANNELS = ["بالمنطقة", "بالمندوب", "نقدي", "آجل"]
SALE_INV_COLS = ["رقم الفاتورة", "التاريخ", "العميل", "القناة", "الصنف", "التشغيلة", "الكمية",
                 "سعر البيع", "الخصم %", "التكلفة", "ملاحظة"]

def fix_sales_inv(df):
    """يفضّي سطور فواتير البيع: كمية صفر أو سالبة بتتشال، السعر السالب بيتشال،
    الأرقام العربية بتتقرا، والأعمدة الناقصة بتتعمل فاضية. مفيش تخمين لأي قيمة."""
    import pandas as pd
    if df is None or not hasattr(df, "columns"):
        return pd.DataFrame(columns=SALE_INV_COLS)
    d = df.copy()
    for c in SALE_INV_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[SALE_INV_COLS].copy()
    for c in ("رقم الفاتورة", "التاريخ", "العميل", "القناة", "الصنف", "التشغيلة", "ملاحظة"):
        d[c] = d[c].astype(str).str.strip().replace({"nan": "", "None": ""})
    for c in ("الكمية", "سعر البيع", "الخصم %", "التكلفة"):
        d[c] = _pn(d[c])
    d = d[(d["الكمية"].fillna(0) > 0) & (d["سعر البيع"].fillna(-1) >= 0)]
    d["الخصم %"] = d["الخصم %"].fillna(0).clip(0, 100)
    return d.reset_index(drop=True)

def last_purchase_net(item, history):
    """آخر صافي سعر شراء مسجل للصنف من سجل الأسعار. مفيش سجل → None (مش تخمين)."""
    if history is None or not hasattr(history, "columns") or not str(item or "").strip():
        return None
    try:
        d = history
        if "الصنف" not in d.columns or "الصافي" not in d.columns:
            return None
        c = _canon_fast(item)
        rows = d[d["الصنف"].map(lambda x: _canon_fast(x)) == c]
        if rows.empty:
            return None
        if "التاريخ" in rows.columns:
            rows = rows.sort_values("التاريخ", na_position="first", kind="stable")
        v = pd.to_numeric(rows.iloc[-1]["الصافي"], errors="coerce")
        return float(v) if pd.notna(v) else None
    except Exception:
        return None


def next_invoice_no(inv_df):
    """أول رقم فاتورة فاضل: أكبر رقم + 1، أو 1 لو مفيش فواتير."""
    d = fix_sales_inv(inv_df)
    nums = pd.to_numeric(d["رقم الفاتورة"], errors="coerce").dropna()
    return int(nums.max()) + 1 if len(nums) else 1

def add_invoice_line(inv_df, inv_no, date, customer, channel, item, batch, qty, price, discount_pct=0.0, cost=None, note=""):
    """يضيف سطر فاتورة بعد الفحص. يرجع (الجدول الجديد، رسالة خطأ أو فاضي).
    يرفض: كمية مش موجبة، سعر سالب، خصم برة 0-100، قناة مش معروفة، صنف أو عميل فاضي."""
    errs = []
    q = _pn(qty)
    p = _pn(price)
    try:
        dsc = float(discount_pct or 0)
    except (TypeError, ValueError):
        dsc = None
    if not (q and q > 0): errs.append("الكمية لازم تكون أكبر من صفر")
    if p is None or p < 0: errs.append("سعر البيع مش صالح")
    if dsc is None or not (0 <= dsc <= 100): errs.append("الخصم لازم يكون بين 0 و 100")
    if channel not in SALE_CHANNELS: errs.append("القناة مش معروفة")
    if not str(item or "").strip(): errs.append("اكتب الصنف")
    if not str(customer or "").strip(): errs.append("اكتب العميل")
    if errs:
        return fix_sales_inv(inv_df), "، ".join(errs)
    row = {c: "" for c in SALE_INV_COLS}
    row.update({"رقم الفاتورة": str(inv_no), "التاريخ": str(date or "").strip(), "العميل": str(customer).strip(),
                "القناة": channel, "الصنف": str(item).strip(), "التشغيلة": str(batch or "").strip(),
                "الكمية": q, "سعر البيع": p, "الخصم %": dsc,
                "التكلفة": (_pn(cost) if cost not in (None, "") else None), "ملاحظة": str(note or "").strip()})
    import pandas as pd
    base = fix_sales_inv(inv_df)
    newr = pd.DataFrame([row], columns=SALE_INV_COLS)
    if base.empty: return newr, ""
    return pd.concat([base, newr], ignore_index=True), ""

def invoice_line_total(row):
    """إجمالي سطر الفاتورة بعد الخصم."""
    try:
        return round(float(row["الكمية"]) * float(row["سعر البيع"]) * (1 - float(row.get("الخصم %") or 0) / 100.0), 2)
    except (TypeError, ValueError, KeyError):
        return None

def invoice_line_margin(row):
    """هامش سطر الفاتورة. مفيش تكلفة → None (مش تخمين)."""
    c = row.get("التكلفة")
    try:
        c = float(c)
    except (TypeError, ValueError):
        return None
    t = invoice_line_total(row)
    if t is None:
        return None
    try:
        return round(t - c * float(row["الكمية"]), 2)
    except (TypeError, ValueError, KeyError):
        return None

def get_customers(settings):
    """العملاء من الإعدادات: {الاسم: {القناة، حد الائتمان}}."""
    v = _json_get(settings, "customers_json", {})
    return v if isinstance(v, dict) else {}

def save_customer(settings, name, channel="نقدي", credit_limit=0.0):
    """يضيف أو يعدل عميل. حد الائتمان 0 = نقدي بس (ممنوع آجل)."""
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
    cust[nm] = {"channel": channel if channel in SALE_CHANNELS else "نقدي", "credit_limit": cl}
    out["customers_json"] = _j.dumps(cust, ensure_ascii=False)
    return out

def customer_credit_left(settings, name, inv_df):
    """الائتمان المتبقي للعميل: حد الائتمان ناقص إجمالي فواتيره الآجلة. مفيش حد → 0 (آجل ممنوع)."""
    cust = get_customers(settings).get(name)
    limit = float(cust.get("credit_limit", 0)) if cust else 0.0
    d = fix_sales_inv(inv_df)
    used = 0.0
    for _, r in d[(d["العميل"] == name) & (d["القناة"] == "آجل")].iterrows():
        used += invoice_line_total(r) or 0
    return round(limit - used, 2)

def rep_discount_cap(settings):
    """سقف الخصم المسموح للمندوب % (افتراضي 10)."""
    try:
        return min(max(float((settings or {}).get("rep_discount_cap", 10.0)), 0.0), 100.0)
    except (TypeError, ValueError):
        return 10.0

BUILD_ID = "181"
_SEEN_OPS = []   # آخر معرّفات عمليات حفظ (حماية من الحفظ المكرر)

def new_op_id():
    import uuid as _u
    return _u.uuid4().hex[:16]

def save_gate(data_b64, prev_rows=None):
    """بوابة قبل أي كتابة سحابية: الملف يتفك، يتقرأ، فيه ورقة مخزون سليمة، ومش أصغر بكتير من اللي قبله.
    يرجّع (ok, سبب عربي). مبيعدّلش حاجة."""
    import base64 as _b, io as _io
    if payload_kind(data_b64) == "pack":
        try:
            fr = unpack_frames(_b.b64decode(str(data_b64)[len(PACK_MAGIC):], validate=True))
        except Exception:
            return False, "الحفظ اتمنع: الحزمة مش سليمة."
        if not fr:
            return False, "الحفظ اتمنع: الحزمة من غير أوراق."
        n = sum(len(v) for v in fr.values() if isinstance(v, pd.DataFrame))
        if n <= 0:
            return False, "الحفظ اتمنع: الحزمة مفيهاش صفوف."
    else:
        try:
            raw = _b.b64decode(data_b64, validate=True)
        except Exception:
            return False, "الحفظ اتمنع: الملف مش بصيغة سليمة."
        if len(raw) < 100 or raw[:2] != b"PK":
            return False, "الحفظ اتمنع: مش ملف إكسيل صالح."
        try:
            sh = pd.read_excel(_io.BytesIO(raw), sheet_name=None, dtype=str)
        except Exception:
            return False, "الحفظ اتمنع: الملف مش بيتقرأ."
        if not sh:
            return False, "الحفظ اتمنع: الملف من غير أوراق."
        n = sum(len(v) for v in sh.values())
    if prev_rows and prev_rows >= 20 and n < prev_rows * 0.5:
        return False, "الحفظ اتمنع: الملف الجديد أصغر من نصف القديم (%d صف مقابل %d). لو ده مقصود، نزّل نسخة احتياطية الأول." % (n, prev_rows)
    return True, None

def user_data_save(url, key, token, data_b64, op_id=None, prev_rows=None):
    if not data_b64:
        return False, "مفيش بيانات للحفظ."
    if op_id:
        if op_id in _SEEN_OPS:
            return True, None   # نفس العملية اتنفذت قبل كده: مفيش كتابة تانية
    ok_, why_ = save_gate(data_b64, prev_rows)
    if not ok_:
        return False, why_
    r, e = _rpc(url, key, "save", {"p_tok": token or "", "p_data": data_b64}, timeout=120)
    if r and op_id:
        _SEEN_OPS.append(op_id); del _SEEN_OPS[:-50]
    return (True, None) if r else (False, e or "الحفظ ماتمش.")

def cloud_save_checked(url, key, token, data_b64, known_ts, override=False, op_id=None, prev_rows=None):
    """Save with a two-tab/two-device conflict check. Reads the cloud copy first: if its server timestamp is
    not the one this session last loaded or saved, nothing is written unless override=True.
    Returns (ok, error_text, new_server_ts, conflict). Fail-closed: an unreadable cloud copy blocks the write."""
    remote, e = user_data_load(url, key, token)
    if e:
        _log_tech("PA-SV-02", e)
        return False, "مقدرناش نتأكد من النسخة المحفوظة قبل الكتابة (كود PA-SV-02) — جرّب تاني.", known_ts, False
    rts = str((remote or {}).get("updated_at") or "")
    if remote and rts and rts != str(known_ts or "") and not override:
        return False, ("فيه نسخة أحدث في حسابك اتحفظت من تاب أو جهاز تاني. ما كتبناش فوقها. "
                       "دوس «استرجع آخر نسخة» أو نزّل نسخة احتياطية، وبعدين احفظ."), known_ts, True
    ok, err = user_data_save(url, key, token, data_b64, op_id=op_id, prev_rows=prev_rows)
    if not ok:
        return False, err, known_ts, False
    after, e2 = user_data_load(url, key, token)
    nts = str((after or {}).get("updated_at") or "") if not e2 else ""
    return True, None, nts or known_ts, False

def user_data_delete(url, key, token):
    r, e = _rpc(url, key, "wipe", {"p_tok": token or ""})
    return (True, None) if r else (False, e or "المسح ماتمش.")

def account_delete_remote(url, key, token, password, username):
    """يمسح الحساب كله. بيتأكد من كلمة السر جوه السيرفر."""
    salt, e = _rpc(url, key, "get_salt", {"p_user": username})
    if salt is None:
        return False, e
    _, h = _hash_pw(password or "", salt)
    r, e = _rpc(url, key, "delete_account", {"p_tok": token or "", "p_hash": h})
    if r:
        return True, None
    if e:
        return False, e
    return False, "كلمة السر غلط — الحساب ماتمسحش."

def admin_bootstrap(url, key, ah):
    r, e = _rpc(url, key, "admin_bootstrap", {"p_ah": ah})
    return r

def _user_to_row(u, rec):
    return {"username": u, "display_name": rec.get("name", ""),
            "pw_hash": rec.get("hash", ""), "salt": rec.get("salt", ""),
            "sector": rec.get("sector", "pharma"), "plan": rec.get("plan", "free"),
            "enabled": bool(rec.get("enabled", True)), "expires": rec.get("expires") or None,
            "last_login": rec.get("last_login") or None,
            "reset_requested": any(r.get("username") == u for r in rec.get("_reset_list", []))}

def _row_to_user(row):
    return {"name": row.get("display_name") or "", "salt": row.get("salt") or "",
            "hash": row.get("pw_hash") or "", "sector": row.get("sector") or "pharma",
            "plan": row.get("plan") or "free", "enabled": bool(row.get("enabled", True)),
            "expires": (row.get("expires") or None),
            "created": (str(row.get("created_at") or "")[:10] or None),
            "last_login": (str(row.get("last_login") or "")[:10] or None)}

def accounts_remote_load(url, key, ah):
    """للأدمن بس: يسحب كل الحسابات عبر دالة محمية بهاش كلمة سر الأدمن. يرجع (store, None) أو (None, سبب)."""
    rows, e = _rpc(url, key, "admin_list", {"p_ah": ah}, timeout=30)
    if rows is None:
        return None, e
    store = accounts_new_store()
    for row in rows:
        u = (row.get("username") or "").strip().lower()
        if not u:
            continue
        store["users"][u] = _row_to_user(row)
        if row.get("reset_requested"):
            store["reset_requests"].append({"username": u, "date": "—"})
    return store, None

def accounts_remote_upsert(url, key, ah, username, store):
    u = (username or "").strip().lower()
    rec = store["users"].get(u)
    if rec is None:
        return False, "الحساب مش موجود محليًا."
    rec = dict(rec, _reset_list=store.get("reset_requests", []))
    row = _user_to_row(u, rec)
    r, e = _rpc(url, key, "admin_upsert", {"p_ah": ah, "p_row": row})
    return (True, None) if r else (False, e or "السيرفر رفض الحفظ.")

def accounts_remote_delete(url, key, ah, username):
    r, e = _rpc(url, key, "admin_delete", {"p_ah": ah, "p_user": username})
    return (True, None) if r else (False, e or "المسح ماتمش.")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
_GROQ_SYS = ("إنت مساعد ودود بتتكلم مصري. جاوب باختصار ووضوح. دي أسئلة عامة مش مربوطة "
             "بأي بيانات صيدلية أو أسعار — لو السؤال عن بيانات المستخدم الخاصة قول إنك مش شايفها "
             "والوضع المحلي هو اللي بيجاوب عليها. ماتدّعيش معلومات سعر أو رصيد.")

def ask_general(question, api_key, model=GROQ_MODEL):
    """سؤال عام لـ Groq — بيتبعت السؤال بس، من غير أي بيانات مستخدم.
    يرجع (True, الرد) أو (False, سبب عربي). fail-closed."""
    q = (question or "").strip()
    if not q:
        return False, "اكتب سؤالك الأول."
    if not (api_key or "").strip():
        return False, "مفتاح الوضع العام مش متظبط لسه."
    try:
        r = _req.post(GROQ_URL, headers={"Authorization": "Bearer " + api_key.strip(),
                                         "Content-Type": "application/json"},
                      json={"model": model, "temperature": 0.3, "max_tokens": 700,
                            "messages": [{"role": "system", "content": _GROQ_SYS},
                                         {"role": "user", "content": q}]},
                      timeout=30)
        if r.status_code == 401:
            return False, "المفتاح مرفوض — راجع المفتاح المحفوظ."
        if r.status_code == 429:
            return False, "الحد المجاني وصل لأقصاه دلوقتي — جرّب بعد شوية."
        if r.status_code != 200:
            return False, f"خدمة الوضع العام ردت بخطأ ({r.status_code})."
        ch = (r.json().get("choices") or [{}])[0]
        txt = ((ch.get("message") or {}).get("content") or "").strip()
        return (True, txt) if txt else (False, "مفيش رد واضح — جرّب تاني.")
    except _req.Timeout:
        return False, "الرد اتأخر أوي — جرّب تاني."
    except Exception:
        return False, "مش قادر أوصل لخدمة الوضع العام دلوقتي."

# ---------- v65: مقارنة العروض ببعضها + مطابقة أسرع ومتسامحة مع الأسماء المقطوعة ----------
def cross_compare(offers):
    """مقارنة العروض ببعضها من غير ملف مخزون: تجميع بالاسم المعياري + التركيز.
    يرجع DataFrame: الصنف/عدد الموردين/أرخص مورد/أقل صافي/أغلى مورد/أعلى صافي/الفرق %.
    fail-closed: يرجع جدول فاضي لو مفيش صنف عليه أكتر من مورد."""
    cols = ["الصنف", "عدد الموردين", "أرخص مورد", "أقل صافي", "أغلى مورد", "أعلى صافي", "الفرق %"]
    try:
        if not offers:
            return pd.DataFrame(columns=cols)
        groups = {}
        disp = {}
        for o in offers:
            it, sup = str(o.get("item", "")).strip(), str(o.get("supplier", "")).strip()
            p = num(o.get("price"))
            if not it or not sup or p is None or p <= 0:
                continue
            net = round(p * (1 - (num(o.get("discount")) or 0) / 100), 2)
            _bn = parse_bonus(o.get("bonus"))
            if _bn != (0, 0, 0):
                net = round(net * _bonus_factor(_bn), 2)
            k = (canon(it), strength(it), str(dose_form(it)), str(pack_size(it)))
            if not k[0]:
                continue
            groups.setdefault(k, {})[sup] = min(net, groups.get(k, {}).get(sup, net))
            disp.setdefault(k, it)
        rows = []
        for k, d in groups.items():
            if len(d) < 2:
                continue
            cheap = min(d, key=d.get)
            dear = max(d, key=d.get)
            spread = round((d[dear] - d[cheap]) / d[dear] * 100, 1) if d[dear] > 0 else 0
            rows.append({"الصنف": disp.get(k, k[0]), "عدد الموردين": len(d),
                         "أرخص مورد": cheap, "أقل صافي": d[cheap],
                         "أغلى مورد": dear, "أعلى صافي": d[dear], "الفرق %": spread})
        out = pd.DataFrame(rows, columns=cols)
        return out.sort_values("الفرق %", ascending=False).reset_index(drop=True) if len(out) else out
    except Exception:
        return pd.DataFrame(columns=cols)

def _canon_tokens(c):
    return [t for t in c.split() if len(t) >= 3]

def build_match_index(stock_names):
    """فهرس أسماء المخزون: بالاسم المعياري + بالتوكنز + بالبادئة (للأسماء المقطوعة)."""
    base, strong, tok_idx, prefixes = {}, {}, {}, set()
    for nm in [str(s) for s in stock_names]:
        c, s = canon(nm), strength(nm)
        base.setdefault(c, []).append(nm)
        strong.setdefault((c, s), nm)
        for t in set(_canon_tokens(c)):
            tok_idx.setdefault(t, set()).add(c)
        # بادئة الاسم الأولى (٤+ حروف) عشان الأسماء اللي آخرها مقطوع
        words = c.split()
        if words and len(words[0]) >= 4:
            prefixes.add(words[0])
    return {"base": base, "strong": strong, "tok": tok_idx, "prefixes": prefixes}

def fast_match(item, idx, cutoff=0.6):
    """مطابقة سريعة لصنف عرض مقابل فهرس المخزون.
    يرجع (اسم_المخزون أو None, ملاحظة) — ملاحظة «تقريبي - راجعه» للمطابقة التقريبية
    أو بالبادئة (أسماء مقطوعة)، وفاضية للمطابقة المؤكدة. fail-closed: الشك = من غير مطابقة."""
    c, s = canon(item), strength(item)
    if not c:
        return None, ""
    _cur_item = [item]
    def pick(cc, ss):
        if ss and (cc, ss) in idx["strong"] and letters_ok(item, idx["strong"][(cc, ss)]):
            return idx["strong"][(cc, ss)]
        cands = idx["base"].get(cc)
        if cands:
            cands = [x for x in cands if letters_ok(_cur_item[0], x)]
        if not cands:
            return None
        if len(cands) == 1:
            return cands[0] if _strength_ok(ss, cands[0]) else None
        for nm in cands:
            if not strength(nm):
                return nm
        return cands[0] if _strength_ok(ss, cands[0]) else None
    hit = pick(c, s)
    if hit and not letters_ok(item, hit):
        return None, ""
    if hit:
        return hit, ""
    # ترشيح بالتوكنز بدل المسح الكامل — نفس منطق difflib بس على قائمة قصيرة
    cand = set()
    for t in set(_canon_tokens(c)):
        cand |= idx["tok"].get(t, set())
    if cand:
        kk = difflib.get_close_matches(c, list(cand), n=1, cutoff=cutoff)
        if kk:
            hit = pick(kk[0], s)
            if hit and approx_ok(item, hit):
                return hit, "تقريبي - راجعه"
    # الاسم المقطوع: أول كلمة متطابقة وطولها ٤+ وباقي الاسم في العرض أطول أو مساوي
    w = c.split()
    if w and w[0] in idx["prefixes"] and len(w[0]) >= 4:
        pref_cands = [cc for cc in idx["base"] if cc.split() and cc.split()[0] == w[0]]
        same_strength = [cc for cc in pref_cands if strength(idx["base"][cc][0]) == s]
        use = same_strength or pref_cands
        if len(use) == 1 and approx_ok(item, idx["base"][use[0]][0]):
            return idx["base"][use[0]][0], "اسم مقطوع في المخزون - راجعه"
    return None, ""


# ---------------- v70: labeled synthetic demo data (أسماء وهمية صريحة، للتجربة بس) ----------------
def make_demo_data():
    """بيانات تجريبية بنفس شكل خرج load_my_data. كل الأسماء وهمية صراحة (دواء تجريبي / شركة تجريبية /
    مورد تجريبي) عشان مستحيل تتلخبط مع بيانات حقيقية. Never raises."""
    import datetime as _dtd
    _t = _dtd.date.today()
    def _ago(n):
        return str(_t - _dtd.timedelta(days=n))
    items = [
        "دواء تجريبي أ 500 مجم",
        "دواء تجريبي ب 250 مجم",
        "دواء تجريبي ج 10 مجم",
        "فيتامين تجريبي د 1000 مجم",
        "شراب تجريبي هـ 120 مل",
    ]
    history = pd.DataFrame([
        [_ago(75), "مورد تجريبي أ", items[0], 55.0, 10.0, 49.5],
        [_ago(48), "مورد تجريبي أ", items[0], 56.0, 10.0, 50.4],
        [_ago(21), "مورد تجريبي ب", items[0], 56.0, 14.0, 48.2],
        [_ago(6),  "مورد تجريبي أ", items[0], 58.0, 10.0, 52.2],
        [_ago(60), "مورد تجريبي ب", items[1], 32.0, 8.0, 29.4],
        [_ago(15), "مورد تجريبي ب", items[1], 33.5, 8.0, 30.8],
        [_ago(30), "مورد تجريبي أ", items[2], 90.0, 15.0, 76.5],
        [_ago(8),  "مورد تجريبي أ", items[2], 94.0, 15.0, 79.9],
        [_ago(40), "مورد تجريبي ب", items[3], 120.0, 5.0, 114.0],
        [_ago(12), "مورد تجريبي ب", items[3], 120.0, 7.0, 111.6],
        [_ago(25), "مورد تجريبي أ", items[4], 27.0, 10.0, 24.3],
        [_ago(4),  "مورد تجريبي أ", items[4], 28.5, 10.0, 25.7],
    ], columns=HIST_COLS)
    stock = pd.DataFrame([
        [items[0], 6,   "", "", "شركة تجريبية واحد", "رف أ1", 10.0, 10.0, "", 312.0,   6,   "", 20, 90],
        [items[1], 45,  "", "", "شركة تجريبية واحد", "رف أ2", 8.0,  8.0,  "", 1386.0,  45,  "", 15, 30],
        [items[2], 30,  "", "", "شركة تجريبية اتنين", "رف ب1", 15.0, 15.0, "", 2397.0,  30,  "", 10, 12],
        [items[3], 100, "", "DEMO-1", "شركة تجريبية اتنين", "رف ب2", 5.0,  5.0,  "", 11160.0, 100, "", 25, 20],
        [items[4], 3,   "", "", "شركة تجريبية واحد", "رف أ3", 10.0, 10.0, "", 77.1,    3,   "", 12, 60],
        [items[3], 0,   "", "DEMO-2", "شركة تجريبية اتنين", "رف ب2", 5.0,  5.0,  "", 0.0, 0, "", 25, 20],  # v105: synthetic duplicate code (to demo the merge)
    ], columns=STOCK_SHEET_COLS)
    batches = pd.DataFrame([
        [items[0], "DEMO-B1", str(_t + _dtd.timedelta(days=45)), 6],
        [items[1], "DEMO-B2", str(_t + _dtd.timedelta(days=400)), 45],
        [items[4], "DEMO-B3", str(_t + _dtd.timedelta(days=30)), 3],
    ], columns=BATCH_SHEET_COLS)
    discounts = pd.DataFrame([
        [items[0], "شركة تجريبية واحد", 10.0, 0.0, "بيانات تجريبية"],
        [items[1], "شركة تجريبية واحد", 8.0,  0.0, "بيانات تجريبية"],
        [items[2], "شركة تجريبية اتنين", 15.0, 0.0, "بيانات تجريبية"],
        [items[3], "شركة تجريبية اتنين", 5.0,  0.0, "بيانات تجريبية"],
        [items[4], "شركة تجريبية واحد", 10.0, 0.0, "بيانات تجريبية"],
    ], columns=DISCOUNT_COLS)
    public = pd.DataFrame([
        [items[0], "", "شركة تجريبية واحد", 65.0, 60.0, "مادة فعالة تجريبية أ", "", "20 قرص", "أدوية تجريبية", "", ""],
        [items[1], "", "شركة تجريبية واحد", 38.0, 38.0, "مادة فعالة تجريبية ب", "", "24 قرص", "أدوية تجريبية", "", ""],
        [items[2], "", "شركة تجريبية اتنين", 105.0, 99.0, "مادة فعالة تجريبية ج", "", "10 قرص", "أدوية تجريبية", "", ""],
        [items[3], "", "شركة تجريبية اتنين", 135.0, 135.0, "فيتامين تجريبي", "", "30 قرص", "فيتامينات تجريبية", "", ""],
        [items[4], "", "شركة تجريبية واحد", 24.0, 30.0, "مادة فعالة تجريبية هـ", "", "120 مل", "أدوية تجريبية", "", ""],
    ], columns=PUBLIC_COLS)
    suppliers = pd.DataFrame([
        ["مورد تجريبي أ", 3],
        ["مورد تجريبي ب", 5],
    ], columns=SUPPLIER_COLS)
    offer_log = pd.DataFrame([
        [_ago(21), "مورد تجريبي أ", 12],
        [_ago(6),  "مورد تجريبي ب", 8],
        [_ago(2),  "مورد تجريبي أ", 15],
    ], columns=OFFER_LOG_COLS)
    counts = pd.DataFrame([
        [_ago(9), items[1], 47, 45, -2],
        [_ago(9), items[3], 100, 100, 0],
    ], columns=COUNT_COLS)
    returns = pd.DataFrame([
        [_ago(14), items[0], "مورد تجريبي أ", 2, "مرتجع", "قرب انتهاء (تجريبي)", "تم"],
    ], columns=RETURNS_SHEET_COLS)
    return {"links": {}, "history": history, "suppliers": suppliers,
            "settings": {"buyer": "صيدلية تجريبية", "cover_days": 45, "min_months": 6,
                         "lead_days": 7, "safety_days": 7},
            "discounts": discounts, "public": public, "public_src": None, "item_disc": None,
            "reference": None, "stock": stock, "batches": batches, "returns": returns,
            "cofix": None, "approved": None, "orders": None, "announcements": None,
            "controlled": None, "recv": None, "ibarc": None, "reasons": None,
            "offer_log": offer_log, "counts": counts}


def make_demo_offers():
    """عرضين تجريبيين لشاشة المقارنة (نفس شكل خرج parse_excel). أسماء وهمية صراحة. Never raises."""
    try:
        md = make_demo_data()
        pub = md["public"]
        rows_a, rows_b = [], []
        da = [12, 10, 14, 8, 15]
        db = [10, 13, 12, 11, 14]
        for i, (_, r) in enumerate(pub.iterrows()):
            item = str(r["الصنف"]).strip()
            ppub = num(r.get("سعر الجمهور")) or 0
            if not ppub:
                continue
            for rows, ds, sup in ((rows_a, da, "مورد تجريبي أ"), (rows_b, db, "مورد تجريبي ب")):
                d = ds[i % len(ds)]
                rows.append(dict(item=item, supplier=sup, price=round(ppub * (1 - d / 100.0), 1),
                                 discount=d, min_qty=0, expiry=None, batch="",
                                 bonus=("10+1" if (i == 1 and sup.endswith("أ")) else "")))
        return [{"key": "عرض تجريبي 1.xlsx", "guess": "مورد تجريبي أ", "rows": rows_a},
                {"key": "عرض تجريبي 2.xlsx", "guess": "مورد تجريبي ب", "rows": rows_b}]
    except Exception:
        return []


# ---------- v74: استوديو التقارير — مسودات من بياناته هو بس، مش للنشر المباشر ----------
def market_pulse_data(item_disc=None, discounts=None, public=None, top_n=5):
    """أعلى أصنافه أساسيًا من بياناته هو (أساسي الأصناف المتعلم أولًا، ولو مفيش: خصومات الأصناف)،
    مع سعر صيدلي تقريبي = جمهور × (1 − أساسي) لما سعر الجمهور معروف. Fail-closed:
    يرجع (rows, coverage) وrows فاضية لو مفيش مصدر. coverage بيوصف المصدر والتغطية بالظبط."""
    src = None
    dcol = None
    if item_disc is not None and len(item_disc) and "أساسي % (متعلم)" in item_disc.columns:
        src, dcol = "أساسي الأصناف (متعلم من عروضك وفواتيرك)", "أساسي % (متعلم)"
    elif discounts is not None and len(discounts) and "أساسي %" in discounts.columns:
        src, dcol = "خصومات الأصناف (المدخلة في ملفك)", "أساسي %"
    if src is None:
        return [], ""
    d = item_disc if "متعلم" in dcol else discounts
    d = d.copy()
    d["_d"] = _pn(d[dcol], errors="coerce")
    d = d[d["_d"].notna() & (d["_d"] > 0)]
    if not len(d):
        return [], ""
    total = len(d)
    d = d.sort_values("_d", ascending=False).head(top_n)
    pidx = public_price_index(fix_public(public)) if public is not None and len(public) else {}
    rows = []
    for _, r in d.iterrows():
        item = str(r["الصنف"]).strip()
        disc = float(r["_d"])
        v = pidx.get((_canon_fast(item), strength(item)))
        ppub = v[0] if v else None
        rows.append({"item": item, "company": str(r.get("الشركة") or "").strip(),
                     "discount": disc, "public": ppub,
                     "pharmacist": round(ppub * (1 - disc / 100.0), 2) if ppub else None})
    coverage = f"المصدر: {src} — تغطية {total} صنف من ملفك. مش مسح للسوق كله."
    return rows, coverage


def draft_market_pulse(rows, coverage, top_n=5):
    """مسودة ✅ أعلى الخصومات بصيغة جاهزة للمراجعة. النص بيتعرض للتعديل قبل أي نشر — التطبيق مش بينشر."""
    if not rows:
        return ""
    import datetime as _dtd
    day = _dtd.date.today().strftime("%Y/%m/%d")
    lines = [f"✅ أعلى الخصومات عندي النهارده {day}", ""]
    for i, r in enumerate(rows, 1):
        s = f"{i}) {r['item']}"
        if r["company"]:
            s += f" ({r['company']})"
        s += f" — أساسي {r['discount']:g}%"
        if r["pharmacist"] is not None:
            s += f" — سعر صيدلي تقريبي {r['pharmacist']:g} (جمهور {r['public']:g})"
        lines.append(s)
    lines += ["", f"📌 {coverage}", "✏️ مسودة للمراجعة قبل النشر."]
    return "\n".join(lines)


# ---------------- v101: duplicate stock names (review only, never automatic merge) ----------------
DUP_COLS = ["المجموعة", "الصنف", "الشركة", "الكود", "الباركود", "الكمية", "الحالة", "اقتراح"]

def stock_duplicates(stock, default_min=5):
    """Find stock rows that share one name. Review only: nothing is merged or deleted.
    Classes (fail-closed, a different company is NEVER treated as the same item):
      'تكرار محتمل - صفر + رصيد'  same name+company, one row has stock and the other is 0
                                   (the 0 row is probably an old code: do not reorder it blindly)
      'نفس الصنف بكودين'           same name+company, both have stock (two codes or batches)
      'شركات مختلفة'               same name, different companies (keep separate)
    Returns a DataFrame with DUP_COLS, one row per stock row inside a group. Never raises."""
    try:
        d = fix_stock_sheet(stock)
        if d is None or d.empty or "الصنف" not in d.columns:
            return pd.DataFrame(columns=DUP_COLS)
        d = d.copy()
        d["_n"] = d["الصنف"].astype(str).str.strip()
        d = d[d["_n"] != ""]
        d = d[d["_n"].duplicated(keep=False)]
        if d.empty:
            return pd.DataFrame(columns=DUP_COLS)
        rows, gid = [], 0
        for n, x in d.groupby("_n", sort=False):
            gid += 1
            q = _pn(x["الكمية"], errors="coerce").fillna(0)
            comp = x["الشركة"].astype(str).str.strip() if "الشركة" in x.columns else pd.Series([""] * len(x), index=x.index)
            if comp.nunique() > 1:
                cls, sug = "شركات مختلفة", "سيبهم منفصلين: شركة كل واحد غير التاني"
            elif (q > 0).any() and (q <= 0).any():
                cls, sug = "تكرار محتمل - صفر + رصيد", "الصفر غالبًا كود قديم: متطلبوش من غير ما تراجع. الدمج قرارك"
            elif (q > 0).all():
                cls, sug = "نفس الصنف بكودين", f"مجموع رصيدهم {q.sum():g}. احسب الطلب على المجموع وإنت تقرر تدمجهم"
            else:
                cls, sug = "تكرار محتمل - الاتنين صفر", "راجع هل الصنف لسه بيتباع قبل ما تطلبه مرتين"
            for i, r in x.iterrows():
                rows.append({"المجموعة": gid, "الصنف": r["_n"], "الشركة": str(r.get("الشركة", "") or ""),
                             "الكود": str(r.get("الكود", "") or ""), "الباركود": str(r.get("باركود", r.get("الباركود", "")) or ""),
                             "الكمية": float(q.loc[i]), "الحالة": cls, "اقتراح": sug})
        return pd.DataFrame(rows, columns=DUP_COLS)
    except Exception:
        return pd.DataFrame(columns=DUP_COLS)


def covered_by_twin(stock, default_min=5):
    """Names (stripped) of ZERO-stock rows whose same-name+same-company twin has stock above the default minimum:
    the item is not really missing. Used to flag, never to delete."""
    out = set()
    try:
        dup = stock_duplicates(stock)
        if dup.empty:
            return out
        for _, g in dup[dup["الحالة"] == "تكرار محتمل - صفر + رصيد"].groupby("المجموعة"):
            if (g["الكمية"] > default_min).any():
                out.add(str(g["الصنف"].iloc[0]))
    except Exception:
        pass
    return out


# ---------------- v102: unified order (missing -> offers on the SAME pack -> one draft per supplier) ----------------
UORDER_COLS = ["الصنف", "الكمية", "مصدر الكمية", "أرخص مورد", "صافي الوحدة", "البونص", "الشهور للصلاحية",
              "حد أدنى للمورد", "عدد العروض", "مصدر العرض", "وقت العرض", "الحالة", "تنبيه"]

def unified_order_lines(so, offers, today=None, min_months=6, offers_seen_at="", stock_asof=None,
                        default_min_note=True, max_stock_age_days=3):
    """Join the suggested order (missing items) with offers ON THE SAME PACK.
    Principles: no invented quantity (the quantity is the suggested-order estimate and says so),
    every line carries its source file and the time the offer was read, same pack = exact match only
    (an approximate match is reported as 'تقريبي - مش مختار' and never picked), short-dated offers are
    skipped, a line below the supplier minimum is flagged not changed. Returns a DataFrame with UORDER_COLS. Never raises."""
    try:
        today = today or dt.date.today()
        if so is None or len(so) == 0:
            return pd.DataFrame(columns=UORDER_COLS)
        rows_in = [dict(o) for o in (offers or []) if o.get("item") and o.get("price") is not None]
        idx = build_match_index([o["item"] for o in rows_in]) if rows_in else None
        by_item = {}
        for o in rows_in:
            by_item.setdefault(str(o["item"]), []).append(o)
        stale = ""
        if stock_asof is not None:
            try:
                age = (today - stock_asof).days
                if age > max_stock_age_days:
                    stale = f"المخزون عمره {age} يوم: حدّثه قبل ما تبعت"
            except Exception:
                pass
        out = []
        for _, r in so.iterrows():
            name = str(r["الصنف"])
            _q0 = _pn(r["الكمية المقترحة"], errors="coerce")
            qty = int(_q0) if pd.notna(_q0) else float("nan")
            src_q = ((("تقدير: " + str(r.get("أساس الكمية", "")) ) if str(r.get("أساس الكمية", "")).startswith("مبيعات") else "تقدير: الحد الأدنى×2 − الرصيد (الحد من ملفك)") if pd.notna(_q0)
                     else "مفيش أساس للكمية (مفيش حد أدنى ولا مبيعات): اكتبها بنفسك")
            line = {"الصنف": name, "الكمية": qty, "مصدر الكمية": src_q, "أرخص مورد": "", "صافي الوحدة": None, "البونص": "",
                    "الشهور للصلاحية": None, "حد أدنى للمورد": None, "عدد العروض": 0, "مصدر العرض": "", "وقت العرض": "",
                    "الحالة": "مفيش عرض على نفس العبوة", "تنبيه": stale}
            warn = [stale] if stale else []
            twin = str(r.get("🔁 كود تاني", "") or "")
            if twin:
                warn.append(twin)
            if idx is not None:
                hit, note = fast_match(name, idx)
                if hit and not note:
                    cands = []
                    for o in by_item.get(str(hit), []):
                        net = round(float(o["price"]) * (1 - float(o.get("discount") or 0) / 100), 2)
                        bn = parse_bonus(o.get("bonus"))
                        if bn != (0, 0, 0):
                            net = round(net * _bonus_factor(bn), 2)
                        e = o.get("expiry")
                        ml = round((e - today).days / 30.4, 1) if e else None
                        cands.append((net, o, ml, bool(e and ml < min_months)))
                    ok = [c for c in cands if not c[3]]
                    line["عدد العروض"] = len(cands)
                    if cands and not ok:
                        line["الحالة"] = "كل العروض قريبة الانتهاء"
                        warn.append(f"{len(cands)} عرض اتستبعد لقرب الانتهاء")
                    elif ok:
                        net, o, ml, _sd = sorted(ok, key=lambda c: c[0])[0]
                        line.update({"أرخص مورد": str(o.get("supplier", "")), "صافي الوحدة": net,
                                     "البونص": str(o.get("bonus") or ""), "الشهور للصلاحية": ml,
                                     "حد أدنى للمورد": (o.get("min_qty") or None),
                                     "مصدر العرض": str(o.get("source", o.get("supplier", ""))), "وقت العرض": offers_seen_at,
                                     "الحالة": "فيه عرض"})
                        if o.get("min_qty") and pd.notna(qty) and qty < float(o["min_qty"]):
                            warn.append(f"أقل من الحد الأدنى للمورد ({int(float(o['min_qty']))})")
                        if len(cands) > len(ok):
                            warn.append(f"{len(cands) - len(ok)} عرض اتستبعد لقرب الانتهاء")
                elif hit and note:
                    line["الحالة"] = "عرض تقريبي - مش مختار"
                    warn.append("فيه اسم قريب في العروض بس مش نفس العبوة بالظبط: راجعه بإيدك")
            line["تنبيه"] = " | ".join(w for w in warn if w)
            out.append(line)
        return pd.DataFrame(out, columns=UORDER_COLS)
    except Exception:
        return pd.DataFrame(columns=UORDER_COLS)


def unified_order_drafts(lines, buyer=""):
    """Per-supplier DRAFT messages from lines the user approved (rows with 'اعتمد' True and qty > 0 and a price).
    Draft only: the user reviews and sends. Nothing is sent, no supplier is contacted."""
    try:
        if lines is None or len(lines) == 0:
            return []
        d = lines[(lines.get("اعتمد", False) == True) & (lines["الكمية"] > 0) & (lines["أرخص مورد"] != "") & lines["صافي الوحدة"].notna()]
        cmp_like = pd.DataFrame({"الصنف": d["الصنف"], "أرخص مورد": d["أرخص مورد"], "السعر بعد الخصم": d["صافي الوحدة"],
                                 "الكمية المقترحة": d["الكمية"], "حد أدنى عند الأرخص": d["حد أدنى للمورد"]})
        return build_order_messages(cmp_like, buyer) if len(cmp_like) else []
    except Exception:
        return []


# ---------------- v103: safe duplicate merge (preview -> apply on a COPY -> undo) ----------------
MERGE_SAFE = ("تكرار محتمل - صفر + رصيد", "نفس الصنف بكودين")
MERGE_LOG_COLS = ["الصنف", "الشركة", "الكود المحتفظ به", "أكواد اتدمجت (مرجع)", "رصيد قبل", "رصيد بعد", "الحالة"]

def merge_stock_duplicates(stock, classes=MERGE_SAFE, apply=False):
    """Merge same-name + SAME-company duplicate stock rows. Only the classes in `classes` are touched
    (different companies and both-zero groups never are). The kept row is the one with the largest stock;
    its quantity becomes the sum, and the other codes are kept in the column 'أكواد قديمة (مرجع)'.
    apply=False returns only the preview log. apply=True returns (merged_copy, log). The input is never changed,
    so undo = keep the original. Never raises: on error returns the original untouched."""
    try:
        base = fix_stock_sheet(stock)
        dup = stock_duplicates(stock)
        if base is None or base.empty or dup.empty:
            return (stock, pd.DataFrame(columns=MERGE_LOG_COLS)) if apply else pd.DataFrame(columns=MERGE_LOG_COLS)
        base = base.copy()
        base["_n"] = base["الصنف"].astype(str).str.strip()
        qn = _pn(base["الكمية"], errors="coerce").fillna(0)
        drop, log = [], []
        if "أكواد قديمة (مرجع)" not in base.columns:
            base["أكواد قديمة (مرجع)"] = ""
        for gid, g in dup[dup["الحالة"].isin(classes)].groupby("المجموعة"):
            name = str(g["الصنف"].iloc[0])
            idx = base.index[base["_n"] == name]
            if len(idx) < 2:
                continue
            comp = base.loc[idx, "الشركة"].astype(str).str.strip() if "الشركة" in base.columns else pd.Series([""] * len(idx), index=idx)
            if comp.nunique() > 1:
                continue
            keep = qn.loc[idx].idxmax()
            others = [i for i in idx if i != keep]
            codes = [str(base.at[i, "الكود"]) for i in others] if "الكود" in base.columns else []
            before = float(qn.loc[idx].sum())
            if apply:
                base.at[keep, "الكمية"] = before
                base.at[keep, "أكواد قديمة (مرجع)"] = ", ".join(c for c in codes if c)
                drop += others
            log.append({"الصنف": name, "الشركة": str(comp.iloc[0]), "الكود المحتفظ به": str(base.at[keep, "الكود"]) if "الكود" in base.columns else "",
                        "أكواد اتدمجت (مرجع)": ", ".join(c for c in codes if c), "رصيد قبل": f"{', '.join(f'{qn.at[i]:g}' for i in idx)}",
                        "رصيد بعد": before, "الحالة": g["الحالة"].iloc[0]})
        lg = pd.DataFrame(log, columns=MERGE_LOG_COLS)
        if not apply:
            return lg
        out = base.drop(index=drop).drop(columns=["_n"]).reset_index(drop=True)
        return out, lg
    except Exception:
        return (stock, pd.DataFrame(columns=MERGE_LOG_COLS)) if apply else pd.DataFrame(columns=MERGE_LOG_COLS)


# ---------------- v112: generic sales import (item / qty / month), fail-closed linking + data coverage ----------------
_SALES_ITEM = ("اسم الصنف", "إسم الصنف", "اسم الدواء", "الصنف", "صنف", "بيان", "item", "name", "product", "drug")
_SALES_QTY = ("الكمية المباعة", "كمية مباعة", "مباع", "مبيعات", "المبيعات", "الكمية", "كمية", "عدد", "sold", "sales", "qty", "quantity", "units")
_SALES_MONTH = ("الشهر", "شهر", "month", "التاريخ", "تاريخ", "date", "period")
_SALES_CO = ("الشركة", "شركة", "company", "manufacturer", "المصنع")


def parse_sales_table(raw):
    """Read a plain sales table (any column order/names): item, sold quantity, optional month/date,
    optional company. Returns (df, info). df columns: الصنف, الكمية المباعة, الشهر, الشركة (empty when absent).
    Fail-closed: if item or quantity column cannot be found, df is None and info['error'] says why. Never raises."""
    try:
        if raw is None or len(raw) == 0:
            return None, {"error": "الملف فاضي"}
        d = raw.copy()
        cols = [str(c).strip() for c in d.columns]
        d.columns = cols
        def pick(words, exclude=()):
            for w in words:
                for c in cols:
                    if c in exclude: continue
                    if w in norm(c).lower() or w in c:
                        return c
            return None
        ci = pick(_SALES_ITEM)
        used = {ci} if ci else set()
        cq = pick(_SALES_QTY, used)
        used |= {cq} if cq else set()
        cm = pick(_SALES_MONTH, used)
        used |= {cm} if cm else set()
        cc = pick(_SALES_CO, used)
        if not ci or not cq:
            return None, {"error": "مش لاقي عمود اسم الصنف أو الكمية المباعة. اسمّي العمودين «الصنف» و«الكمية المباعة» وارفع تاني.", "columns": cols}
        out = pd.DataFrame({
            "الصنف": d[ci].astype(str).str.strip(),
            "الكمية المباعة": _tonum(d[cq]),
            "الشهر": "",
            "الشركة": d[cc].fillna("").astype(str).str.strip() if cc else "",
        })
        if cm:
            _iso = d[cm].astype(str).str.match(r"^\d{4}-\d{1,2}(-\d{1,2})?")
            _m = pd.Series(pd.NaT, index=d.index, dtype="datetime64[ns]")
            if _iso.any():
                _m[_iso] = pd.to_datetime(d[cm][_iso].astype(str).str[:10], errors="coerce")
            if (~_iso).any():
                _m[~_iso] = _pdt(d[cm][~_iso])
            out["الشهر"] = [x.strftime("%Y-%m") if pd.notna(x) else str(v).strip() for x, v in zip(_m, d[cm])]
        bad = int(out["الكمية المباعة"].isna().sum())
        out = out[(out["الصنف"] != "") & (out["الصنف"].str.lower() != "nan") & out["الكمية المباعة"].notna() & (out["الكمية المباعة"] > 0)]
        return out.reset_index(drop=True), {"item_col": ci, "qty_col": cq, "month_col": cm, "company_col": cc,
                                            "rows": len(out), "skipped_bad_qty": bad,
                                            "months": sorted({m for m in out["الشهر"] if m})}
    except Exception as e:
        return None, {"error": "الملف مش مفهوم: " + str(e)[:60]}


def apply_sales_to_stock(stock, sales):
    """Link sales rows to stock rows and write the monthly average into مبيعات الشهر.
    Fail-closed: a sales name links only when exactly ONE stock row has the same canonical name AND
    approx_ok on strength/letters (and the same company when the sales row carries one). Zero rows ->
    'unmatched', several rows -> 'ambiguous'; neither is guessed. Several months: monthly average =
    total / number of distinct months. Returns (new_stock, report). Never raises (on error returns stock untouched)."""
    rep = {"matched": 0, "unmatched": [], "ambiguous": [], "months": 0, "stock_rows": 0, "rows_written": 0}
    try:
        if stock is None or len(stock) == 0 or sales is None or len(sales) == 0:
            return stock, rep
        d = stock.copy()
        if "مبيعات الشهر" not in d.columns:
            d["مبيعات الشهر"] = float("nan")
        d["مبيعات الشهر"] = _pn(d["مبيعات الشهر"], errors="coerce")
        rep["stock_rows"] = len(d)
        months = {m for m in sales["الشهر"] if m}
        nm = max(len(months), 1)
        rep["months"] = nm
        by = {}
        for i, (nm_, dn) in enumerate(zip(d["الصنف"].astype(str), d["الصنف في القاموس"].astype(str) if "الصنف في القاموس" in d.columns else [""] * len(d))):
            for nme in {nm_, dn}:
                if nme and nme.lower() != "nan":
                    by.setdefault(canon(nme), set()).add(i)
        agg = sales.groupby([sales["الصنف"], sales["الشركة"]], dropna=False)["الكمية المباعة"].sum().reset_index()
        idx = list(d.index)
        for _, r in agg.iterrows():
            nme, co, tot = str(r["الصنف"]), str(r["الشركة"] or "").strip(), float(r["الكمية المباعة"])
            cand = [i for i in by.get(canon(nme), set())
                    if approx_ok(nme, str(d["الصنف"].iloc[i])) or (("الصنف في القاموس" in d.columns) and approx_ok(nme, str(d["الصنف في القاموس"].iloc[i])))]
            if co:
                cand = [i for i in cand if _co_norm(str(d["الشركة"].iloc[i])) == _co_norm(co)]
            if len(cand) == 1:
                d.iloc[cand[0], d.columns.get_loc("مبيعات الشهر")] = round(tot / nm, 2)
                rep["matched"] += 1
                rep["rows_written"] += 1
            elif len(cand) == 0:
                rep["unmatched"].append(nme)
            else:
                rep["ambiguous"].append(nme)
        return d, rep
    except Exception:
        return stock, rep


def data_coverage(md):
    """What the loaded بياناتي can and cannot support, in plain counts. One row per section:
    (القسم, الحالة, التفاصيل). Counts only, no guesses. Never raises."""
    rows = []
    try:
        md = md or {}
        def n(k):
            v = md.get(k)
            return 0 if v is None else len(v)
        st_ = md.get("stock")
        ns = 0 if st_ is None else len(st_)
        rows.append(("المخزون", "✅" if ns else "❌", f"{ns:,} صنف" if ns else "مفيش شيت مخزون: من غيره مفيش طلب مقترح ولا تنبيه نواقص"))
        if ns:
            def cnt(c):
                return int((_pn(st_[c], errors="coerce").fillna(0) > 0).sum()) if c in st_.columns else 0
            z = int((_pn(st_["الكمية"], errors="coerce").fillna(0) <= 0).sum()) if "الكمية" in st_.columns else 0
            rows.append(("رصيد صفر", "ℹ️", f"{z:,} من {ns:,}"))
            cs, cmn = cnt("مبيعات الشهر"), cnt("الحد الأدنى")
            rows.append(("مبيعات الشهر", "✅" if cs else "⚠️", f"{cs:,} صنف عليه مبيعات" if cs else "فاضية: مفيش كمية مقترحة من المبيعات (ارفع ملف مبيعات)"))
            rows.append(("الحد الأدنى", "✅" if cmn else "⚠️", f"{cmn:,} صنف له حد" if cmn else "فاضي: الكمية المقترحة فاضية وإنت اللي بتكتبها"))
        for k, label, miss in (("history", "سجل الأسعار", "فاضي: مفيش اتجاه أسعار"), ("batches", "التشغيلات والصلاحيات", "فاضية: مفيش تنبيه صلاحية"),
                               ("suppliers", "الموردين", "فاضي"), ("public", "أسعار الجمهور", "فاضية"), ("reference", "مرجع الأصناف", "فاضي")):
            c = n(k)
            rows.append((label, "✅" if c else "⚠️", f"{c:,} صف" if c else miss))
    except Exception:
        pass
    return pd.DataFrame(rows, columns=["القسم", "الحالة", "التفاصيل"])


# ---------------- v115: order -> partial receipt -> batch/expiry -> invoice chain (same PO number) ----------------
CHAIN_COLS = ["نوع", "رقم الطلب", "الصنف", "الكمية", "العبوة", "الباتش", "الصلاحية", "التاريخ", "سعر الوحدة", "المورد"]
CHAIN_KINDS = ["طلب", "استلام", "فاتورة"]

def fix_chain(df):
    """Normalize the chain sheet. Never raises. Rows with an unknown kind or empty item/PO are dropped."""
    if df is None or len(df) == 0:
        return pd.DataFrame(columns=CHAIN_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in CHAIN_COLS:
        if c not in d.columns: d[c] = ""
    d = d[CHAIN_COLS]
    for c in ("نوع", "رقم الطلب", "الصنف", "العبوة", "الباتش", "الصلاحية", "التاريخ", "المورد"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    for c in ("الكمية", "سعر الوحدة"):
        d[c] = _tonum(d[c])
    d = d[d["نوع"].isin(CHAIN_KINDS) & (d["رقم الطلب"] != "") & (d["الصنف"] != "")]
    return d.reset_index(drop=True)

def chain_add(df, rows):
    """Append rows once: an identical row (kind, PO, item, qty, batch, expiry, date, pack) is skipped
    (save-once rule: pressing save twice never doubles a receipt). Returns (new_df, added, skipped)."""
    base = fix_chain(df)
    new = fix_chain(pd.DataFrame(rows))
    key = lambda x: (x["نوع"], x["رقم الطلب"], x["الصنف"], x["الكمية"], x["الباتش"], x["الصلاحية"], x["التاريخ"], x["العبوة"])
    seen = {key(r) for _, r in base.iterrows()}
    keep = []; edited = 0
    for _, r in new.iterrows():
        k = key(r)
        if k in seen: continue
        if r["نوع"] == "طلب":
            # same PO + item order line re-entered with a new qty: edit that line, do not add a second one (v144, تقدير)
            _m = (base["نوع"] == "طلب") & (base["رقم الطلب"] == r["رقم الطلب"]) & (base["الصنف"] == r["الصنف"])
            if _m.any():
                base = base.copy(); base.loc[_m, "الكمية"] = r["الكمية"]
                if "سعر الوحدة" in base.columns and float(_pn(pd.Series([r.get("سعر الوحدة", 0)]), errors="coerce").fillna(0).iloc[0]) > 0:
                    base.loc[_m, "سعر الوحدة"] = r["سعر الوحدة"]
                seen.add(k); edited += 1; continue
        seen.add(k); keep.append(r)
    added = len(keep) + edited
    out = pd.concat([base, pd.DataFrame(keep)], ignore_index=True) if keep else base
    return out, added, len(new) - added

def lots_from_receipts(chain, batches):
    """Receipts with a batch and a valid expiry become rows in the batch sheet so FEFO and recall see them.
    Fail-closed: a (item, batch) that already exists in the sheet is skipped (never double-counted),
    conflicting expiries for one lot are skipped, receipts without batch/expiry/qty are skipped.
    Returns (new_batches, added, notes)."""
    ch = fix_chain(chain); base = fix_batch_sheet(batches)
    notes = []
    r = ch[ch["نوع"] == "استلام"]
    if r.empty: return base, 0, ["مفيش استلام مسجل"]
    have = {(_exact_key(a), _exact_key(b)) for a, b in zip(base["الصنف"], base["الباتش"])}
    rows = []; skipped_exist = skipped_bad = skipped_conf = 0
    for (it, bt), g in r.groupby(["الصنف", "الباتش"], sort=False):
        bt = str(bt).strip()
        ex = pd.to_datetime(g["الصلاحية"], errors="coerce")
        q = float(_pn(g["الكمية"], errors="coerce").fillna(0).sum())
        if not bt or ex.isna().all() or q <= 0:
            skipped_bad += 1; continue
        exs = sorted({e.strftime("%Y-%m-%d") for e in ex.dropna()})
        if len(exs) > 1:
            skipped_conf += 1; continue
        if (_exact_key(it), _exact_key(bt)) in have:
            skipped_exist += 1; continue
        rows.append({"الصنف": it, "الباتش": bt, "تاريخ انتهاء الصلاحية": exs[0], "الكمية": q})
    if skipped_exist: notes.append(f"{skipped_exist} تشغيلة موجودة في الشيت أصلا: ما اتعدلتش")
    if skipped_bad: notes.append(f"{skipped_bad} استلام من غير باتش أو صلاحية أو كمية: ما اتضافش")
    if skipped_conf: notes.append(f"{skipped_conf} تشغيلة بصلاحيتين مختلفتين: ما اتضافتش")
    if not rows: return base, 0, notes
    return fix_batch_sheet(pd.concat([base, pd.DataFrame(rows)], ignore_index=True)), len(rows), notes

def chain_match(df, today=None, expected_days=7, min_shelf_days=90):
    """Three-way match per (PO, item): ordered vs received vs invoiced. Counts only, no guesses.
    Statuses (all that apply, joined): تمام / استلام جزئي (ناقص N) / متأخر / استلام زيادة /
    فاتورة أكبر من المستلم / فاتورة بدون استلام / استلام بدون طلب / عبوة مختلفة /
    استلام من غير باتش أو صلاحية / صلاحية قصيرة. A late flag needs the order date (or a
    'تاريخ' on the order row) and compares to expected_days (default 7 = تقدير, adjustable)."""
    import datetime as _dt
    d = fix_chain(df)
    cols = ["رقم الطلب", "الصنف", "مطلوب", "مستلم", "مفوتر", "الحالة"]
    if d.empty:
        return pd.DataFrame(columns=cols)
    t = today or _dt.date.today()
    rows = []
    for (po, it), g in d.groupby(["رقم الطلب", "الصنف"], sort=False):
        o = g[g["نوع"] == "طلب"]; r = g[g["نوع"] == "استلام"]; v = g[g["نوع"] == "فاتورة"]
        qo = float(o["الكمية"].sum()) if len(o) else None
        qr = float(r["الكمية"].sum()) if len(r) else 0.0
        qv = float(v["الكمية"].sum()) if len(v) else 0.0
        fl = []
        if qo is None:
            fl.append("استلام بدون طلب" if len(r) else "فاتورة بدون طلب")
        else:
            if len(r) and qr < qo: fl.append(f"استلام جزئي (ناقص {qo - qr:g})")
            if not len(r) and not len(v): fl.append(f"لسه مستني الاستلام ({qo:g})")
            if qr > qo: fl.append(f"استلام زيادة ({qr - qo:g})")
            if not len(r) and len(v): pass
            od = pd.to_datetime(o["التاريخ"].iloc[0], errors="coerce")
            if qr < qo and pd.notna(od) and (t - od.date()).days > expected_days:
                fl.append(f"متأخر {(t - od.date()).days - expected_days} يوم")
        if len(v) and qv > qr:
            fl.append("فاتورة بدون استلام" if not len(r) else f"فاتورة أكبر من المستلم ({qv - qr:g})")
        _po = _pn(o["سعر الوحدة"], errors="coerce"); _po = _po[_po > 0]
        _pv = _pn(v["سعر الوحدة"], errors="coerce"); _pv = _pv[_pv > 0]
        if len(_po) and len(_pv):
            _a, _b = float(_po.iloc[-1]), float(_pv.iloc[-1])
            if abs(_b - _a) / _a * 100 >= 0.5:
                fl.append("سعر الفاتورة %s من الطلب (%+.1f%%)" % ("أعلى" if _b > _a else "أقل", (_b - _a) / _a * 100))
        packs = {p for p in list(o["العبوة"]) + list(r["العبوة"]) + list(v["العبوة"]) if str(p).strip()}
        if len(packs) > 1: fl.append("عبوة مختلفة: " + " / ".join(sorted(packs)))
        if len(r) and ((r["الباتش"] == "") | (r["الصلاحية"] == "")).any():
            fl.append("استلام من غير باتش أو صلاحية")
        for ex in r["الصلاحية"]:
            e = pd.to_datetime(ex, errors="coerce")
            if pd.notna(e) and (e.date() - t).days < min_shelf_days:
                fl.append("صلاحية قصيرة"); break
        rows.append({"رقم الطلب": po, "الصنف": it, "مطلوب": qo, "مستلم": qr, "مفوتر": qv,
                     "الحالة": "✅ تمام" if not fl else "⚠️ " + "، ".join(fl)})
    return pd.DataFrame(rows, columns=cols)


# ---------------- v116: quality indicators (days of cover, count accuracy, FEFO, supplier fill/OTIF, reorder point) ----------------
def _exact_key(s):
    """Fail-closed name key for chain/batch links: exact text after whitespace normalization (canon() drops standalone letters)."""
    return re.sub(r"\s+", " ", str(s or "")).strip()

def days_of_cover(stock, threshold_days=14):
    """Days of cover = on-hand / (monthly sales / 30). Only items with a real positive monthly sales figure
    are scored; items without are COUNTED as 'no data', never guessed. Returns (table, n_no_data) where the table
    holds items at or below threshold_days, lowest first."""
    cols = ["الصنف", "الشركة", "الكمية الحالية", "مبيعات الشهر", "أيام التغطية"]
    if stock is None or len(stock) == 0:
        return pd.DataFrame(columns=cols), 0
    d = fix_stock_sheet(stock)
    if d.empty or "مبيعات الشهر" not in d.columns:
        return pd.DataFrame(columns=cols), int(len(d))
    sales = _pn(d["مبيعات الشهر"], errors="coerce")
    oh = _pn(d["الكمية"], errors="coerce").fillna(0)
    ok = sales.notna() & (sales > 0)
    out = pd.DataFrame({"الصنف": stock_display_names(d), "الشركة": d["الشركة"], "الكمية الحالية": oh,
                        "مبيعات الشهر": sales, "أيام التغطية": (oh / (sales / 30.0)).round(1)})[ok]
    out = out[out["أيام التغطية"] <= float(threshold_days)].sort_values("أيام التغطية").reset_index(drop=True)
    return out, int((~ok).sum())

def count_accuracy(counts):
    """Inventory record accuracy from the user's own count sessions: share of counted lines where الفعلي == المسجل.
    Returns dict(lines, exact, accuracy_pct|None, abs_gap_units). None when there are no counted lines."""
    c = fix_counts(counts)
    c = c[c["المسجل"].notna() & c["الفعلي"].notna()]
    if c.empty:
        return {"lines": 0, "exact": 0, "accuracy_pct": None, "abs_gap_units": 0.0}
    ex = int((c["المسجل"] == c["الفعلي"]).sum())
    return {"lines": int(len(c)), "exact": ex, "accuracy_pct": round(100.0 * ex / len(c), 1),
            "abs_gap_units": float((c["الفعلي"] - c["المسجل"]).abs().sum())}

def fefo_plan(batches, item, qty, today=None, min_shelf_days=90, holds=None):
    """First-expiry-first-out allocation for `qty` units of `item` from the batch sheet. Expired batches are
    QUARANTINED (never allocated). Batches with an unknown expiry are skipped and reported. Batches under
    min_shelf_days (تقدير) are allocated but flagged. Returns (plan_df, short_by, notes)."""
    import datetime as _dt
    t = today or _dt.date.today()
    b = fix_batch_sheet(batches)
    cols = ["الباتش", "الصلاحية", "الكمية المسحوبة", "ملاحظة"]
    notes = []
    if b.empty or not str(item or "").strip():
        return pd.DataFrame(columns=cols), float(qty or 0), ["مفيش شيت تشغيلات للصنف ده"]
    key = _exact_key(item)
    kk = _exact_key
    g = b[b["الصنف"].map(kk) == key].copy()
    if g.empty:
        return pd.DataFrame(columns=cols), float(qty or 0), ["الصنف مالوش تشغيلات مسجلة"]
    g["_e"] = pd.to_datetime(g["تاريخ انتهاء الصلاحية"], errors="coerce")
    g["_q"] = _pn(g["الكمية"], errors="coerce").fillna(0)
    unk = g[g["_e"].isna()]
    if len(unk): notes.append(f"{len(unk)} تشغيلة من غير صلاحية: ما اتحسبتش")
    exp = g[g["_e"].notna() & (g["_e"].dt.date < t)]
    if len(exp): notes.append(f"{len(exp)} تشغيلة منتهية: حجر ومش بتتصرف")
    hk = held_keys(holds)
    if hk:
        _h = g["الباتش"].map(lambda x: (key, _exact_key(x)) in hk)
        if int(_h.sum()): notes.append(f"{int(_h.sum())} تشغيلة محجوزة أو مسحوبة: مش بتتصرف")
        g = g[~_h]
    ok = g[g["_e"].notna() & (g["_e"].dt.date >= t) & (g["_q"] > 0)].sort_values("_e")
    need = float(qty or 0); rows = []
    for _, r in ok.iterrows():
        if need <= 0: break
        take = min(need, float(r["_q"])); need -= take
        days = (r["_e"].date() - t).days
        rows.append({"الباتش": r["الباتش"], "الصلاحية": r["_e"].strftime("%Y-%m-%d"), "الكمية المسحوبة": take,
                     "ملاحظة": f"صلاحية قصيرة ({days} يوم)" if days < min_shelf_days else ""})
    return pd.DataFrame(rows, columns=cols), max(need, 0.0), notes

def supplier_fill_otif(chain, expected_days=7):
    """Per-supplier fill rate (received/ordered units) and OTIF (order lines fully received within expected_days of the
    order date) from the user's own chain log. Needs the order row to carry المورد and a date. Counts only."""
    d = fix_chain(chain)
    cols = ["المورد", "سطور الطلب", "نسبة التوريد %", "OTIF %"]
    if d.empty:
        return pd.DataFrame(columns=cols)
    rows = []
    o = d[(d["نوع"] == "طلب") & (d["المورد"] != "")]
    for sup, go in o.groupby("المورد"):
        ordered = rcv = full = ontime = 0.0; n = 0
        for _, r in go.iterrows():
            rr = d[(d["نوع"] == "استلام") & (d["رقم الطلب"] == r["رقم الطلب"]) & (d["الصنف"] == r["الصنف"])]
            q = float(r["الكمية"] or 0)
            if q <= 0: continue
            n += 1; ordered += q; got = float(rr["الكمية"].sum()) if len(rr) else 0.0
            rcv += min(got, q)
            od = pd.to_datetime(r["التاريخ"], errors="coerce")
            last = pd.to_datetime(rr["التاريخ"], errors="coerce").max() if len(rr) else pd.NaT
            if got >= q and pd.notna(od) and pd.notna(last) and (last - od).days <= expected_days:
                ontime += 1
        if n:
            rows.append({"المورد": sup, "سطور الطلب": n, "نسبة التوريد %": round(100 * rcv / ordered, 1),
                         "OTIF %": round(100 * ontime / n, 1)})
    return pd.DataFrame(rows, columns=cols)

def reorder_point_plan(stock, chain=None, lead_days=7, safety_days=7):
    """Reorder point = daily sales x (lead + safety days). Inventory position = on-hand + OPEN order units
    (ordered minus received on the chain log). An item is flagged when position <= point. Only items with a real
    monthly sales figure are scored; the rest are counted as no data. Returns (table, n_no_data)."""
    cols = ["الصنف", "الكمية الحالية", "طلبات مفتوحة", "الموقف", "نقطة الطلب", "الكمية المقترحة"]
    if stock is None or len(stock) == 0:
        return pd.DataFrame(columns=cols), 0
    d = fix_stock_sheet(stock)
    if d.empty or "مبيعات الشهر" not in d.columns:
        return pd.DataFrame(columns=cols), int(len(d))
    sales = _pn(d["مبيعات الشهر"], errors="coerce")
    oh = _pn(d["الكمية"], errors="coerce").fillna(0)
    names = stock_display_names(d)
    openq = {}
    ch = fix_chain(chain)
    if not ch.empty:
        for (po, it), g in ch.groupby(["رقم الطلب", "الصنف"]):
            o = float(g[g["نوع"] == "طلب"]["الكمية"].sum()); r = float(g[g["نوع"] == "استلام"]["الكمية"].sum())
            if o > r:
                k = _exact_key(it)
                openq[k] = openq.get(k, 0.0) + (o - r)
    ok = sales.notna() & (sales > 0)
    rows = []
    for i in d.index[ok]:
        daily = float(sales[i]) / 30.0
        pt = daily * (float(lead_days) + float(safety_days))
        k = _exact_key(names[i])
        oq = openq.get(k, 0.0); pos = float(oh[i]) + oq
        if pos <= pt:
            rows.append({"الصنف": names[i], "الكمية الحالية": float(oh[i]), "طلبات مفتوحة": oq, "الموقف": round(pos, 1),
                         "نقطة الطلب": round(pt, 1), "الكمية المقترحة": float(max(1, round(pt * 2 - pos)))})
    out = pd.DataFrame(rows, columns=cols)
    if not out.empty: out = out.sort_values("الموقف").reset_index(drop=True)
    return out, int((~ok).sum())


# ---------------- v119: procurement assistant layer (deterministic first; a language model is optional and only rewords) ----------------
ASK2_EXAMPLES = [
    "إيه الناقص عندي؟",
    "إيه الراكد؟",
    "إيه اللي قرب ينتهي؟",
    "ليه «اسم الصنف» في الطلب؟",
    "في أسعار غريبة أو تكرار؟",
]

def parse_ask2(q):
    """Second-layer intent parser for the procurement assistant: shortage / stagnant / expiring / why_item /
    anomalies. Returns "" when nothing matches so the first-layer parser (parse_ask) keeps its answers."""
    t = _fold(norm(q).lower())
    t = re.sub(r"[\u064B-\u0652\u0670]", "", t)
    if not t:
        return ""
    if re.search(r"ليه .{0,30}(في|ف) .{0,6}(الطلب|الاقتراح)|ليه (اتطلب|اقترحت|مقترح)|سبب (الطلب|الاقتراح)", t):
        return "why_item"
    if re.search(r"غريب|شاذ|فجاه|قفز|تكرار|مكرر|اتكرر|غلط في (السعر|الكميه)", t):
        return "anomalies"
    if re.search(r"راكد|واقف ما بيتباع|مش (بيت|بتت|هيت)باع|مبيعاتو صفر|ميت", t):
        return "stagnant"
    if re.search(r"قرب (ينتهي|يخلص صلاحيته)|صلاحي|هينتهي|منتهي|هتنتهي|expir", t):
        return "expiring"
    if re.search(r"ايه الناقص|الناقص|اطلب ايه|محتاج اطلب|المفروض اطلب|هيخلص|قرب (يخلص|ينفد)|نواقص", t):
        return "shortage"
    # v171: اسأل عن البيع
    if re.search(r"(بيعت|بعت|اتباع|اتبعت).{0,25}(النهارده|اليوم|النهار)|مبيعات (النهارده|اليوم)", t):
        return "sales_today"
    if re.search(r"(اكتر|احسن|افضل).{0,15}عميل|عميل.{0,15}(اكتر|كتر)", t):
        return "top_customer"
    if re.search(r"هامش (البيع|المبيعات|الفواتير)|كسبت كام|ربح (البيع|المبيعات|الفواتير)|صافي (البيع|المبيعات|الربح)", t):
        return "sales_margin"
    if re.search(r"(اكتر|اسرع).{0,15}صنف.{0,15}(بيع|بيتباع|مبيع)|صنف بيتباع (كتير|اكتر)|اللي بيتباع (كتير|اكتر)", t):
        return "top_sold"
    if re.search(r"(اجمالي|كام|قد ايه).{0,25}(مبيعات|فواتير البيع|البيع)|مبيعاتي (كام|قد)", t):
        return "sales_total"
    return ""

def detect_anomalies(history=None, recv=None, jump_pct=25.0, qty_x=10.0):
    """Flags (never fixes): (1) price jump above jump_pct vs the previous price of the same item+supplier,
    (2) received quantity above qty_x times that item's median received quantity (needs 3+ receipts),
    (3) exact duplicate receipt rows (same date, item, supplier, quantity). Returns a list of text lines."""
    out = []
    try:
        if history is not None and len(history):
            h = history.copy()
            h["_d"] = _pdt(h["التاريخ"]); h["_p"] = _tonum(h["السعر"])
            h = h[h["_d"].notna() & h["_p"].notna() & (h["_p"] > 0)].sort_values("_d")
            for (it, sup), g in h.groupby(["الصنف", "المورد"]):
                p = g["_p"].tolist()
                if len(p) >= 2:
                    ch = (p[-1] - p[-2]) / p[-2] * 100.0
                    if abs(ch) >= jump_pct:
                        out.append(f"💲 {it} ({sup}): السعر اتغير {ch:+.0f}% (من {p[-2]:g} إلى {p[-1]:g}) في سجل الأسعار")
        if recv is not None and len(recv):
            r = fix_recv(recv)
            for it, g in r.groupby("الصنف"):
                q = g["الكمية المستلمة"].dropna()
                if len(q) >= 3:
                    med = float(q.median())
                    if med > 0 and float(q.iloc[-1]) > qty_x * med:
                        out.append(f"📦 {it}: آخر استلام {q.iloc[-1]:g} وده أكتر من {qty_x:g} أضعاف المعتاد ({med:g})")
            dup = r[r.duplicated(["التاريخ", "الصنف", "المورد", "الكمية المستلمة"], keep="first")]
            for _, x in dup.head(20).iterrows():
                out.append(f"♻️ {x['الصنف']}: استلام مكرر بنفس التاريخ والمورد والكمية ({x['التاريخ']})")
    except Exception:
        pass
    return out

def ask_smart(q, stock=None, history=None, recv=None, batches=None, chain=None, lead_days=7, safety_days=7, today=None, sales_inv=None):
    """Answer a second-layer question strictly from the user's own sheets. Returns (head, lines, suggestion) or None
    when the question is not a second-layer one. Every answer names its source and says plainly what data is missing."""
    import datetime as _dt
    intent = parse_ask2(q)
    if not intent:
        return None
    t = today or _dt.date.today()
    if intent in ("sales_today", "sales_total", "top_customer", "sales_margin", "top_sold"):
        d = fix_sales_inv(sales_inv)
        if d.empty:
            return ("بيانات ناقصة: مفيش فواتير بيع مسجلة عندك.", [], "سجّل فواتير البيع من صفحة البيع الأول، وكل الأرقام هنا من سجلك إنت.")
        dd = _inv_amounts(sales_inv)
        dd["_d"] = _pdt(dd["التاريخ"])
        if intent == "sales_today":
            n, rev, prof, no_cost = sales_totals(sales_inv, day=t)
            if n == 0:
                return ("مفيش فواتير بيع بتاريخ النهارده في سجلك.", [], "الإجمالي من فواتير البيع المسجلة بس.")
            _pt = f"{prof:g} ج.م" if prof is not None else "غير محسوب (مفيش تكلفة مسجلة)"
            lines = [f"• {n} فاتورة، إجمالي البيع {rev:g} ج.م، الربح {_pt}" + (f" (الربح من غير {no_cost} سطر مالهمش تكلفة مسجلة)" if (no_cost and prof is not None) else "")]
            return (f"مبيعات النهارده {t.isoformat()} (من سجل فواتير البيع):", lines, "")
        if intent == "sales_total":
            n, rev, prof, no_cost = sales_totals(sales_inv)
            rng = dd["_d"].dropna()
            span = f"من {rng.min().date().isoformat()} لـ {rng.max().date().isoformat()}" if len(rng) else "التواريخ مش مقروءة"
            _pt = f"{prof:g} ج.م" if prof is not None else "غير محسوب (مفيش تكلفة مسجلة)"
            lines = [f"• {n} فاتورة ({span})، إجمالي البيع {rev:g} ج.م، الربح {_pt}" + (f" (الربح من غير {no_cost} سطر مالهمش تكلفة مسجلة)" if (no_cost and prof is not None) else "")]
            return ("إجمالي المبيعات (من سجل فواتير البيع كله):", lines, "")
        if intent == "top_customer":
            g = sales_by_customer(sales_inv).head(5)
            lines = [f"• {r['العميل']}: {r['إجمالي البيع']:g} ج.م في {r['عدد الفواتير']} فاتورة، ربح {r['الربح']:g} ج.م" for _, r in g.iterrows()]
            return ("أكتر العملاء شراء (من سجل فواتير البيع):", lines, "")
        if intent == "sales_margin":
            n, rev, prof, no_cost = sales_totals(sales_inv)
            if prof is None:
                return ("هامش البيع: غير محسوب - مفيش ولا سطر فاتورة ليه تكلفة مسجلة (فشل مغلق، مش تخمين).", [], "سجّل تكلفة الشراء في سطور الفواتير علشان يتحسب الربح.")
            pct = (prof / rev * 100.0) if rev > 0 else 0.0
            lines = [f"• إجمالي البيع {rev:g} ج.م، الربح {prof:g} ج.م، الهامش {pct:.1f}%"]
            if no_cost:
                lines.append(f"• تنبيه: {no_cost} سطر مالهمش تكلفة مسجلة، فالربح ناقصهم (فشل مغلق، مش تخمين).")
            return ("هامش البيع (من سجل فواتير البيع وتكلفة الشراء المسجلة):", lines, "")
        if intent == "top_sold":
            g = sales_top_items(sales_inv, n=10)
            lines = [f"• {r['الصنف']}: {r['الكمية المباعة']:g} قطعة، بيع {r['إجمالي البيع']:g} ج.م" for _, r in g.iterrows()]
            return ("أكتر الأصناف بيعا بالكمية (من سجل فواتير البيع):", lines, "")
    if intent == "shortage":
        if stock is None or len(stock) == 0:
            return ("بيانات ناقصة: مفيش شيت مخزون.", [], "ارفع بياناتي.xlsx فيها المخزون.")
        rp, nd = reorder_point_plan(stock, chain, lead_days, safety_days)
        if not rp.empty:
            lines = [f"• {r['الصنف']}: رصيد {r['الكمية الحالية']:g} + طلبات مفتوحة {r['طلبات مفتوحة']:g}، نقطة الطلب {r['نقطة الطلب']:g}" for _, r in rp.head(10).iterrows()]
            return (f"{len(rp)} صنف تحت نقطة الطلب (مبيعات الشهر × {lead_days + safety_days} يوم):", lines, f"{nd:,} صنف من غير مبيعات مش متقيمين.")
        so = suggested_order(stock)
        so = so[so["الكمية المقترحة"].notna()] if not so.empty else so
        if not so.empty:
            lines = [f"• {r['الصنف']}: رصيد {r['الكمية الحالية']:g}، الحد الأدنى {r['الحد الأدنى']:g} (أساس: {r['أساس الكمية']})" for _, r in so.head(10).iterrows()]
            return (f"{len(so)} صنف تحت الحد الأدنى بتاعك:", lines, "")
        return ("بيانات ناقصة: مفيش مبيعات شهر ولا حد أدنى في الملف، فمقدرش أحسب الناقص من غير تخمين.", [],
                "استورد مبيعات الشهر من بياناتي أو اكتب الحد الأدنى للأصناف.")
    if intent == "stagnant":
        if stock is None or len(stock) == 0 or "مبيعات الشهر" not in stock.columns:
            return ("بيانات ناقصة: محتاج شيت مخزون فيه مبيعات الشهر.", [], "")
        d = fix_stock_sheet(stock)
        s = _tonum(d["مبيعات الشهر"]); oh = _tonum(d["الكمية"]).fillna(0)
        z = d[(s == 0) & (oh > 0)]
        n_nd = int(s.isna().sum())
        if z.empty:
            return ("مفيش أصناف عليها رصيد ومبيعاتها صفر في الملف." if n_nd < len(d) else "بيانات ناقصة: مفيش مبيعات شهر متسجلة.", [],
                    f"{n_nd:,} صنف من غير مبيعات مش متقيمين.")
        zz = z.assign(_oh=oh[z.index]).sort_values("_oh", ascending=False).head(10)
        lines = [f"• {n}: رصيد {q:g}، مبيعات الشهر صفر" for n, q in zip(stock_display_names(zz), zz["_oh"])]
        return (f"{len(z)} صنف راكد (رصيد ومبيعات الشهر صفر):", lines, f"{n_nd:,} صنف من غير مبيعات مش متقيمين.")
    if intent == "expiring":
        b = fix_batch_sheet(batches) if batches is not None else pd.DataFrame()
        if b.empty:
            return ("بيانات ناقصة: مفيش شيت تشغيلات فيه صلاحيات.", [], "سجّل الاستلام بالباتش والصلاحية.")
        e = _pdt(b["تاريخ انتهاء الصلاحية"]); days = (e.dt.date.map(lambda x: (x - t).days if pd.notna(x) else None))
        b = b.assign(_days=days)
        soon = b[b["_days"].notna() & (b["_days"] <= 90)].sort_values("_days").head(10)
        n_unk = int(b["_days"].isna().sum())
        if soon.empty:
            return ("مفيش تشغيلات صلاحيتها أقل من 90 يوم في الشيت.", [], f"{n_unk:,} تشغيلة من غير صلاحية مش متقيمة." if n_unk else "")
        lines = [f"• {r['الصنف']} باتش {r['الباتش']}: " + ("منتهية" if r["_days"] < 0 else f"باقي {int(r['_days'])} يوم") + f" (كمية {r['الكمية']})" for _, r in soon.iterrows()]
        return (f"{len(soon)} تشغيلة صلاحيتها 90 يوم أو أقل:", lines, "المنتهية بتتحجر ومش بتتصرف في سحب FEFO.")
    if intent == "why_item":
        if stock is None or len(stock) == 0:
            return ("بيانات ناقصة: مفيش شيت مخزون.", [], "")
        so = suggested_order(stock)
        item = _ask_find_name(q, list(so["الصنف"].astype(str))) if not so.empty else ""
        if not item:
            return ("الصنف ده مش في الطلب المقترح (أو الاسم مش واضح في سؤالك).", [], "اكتب الاسم زي ما هو في شيت المخزون.")
        r = so[so["الصنف"].astype(str) == item].iloc[0]
        lines = [f"• الرصيد الحالي: {r['الكمية الحالية']:g}", f"• الحد الأدنى: {'غير مسجل' if pd.isna(r['الحد الأدنى']) else format(r['الحد الأدنى'], 'g')}",
                 f"• الكمية المقترحة: {'فاضية: اكتبها بنفسك' if pd.isna(r['الكمية المقترحة']) else format(r['الكمية المقترحة'], 'g')}",
                 f"• الأساس: {r['أساس الكمية']}"]
        if str(r.get("🔁 كود تاني") or "").strip():
            lines.append(f"• تنبيه: {r['🔁 كود تاني']}")
        return (f"سبب ظهور «{item}» في الطلب المقترح:", lines, "")
    if intent == "anomalies":
        a = detect_anomalies(history, recv)
        if history is None and recv is None:
            return ("بيانات ناقصة: محتاج سجل أسعار أو سجل استلام.", [], "")
        if not a:
            return ("مفيش أسعار قافزة ولا كميات غريبة ولا استلامات مكررة في اللي مسجل.", [], "الفحص بيحتاج صنفين في السجل على الأقل لكل سعر.")
        return (f"{len(a)} ملاحظة (بتتعلّم بس، ما بتتصلحش لوحدها):", a[:15], "راجعها قبل الاعتماد على الأرقام دي.")
    return None


# ---------------- v120: guard (import inspector, live risk register, system health) ----------------
def inspect_import(md, today=None):
    """Automatic scan of a freshly loaded بياناتي for EXPECTED problems before they hurt. Flags only (never edits).
    Returns a list of (severity, text) with severity in {"high", "medium", "info"}. Never raises."""
    import datetime as _dt
    t = today or _dt.date.today()
    out = []
    try:
        md = md or {}
        st_ = md.get("stock")
        if st_ is not None and len(st_):
            d = fix_stock_sheet(st_)
            q = _tonum(d["الكمية"])
            neg = int((q < 0).sum())
            if neg: out.append(("high", f"{neg:,} صنف رصيده بالسالب في المخزون"))
            bad = int(d["الصنف"].astype(str).str.contains("\ufffd").sum())
            if bad: out.append(("medium", f"{bad:,} اسم صنف فيه حروف تالفة (ترميز) في المخزون، الربط بيعتمد على عمود القاموس"))
            if "مبيعات الشهر" in d.columns:
                s = _tonum(d["مبيعات الشهر"])
                if int((s < 0).sum()): out.append(("high", f"{int((s < 0).sum()):,} صنف مبيعاته بالسالب"))
                if int(s.isna().sum()) == len(d): out.append(("info", "مبيعات الشهر فاضية بالكامل: مؤشرات التغطية ونقطة الطلب هتقول «بيانات ناقصة»"))
            try:
                dup = stock_duplicates(st_)
                n = 0 if dup is None else len(dup)
                if n: out.append(("medium", f"{n:,} صنف مكرر بكودين (اسم وشركة واحدة): استخدم الدمج الآمن"))
            except Exception:
                pass
        b = md.get("batches")
        if b is not None and len(b):
            bb = fix_batch_sheet(b)
            e = _pdt(bb["تاريخ انتهاء الصلاحية"])
            unk = int(e.isna().sum())
            if unk: out.append(("medium", f"{unk:,} تشغيلة من غير تاريخ صلاحية مفهوم"))
            odd = int(((e.dt.year < 2000) | (e.dt.year > 2100)).sum())
            if odd: out.append(("high", f"{odd:,} تشغيلة تاريخها خارج المعقول (قبل 2000 أو بعد 2100)"))
            ex = int((e.dt.date < t).sum()) if e.notna().any() else 0
            if ex: out.append(("info", f"{ex:,} تشغيلة منتهية: بتتحجر ومش بتتصرف"))
        h = md.get("history")
        if h is not None and len(h):
            d = _pdt(h["التاريخ"])
            fut = int((d.dt.date > t).sum()) if d.notna().any() else 0
            if fut: out.append(("high", f"{fut:,} صف في سجل الأسعار تاريخه في المستقبل"))
            old = int((d.dt.year < 2015).sum())
            if old: out.append(("medium", f"{old:,} صف تاريخه قبل 2015"))
            nod = int(d.isna().sum())
            if nod: out.append(("medium", f"{nod:,} صف في سجل الأسعار من غير تاريخ مفهوم"))
            p = _tonum(h["السعر"])
            if int((p <= 0).sum()) + int(p.isna().sum()): out.append(("high", f"{int((p <= 0).sum()) + int(p.isna().sum()):,} صف سعره صفر أو فاسد"))
            for line in detect_anomalies(h, md.get("recv"))[:5]:
                out.append(("medium", line))
        r = md.get("recv")
        if r is not None and len(r):
            rr = fix_recv(r)
            dd = int(rr.duplicated(["التاريخ", "الصنف", "المورد", "الكمية المستلمة"]).sum())
            if dd: out.append(("medium", f"{dd:,} استلام مكرر بنفس التاريخ والصنف والمورد والكمية"))
    except Exception as e:
        out.append(("info", "الفحص التلقائي وقف عند خطأ داخلي، وده مش معناه إن البيانات سليمة"))
    order = {"high": 0, "medium": 1, "info": 2}
    return sorted(out, key=lambda x: order.get(x[0], 3))

RISK_REGISTER = [
    # (id, الخطر, الاحتمال, الأثر, الكاشف المبكر, الوقاية أو البديل الآمن, التغطية)
    # التغطية: مغطى = في كود/اختبار بنتحقق منه | جزئي = بنكتشفه بس أو مغطى لحد حد | برا سيطرتنا = بنكتشفه بدري ونخفف بس
    ("R01", "تواريخ ISO تتقلب يوم/شهر", "عالي", "عالي", "اختبار REG-v116 + فاحص الاستيراد", "كل التواريخ بتعدي على _pdt", "مغطى"),
    ("R02", "أرقام عربية تتحول لفاضي", "عالي", "متوسط", "اختبار REG-v117 + تمرين الفشل", "كل الأرقام بتعدي على _tonum", "مغطى"),
    ("R03", "صيغ إكسيل خبيثة", "متوسط", "عالي", "اختبار REG-v118 + تمرين الفشل", "علامة اقتباس عند الحفظ والقراءة", "مغطى"),
    ("R04", "ملف ضخم أو تالف يوقع التطبيق", "متوسط", "عالي", "تمرين الفشل (ملف تالف/فاضي)", "حد 30 ميجا وقراءة من غير استثناء", "مغطى"),
    ("R05", "كمية طلب مخترعة", "عالي", "عالي", "اختبار REG-v109", "كل سطر طلب له مصدر وأساس، ومفيش تخمين", "مغطى"),
    ("R06", "حفظ مرتين يكرر الصفوف", "متوسط", "متوسط", "اختبار REG-v115/v121", "حفظ مرة واحدة + معرّف عملية", "مغطى"),
    ("R07", "حذف حساب بالغلط", "منخفض", "عالي", "اختبار REG-v114", "نسخة احتياطية + اسم مستخدم + كلمة سر + تأكيد", "مغطى"),
    ("R08", "ربط صنف بعبوة/تركيز غلط", "متوسط", "عالي", "اختبار REG-v112", "الربط يفشل بأمان عند اختلاف التركيز أو الحرف", "مغطى"),
    ("R09", "حفظ ملف فاسد أو ناقص فوق السليم", "متوسط", "عالي", "بوابة الحفظ v121 + تمرين الفشل", "منع الكتابة لو الملف تالف أو أصغر من النصف", "مغطى"),
    ("R10", "تغيّر شكل ملف المخزون/السجل", "متوسط", "متوسط", "فحص تغيّر الشكل v121 في «مشاكل متوقعة»", "تنبيه قبل ما الحسابات تتأثر", "مغطى"),
    ("R11", "فقد بيانات بدون نسخة قابلة للاسترجاع", "منخفض", "عالي", "تمرين الاسترجاع v122 + نسخة Drive ليلية", "نسخ 7 أيام + تحميل يدوي قبل الحذف", "جزئي: النسخة الليلية لملف المالك، ومش لكل المستخدمين"),
    ("R12", "جلستين بنفس الحساب: آخر حفظ يكسب", "متوسط", "عالي", "—", "بوابة الحجم تمنع بس الضياع الكبير", "جزئي: محتاج رقم نسخة في قاعدة البيانات"),
    ("R13", "Supabase المجاني يتوقف بعد 7 أيام خمول", "عالي", "عالي", "الحارس: نداء قراءة يومي + تحذير بعد 4 أيام", "المحافظة على النشاط", "جزئي: تقدير إن النداء بيحسب نشاط، لسه مش متأكد"),
    ("R14", "نوم Streamlit المجاني بعد 12 ساعة", "عالي", "متوسط", "الحارس كل ساعتين (يفتح الصفحة ويقيس الزمن)", "فتح دوري بيصحّيه (تقدير)", "جزئي: مش بنمنع النوم على حساب الزوار"),
    ("R15", "حد ذاكرة الاستضافة المجانية", "متوسط", "عالي", "ذروة الذاكرة في صحة النظام + اتجاه زمن الاستجابة", "ملف أصغر/ترقية استضافة", "جزئي: مقاس محليًا (185 ميجا/جلسة)، مش من السيرفر"),
    ("R16", "تعطل الاستضافة أو GitHub أو Supabase", "منخفض", "عالي", "الحارس: HTTP + زمن + sha", "نسخة احتياطية محلية + دليل الانتقال لاستضافة خاصة", "برا سيطرتنا: نكتشف بدري ونخفف"),
    ("R17", "تغيّر شكل الموقع المصدر للأسعار", "متوسط", "متوسط", "الحصاد بيوقف عند أي تغيير/401/429/403", "الأسعار المجمعة بتاريخها ومش بتتعرض كرسمية", "برا سيطرتنا: نكتشف ونوقف بس"),
    ("R18", "انتهاء توكن الحصاد", "عالي", "منخفض", "الحارس يقرا exp ويحذر قبل 45 دقيقة", "تجديد بدخول الخزنة قبل 401", "مغطى"),
    ("R19", "اختلاف إصدارات المكتبات", "متوسط", "متوسط", "عرض الإصدارات في صحة النظام", "requirements.lock.txt مثبتة (للاستضافة الخاصة بس)", "جزئي: النشر الحالي بـ requirements.txt غير مثبّتة"),
    ("R20", "فجوة النشر: ملف ناقص في الريبو", "منخفض", "عالي", "الحارس يفحص وجود app.py وcore.py", "ترتيب نشر قصير + استرجاع فوري", "جزئي: حصلت فعلاً في v122 (دقيقتين)، والفحص كل ساعتين مش لحظي"),
    ("R21", "تسريب مفاتيح", "منخفض", "عالي", "فحص أنماط المفاتيح في launch_check", "المفاتيح في secrets والخزنة بس", "مغطى"),
    ("R22", "حسابات مالية (تقريب/ضريبة/عملة)", "متوسط", "عالي", "—", "—", "مفتوح: محتاج مراجعة بند بند"),
    ("R23", "منطقة زمنية وتغيّر التوقيت الصيفي", "متوسط", "منخفض", "—", "التواريخ تعامل كتاريخ بس من غير ساعة", "جزئي"),
    ("R24", "بيانات قديمة تظهر كحديثة", "متوسط", "متوسط", "فاحص الاستيراد: تواريخ قديمة/مستقبلية", "تاريخ جمع الأسعار ظاهر", "جزئي"),
    ("R25", "خطأ بشري: رفع ملف غلط", "عالي", "متوسط", "فاحص الاستيراد + مراجعة التدقيق", "سجل التدقيق بيوضح إيه اتغير ومتى", "جزئي"),
    ("R26", "موبايل ضعيف أو شاشة ضيقة", "متوسط", "متوسط", "—", "كل جدول فيه تلميح سحب", "مفتوح: محتاج اختبار على جهاز حقيقي"),
    ("R27", "مستخدمين متزامنين أكتر من الحد المجاني", "متوسط", "عالي", "اتجاه زمن الاستجابة", "رفع الاستضافة (قرار فلوس عندك)", "جزئي: مفيش اختبار حمل فعلي"),
]

# ---------------- v123: audit log + review ----------------
AUDIT_COLS = ["الوقت", "الحدث", "التفاصيل"]

def fix_audit(df):
    """سجل التدقيق: وقت/حدث/تفاصيل. مبيرفعش استثناء. آخر 500 سطر بس."""
    try:
        if df is None or not hasattr(df, "columns"):
            return pd.DataFrame(columns=AUDIT_COLS)
        d = df.copy()
        for c_ in AUDIT_COLS:
            if c_ not in d.columns:
                d[c_] = ""
        d = d[AUDIT_COLS].fillna("").astype(str)
        d = d[(d["الحدث"].str.strip() != "")]
        return d.tail(500).reset_index(drop=True)
    except Exception:
        return pd.DataFrame(columns=AUDIT_COLS)

def audit_add(df, action, detail="", now=None):
    """يضيف سطر. التفاصيل أرقام ملخصة بس (مفيش أسماء أصناف/أسعار) ومقصوصة 160 حرف."""
    import datetime as _dt
    t = now or _dt.datetime.now()
    row = pd.DataFrame([{"الوقت": t.strftime("%Y-%m-%d %H:%M"), "الحدث": str(action)[:40], "التفاصيل": str(detail)[:160]}])
    return fix_audit(pd.concat([fix_audit(df), row], ignore_index=True))

def audit_review(df, now=None):
    """مراجعة شذوذ: أحداث منع حفظ متكررة، أو رفع ملفات كتير في ساعة، أو حذف. يرجّع قائمة تنبيهات (فاضية = سليم)."""
    import datetime as _dt
    d = fix_audit(df)
    if d.empty:
        return []
    t = now or _dt.datetime.now()
    ts = pd.to_datetime(d["الوقت"], errors="coerce")
    recent = d[(ts >= t - _dt.timedelta(hours=1)) & ts.notna()]
    out = []
    n_block = int(recent["الحدث"].str.contains("منع").sum())
    if n_block >= 2:
        out.append("%d حفظ اتمنع في آخر ساعة: راجع الملف اللي بترفعه" % n_block)
    n_up = int(recent["الحدث"].str.contains("رفع").sum())
    if n_up >= 4:
        out.append("%d رفع ملفات في آخر ساعة: ممكن تكون بتبدّل ملفات غلط" % n_up)
    if int(d["الحدث"].str.contains("حذف").sum()):
        out.append("فيه حدث حذف مسجّل في السجل")
    return out

def system_health():
    """Plain facts about this running process for the admin page. No secrets."""
    import sys as _sys, platform as _pf
    try:
        import resource as _res
        rss = _res.getrusage(_res.RUSAGE_SELF).ru_maxrss / 1024.0
    except Exception:
        rss = None
    try:
        import openpyxl as _ox; oxv = _ox.__version__
    except Exception:
        oxv = "?"
    return {"python": _sys.version.split()[0], "pandas": pd.__version__, "openpyxl": oxv, "platform": _pf.system(),
            "peak_memory_mb": None if rss is None else round(rss, 0)}


EXPECTED_COLS = {"stock": ["الصنف", "الكمية"], "history": ["التاريخ", "المورد", "الصنف", "السعر"],
                 "recv": ["التاريخ", "الصنف", "المورد", "الكمية المستلمة"]}

def format_drift(md):
    """بعد قراءة الملف: أعمدة أساسية ناقصة أو ورقة اتغير شكلها. قائمة نصوص (فاضية = سليم). مبتعدّلش حاجة."""
    out = []
    for k, cols in EXPECTED_COLS.items():
        d = (md or {}).get(k)
        if d is None or not len(d):
            continue
        miss = [c_ for c_ in cols if c_ not in d.columns]
        if miss:
            out.append("ورقة %s ناقصها عمود: %s (شكل الملف اتغير؟)" % (k, "، ".join(miss)))
    return out


# ---------------- v122: guardian status, error budget, restore + failure drills ----------------
def error_budget(samples, target=0.99):
    """samples: قائمة نتايج فحص (True = سليم). target: هدف التوفر. يرجّع dict بالتوفر والميزانية المتبقية.
    ميزانية الخطأ = الفشل المسموح (1-target) من إجمالي العينات. مفيش عينات = بيانات ناقصة."""
    s = [bool(x) for x in (samples or [])]
    if not s:
        return {"n": 0, "availability": None, "allowed_failures": None, "failures": None, "budget_left": None, "status": "بيانات ناقصة"}
    n, bad = len(s), sum(1 for x in s if not x)
    allowed = round((1 - target) * n, 6)
    left = round(allowed - bad, 6)
    status = "سليم" if bad == 0 else ("تحذير: الميزانية بتخلص" if left > 0 else "الميزانية خلصت: وقّف أي تغيير")
    return {"n": n, "availability": round(100.0 * (n - bad) / n, 2), "allowed_failures": round(allowed, 2),
            "failures": bad, "budget_left": round(left, 2), "status": status}

def probe_supabase(url, key, timeout=10):
    """نداء قراءة واحد خفيف (دالة بتوكن فاضي). يرجّع (ok, ms, سبب). مبيكتبش حاجة."""
    import time as _t
    if not url or not key:
        return None, None, "مش مربوط"
    s = _t.time()
    try:
        r = _req.post(url + "/rest/v1/rpc/" + RPC_PREFIX + "app_load", headers=_sb_headers(key), json={"p_tok": ""}, timeout=timeout)
        ms = round((_t.time() - s) * 1000)
        if r.status_code in (200, 400):
            return True, ms, ("بطيء" if ms > 3000 else "سليم")
        return False, ms, "رد غير متوقع %s" % r.status_code
    except Exception as e:
        return False, None, "مفيش اتصال (%s)" % type(e).__name__

def restore_drill(xlsx_bytes):
    """تمرين استرجاع: يقرا الملف، يبنيه تاني بنفس دوال الحفظ، يقراه، ويقارن كل ورقة (عدد الصفوف + بصمة المحتوى).
    ما بيلمسش الملف الأصلي. يرجّع (ok, [سطور])."""
    import hashlib as _h, inspect as _i
    def sig(v):
        if v is None: return (0, "")
        if isinstance(v, dict): return (len(v), _h.md5(repr(sorted((str(k), str(x)) for k, x in v.items())).encode()).hexdigest()[:10])
        if hasattr(v, "astype"):
            d = v.astype(str).fillna("") if hasattr(v, "columns") else v
            return (len(v), _h.md5(d.to_csv(index=False).encode("utf-8")).hexdigest()[:10])
        return (0, "")
    try:
        a = load_my_data(xlsx_bytes)
        ok_keys = set(_i.signature(build_my_data).parameters)
        b_bytes = build_my_data(**{k: v for k, v in a.items() if k in ok_keys and v is not None})
        b = load_my_data(b_bytes)
    except Exception as e:
        return False, ["التمرين وقف بخطأ: %s" % type(e).__name__]
    lines, ok = [], True
    for k in sorted(set(a) | set(b)):
        sa, sb = sig(a.get(k)), sig(b.get(k))
        if sa[0] == 0 and sb[0] == 0:
            continue
        if sa[0] != sb[0] or sa[1] != sb[1]:
            if k in ("links",) and sa[0] == sb[0]:
                continue
            ok = False; lines.append("%s: قبل %s صف، بعد %s صف%s" % (k, sa[0], sb[0], " (المحتوى اختلف)" if sa[0] == sb[0] else ""))
    if ok: lines.append("الاسترجاع مطابق: %d ورقة بنفس العدد والمحتوى" % sum(1 for k in a if sig(a[k])[0]))
    return ok, lines

def failure_drills():
    """تمارين فشل على بيانات مصنوعة في الذاكرة (من غير ما نلمس بيانات حقيقية): كل واحد لازم يتصرف بأمان من غير ما يوقع."""
    import base64 as _b
    res = []
    def run(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, "وقع: %s" % type(e).__name__
        res.append((name, bool(ok), note))
    run("ملف تالف (بايتات عشوائية)", lambda: (isinstance(load_my_data(b"not an excel file at all"), dict), "رجع بيانات فاضية بدل خطأ"))
    run("ملف فاضي", lambda: (isinstance(load_my_data(b""), dict), "رجع بيانات فاضية"))
    run("حفظ سحابي بملف فاسد", lambda: (save_gate(_b.b64encode(b"x" * 500).decode())[0] is False, "اتمنع قبل الكتابة"))
    run("حفظ ملف أصغر من النصف", lambda: (save_gate(_b.b64encode(build_my_data()).decode(), prev_rows=10**6)[0] is False, "اتمنع"))
    run("أرقام عربية في الكمية", lambda: (float(_tonum(pd.Series(["١٢٣"])).iloc[0]) == 123.0, "اتقرأت 123"))
    run("تاريخ ISO", lambda: (str(_pdt(pd.Series(["2026-03-04"])).iloc[0].date()) == "2026-03-04", "اتقرأ 4 مارس مش 3 أبريل"))
    run("صيغة إكسيل خبيثة", lambda: (_xl_safe_value_ok(), "اتعطلت بعلامة اقتباس"))
    run("خطأ شبكة في Supabase", lambda: (probe_supabase("https://invalid.invalid", "k", timeout=2)[0] is False, "رجع فشل واضح من غير استثناء"))
    return res

def _xl_safe_value_ok():
    df = pd.DataFrame({"a": ["=1+1", "عادي"]})
    try:
        out = _xl_safe(df)
        return str(out.iloc[0, 0]).startswith("'")
    except Exception:
        return False


# ---------------- v124: حجز وسحب التشغيلات (lot hold / recall) ----------------
HOLD_COLS = ["الصنف", "الباتش", "الحالة", "السبب", "التاريخ"]
HOLD_STATES = ["حجز", "سحب"]

def fix_holds(df):
    """ورقة الحجز: صنف + باتش + حالة (حجز/سحب) + سبب + تاريخ. مبيرفعش استثناء. حالة مش معروفة بتتشال. آخر حالة للباتش هي اللي بتفضل."""
    try:
        if df is None or not hasattr(df, "columns"):
            return pd.DataFrame(columns=HOLD_COLS)
        d = df.copy()
        for c_ in HOLD_COLS:
            if c_ not in d.columns: d[c_] = ""
        d = d[HOLD_COLS].fillna("").astype(str)
        for c_ in HOLD_COLS: d[c_] = d[c_].str.strip()
        d = d[(d["الصنف"] != "") & (d["الباتش"] != "") & d["الحالة"].isin(HOLD_STATES)]
        d["_k"] = d["الصنف"].map(_exact_key) + "|" + d["الباتش"].map(_exact_key)
        d["_recall"] = d["الحالة"].eq("سحب").astype(int)
        d = d.sort_values("_recall", kind="stable").drop_duplicates("_k", keep="last")
        return d.drop(columns=["_k", "_recall"]).reset_index(drop=True)
    except Exception:
        return pd.DataFrame(columns=HOLD_COLS)

def holds_set(df, item, batch, state, reason="", today=None):
    """يحجز/يسحب تشغيلة (أو يغيّر حالتها). الصنف والباتش لازم. يرجّع (df, رسالة)."""
    import datetime as _dt
    if not str(item or "").strip() or not str(batch or "").strip():
        return fix_holds(df), "الصنف والباتش لازم."
    if state not in HOLD_STATES:
        return fix_holds(df), "الحالة لازم تكون حجز أو سحب."
    existing = fix_holds(df)
    hit = existing[(existing["الصنف"].map(_exact_key) == _exact_key(item)) & (existing["الباتش"].map(_exact_key) == _exact_key(batch))]
    if state == "حجز" and (hit["الحالة"] == "سحب").any():
        return existing, "سحب مسجل: مينفعش يتحول لحجز."
    row = pd.DataFrame([{"الصنف": item, "الباتش": batch, "الحالة": state, "السبب": str(reason)[:120],
                         "التاريخ": (today or _dt.date.today()).isoformat()}])
    return fix_holds(pd.concat([fix_holds(df), row], ignore_index=True)), "اتسجلت: %s" % state

def holds_release(df, item, batch):
    """يفك الحجز (للحجز بس). السحب الرسمي مبيتفكش من هنا: لازم تمسحه إنت من الورقة عن قصد."""
    d = fix_holds(df)
    k = (_exact_key(item), _exact_key(batch))
    m = (d["الصنف"].map(_exact_key) == k[0]) & (d["الباتش"].map(_exact_key) == k[1])
    if not m.any():
        return d, "مفيش حجز بالاسم ده."
    if (d[m]["الحالة"] == "سحب").any():
        return d, "ده سحب مش حجز: مبيتفكش من هنا."
    return d[~m].reset_index(drop=True), "اتفك الحجز."

def held_keys(df):
    d = fix_holds(df)
    return {(_exact_key(a), _exact_key(b)) for a, b in zip(d["الصنف"], d["الباتش"])}

def recall_report(batches, holds, chain=None):
    """لكل تشغيلة محجوزة/مسحوبة: الكمية الموجودة في التشغيلات ومن أي مورد استلمتها (من سلسلة الطلب لو متسجلة).
    ناقص = «بيانات ناقصة». ما بيخمّنش."""
    h = fix_holds(holds)
    cols = ["الصنف", "الباتش", "الحالة", "السبب", "كمية في المخزون", "المورد (من السلسلة)"]
    if h.empty:
        return pd.DataFrame(columns=cols)
    b = fix_batch_sheet(batches)
    ch = fix_chain(chain)
    rows = []
    for _, r in h.iterrows():
        ik, bk = _exact_key(r["الصنف"]), _exact_key(r["الباتش"])
        qty = "بيانات ناقصة"
        if not b.empty:
            m = (b["الصنف"].map(_exact_key) == ik) & (b["الباتش"].map(_exact_key) == bk)
            if m.any():
                qty = float(_pn(b[m]["الكمية"], errors="coerce").fillna(0).sum())
        sup = "بيانات ناقصة"
        if not ch.empty and "المورد" in ch.columns:
            m2 = (ch["الصنف"].map(_exact_key) == ik) & (ch["الباتش"].map(_exact_key) == bk) & (ch["المورد"].astype(str) != "")
            if m2.any():
                sup = "، ".join(sorted(set(ch[m2]["المورد"].astype(str))))
            else:
                po = ch[(ch["الباتش"].map(_exact_key) == bk) & (ch["الصنف"].map(_exact_key) == ik)]["رقم الطلب"].tolist()
                if po:
                    o = ch[(ch["نوع"] == "طلب") & ch["رقم الطلب"].isin(po) & (ch["المورد"].astype(str) != "")]
                    if len(o): sup = "، ".join(sorted(set(o["المورد"].astype(str))))
        rows.append({"الصنف": r["الصنف"], "الباتش": r["الباتش"], "الحالة": r["الحالة"], "السبب": r["السبب"], "كمية في المخزون": qty, "المورد (من السلسلة)": sup})
    return pd.DataFrame(rows, columns=cols)


# ---------------- v125: توقع إعادة الطلب بحجز جزء للاختبار (holdout) ----------------
SALESH_COLS = ["الصنف", "الشهر", "الكمية"]

def fix_sales_hist(df):
    """تاريخ مبيعات شهري: صنف + شهر (YYYY-MM) + كمية >= 0. مبيرفعش استثناء. المكرر (نفس الصنف/الشهر) آخر واحد بيكسب."""
    try:
        if df is None or not hasattr(df, "columns"):
            return pd.DataFrame(columns=SALESH_COLS)
        d = df.copy()
        for c_ in SALESH_COLS:
            if c_ not in d.columns: d[c_] = ""
        d = d[SALESH_COLS].copy()
        d["الصنف"] = d["الصنف"].fillna("").astype(str).str.strip()
        def _m(x):
            s = str(x).strip()[:7].replace("/", "-")
            m = re.match(r"^(\d{4})-(\d{1,2})$", s)
            if not m or not (1 <= int(m.group(2)) <= 12): return ""
            return "%s-%02d" % (m.group(1), int(m.group(2)))
        d["الشهر"] = d["الشهر"].map(_m)
        d["الكمية"] = _pn(_tonum(d["الكمية"]), errors="coerce")
        d = d[(d["الصنف"] != "") & (d["الشهر"] != "") & d["الكمية"].notna() & (d["الكمية"] >= 0)]
        d["_k"] = d["الصنف"].map(_exact_key) + "|" + d["الشهر"]
        return d.drop_duplicates("_k", keep="last").drop(columns="_k").reset_index(drop=True)
    except Exception:
        return pd.DataFrame(columns=SALESH_COLS)

FORECAST_MIN_MONTHS = 5

def _fc_methods(vals):
    """vals: قايمة كميات شهرية متتالية. بترجّع توقع الشهر الجاي بتلات طرق بسيطة."""
    n = len(vals)
    out = {"آخر شهر": float(vals[-1]), "متوسط 3 شهور": float(sum(vals[-3:]) / min(3, n))}
    w = vals[-6:]; ws = list(range(1, len(w) + 1))
    out["متوسط مرجّح (6 شهور)"] = float(sum(a * b for a, b in zip(w, ws)) / sum(ws))
    return out

def reorder_forecast(salesh, stock=None):
    """لكل صنف عنده >= 5 شهور: الشهر قبل الأخير لاختيار الطريقة، والأخير اختبار مستقل لم يدخل الاختيار. شهر اختبار واحد لا يثبت ثقة عالية.
    التوقع للشهر الجاي = الطريقة الفايزة على كل الشهور. الأشهر لازم تكون متتالية (فجوة = بيانات ناقصة). كله «تقدير» مش ضمان.
    بيرجّع (جدول, عدد أصناف مش كفاية بياناتها)."""
    cols = ["الصنف", "شهور", "الطريقة", "توقع الشهر الجاي (تقدير)", "خطأ على الشهر المخبّي %", "الثقة", "الرصيد الحالي", "يكفي (شهر)"]
    d = fix_sales_hist(salesh)
    if d.empty:
        return pd.DataFrame(columns=cols), 0
    stk = {}
    if stock is not None and len(stock):
        s = fix_stock_sheet(stock)
        if not s.empty:
            nm = stock_display_names(s); q = _pn(s["الكمية"], errors="coerce").fillna(0)
            for i in s.index: stk[_exact_key(nm[i])] = float(q[i])
    rows = []; short = 0
    for it, g in d.groupby("الصنف", sort=False):
        g = g.sort_values("الشهر")
        ms = list(g["الشهر"]); vals = [float(x) for x in g["الكمية"]]
        def _idx(m): return int(m[:4]) * 12 + int(m[5:7])
        consecutive = all(_idx(ms[i + 1]) - _idx(ms[i]) == 1 for i in range(len(ms) - 1))
        if len(vals) < FORECAST_MIN_MONTHS or not consecutive:
            short += 1; continue
        selection = vals[-2]; train = vals[:-2]
        errs = {k: abs(v - selection) for k, v in _fc_methods(train).items()}
        best = min(errs, key=lambda k: (errs[k], k))
        fc = _fc_methods(vals)[best]
        hold = vals[-1]
        test_pred = _fc_methods(vals[:-1])[best]
        denom = max(hold, 1.0)
        err_pct = round(100.0 * abs(test_pred - hold) / denom, 1)
        conf = "اختبار مستقل واحد فقط" if err_pct <= 40 else "ضعيفة"
        oh = stk.get(_exact_key(it))
        cover = round(oh / fc, 1) if (oh is not None and fc > 0) else None
        rows.append({"الصنف": it, "شهور": len(vals), "الطريقة": best, "توقع الشهر الجاي (تقدير)": round(fc, 1),
                     "خطأ على الشهر المخبّي %": err_pct, "الثقة": conf,
                     "الرصيد الحالي": oh if oh is not None else "بيانات ناقصة", "يكفي (شهر)": cover if cover is not None else "بيانات ناقصة"})
    out = pd.DataFrame(rows, columns=cols)
    if not out.empty:
        out["_r"] = out["الثقة"].map({"ضعيفة": 0, "متوسطة": 1, "عالية": 2}); out = out.sort_values(["_r", "الصنف"]).drop(columns="_r").reset_index(drop=True)
    return out, short


# ---------------- v126: ملخص الإدارة بالاستثناءات ----------------
def mgmt_brief(stock=None, batches=None, chain=None, holds=None, audit=None, salesh=None, today=None, expiry_days=90, lead_days=7, safety_days=7):
    """ملخص قصير: بنود الاستثناء بس (اللي محتاج قرار). كل بند: المجال، الحالة (قياس/بيانات ناقصة)، العدد، الإجراء.
    مفيش استثناء = سطر «سليم». مفيش تخمين: مصدر ناقص = «بيانات ناقصة» بدل ما يتحسب سليم. بيرجّع (جدول, عدد الاستثناءات)."""
    import datetime as _dt
    t = today or _dt.date.today()
    cols = ["المجال", "الحالة", "العدد", "من إجمالي", "الإجراء المقترح"]
    rows = []
    def add(area, state, n, act, den=""): rows.append({"المجال": area, "الحالة": state, "العدد": n, "من إجمالي": den, "الإجراء المقترح": act})
    # نواقص
    try:
        rp, nd = reorder_point_plan(stock, chain, lead_days, safety_days)
        if stock is None or len(stock) == 0 or (rp.empty and nd >= len(fix_stock_sheet(stock))):
            add("نواقص", "بيانات ناقصة", "-", "أضف مبيعات الشهر للمخزون")
        else:
            _ns = len(fix_stock_sheet(stock))
            if len(rp): add("نواقص", "استثناء", int(len(rp)), "افتح «الطلب المقترح» (تحت نقطة الطلب)", "%d صنف متقيّم من %d في المخزون" % (_ns - nd, _ns))
            if nd: add("مبيعات ناقصة", "بيانات ناقصة", nd, "أصناف بدون مبيعات صالحة: مش متقيّمة.", "%d صنف" % _ns)
    except Exception:
        add("نواقص", "بيانات ناقصة", "-", "راجع ورقة المخزون")
    # صلاحيات
    try:
        b = fix_batch_sheet(batches)
        if b.empty:
            add("صلاحيات", "بيانات ناقصة", "-", "أضف ورقة التشغيلات")
        else:
            dd = pd.to_datetime(b["تاريخ انتهاء الصلاحية"], errors="coerce")
            days = (dd - pd.Timestamp(t)).dt.days
            q = _pn(b["الكمية"], errors="coerce").fillna(0)
            n_exp = int(((days < 0) & (q > 0)).sum())
            n = int(((days >= 0) & (days <= expiry_days) & (q > 0)).sum())
            n_missing = int(dd.isna().sum())
            if n_exp: add("منتهي الصلاحية", "استثناء", n_exp, "اعزل التشغيلات المنتهية: ممنوع صرفها. راجع مسار المرتجع.", "%d تشغيلة (%d بتاريخ معروف)" % (len(b), int(dd.notna().sum())))
            if n: add("صلاحيات", "استثناء", n, "تشغيلات هتنتهي خلال %d يوم: راجع الصلاحية والحجز قبل أي صرف." % expiry_days, "%d تشغيلة (%d بتاريخ معروف)" % (len(b), int(dd.notna().sum())))
            if n_missing: add("صلاحيات غير معروفة", "بيانات ناقصة", n_missing, "أكمل تاريخ الصلاحية، التشغيلات دي مش داخلة التقييم.", "%d تشغيلة" % len(b))
    except Exception:
        add("صلاحيات", "بيانات ناقصة", "-", "راجع ورقة التشغيلات")
    # حجز وسحب
    try:
        h = fix_holds(holds)
        if len(h): add("حجز وسحب", "استثناء", int(len(h)), "راجع جدول الحجز: افك الحجز أو سلّم المسحوب", "%d تشغيلة في الشيت" % len(fix_batch_sheet(batches)))
    except Exception:
        pass
    # موردين
    try:
        so = supplier_fill_otif(chain)
        if so.empty:
            add("موردين", "بيانات ناقصة", "-", "سجّل طلبات باستلامها في سلسلة الطلب")
        else:
            bad = so[(_pn(so["نسبة التوريد %"], errors="coerce") < 80) | (_pn(so["OTIF %"], errors="coerce") < 60)]
            if len(bad): add("موردين", "استثناء", int(len(bad)), "مورد توريده أقل من 80% أو OTIF أقل من 60%: " + "، ".join(bad["المورد"].astype(str).head(3)), "%d مورد" % len(so))
    except Exception:
        pass
    # تدقيق
    try:
        al = audit_review(audit)
        if al: add("تدقيق", "استثناء", len(al), al[0])
    except Exception:
        pass
    # توقع بثقة ضعيفة
    try:
        fc, _s = reorder_forecast(salesh, stock)
        if len(fc):
            low = fc[fc["الثقة"] == "ضعيفة"]
            if len(low): add("توقع", "استثناء", int(len(low)), "توقع بثقة ضعيفة: متتخدش بيه قرار طلب من غير مراجعة", "%d صنف متوقع، و%d صنف بيانات ناقصة" % (len(fc), _s))
    except Exception:
        pass
    exc = [r for r in rows if r["الحالة"] == "استثناء"]
    miss = [r for r in rows if r["الحالة"] == "بيانات ناقصة"]
    out = exc + miss
    if not out:
        out = [{"المجال": "الكل", "الحالة": "سليم", "العدد": 0, "من إجمالي": "", "الإجراء المقترح": "مفيش استثناء من المقاس"}]
    return pd.DataFrame(out, columns=cols), len(exc)


# ---------------- v127: ملف offline محمول (لقطة HTML واحدة بتتفتح من غير نت ولا الأداة) ----------------
def offline_snapshot_html(stock=None, batches=None, chain=None, holds=None, audit=None, salesh=None, today=None, max_rows=200):
    """HTML واحد مستقل (من غير سكريبت ولا روابط خارجية): ملخص الاستثناءات + النواقص + الصلاحيات القريبة + الحجز والسحب.
    لقطة وقت الإنشاء: مش بتتحدّث. كل النصوص بتتعمل لها escape. بيرجّع str."""
    import datetime as _dt, html as _h
    t = today or _dt.date.today()
    def tbl(df, title):
        if df is None or len(df) == 0:
            return "<h2>%s</h2><p>مفيش بنود.</p>" % _h.escape(title)
        d = df.head(max_rows)
        th = "".join("<th>%s</th>" % _h.escape(str(x)) for x in d.columns)
        tr = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % _h.escape(str(v)) for v in r) for r in d.itertuples(index=False))
        more = "<p>معروض %d من %d.</p>" % (len(d), len(df)) if len(df) > len(d) else ""
        return "<h2>%s</h2><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>%s" % (_h.escape(title), th, tr, more)
    br, n = mgmt_brief(stock, batches, chain, holds, audit, salesh, today=t)
    try: rp, nd = reorder_point_plan(stock, chain)
    except Exception: rp, nd = pd.DataFrame(), 0
    ex = pd.DataFrame()
    try:
        b = fix_batch_sheet(batches)
        if not b.empty:
            dd = pd.to_datetime(b["تاريخ انتهاء الصلاحية"], errors="coerce")
            b = b.assign(**{"أيام متبقية": (dd - pd.Timestamp(t)).dt.days})
            ex = b[(b["أيام متبقية"] <= 90) & (_pn(b["الكمية"], errors="coerce").fillna(0) > 0)].sort_values("أيام متبقية")
    except Exception:
        pass
    try: rr = recall_report(batches, holds, chain)
    except Exception: rr = pd.DataFrame()
    css = "body{font-family:Tahoma,Arial,sans-serif;direction:rtl;margin:1rem;max-width:1000px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #999;padding:.4rem;text-align:right}th{background:#e6f2f2}h1{color:#0d7377}.n{background:#fff7e0;border:1px solid #d9b44a;padding:.5rem}@media print{.n{border:1px solid #000}}"
    return ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>لقطة المشتريات %s</title><style>%s</style></head><body><h1>لقطة المشتريات: %s</h1>"
            "<p class=\"n\">دي لقطة ثابتة وقت الإنشاء، مش بتتحدّث. الأرقام من بياناتك بس. التقدير مكتوب «تقدير». «بيانات ناقصة» = المصدر مش موجود. %d استثناء.</p>%s%s%s%s</body></html>"
            % (t.isoformat(), css, t.isoformat(), n, tbl(br, "ملخص الاستثناءات"), tbl(rp, "نواقص (تحت نقطة الطلب)") + ("<p>%d صنف من غير مبيعات: مش متقيّم.</p>" % nd if nd else ""),
               tbl(ex[["الصنف", "الباتش", "تاريخ انتهاء الصلاحية", "الكمية", "أيام متبقية"]] if len(ex) else ex, "صلاحيات خلال 90 يوم (تقدير)"), tbl(rr, "حجز وسحب التشغيلات")))


def content_digest(value):
    """Stable content fingerprint including same-shape edits, nulls, columns and ordering."""
    import hashlib, json
    if isinstance(value, pd.DataFrame):
        payload = value.to_json(orient="split", date_format="iso", default_handler=str)
    else:
        payload = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def validate_mydata_workbook(raw):
    """Validate entire workbook before a replacement. Empty known sheets are valid; unreadable/foreign files are not."""
    try:
        source = io.BytesIO(bytes(raw))
        with pd.ExcelFile(source) as xl:
            known = set(MYDATA_SHEETS.values()).intersection(xl.sheet_names)
            if not known:
                return False, "الملف مش بياناتي: مفيش ورقة معروفة. بيانات الشاشة متغيرتش."
            for name in xl.sheet_names:
                pd.read_excel(xl, name)
        return True, ""
    except Exception:
        return False, "الملف تالف أو مش ملف إكسيل صالح. بيانات الشاشة متغيرتش."


# ---------- v137: مساعد الأدمن مجمّع فقط (مفيش اسم حساب ولا طلب فردي ولا عميل بالاسم في أي مخرج) ----------
ADMIN_K = 10  # أقل حجم عينة نعرض عليه أرقام. تحته: "بيانات غير كافية".

def _d(s):
    try:
        return dt.date.fromisoformat(s)
    except Exception:
        return None

def admin_k(c, total=None):
    """يخفي العدّادات الصغيرة (1..K-1) عشان مفيش حساب بعينه يبان."""
    return "أقل من %d" % ADMIN_K if 0 < c < ADMIN_K else str(c)

ADMIN_INSUFFICIENT = "بيانات غير كافية: عدد الحسابات أقل من %d، فالمساعد مش بيعرض أرقام ولا خطوات عن حسابات بعينها. تقدر تجرّب الديمو التجريبي." % ADMIN_K

def admin_demo_store(today=None):
    """سجل تجريبي مصنوع (أسماء وهمية بوضوح) لعرض شكل المساعد لما العينة صغيرة."""
    t = today or dt.date.today()
    st = accounts_new_store()
    for i in range(14):
        create_user(st, "demo%02d" % i, "ديمو %d" % i, "demo-pw-1234", plan=("paid" if i % 4 == 0 else "free"),
                    days=(5 if i == 3 else None), today=t - dt.timedelta(days=(i * 3) % 28))
        if i % 3 != 0:
            st["users"]["demo%02d" % i]["last_login"] = (t - dt.timedelta(days=(i * 5) % 40)).isoformat()
    st["users"]["demo05"]["enabled"] = False
    for u in ("demo02", "demo07"):
        request_password_reset(st, u, today=t)
    return st

def admin_insights(store, today=None, extra=None):
    """مؤشرات مجمّعة فقط. مفيش قوايم أسماء. العدّادات الصغيرة بتتخفي. العينة تحت 10 = بيانات غير كافية."""
    t = today or dt.date.today()
    users = (store or {}).get("users", {}) or {}
    n = len(users)
    out = {"today": t.isoformat(), "total": n, "insufficient": n < ADMIN_K, "k": ADMIN_K,
           "privacy": "المساعد بيحسب أرقام مجمّعة بس من سجل الحسابات. مفيش اسم حساب ولا طلب فردي ولا ملف مستخدم بيظهر فيه، والعدّادات الأصغر من %d بتتخفي." % ADMIN_K}
    if n < ADMIN_K:
        out.update({"alerts": [], "ideas": ["اعرض الديمو لحد ما العدد يوصل %d حساب." % ADMIN_K], "drafts": {}, "weekly_signups": [], "forecast_label": ADMIN_INSUFFICIENT,
                    "active": None, "paid": None, "paid_share": None, "new7": None, "new30": None, "counts": {}, "message": ADMIN_INSUFFICIENT})
        return out
    recs = list(users.values())
    def age(s):
        d = _d(s) if s else None
        return None if d is None else (t - d).days
    active = [r for r in recs if r.get("enabled")]
    c = {
        "expired_enabled": sum(1 for r in active if r.get("expires") and _d(r["expires"]) and _d(r["expires"]) < t),
        "expiring7": sum(1 for r in active if r.get("expires") and _d(r["expires"]) and 0 <= (_d(r["expires"]) - t).days <= 7),
        "never": sum(1 for r in active if not r.get("last_login")),
        "dormant": sum(1 for r in active if r.get("last_login") and (age(r["last_login"]) or 0) >= 14),
        "resets": len((store or {}).get("reset_requests", []) or []),
    }
    paid = sum(1 for r in recs if r.get("plan") == "paid")
    new7 = sum(1 for r in recs if age(r.get("created")) is not None and age(r.get("created")) <= 7)
    new30 = sum(1 for r in recs if age(r.get("created")) is not None and age(r.get("created")) <= 30)
    weeks = []
    for k in range(4):
        lo, hi = 7 * (k + 1), 7 * k
        weeks.append(sum(1 for r in recs if age(r.get("created")) is not None and hi <= age(r.get("created")) < lo))
    weeks = weeks[::-1]
    alerts = []
    if c["resets"]:
        alerts.append(("عالي", f"طلبات إعادة تعيين كلمة سر مفتوحة: {admin_k(c['resets'])} من {n} حساب", "راجعها من تبويب المستخدمين. (مقاس)"))
    if c["expired_enabled"]:
        alerts.append(("عالي", f"حسابات منتهية ولسه مفعّلة: {admin_k(c['expired_enabled'])} من {len(active)} شغال", "جدّد أو عطّل من تبويب المستخدمين. (مقاس)"))
    if c["expiring7"]:
        alerts.append(("متوسط", f"اشتراكات تنتهي خلال 7 أيام: {admin_k(c['expiring7'])} من {len(active)} شغال", "جهّز تذكير تجديد (مسودة). (مقاس)"))
    if c["never"]:
        alerts.append(("متوسط", f"حسابات شغالة ما دخلتش أبدًا: {admin_k(c['never'])} من {len(active)}", "راجع تجربة أول دخول. (مقاس)"))
    if c["dormant"]:
        alerts.append(("متوسط", f"حسابات غايبة 14 يوم أو أكتر: {admin_k(c['dormant'])} من {len(active)}", "اسأل عينة منهم عن السبب. (مقاس)"))
    if not paid:
        alerts.append(("منخفض", f"مفيش حساب مدفوع من {n}", "حدّد إيه اللي يستاهل الدفع قبل أي باقة. (مقاس)"))
    ideas = [
        "شغّل «أول 10 دقايق»: ارفع ملف تجريبي، افتح الاستلام، حمّل النسخة. (تقدير)",
        "اسأل عملاء فعّالين سؤال واحد: أنهي شاشة وفّرت وقت؟ ورتّب التطوير عليه. (تقدير)",
        "انشر «ما الجديد» كل نسخة بلقطة قبل/بعد على بيانات وهمية. (تقدير)",
    ]
    drafts = {
        "تذكير تجديد": "أهلاً {الاسم}، اشتراكك في مساعد الصيدلي هينتهي يوم {التاريخ}. لو عايز تكمّل قولي أجدّد لك المدة.",
        "ترحيب لمن لم يدخل": "أهلاً {الاسم}، حسابك جاهز. أسهل بداية: جرّب زرار البيانات التجريبية وافتح «استلام سريع». لو وقفت في خطوة ابعتلي.",
        "سؤال عن الحال لمن غاب": "أهلاً {الاسم}، لاحظت إنك مدخلتش من فترة. فيه حاجة وقفتك؟ رأيك هيوجّه التطوير الجاي.",
    }
    avg = round(sum(weeks) / 4, 1)
    out.update({"active": len(active), "disabled": n - len(active), "paid": paid, "free": n - paid,
                "paid_share": round(100 * paid / n, 1), "new7": new7, "new30": new30, "weekly_signups": weeks, "weekly_avg": avg,
                "forecast_label": "تقدير: متوسط آخر 4 أسابيع (" + str(sum(weeks)) + " تسجيل). مش توقع مؤكد.",
                "counts": c, "alerts": alerts, "ideas": ideas, "drafts": drafts, "extra": extra or {}})
    return out

def admin_briefing(ins):
    if ins.get("insufficient"):
        return "📋 ملخص " + ins["today"] + "\n" + ADMIN_INSUFFICIENT
    L = [f"📋 ملخص {ins['today']}"]
    L.append(f"الحسابات: {ins['active']} شغال من {ins['total']}. مدفوع {ins['paid']} من {ins['total']} ({ins['paid_share']}%).")
    L.append(f"جديد: {admin_k(ins['new7'])} آخر 7 أيام، {admin_k(ins['new30'])} آخر 30 يوم. {ins['forecast_label']}")
    if ins["alerts"]:
        L.append("محتاج انتباه:")
        for sev, txt, act in ins["alerts"]:
            L.append(f"- [{sev}] {txt}. {act}")
    else:
        L.append("مفيش تنبيهات دلوقتي.")
    return "\n".join(L)

def admin_health_summary(store, today=None):
    """توزيع صحة الحسابات بالشرائح بس (مفيش جدول فردي). الدرجة تقدير بقواعد معلنة."""
    t = today or dt.date.today()
    users = (store or {}).get("users", {}) or {}
    if len(users) < ADMIN_K:
        return [{"الشريحة": "بيانات غير كافية", "العدد": "-", "من": len(users)}]
    rs = {r.get("username") for r in (store or {}).get("reset_requests", []) or []}
    bands = {"🔴 خطر": 0, "🟡 انتبه": 0, "✅ كويس": 0}
    for u, r in users.items():
        sc, _ = account_health(r, t, u in rs)
        bands["🔴 خطر" if sc < 50 else ("🟡 انتبه" if sc < 80 else "✅ كويس")] += 1
    return [{"الشريحة": b, "العدد": admin_k(v), "من": len(users)} for b, v in bands.items()]

def account_health(rec, today=None, has_reset=False):
    t = today or dt.date.today()
    score, why = 100, []
    if not rec.get("enabled"):
        return 0, ["الحساب متوقف"]
    ll = _d(rec.get("last_login")) if rec.get("last_login") else None
    if ll is None:
        score -= 40; why.append("عمره ما دخل (-40)")
    else:
        g = (t - ll).days
        if g >= 30: score -= 40; why.append(f"غايب {g} يوم (-40)")
        elif g >= 14: score -= 25; why.append(f"غايب {g} يوم (-25)")
        elif g >= 7: score -= 10; why.append(f"آخر دخول من {g} أيام (-10)")
    ex = _d(rec.get("expires")) if rec.get("expires") else None
    if ex is not None:
        left = (ex - t).days
        if left < 0: score -= 35; why.append("الاشتراك منتهي (-35)")
        elif left <= 7: score -= 15; why.append(f"ينتهي بعد {left} يوم (-15)")
    if has_reset:
        score -= 10; why.append("طلب كلمة سر مفتوح (-10)")
    return max(0, score), why or ["مفيش خصومات"]

def admin_week_plan(store, today=None):
    """خطة أسبوع بفئات مجمّعة، من غير أسماء. العدّادات الصغيرة بتتخفي."""
    ins = admin_insights(store, today)
    if ins["insufficient"]:
        return [{"أولوية": "-", "الإجراء": ADMIN_INSUFFICIENT, "السبب": "العينة " + str(ins["total"]) + " من " + str(ADMIN_K)}]
    c = ins["counts"]; n = ins["total"]
    plan = []
    if c["resets"]: plan.append((1, "راجع طلبات كلمة السر المفتوحة من تبويب المستخدمين", f"{admin_k(c['resets'])} من {n} (مقاس)"))
    if c["expired_enabled"]: plan.append((1, "جدّد أو عطّل الحسابات المنتهية", f"{admin_k(c['expired_enabled'])} منتهي ومفعّل (مقاس)"))
    if c["expiring7"]: plan.append((2, "جهّز تذكير تجديد (مسودة)", f"{admin_k(c['expiring7'])} ينتهي خلال 7 أيام (مقاس)"))
    if c["dormant"]: plan.append((3, "اسأل عينة من الغايبين عن السبب", f"{admin_k(c['dormant'])} غايب 14 يوم+ (مقاس)"))
    if c["never"]: plan.append((3, "راجع تجربة أول دخول", f"{admin_k(c['never'])} ما دخلش (مقاس)"))
    if not ins["paid"]: plan.append((4, "اسأل 3 عملاء إيه اللي يستاهل الدفع قبل أي باقة", f"0 مدفوع من {n} (مقاس)"))
    plan.append((5, "اختار شاشة واحدة وحسّنها بناءً على كلام عميل فعلي", "تقدير"))
    plan.sort(key=lambda x: x[0])
    return [{"أولوية": p, "الإجراء": a, "السبب": w} for p, a, w in plan]

def admin_anomalies(store, today=None):
    users = (store or {}).get("users", {}) or {}
    if len(users) < ADMIN_K:
        return [ADMIN_INSUFFICIENT]
    t = today or dt.date.today()
    out = []
    byday = {}
    for r in users.values():
        d = r.get("created")
        if d: byday[d] = byday.get(d, 0) + 1
    for d, cnt in sorted(byday.items()):
        if cnt >= ADMIN_K:
            out.append(f"تسجيل جماعي: {cnt} حساب في يوم {d}. لو مش حملة منك افحص.")
    act = [r for r in users.values() if r.get("enabled")]
    dorm = sum(1 for r in act if r.get("last_login") and (t - (_d(r["last_login"]) or t)).days >= 14)
    nev = sum(1 for r in act if not r.get("last_login"))
    if act and (dorm + nev) * 2 > len(act):
        out.append(f"أكتر من نص الحسابات الشغالة خاملة: {admin_k(dorm + nev)} من {len(act)}.")
    rq = len((store or {}).get("reset_requests", []) or [])
    if rq * 3 >= len(users) and rq >= 2:
        out.append(f"طلبات كلمة سر كتير: {admin_k(rq)} من {len(users)}. افحص لو فيه مشكلة دخول.")
    return out or ["مفيش شذوذ واضح بالقواعد دي."]

def admin_funnel(store, today=None):
    t = today or dt.date.today()
    users = (store or {}).get("users", {}) or {}
    n = len(users)
    nm = ["أول استيراد ناجح", "أول مسودة أوردر", "محاولات مقابل إتمام"]
    if n < ADMIN_K:
        return {"rows": [{"الخطوة": "بيانات غير كافية", "العدد": "-", "من": n, "النسبة": None}], "not_measured": nm, "caveat": ADMIN_INSUFFICIENT, "enabled": None}
    logged = [r for r in users.values() if r.get("last_login")]
    recent = [r for r in logged if _d(r["last_login"]) and 0 <= (t - _d(r["last_login"])).days <= 7]
    paid = [r for r in users.values() if r.get("plan") == "paid"]
    rows = [{"الخطوة": a, "العدد": admin_k(b), "من": n, "النسبة": round(100 * b / n, 1)} for a, b in
            [("سجّل", n), ("دخل مرة على الأقل", len(logged)), ("دخل آخر 7 أيام (مؤشر نشاط)", len(recent)), ("مدفوع", len(paid))]]
    return {"rows": rows, "not_measured": nm, "caveat": "العينة " + str(n) + " حساب. مفيش مقارنة A/B.", "enabled": None}

def admin_decision_brief(store, today=None):
    t = today or dt.date.today()
    ins = admin_insights(store, t)
    if ins["insufficient"]:
        return {"action": "استنى لحد ما يوصل عدد الحسابات %d أو جرّب الديمو" % ADMIN_K, "evidence": [ADMIN_INSUFFICIENT, "العينة " + str(ins["total"]) + " من " + str(ADMIN_K)],
                "upside": "تجنّب قرار مبني على عينة صغيرة", "risk": "التأخير في فهم المستخدمين؛ كلّم العملاء مباشرة في الوقت ده",
                "next_check": "ارجع لما العدد يوصل %d" % ADMIN_K, "label": "تقدير بقواعد: مش توصية مؤكدة", "n": ins["total"]}
    c, n, act, stamp = ins["counts"], ins["total"], ins["active"], ins["today"]
    if c["resets"]:
        a, e1, up, rk = "راجع طلبات كلمة السر المفتوحة", f"طلبات كلمة سر مفتوحة: {admin_k(c['resets'])} من {n} حساب ({stamp})", "عملاء يرجعوا يشتغلوا", "إرسال الكلمة بطريقة غير آمنة؛ استخدم قناة خاصة"
    elif c["expired_enabled"]:
        a, e1, up, rk = "جدّد أو عطّل الحسابات المنتهية", f"منتهية ومفعّلة: {admin_k(c['expired_enabled'])} من {act} شغال ({stamp})", "اتساق الاشتراكات", "تعطيل حساب لسه محتاجه؛ اسأل الأول"
    elif c["expiring7"]:
        a, e1, up, rk = "جهّز تذكير تجديد (مسودة)", f"تنتهي خلال 7 أيام: {admin_k(c['expiring7'])} من {act} شغال ({stamp})", "تجديد مبكر", "رسالة تبان ضغط بيع؛ خليها سؤال"
    elif c["never"]:
        a, e1, up, rk = "راجع تجربة أول دخول", f"ما دخلتش أبدًا: {admin_k(c['never'])} من {act} شغال ({stamp})", "تفعيل أكتر", "المشكلة ممكن تبقى في الشاشة الأولى نفسها"
    elif c["dormant"]:
        a, e1, up, rk = "اسأل عينة من الغايبين عن السبب", f"غايبة 14 يوم+: {admin_k(c['dormant'])} من {act} شغال ({stamp})", "معرفة سبب التوقف", "ردود قليلة"
    else:
        a, e1, up, rk = "كلّم عملاء فعّالين واسألهم أنهي شاشة وفّرت وقت", f"مفيش تنبيهات من {n} حساب ({stamp})", "ترتيب التطوير على كلام حقيقي", "رأي واحد مش دليل"
    e2 = f"المدفوع {ins['paid']} من {n} ({ins['paid_share']}%)؛ التغطية: سجل الحسابات بس، مفيش بيانات استخدام"
    return {"action": a, "evidence": [e1, e2], "upside": up, "risk": rk, "next_check": "ارجع بعد 7 أيام (" + (t + dt.timedelta(days=7)).isoformat() + ")", "label": "تقدير بقواعد: مش توصية مؤكدة", "n": n}

def pricing_sandbox(price_egp, base_accounts, conversion_pct, monthly_cost_egp):
    try:
        p, b, c, k = float(price_egp), int(base_accounts), float(conversion_pct), float(monthly_cost_egp)
    except Exception:
        return None
    if min(p, b, c, k) < 0 or c > 100 or any(x != x for x in (p, c, k)) or p == 0:
        return None
    payers = int(round(b * c / 100))
    rev = round(payers * p, 2)
    be = int(-(-k // p)) if k > 0 else 0
    return {"currency": "EGP", "hypothetical": True, "payers": payers, "monthly_revenue": rev, "monthly_cost": k, "net": round(rev - k, 2), "break_even_payers": be,
            "note": "افتراضي مش فعلي. الأسعار دي مش متحققة من السوق، ومفيش حاجة اتغيّرت في الباقات."}

_ADMIN_INTENTS = [
    (("ملخص", "صباح", "briefing", "النهارده", "النهاردة", "اخبار", "أخبار"), "brief"),
    (("خطر", "مشكل", "تنبيه", "انتبه", "عاجل"), "alerts"),
    (("نمو", "تسجيل", "جديد", "توقع", "اتجاه"), "growth"),
    (("باقة", "سعر", "تسعير", "مدفوع", "دفع", "تحويل", "ايراد", "إيراد"), "pricing"),
    (("غايب", "خامل", "نشاط", "تجديد", "انتهاء"), "churn"),
    (("خطة", "اسبوع", "أسبوع", "أولويات", "اولويات"), "plan"),
    (("شذوذ", "غريب", "مريب"), "anom"),
    (("صحة", "درجة"), "health"),
    (("رسالة", "مسودة", "اكتب"), "drafts"),
    (("فكرة", "أفكار", "افكار", "استراتيجية", "تسويق", "محتوى"), "ideas"),
]

def admin_ask(ins, question, store=None, today=None):
    """راوتر كلمات مفتاحية. كل الردود مجمّعة. أي اسم حساب في السؤال بيتجاهل ومش بيتعمل عليه تقرير."""
    q = (question or "").strip().lower()
    if not q:
        return "اكتب سؤالك: ملخص، تنبيهات، نمو، باقات، خمول، خطة الأسبوع، شذوذ، صحة، مسودات، أفكار."
    kind = next((k for keys, k in _ADMIN_INTENTS if any(w in q for w in keys)), None)
    if kind is None:
        return "ده برا اللي أقدر أحسبه (أرقام مجمّعة من سجل الحسابات). اسأل عن: ملخص، تنبيهات، نمو، باقات، خمول، خطة، شذوذ، صحة، مسودات، أفكار. ومبجاوبش عن حساب بعينه هنا."
    if ins.get("insufficient") and kind not in ("pricing", "ideas"):
        return ADMIN_INSUFFICIENT
    if kind == "brief": return admin_briefing(ins)
    if kind == "alerts": return "\n".join(f"- [{s}] {t}. {a}" for s, t, a in ins["alerts"]) or "مفيش تنبيهات."
    if kind == "growth": return f"تسجيلات آخر 4 أسابيع: {ins['weekly_signups']}. {ins['forecast_label']}"
    if kind == "pricing":
        return ("مفيش سعر متحقق من السوق عندي. جرّب صندوق التسعير الافتراضي بالجنيه. " + ("" if ins.get("insufficient") else f"المدفوع {ins['paid']} من {ins['total']}.") + " (تقدير)")
    if kind == "churn":
        c = ins["counts"]; return f"غايبين 14 يوم+: {admin_k(c['dormant'])} | ما دخلوش: {admin_k(c['never'])} | ينتهوا خلال 7 أيام: {admin_k(c['expiring7'])} | منتهي ومفعّل: {admin_k(c['expired_enabled'])} (من {ins['active']} شغال)."
    if kind == "plan": return "\n".join(f"{p['أولوية']}. {p['الإجراء']} ({p['السبب']})" for p in admin_week_plan(store, today))
    if kind == "anom": return "\n".join("- " + a for a in admin_anomalies(store, today))
    if kind == "health": return "\n".join(f"{r['الشريحة']}: {r['العدد']} من {r['من']}" for r in admin_health_summary(store, today))
    if kind == "drafts": return "\n\n".join(f"✉️ {k}:\n{v}" for k, v in ins["drafts"].items()) + "\n(مسودات عامة بس: انت اللي تراجع وتبعت.)"
    return "\n".join("- " + x for x in ins["ideas"])

def admin_export_text(store, today=None):
    ins = admin_insights(store, today)
    L = [admin_briefing(ins), "", "خطة الأسبوع:"]
    for p in admin_week_plan(store, today):
        L.append(f"{p['أولوية']}. {p['الإجراء']} ({p['السبب']})")
    L += ["", "شذوذ:"] + ["- " + a for a in admin_anomalies(store, today)]
    return "\n".join(L)


# ---------- v141: نصائح عامة بمصدر (MedlinePlus، NLM) ----------
_ML = "https://medlineplus.gov/druginfo/meds/"
_TIPS_MISSED = "لو نسيت جرعة: خدها أول ما تفتكر، ولو قرب ميعاد الجرعة الجاية سيبها وكمّل مواعيدك، ومتضاعفش الجرعة."
MED_TIPS = {
    "acetaminophen": {"alias": ("paracetamol", "acetaminophen"), "src": _ML + "a681004.html",
        "tips": ["بيستخدم لتخفيف الألم الخفيف إلى المتوسط وخفض الحرارة.", "كمّل أكلك العادي إلا لو دكتورك قال غير كده.",
                 "الدواء ده غالبًا بيتاخد عند الحاجة. لو الدكتور كتبه بانتظام وفاتتك جرعة: خدها أول ما تفتكر، ولو قرب ميعاد الجرعة الجاية سيبها، ومتضاعفش."]},
    "ibuprofen": {"alias": ("ibuprofen",), "src": _ML + "a682159.html",
        "tips": ["بيخفف الألم والتورم والتيبس في التهاب المفاصل والألم الخفيف إلى المتوسط، وآلام الدورة.", "كمّل أكلك العادي إلا لو دكتورك قال غير كده.", _TIPS_MISSED]},
    "amoxicillin": {"alias": ("amoxicillin", "amoxycillin"), "src": _ML + "a685001.html",
        "tips": ["مضاد حيوي من عائلة البنسلين. مبيعالجش البرد ولا الإنفلونزا.", "كمّل أكلك العادي إلا لو دكتورك قال غير كده.", _TIPS_MISSED]},
    "metformin": {"alias": ("metformin",), "src": _ML + "a696005.html",
        "tips": ["بيستخدم لمرض السكر من النوع التاني، بيقلل السكر اللي بيتمتص من الأكل واللي بيطلعه الكبد.", "اتبع نصايح الأكل والرياضة من دكتورك وكُل أكل صحي.", _TIPS_MISSED]},
    "omeprazole": {"alias": ("omeprazole",), "src": _ML + "a693050.html",
        "tips": ["بيستخدم لأعراض ارتجاع المريء وحرقان المعدة.", "كمّل أكلك العادي إلا لو دكتورك قال غير كده.", _TIPS_MISSED]},
    "atorvastatin": {"alias": ("atorvastatin",), "src": _ML + "a600045.html",
        "tips": ["بيقلل الكوليسترول وخطر الجلطات والسكتة.", "اتبع أكل قليل الدهون والكوليسترول، وكلّم دكتورك عن الجريب فروت وعصيره.", _TIPS_MISSED]},
    "amlodipine": {"alias": ("amlodipine",), "src": _ML + "a692044.html",
        "tips": ["بيستخدم لضغط الدم العالي وبعض أنواع ألم الصدر.", "لو الدكتور كتبلك أكل قليل الملح، اتبعه بدقة.",
                 "لو نسيت جرعة: خدها أول ما تفتكر، ولو باقي أقل من 12 ساعة على الجرعة الجاية سيبها، ومتضاعفش."]},
    "azithromycin": {"alias": ("azithromycin",), "src": _ML + "a697037.html",
        "tips": ["مضاد حيوي. مبيعالجش البرد ولا الإنفلونزا.", "كمّل أكلك العادي إلا لو دكتورك قال غير كده.", _TIPS_MISSED]},
    "cetirizine": {"alias": ("cetirizine",), "src": _ML + "a623043.html",
        "tips": ["مضاد هيستامين لأعراض الحساسية: عطس، سيلان الأنف، حكة، وكمان الأرتيكاريا.", "كمّل أكلك العادي إلا لو دكتورك قال غير كده.", _TIPS_MISSED]},
    "diclofenac": {"alias": ("diclofenac",), "src": _ML + "a689002.html",
        "tips": ["بيخفف الألم والتورم والتيبس في التهاب المفاصل والألم الخفيف إلى المتوسط.", "كمّل أكلك العادي إلا لو دكتورك قال غير كده.", _TIPS_MISSED]},
}
MED_TIPS_NOTE = "معلومات عامة من مصدر عام، مش نصيحة طبية ولا قرار جرعات. اسأل الدكتور أو الصيدلي."


def tips_for(active):
    """General, sourced tips only for a single-ingredient match. Returns None if not exactly one known ingredient."""
    import re as _re
    parts = [p for p in _re.split(r"[+/,;&]| and ", str(active or "").lower()) if p.strip()]
    if len(parts) != 1:
        return None
    w = _re.sub(r"[^a-z]", " ", parts[0]).split()
    for k, v in MED_TIPS.items():
        if any(a in w for a in v["alias"]):
            return {"ingredient": k, "tips": v["tips"], "src": v["src"], "note": MED_TIPS_NOTE}
    return None


# ---------- v147: مسودة توزيع الطلبية على الموردين (مسودة بس، مفيش إرسال) ----------
def split_order(allo, cmp_, min_order=None, terms_days=None, monthly_rate=0.0):
    """Split the suggested order across suppliers. Start from the cheapest offer per item.
    A supplier whose order total is under its minimum is merged into the next-cheapest
    suppliers only when EVERY one of its items has an alternative; otherwise it stays and
    is flagged. monthly_rate (percent per month, user-entered, default 0) turns credit days
    into an effective price: nothing is assumed when it is 0. Returns (lines_df, summary_df,
    notes). Draft only."""
    min_order = {str(k): float(v or 0) for k, v in (min_order or {}).items()}
    terms_days = {str(k): float(v or 0) for k, v in (terms_days or {}).items()}
    rate = float(monthly_rate or 0) / 100.0
    notes = []
    if allo is None or len(allo) == 0 or cmp_ is None or len(cmp_) == 0:
        return pd.DataFrame(), pd.DataFrame(), ["مفيش عروض أو كميات مقترحة عشان نوزع."]
    need = {str(r["الصنف"]): int(r["الكمية المقترحة"]) for _, r in cmp_.iterrows() if int(r["الكمية المقترحة"] or 0) > 0}
    if not need:
        return pd.DataFrame(), pd.DataFrame(), ["مفيش أصناف محتاجة طلب دلوقتي."]
    def eff(net, sup):
        return float(net) * (1 + rate * terms_days.get(sup, 0.0) / 30.0)
    opts = {}
    for item, qty in need.items():
        g = allo[allo["item"] == item]
        if len(g) == 0:
            continue
        ok = g[~g["short_dated"]] if "short_dated" in g.columns else g
        g = ok if len(ok) else g
        lst = sorted(((eff(r["net"], str(r["supplier"])), float(r["net"]), str(r["supplier"])) for _, r in g.iterrows()))
        opts[item] = lst
    assign = {it: 0 for it in opts}
    def cur(it):
        return opts[it][assign[it]]
    def totals():
        t = {}
        for it in opts:
            _, net, sup = cur(it)
            t[sup] = t.get(sup, 0.0) + net * need[it]
        return t
    base_total = sum(cur(it)[1] * need[it] for it in opts)
    dropped = set()
    for _ in range(20):
        t = totals()
        low = sorted((v, s) for s, v in t.items() if min_order.get(s, 0) > 0 and v < min_order[s] and s not in dropped)
        if not low:
            break
        _, sup = low[0]
        dropped.add(sup)
        its = [it for it in opts if cur(it)[2] == sup]
        alt = {}
        for it in its:
            k = next((i for i, o in enumerate(opts[it]) if o[2] != sup and o[2] not in dropped), None)
            if k is None:
                alt = None
                break
            alt[it] = k
        if alt is None:
            notes.append(f"«{sup}» تحت الحد الأدنى ومفيش بديل لكل أصنافه، فاضل زي ما هو مع علامة.")
            continue
        for it, k in alt.items():
            assign[it] = k
        notes.append(f"«{sup}» كان تحت الحد الأدنى، فاتنقلت أصنافه لأرخص مورد بديل.")
    rows = []
    for it in opts:
        e, net, sup = cur(it)
        rows.append({"الصنف": it, "المورد": sup, "الكمية": need[it], "السعر بعد الخصم": round(net, 2),
                     "إجمالي السطر": round(net * need[it], 2), "أيام الآجل": int(terms_days.get(sup, 0))})
    lines = pd.DataFrame(rows)
    tot = lines.groupby("المورد")["إجمالي السطر"].sum()
    srows = []
    for sup, v in tot.items():
        m = min_order.get(sup, 0)
        srows.append({"المورد": sup, "عدد الأصناف": int((lines["المورد"] == sup).sum()), "الإجمالي": round(float(v), 2),
                      "الحد الأدنى": m, "أيام الآجل": int(terms_days.get(sup, 0)),
                      "الحالة": ("تحت الحد الأدنى ⚠️" if m > 0 and v < m else "تمام")})
    summ = pd.DataFrame(srows)
    extra = round(float(lines["إجمالي السطر"].sum()) - base_total, 2)
    notes.append(f"تكلفة التوزيع مقارنة بأرخص مورد لكل صنف: {extra:+,.2f} جنيه." if extra else "التوزيع نفس تكلفة أرخص مورد لكل صنف.")
    if rate == 0 and any(v > 0 for v in terms_days.values()):
        notes.append("الآجل معروض للمقارنة بس: ما اتحسبش في السعر لأن نسبة التمويل الشهرية صفر.")
    return lines, summ, notes


def split_order_messages(lines, buyer=""):
    """Per-supplier draft texts from split_order lines (draft: the user reviews and sends)."""
    if lines is None or len(lines) == 0:
        return []
    df = lines.rename(columns={"المورد": "أرخص مورد", "الكمية": "الكمية المقترحة"})
    df = df.assign(**{"حد أدنى عند الأرخص": 0})
    return build_order_messages(df, buyer)


# ---------- v148: لصق عرض مورد من إكسيل ----------
def parse_pasted_offer(text, supplier):
    """Rows (same shape as parse_excel) from a block copied out of Excel (tab separated,
    first line is the header). Reuses parse_excel so column guessing stays identical.
    Returns [] when the paste has no header + data rows. Never raises."""
    try:
        import io as _io
        lines = [l for l in str(text or "").replace("\r", "").split("\n") if l.strip()]
        if len(lines) < 2:
            return []
        sep = "\t" if "\t" in lines[0] else (";" if ";" in lines[0] else ",")
        df = pd.read_csv(_io.StringIO("\n".join(lines)), sep=sep, dtype=str, keep_default_na=False, engine="python", on_bad_lines="skip")
        if df.shape[1] < 2 or df.empty:
            return []
        bio = _io.BytesIO()
        df.to_excel(bio, index=False)
        bio.seek(0)
        bio.name = "pasted.xlsx"
        return parse_excel(bio, supplier)
    except Exception:
        return []


# ---------- v149: مساعد الأدمن بالذكاء الاصطناعي (أرقام مجمّعة فقط) ----------
_PII_RE = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+|@\w+|\+?\d[\d\s-]{6,}\d|https?://\S+")

def admin_ai_context(ins):
    """نص مجمّع للإرسال للنموذج: أرقام مجمّعة بس، العدّادات الصغيرة متخفية بنفس admin_k.
    مفيش أسماء حسابات ولا طلبات فردية. يرجع None لو العينة أقل من K."""
    if not ins or ins.get("insufficient"):
        return None
    c = ins.get("counts") or {}
    L = [f"التاريخ: {ins['today']}",
         f"إجمالي الحسابات: {ins['total']} | شغال: {ins['active']} | مدفوع: {ins['paid']} ({ins['paid_share']}%)",
         f"جديد آخر 7 أيام: {admin_k(ins['new7'])} | آخر 30 يوم: {admin_k(ins['new30'])}",
         f"تسجيلات آخر 4 أسابيع (الأقدم للأحدث): {[admin_k(x) for x in ins['weekly_signups']]}",
         f"خمول 14 يوم+: {admin_k(c.get('dormant', 0))} | ما دخلوش: {admin_k(c.get('never', 0))} | ينتهوا خلال 7 أيام: {admin_k(c.get('expiring7', 0))} | منتهي ومفعّل: {admin_k(c.get('expired_enabled', 0))} | طلبات إعادة تعيين: {admin_k(c.get('resets', 0))}"]
    for sev, txt, act in ins.get("alerts", []):
        L.append(f"تنبيه [{sev}]: {txt}")
    return "\n".join(L)

_ADMIN_AI_SYS = ("إنت مساعد أدمن لمنتج برمجي (مساعد صيدلي) بتتكلم مصري، مختصر وعملي. "
                 "هتاخد ملخص أرقام مجمّعة عن الحسابات وسؤال من الأدمن. اعتمد على الأرقام دي بس. "
                 "ماتخترعش أرقام ولا أسماء ولا أسعار سوق. لو الإجابة محتاجة بيانات مش موجودة قول كده. "
                 "قدّم تحليل وأولويات وأفكار ومسودات رسائل عامة بقوالب ({الاسم}). "
                 "إنت ماتنفذش أي حاجة: ماتغيّرش باقات ولا تبعت رسائل ولا تعطّل حسابات، الأدمن هو اللي ينفّذ. "
                 "فرّق بين رقم مقاس (من البيانات) وتقدير (رأيك).")

def admin_ai_ask(ins, question, api_key, model=GROQ_MODEL, history=None):
    """يرجع (True, رد) أو (False, سبب). fail-closed: عينة صغيرة = مفيش إرسال لأي حاجة.
    السؤال بيتنضّف من إيميلات وأرقام تليفون ولينكات و@ قبل الإرسال."""
    q = (question or "").strip()
    if not q:
        return False, "اكتب سؤالك الأول."
    ctx = admin_ai_context(ins)
    if ctx is None:
        return False, ADMIN_INSUFFICIENT
    if not (api_key or "").strip():
        return False, "مفتاح الذكاء الاصطناعي مش متظبط."
    q = _PII_RE.sub("[محذوف]", q)[:600]
    msgs = [{"role": "system", "content": _ADMIN_AI_SYS},
            {"role": "user", "content": "الأرقام المجمّعة:\n" + ctx + "\n\nسؤال الأدمن: " + q}]
    try:
        r = _req.post(GROQ_URL, headers={"Authorization": "Bearer " + api_key.strip(), "Content-Type": "application/json"},
                      json={"model": model, "temperature": 0.3, "max_tokens": 800, "messages": msgs}, timeout=30)
        if r.status_code == 401: return False, "المفتاح مرفوض."
        if r.status_code == 429: return False, "الحد المجاني وصل لأقصاه دلوقتي."
        if r.status_code != 200: return False, f"الخدمة ردت بخطأ ({r.status_code})."
        txt = (((r.json().get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
        return (True, txt) if txt else (False, "مفيش رد واضح.")
    except _req.Timeout:
        return False, "الرد اتأخر."
    except Exception:
        return False, "مش قادر أوصل للخدمة دلوقتي."


# ---------- v149: مساعد الأدمن بخطوات متعددة (أدوات قراءة مجمّعة فقط) ----------
def _admin_tool_defs():
    def fn(name, desc):
        return {"type": "function", "function": {"name": name, "description": desc,
                "parameters": {"type": "object", "properties": {}, "required": []}}}
    return [fn("get_summary", "ملخص أرقام الحسابات المجمّعة (إجمالي، شغال، مدفوع، جديد)"),
            fn("get_alerts", "تنبيهات الأدمن المجمّعة"),
            fn("get_growth", "تسجيلات آخر 4 أسابيع وتقدير النمو"),
            fn("get_churn", "الخمول والانتهاء والحسابات اللي ما دخلتش"),
            fn("get_funnel", "قمع: سجّل، دخل، نشط آخر 7 أيام، مدفوع"),
            fn("get_week_plan", "خطة الأسبوع المقترحة بالقواعد"),
            fn("get_anomalies", "شذوذ في الأرقام المجمّعة"),
            fn("get_drafts", "قوالب رسائل عامة (مسودات، مش بتتبعت)")]

def _admin_run_tool(name, ins, store, today):
    """أدوات قراءة بس. كل مخرجاتها مجمّعة ومتخفّي فيها العدّادات الصغيرة. مفيش أداة بتغيّر أو بتبعت."""
    try:
        if name == "get_summary": return admin_ai_context(ins) or ADMIN_INSUFFICIENT
        if name == "get_alerts": return "\n".join(f"[{s}] {t}" for s, t, a in ins.get("alerts", [])) or "مفيش تنبيهات."
        if name == "get_growth": return f"{[admin_k(x) for x in ins['weekly_signups']]} | {ins['forecast_label']}"
        if name == "get_churn":
            c = ins["counts"]
            return (f"غايب 14+: {admin_k(c['dormant'])} | ما دخلوش: {admin_k(c['never'])} | بينتهوا خلال 7: {admin_k(c['expiring7'])} "
                    f"| منتهي ومفعّل: {admin_k(c['expired_enabled'])} من {ins['active']} شغال")
        if name == "get_funnel":
            f = admin_funnel(store, today)
            return "\n".join(f"{r['الخطوة']}: {r['العدد']} من {r['من']}" for r in f["rows"]) + "\n" + f["caveat"]
        if name == "get_week_plan":
            return "\n".join(f"{p['أولوية']}. {p['الإجراء']} ({p['السبب']})" for p in admin_week_plan(store, today))
        if name == "get_anomalies": return "\n".join(admin_anomalies(store, today))
        if name == "get_drafts": return "\n".join(f"{k}: {v}" for k, v in ins.get("drafts", {}).items())
    except Exception:
        return "الأداة مش متاحة دلوقتي."
    return "أداة غير معروفة."

_ADMIN_AGENT_SYS = ("إنت مساعد أدمن لمنتج برمجي (مساعد صيدلي) بتتكلم مصري، مختصر وعملي. عندك أدوات قراءة بس لأرقام مجمّعة. "
                    "نادي على الأدوات اللي محتاجها (أكتر من خطوة لو لزم) قبل ما تجاوب، واعتمد على نتايجها بس. "
                    "ماتخترعش أرقام ولا أسماء ولا أسعار سوق. مفيش عندك أي أداة تنفّذ: ماتدّعيش إنك غيّرت أو بعتّ حاجة، "
                    "الأدمن هو اللي ينفّذ. فرّق بين رقم مقاس (من الأدوات) وتقدير (رأيك). اختم بأولويات قصيرة لو مناسب.")

def admin_agent_ask(ins, store, question, api_key, today=None, model=GROQ_MODEL, max_steps=4):
    """حلقة أدوات متعددة الخطوات. يرجع (True, رد, [أسماء الأدوات المستخدمة]) أو (False, سبب, [])."""
    q = (question or "").strip()
    if not q: return False, "اكتب سؤالك الأول.", []
    if admin_ai_context(ins) is None: return False, ADMIN_INSUFFICIENT, []
    if not (api_key or "").strip(): return False, "مفتاح الذكاء الاصطناعي مش متظبط.", []
    q = _PII_RE.sub("[محذوف]", q)[:600]
    msgs = [{"role": "system", "content": _ADMIN_AGENT_SYS}, {"role": "user", "content": q}]
    used = []
    try:
        for step in range(max_steps + 1):
            body = {"model": model, "temperature": 0.2, "max_tokens": 900, "messages": msgs}
            if step < max_steps:
                body["tools"] = _admin_tool_defs(); body["tool_choice"] = "auto"
            r = _req.post(GROQ_URL, headers={"Authorization": "Bearer " + api_key.strip(), "Content-Type": "application/json"}, json=body, timeout=30)
            if r.status_code == 401: return False, "المفتاح مرفوض.", used
            if r.status_code == 429: return False, "الحد المجاني وصل لأقصاه دلوقتي.", used
            if r.status_code != 200: return False, f"الخدمة ردت بخطأ ({r.status_code}).", used
            m = (r.json().get("choices") or [{}])[0].get("message") or {}
            calls = m.get("tool_calls") or []
            if not calls:
                txt = (m.get("content") or "").strip()
                return (True, txt, used) if txt else (False, "مفيش رد واضح.", used)
            msgs.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": calls})
            for c in calls[:4]:
                nm = ((c.get("function") or {}).get("name") or "")
                used.append(nm)
                msgs.append({"role": "tool", "tool_call_id": c.get("id", ""), "content": _admin_run_tool(nm, ins, store, today)})
        return False, "المساعد ما خلّصش في الخطوات المسموحة.", used
    except _req.Timeout:
        return False, "الرد اتأخر.", used
    except Exception:
        return False, "مش قادر أوصل للخدمة دلوقتي.", used


# ---------------- v168: حاسبة الرحلة وسجل الرحلات ----------------

TRIP_COLS = ["رقم الرحلة", "التاريخ", "من", "إلى", "المسافة كم", "قيمة البضاعة",
             "قيمة البيع المتوقعة", "تكلفة المندوب", "يومية السائق", "تكلفة العربية", "البنزين",
             "مصاريف الطريق", "نصيب التكاليف الثابتة", "الفاقد والمرتجعات", "تكلفة أجل التحصيل",
             "إجمالي التكاليف", "صافي الربح", "الهامش %", "ملاحظة", "المندوب", "وسيلة النقل"]
TRIP_NUM = ["المسافة كم", "قيمة البضاعة", "قيمة البيع المتوقعة", "تكلفة المندوب",
            "يومية السائق", "تكلفة العربية", "البنزين", "مصاريف الطريق", "نصيب التكاليف الثابتة",
            "الفاقد والمرتجعات", "تكلفة أجل التحصيل",
            "إجمالي التكاليف", "صافي الربح", "الهامش %"]

# إحداثيات تقريبية لمدن مصر (تقدير) — المسافة بتتحسب منها بمعامل طريق 1.25
CITY_KM = {
    "منيا القمح": (30.594, 31.255), "الزقازيق": (30.588, 31.502), "بنها": (30.467, 31.184),
    "شبراخيت": (31.108, 30.717), "دمنهور": (31.040, 30.470), "كفر الشيخ": (31.111, 30.939),
    "إسكندرية": (31.200, 29.917), "القاهرة": (30.044, 31.236), "الجيزة": (30.013, 31.209),
    "شبرا الخيمة": (30.129, 31.242), "طنطا": (30.786, 31.000), "المحلة الكبرى": (30.969, 31.164),
    "المنصورة": (31.041, 31.379), "دمياط": (31.417, 31.814), "بورسعيد": (31.265, 32.302),
    "الإسماعيلية": (30.596, 32.272), "السويس": (29.967, 32.550), "بلبيس": (30.420, 31.562),
    "فاقوس": (30.729, 31.793), "أبو كبير": (30.726, 31.672), "العاشر من رمضان": (30.297, 31.740),
    "السادات": (30.361, 30.530), "الفيوم": (29.308, 30.843), "بني سويف": (29.074, 31.098),
    "المنيا": (28.101, 30.750), "أسيوط": (27.181, 31.184), "سوهاج": (26.556, 31.695),
    "قنا": (26.155, 32.716), "الأقصر": (25.687, 32.640), "أسوان": (24.089, 32.900),
    "مرسى مطروح": (31.354, 27.237), "الغردقة": (27.258, 33.812), "شرم الشيخ": (27.915, 34.330),
    "6 أكتوبر": (29.952, 30.914), "حلوان": (29.841, 31.334), "كفر الدوار": (31.134, 30.129),
    "إدكو": (31.299, 30.293), "رشيد": (31.404, 30.416), "سيدي سالم": (31.271, 30.786),
    "بيلا": (31.206, 31.194), "دسوق": (31.132, 30.646), "ميت غمر": (30.716, 31.259),
    "أجا": (30.941, 31.290), "السنبلاوين": (30.882, 31.464), "طلخا": (31.053, 31.378),
}
ROAD_FACTOR = 1.25  # معامل تحويل المسافة المستقيمة لطريق (تقدير)

def _hav_km(a, b):
    import math
    la1, lo1 = CITY_KM[a]; la2, lo2 = CITY_KM[b]
    r = 6371.0
    p1, p2 = math.radians(la1), math.radians(la2)
    dp = math.radians(la2 - la1); dl = math.radians(lo2 - lo1)
    h = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.asin(min(1.0, math.sqrt(h)))

def city_list():
    return sorted(CITY_KM.keys())

def city_distance(a, b):
    """مسافة تقريبية بين مدينتين (كم، تقدير من الإحداثيات × معامل طريق).
    نفس المدينة → 0. مدينة مش في الجدول → None (المستخدم يكتب المسافة بنفسه، مفيش تخمين)."""
    a, b = str(a or "").strip(), str(b or "").strip()
    if not a or not b:
        return None
    if a == b:
        return 0.0
    if a not in CITY_KM or b not in CITY_KM:
        return None
    km = _hav_km(a, b) * ROAD_FACTOR
    return round(km / 5) * 5

def fuel_cost(km, km_per_liter, liter_price):
    """تكلفة البنزين = مسافة ÷ استهلاك × سعر اللتر. مدخلات ناقصة أو صفر → None (مفيش تخمين)."""
    km, kpl, lp = num(km), num(km_per_liter), num(liter_price)
    if km is None or kpl in (None, 0) or lp is None:
        return None
    return round(km / kpl * lp, 2)

def fixed_share(monthly_fixed, trips_per_month=None, month_sales=None, trip_revenue=None):
    """نصيب الرحلة من التكاليف الشهرية الثابتة (مرتبات/إيجار/نفقات) — تقدير بطريقتين:
    على عدد الرحلات، أو على نسبة قيمة الرحلة من مبيعات الشهر. مدخلات ناقصة → None."""
    mf = num(monthly_fixed)
    if mf is None:
        return None
    tpm = num(trips_per_month)
    if tpm not in (None, 0):
        return round(mf / tpm, 2)
    ms, tr = num(month_sales), num(trip_revenue)
    if ms not in (None, 0) and tr is not None:
        return round(mf * tr / ms, 2)
    return None

def trip_calc(goods_cost, expected_revenue, rep_cost=0, vehicle_cost=0, fuel=0,
              road=0, fixed=0, required_profit=0):
    """حساب الرحلة كامل. كل خانة فاضية بتتحسب صفر (اختيارية) معلمة، ومفيش رقم بيتخمّن.
    يرجع: إجمالي تكاليف الرحلة، التكلفة الكلية مع البضاعة، الصافي، الهامش، سعر التعادل."""
    g = num(goods_cost) or 0.0
    rev = num(expected_revenue) or None  # صفر أو فاضي = لسه مدخلش -> مفيش صافي متخمّن
    rep = num(rep_cost) or 0.0; veh = num(vehicle_cost) or 0.0
    fu = num(fuel) or 0.0; rd = num(road) or 0.0; fx = num(fixed) or 0.0
    rp = num(required_profit) or 0.0
    trip_cost = round(rep + veh + fu + rd + fx, 2)
    total = round(g + trip_cost, 2)
    net = round(rev - total, 2) if rev is not None else None
    margin = round(net / rev * 100, 1) if (rev not in (None, 0) and net is not None) else None
    breakeven = round(total + rp, 2)  # أقل قيمة بيع تغطي التكاليف + الربح المطلوب
    return {"تكاليف الرحلة": trip_cost, "التكلفة الكلية": total, "صافي الربح": net,
            "الهامش %": margin, "سعر التعادل": breakeven, "حقق المطلوب": (net is not None and net >= rp)}

def fix_trips(df):
    """يفضّي سجل الرحلات: صفوف من غير من/إلى بتتشال، الأرقام العربية بتتقرا،
    الأعمدة الناقصة بتتعمل فاضية. مفيش تخمين لأي قيمة."""
    import pandas as pd
    if df is None or not hasattr(df, "columns"):
        return pd.DataFrame(columns=TRIP_COLS)
    d = df.copy()
    for c in TRIP_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[TRIP_COLS].copy()
    for c in ("رقم الرحلة", "التاريخ", "من", "إلى", "ملاحظة", "المندوب", "وسيلة النقل"):
        d[c] = d[c].astype(str).str.strip().replace({"nan": "", "None": ""})
    for c in TRIP_NUM:
        d[c] = _pn(d[c])
    d = d[(d["من"] != "") & (d["إلى"] != "")]
    return d.reset_index(drop=True)


def assign_trip(trips_df, trip_no, rep="", vehicle="", vehicles=None):
    """يعيّن مندوب ووسيلة نقل لرحلة موجودة. فشل-مغلق: الرحلة لازم تكون موجودة،
    ووسيلة النقل لو اتكتبت لازم تكون من وسائل النقل المتعرفة في الإعدادات.
    يرجع (الجدول الجديد، اتغير؟، رسالة)."""
    d = fix_trips(trips_df)
    idx = d.index[d["رقم الرحلة"].astype(str).str.strip() == str(trip_no).strip()]
    if not len(idx):
        return d, False, "الرحلة مش موجودة"
    v = str(vehicle or "").strip()
    if v:
        known = {str(x.get("name", "")).strip() for x in (vehicles or [])}
        if v not in known:
            return d, False, "وسيلة النقل دي مش متعرفة في الإعدادات"
    i = idx[0]
    r = str(rep or "").strip()
    if not r and not v:
        return d, False, "اكتب مندوب أو اختار وسيلة نقل"
    if r:
        d.at[i, "المندوب"] = r
    if v:
        d.at[i, "وسيلة النقل"] = v
    return d, True, "اتحفظ التعيين"

def trip_schedule(trips_df):
    """جدولة الرحلات لكل مندوب ولكل وسيلة نقل: عدد الرحلات وإجمالي الكم وإجمالي التكاليف وصافي الربح.
    بس الرحلات المتعيّنة. فشل-مغلق: رحلة من غير إجمالي تكاليف مسجل مش بتتحسب في المجاميع (مش صفر)."""
    d = fix_trips(trips_df)
    cols = ["العدد", "إجمالي الكم", "إجمالي التكاليف", "صافي الربح"]
    def _grp(key):
        sub = d[d[key].astype(str).str.strip() != ""]
        rows = []
        for name, g in sub.groupby(sub[key].astype(str).str.strip()):
            km = pd.to_numeric(g["المسافة كم"], errors="coerce")
            tc = pd.to_numeric(g["إجمالي التكاليف"], errors="coerce")
            pf = pd.to_numeric(g["صافي الربح"], errors="coerce")
            rows.append({key: name, "العدد": len(g),
                         "إجمالي الكم": round(km.sum(), 2) if km.notna().any() else None,
                         "إجمالي التكاليف": round(tc.sum(), 2) if tc.notna().any() else None,
                         "صافي الربح": round(pf.sum(), 2) if pf.notna().any() else None})
        return pd.DataFrame(rows, columns=[key] + cols)
    return _grp("المندوب"), _grp("وسيلة النقل")

def next_trip_no(trips_df):
    """أول رقم رحلة فاضل: أكبر رقم + 1، أو 1 لو مفيش رحلات."""
    if trips_df is None or not hasattr(trips_df, "columns") or trips_df.empty:
        return 1
    try:
        nums = pd.to_numeric(trips_df["رقم الرحلة"], errors="coerce").dropna()
        return int(nums.max()) + 1 if len(nums) else 1
    except Exception:
        return 1

def add_trip(trips_df, rec):
    """يضيف رحلة للسجل (فشل-مغلق): لازم من وإلى، والمسافة صفر أو أكتر لو مكتوبة.
    يرجع (الجدول الجديد، قائمة أخطاء)."""
    errs = []
    if not str(rec.get("من", "")).strip():
        errs.append("اكتب مدينة البداية (من)")
    if not str(rec.get("إلى", "")).strip():
        errs.append("اكتب مدينة النهاية (إلى)")
    km = num(rec.get("المسافة كم"))
    if km is not None and km < 0:
        errs.append("المسافة مش ممكن تكون سالبة")
    if errs:
        return fix_trips(trips_df), errs
    row = {c: rec.get(c, "") for c in TRIP_COLS}
    import pandas as pd
    d = fix_trips(trips_df)
    nr = pd.DataFrame([row], columns=TRIP_COLS)
    d = nr if d.empty else pd.concat([d, nr], ignore_index=True)
    return fix_trips(d), []

# ---------- v169: نموذج تكلفة التوزيع الكامل (احترافي، كل الافتراضات معلّمة تقدير) ----------
# مصادر الافتراضات: نشرة bygarage.co لميزانية صيانة السيارة في مصر (أغسطس 2026):
# صيانة واستهلاك عربية اقتصادية 30-55 ألف ج/سنة على 15 ألف كم = حوالي 2-3.7 ج/كم.
# استهلاك القيمة: عربية ~900 ألف تفقد ~20% سنويا = 180 ألف/سنة على 15 ألف كم = 12 ج/كم (خذنا 8 تحفظا).
# الموتوسيكل والنقل نسب مقدرة على نفس المنهج. كل رقم (تقدير) والمستخدم يعدله مرة واحدة على الواقع.
VEHICLE_COST_PROFILES = {
    "موتوسيكل":  {"maint_km": 0.8, "tires_km": 0.4, "depr_km": 2.0, "consumption": 35.0},
    "عربية":     {"maint_km": 2.5, "tires_km": 1.0, "depr_km": 8.0, "consumption": 12.0},
    "نقل/فان":   {"maint_km": 4.0, "tires_km": 2.0, "depr_km": 15.0, "consumption": 8.0},
}
DEFAULT_VEHICLE_TYPE = "عربية"
# أجل التحصيل: تكلفة رأس المال الشهرية الافتراضية 2% (تقدير، يعدلها المستخدم). صفر = بلا تكلفة أجل.
DEFAULT_CAPITAL_PCT_M = 2.0
# فاقد ومرتجعات: نسبة من قيمة البضاعة. الافتراضي صفر (لا افتراض خسارة) ونقترح 1-3% كتقدير شائع.
SUGGESTED_LOSS_PCT = (1.0, 3.0)

def vehicle_profile(vtype):
    """بروفايل تكلفة الكيلو لنوع وسيلة النقل. نوع غير معروف -> بروفايل العربية الافتراضي (تقدير)."""
    return dict(VEHICLE_COST_PROFILES.get(str(vtype or "").strip(), VEHICLE_COST_PROFILES[DEFAULT_VEHICLE_TYPE]))

def trip_full_calc(km, goods, revenue, vehicle_cost_km=None, vtype=None,
                   fuel_price=None, consumption=None,
                   driver=0, rep=0, road=0, fixed=0,
                   loss_pct=0, collect_days=0, capital_pct_m=None, required=0):
    """حساب الرحلة بالتكلفة الكاملة. كل مكوّن ليه مصدر معلّم:
    (إدخالك) كتبه المستخدم، (تقدير) افتراض قابل للتعديل، (من رحلاتك) متوسط متعلّم.
    أي قيمة مجهولة تتساب None ومكانهاش بيتخمّن. يرجع breakdown + النتايج الأساسية."""
    d = num(km)
    g = num(goods) or 0.0
    lines = []  # (البند، القيمة، المصدر)
    vk = num(vehicle_cost_km)
    # البنزين: من سعر يكتبه المستخدم + استهلاك. لو الاستهلاك مش مكتوب نستخدم تقدير نوع العربية.
    # لو فيه تكلفة كيلو مسجلة (شاملة) البنزين بيتجاهل عشان ميتحسبش مرتين
    c = num(consumption)
    c_from_profile = False
    if not c and vtype:
        c = vehicle_profile(vtype)["consumption"]
        c_from_profile = True
    fu = fuel_cost(d, c, fuel_price) if vk is None else None
    if fu is not None:
        lines.append(("البنزين", fu, "إدخالك + استهلاك تقدير" if c_from_profile else "إدخالك"))
    # صيانة + كاوتش وزيت + استهلاك قيمة: تقدير من نوع العربية ما لم يكن المستخدم سجل تكلفة كيلو خاصة
    prof = vehicle_profile(vtype)
    if d is not None and vk is None:
        for lbl, key in (("الصيانة", "maint_km"), ("الكاوتش والزيت", "tires_km"), ("استهلاك قيمة العربية", "depr_km")):
            lines.append((lbl, round(d * prof[key], 2), "تقدير"))
    elif d is not None and vk is not None:
        lines.append(("تكلفة العربية (مسجلة)", round(d * vk, 2), "إدخالك"))
    dr = num(driver) or 0.0; rp = num(rep) or 0.0; rd = num(road) or 0.0; fx = num(fixed) or 0.0
    if dr: lines.append(("يومية السائق", dr, "إدخالك"))
    if rp: lines.append(("تكلفة المندوب", rp, "إدخالك"))
    if rd: lines.append(("مصاريف الطريق (تحميل ورسوم)", rd, "إدخالك"))
    if fx: lines.append(("نصيب التكاليف الثابتة", fx, "تقدير"))
    lp = num(loss_pct) or 0.0
    loss = round(g * lp / 100.0, 2) if lp else 0.0
    if loss: lines.append(("فاقد ومرتجعات", loss, "تقدير" ))
    cpm = num(capital_pct_m)
    cd = num(collect_days) or 0.0
    rev_n = num(revenue)
    delay = 0.0
    if cd and rev_n:
        if cpm is None:
            cpm = DEFAULT_CAPITAL_PCT_M
        delay = round(rev_n * (cpm / 100.0) / 30.0 * cd, 2)
        lines.append(("تكلفة أجل التحصيل", delay, "تقدير"))
    # بنود الصيانة/الكاوتش/الاستهلاك التقديرية تتحسب هنا مباشرة
    est_cost = round(sum(v for lbl, v, _ in lines if lbl in ("الصيانة", "الكاوتش والزيت", "استهلاك قيمة العربية")), 2)
    trip_cost = round((fu or 0.0) + (round(d*vk,2) if (d is not None and vk is not None) else est_cost) + dr + rp + rd + fx + loss + delay, 2)
    total = round(g + trip_cost, 2)
    rp_req = num(required) or 0.0
    net = round(rev_n - total, 2) if rev_n else None
    margin = round(net / rev_n * 100, 1) if (rev_n and net is not None) else None
    return {"البنود": lines, "تكاليف الرحلة": trip_cost, "التكلفة الكلية": total,
            "صافي الربح": net, "الهامش %": margin,
            "سعر التعادل": round(total + rp_req, 2),
            "حقق المطلوب": (net is not None and net >= rp_req)}

def learned_averages(trips_df):
    """متوسطات حقيقية من رحلات المستخدم المحفوظة. مفيش رحلات -> None. مفيش رقم بيتخمّن."""
    t = fix_trips(trips_df)
    if t is None or not hasattr(t, "empty") or t.empty:
        return None
    out = {"عدد الرحلات": len(t)}
    km = _pn(t["المسافة كم"]).dropna() if "المسافة كم" in t else pd.Series(dtype=float)
    cost = _pn(t["إجمالي التكاليف"]).dropna() if "إجمالي التكاليف" in t else pd.Series(dtype=float)
    goods = _pn(t["قيمة البضاعة"]).dropna() if "قيمة البضاعة" in t else pd.Series(dtype=float)
    marg = _pn(t["الهامش %"]).dropna() if "الهامش %" in t else pd.Series(dtype=float)
    if len(km) and len(cost) and km.sum() > 0:
        out["متوسط تكلفة الكيلو"] = float(round((cost - goods.reindex(cost.index, fill_value=0)).sum() / km.sum(), 2))
    if len(marg):
        out["متوسط الهامش %"] = float(round(marg.mean(), 1))
    return out if len(out) > 1 else None

def profit_suggestion(res, required=0):
    """اقتراح نصي: إيه اللي يخلي الرحلة تحقق المطلوب. مبني على أرقام الحساب نفسه فقط."""
    if not res or res.get("صافي الربح") is None:
        return "سجّل قيمة البيع المتوقعة الأول عشان أقدر أقترح."
    req = num(required) or 0.0
    if res["حقق المطلوب"]:
        return "الرحلة محققة المطلوب. ثبّت الأسعار دي في سجل رحلاتك."
    # البيع الناقص = سعر التعادل - البيع الحالي
    current_rev = res["التكلفة الكلية"] + (res["صافي الربح"] or 0)
    short = round(res["سعر التعادل"] - current_rev, 2)
    cost_cut = round(res["تكاليف الرحلة"] - ((current_rev - req) - (res["التكلفة الكلية"] - res["تكاليف الرحلة"])), 2)
    return (f"عشان تحقق المطلوب: إما البيع يزيد {short:,.0f} ج.م عن المتوقع، "
            f"أو تكاليف الرحلة تنزل {max(cost_cut, 0):,.0f} ج.م، "
            f"أو راجع بند الفاقد والبنزين لو أعلى من رحلاتك المعتادة.")

def osrm_distance_km(city_a, city_b):
    """مسافة طريق تقديرية من OSRM (خادم الديمو العام، مجاني بلا مفتاح).
    بيتنده فقط بطلب المستخدم (زر). أسماء مدن فقط تتبعت، والمصدر بيتعرض مع النتيجة.
    يرجع (كم، رسالة مصدر) أو (None، سبب الفشل)."""
    a = CITY_KM.get(str(city_a or "").strip()); b = CITY_KM.get(str(city_b or "").strip())
    if not a or not b:
        return None, "مدينة غير معروفة في جدولنا - المسافة تتكتب يدوي"
    try:
        import urllib.request, json as _j
        url = ("https://router.project-osrm.org/route/v1/driving/"
               f"{a[1]},{a[0]};{b[1]},{b[0]}?overview=false")
        req = urllib.request.Request(url, headers={"User-Agent": "pharmacist-assistant-eg/1.0 (distance check, user-triggered)"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = _j.loads(r.read().decode("utf-8"))
        routes = data.get("routes") or []
        if not routes:
            return None, "OSRM ملقاش طريق بين المدينتين"
        km = round(routes[0]["distance"] / 1000.0, 1)
        return km, "المسافة على الطريق من OSRM / OpenStreetMap (تقدير) — © OpenStreetMap contributors, ODbL"
    except Exception as e:
        return None, "تعذر الاتصال بخادم الخرائط - المسافة تتكتب يدوي"

# ==================== v171: خطوط التوزيع المتكررة وتقارير البيع واسأل عن البيع ====================
ROUTE_COLS = ["الخط", "اليوم", "المندوب", "وسيلة النقل", "العميل", "ملاحظات"]
ROUTE_DAYS = ["السبت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"]

def fix_routes(df):
    """يفضّي شيت خطوط التوزيع: صف من غير خط أو عميل بيتشال، يوم غلط بيتفضّى،
    مفيش تخمين لأي قيمة. لا يفشل أبدا."""
    if df is None or not hasattr(df, "columns"):
        return pd.DataFrame(columns=ROUTE_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in ROUTE_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[ROUTE_COLS].copy()
    for c in ROUTE_COLS:
        d[c] = d[c].fillna("").astype(str).str.strip()
    d.loc[~d["اليوم"].isin(ROUTE_DAYS), "اليوم"] = ""
    return d[(d["الخط"] != "") & (d["العميل"] != "")].reset_index(drop=True)

def add_route_stop(routes, route, day, rep, vehicle, customer, notes=""):
    """يضيف محطة لخط توزيع. يرجع (الجدول الجديد، رسالة خطأ أو فاضي). فشل مغلق: اسم خط أو عميل فاضي = مفيش إضافة."""
    d = fix_routes(routes)
    route, customer = str(route or "").strip(), str(customer or "").strip()
    if not route or not customer:
        return d, "اكتب اسم الخط واختار العميل الأول."
    row = {"الخط": route, "اليوم": day if day in ROUTE_DAYS else "", "المندوب": str(rep or "").strip(),
           "وسيلة النقل": str(vehicle or "").strip(), "العميل": customer, "ملاحظات": str(notes or "").strip()}
    return pd.concat([d, pd.DataFrame([row])], ignore_index=True), ""

def remove_route_stop(routes, row_idx):
    """يمسح محطة برقم سطرها الظاهر. رقم خارج النطاق = مفيش تغيير (فشل مغلق)."""
    d = fix_routes(routes)
    try:
        i = int(row_idx)
    except (TypeError, ValueError):
        return d
    if i < 0 or i >= len(d):
        return d
    return d.drop(d.index[i]).reset_index(drop=True)

def route_names(routes):
    return sorted(fix_routes(routes)["الخط"].unique().tolist())

def routes_for_day(routes, day):
    """محطات يوم معين مرتبة بالخط ثم بترتيب الكتابة."""
    d = fix_routes(routes)
    return d[d["اليوم"] == day].reset_index(drop=True)

STORAGE_COLS = ["المكان", "النوع", "ثلاجة", "ملاحظات"]
STORAGE_TYPES = ["رف", "منطقة", "درج", "غرفة", "أخرى"]
TEMPLOG_COLS = ["التاريخ", "الوقت", "المكان", "الدرجة", "المصدر", "ملاحظة"]

def fix_storage(df):
    """يفضّي شيت أماكن التخزين: صف من غير اسم مكان بيتشال، تكرار نفس الاسم بيتحتفظ بأوله بس،
    علم الثلاجة «نعم» أو فاضي. مفيش تخمين لأي قيمة. لا يفشل أبدا."""
    if df is None or not hasattr(df, "columns"):
        return pd.DataFrame(columns=STORAGE_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in STORAGE_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[STORAGE_COLS].copy()
    for c in STORAGE_COLS:
        d[c] = d[c].fillna("").astype(str).str.strip()
    d["ثلاجة"] = d["ثلاجة"].apply(lambda v: "نعم" if v in ("نعم", "1", "true", "True", "أيوه", "ايوه") else "")
    d = d[d["المكان"] != ""].reset_index(drop=True)
    seen, keep = set(), []
    for ix, r in d.iterrows():
        k = norm(r["المكان"])
        if k in seen:
            continue
        seen.add(k)
        keep.append(ix)
    return d.loc[keep].reset_index(drop=True)

def add_storage_place(storage, name, ptype="", fridge=False, notes=""):
    """يضيف مكان تخزين. يرجع (الجدول الجديد، رسالة خطأ أو فاضي). فشل مغلق: اسم فاضي أو مكرر = مفيش إضافة."""
    d = fix_storage(storage)
    name = str(name or "").strip()
    if not name:
        return d, "اكتب اسم المكان الأول (مثال: رف 3 أو ثلاجة اللقاحات)."
    if norm(name) in set(norm(x) for x in d["المكان"]):
        return d, "المكان ده متعرف قبل كده — عدّل اسمه أو امسح القديم الأول."
    row = {"المكان": name, "النوع": str(ptype or "").strip(), "ثلاجة": "نعم" if fridge else "", "ملاحظات": str(notes or "").strip()}
    return pd.concat([d, pd.DataFrame([row])], ignore_index=True), ""

def remove_storage_place(storage, row_idx):
    """يمسح مكان برقم سطره الظاهر. رقم خارج النطاق = مفيش تغيير (فشل مغلق)."""
    d = fix_storage(storage)
    try:
        i = int(row_idx)
    except (TypeError, ValueError):
        return d
    if i < 0 or i >= len(d):
        return d
    return d.drop(d.index[i]).reset_index(drop=True)

def fridge_places(storage):
    """أسماء الأماكن المعلّمة ثلاجة (سلسلة تبريد 2-8 درجة)."""
    d = fix_storage(storage)
    return set(d.loc[d["ثلاجة"] == "نعم", "المكان"].tolist())

def fix_templog(df):
    """يفضّي سجل قراءات الحرارة: سطر من غير مكان أو من غير درجة رقمية بيتشال،
    المصدر دايما «يدوي» (القراءات بيدخلها المستخدم بنفسه). مفيش تخمين. لا يفشل أبدا."""
    if df is None or not hasattr(df, "columns"):
        return pd.DataFrame(columns=TEMPLOG_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in TEMPLOG_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[TEMPLOG_COLS].copy()
    for c in ("التاريخ", "الوقت", "المكان", "المصدر", "ملاحظة"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    d["الدرجة"] = _pn(d["الدرجة"], errors="coerce")
    d.loc[d["المصدر"] == "", "المصدر"] = "يدوي"
    return d[(d["المكان"] != "") & (d["الدرجة"].notna())].reset_index(drop=True)

def add_temp_reading(templog, place, temp_c, note="", date_str="", time_str=""):
    """يسجل قراءة حرارة يدوية لمكان. يرجع (السجل الجديد، رسالة خطأ أو فاضي).
    فشل مغلق: مكان فاضي أو درجة مش رقم = مفيش تسجيل. المصدر بيتكتب «يدوي» دايما."""
    d = fix_templog(templog)
    place = str(place or "").strip()
    if not place:
        return d, "اختار المكان الأول. لو لسه معرفتوش، ضيفه من فورم أماكن التخزين فوق."
    t = num(temp_c)
    if t is None:
        return d, "اكتب درجة الحرارة رقم (مثال: 5 أو 5.5)."
    if not date_str:
        import datetime as _dt
        date_str = _dt.date.today().isoformat()
    if not time_str:
        import datetime as _dt2
        time_str = _dt2.datetime.now().strftime("%H:%M")
    row = {"التاريخ": str(date_str), "الوقت": str(time_str), "المكان": place, "الدرجة": t,
           "المصدر": "يدوي", "ملاحظة": str(note or "").strip()}
    return pd.concat([d, pd.DataFrame([row])], ignore_index=True), ""

def temp_range_bad(templog, storage):
    """قراءات الأماكن المعلّمة ثلاجة اللي خارج نطاق سلسلة التبريد (2-8 درجة حسب WHO GDP).
    أماكن مش ثلاجة مالهاش نطاق متعرف، فقراءاتها مش بتتحكم (مش بنخمّن نطاق)."""
    d = fix_templog(templog)
    if d.empty:
        return pd.DataFrame(columns=TEMPLOG_COLS + ["الحالة"])
    fr = set(norm(x) for x in fridge_places(storage))
    d = d.copy()
    d["_fr"] = d["المكان"].apply(lambda v: norm(v) in fr)
    bad = d[d["_fr"] & ((d["الدرجة"] < COLD_RANGE[0]) | (d["الدرجة"] > COLD_RANGE[1]))].copy()
    if bad.empty:
        return pd.DataFrame(columns=TEMPLOG_COLS + ["الحالة"])
    bad["الحالة"] = bad["الدرجة"].apply(lambda t: "أقل من 2" if t < COLD_RANGE[0] else "أعلى من 8")
    return bad[TEMPLOG_COLS + ["الحالة"]].reset_index(drop=True)

def cold_stock_report(stock, storage):
    """تقرير الأصناف المبردة من المخزون: أصناف موقعها مكان معلّم ثلاجة، وأصناف اسمها يوحي
    إنها مبردة (قايمة الكلمات المحافظة) بس موقعها مش ثلاجة أو فاضي — دي تحذير.
    يرجع (أصناف في ثلاجة، أصناف يبدو إنها مبردة برة الثلاجة). مش بنخمّن: المجهول None مش بيتقال مبرد."""
    st_ok = fix_stock_sheet(stock)
    fr = set(norm(x) for x in fridge_places(storage))
    cold_cols = ["الصنف", "الموقع", "الكمية"]
    in_fridge, suspect = [], []
    if st_ok.empty:
        return pd.DataFrame(columns=cold_cols), pd.DataFrame(columns=cold_cols)
    for _, r in st_ok.iterrows():
        loc = str(r.get("الموقع") or "").strip()
        in_f = bool(loc) and norm(loc) in fr
        if in_f:
            in_fridge.append({"الصنف": r["الصنف"], "الموقع": loc, "الكمية": r.get("الكمية", "")})
        elif cold_chain_required(r["الصنف"]) is True:
            suspect.append({"الصنف": r["الصنف"], "الموقع": loc or "(فاضي)", "الكمية": r.get("الكمية", "")})
    return pd.DataFrame(in_fridge, columns=cold_cols), pd.DataFrame(suspect, columns=cold_cols)

DISPATCH_COLS = ["رقم الإذن", "التاريخ", "رقم الفاتورة", "العميل", "الحالة", "المستلم", "التوقيع", "وقت التسليم", "ملاحظات"]
DISPATCH_STATUSES = ["قيد التجهيز", "خرج للتسليم", "اتسلّم"]

def fix_dispatch(df):
    """يفضّي شيت أذون الصرف: صف من غير رقم إذن أو رقم فاتورة بيتشال، تكرار نفس الإذن بيتحتفظ بأوله،
    الحالة واحدة من قيد التجهيز/خرج للتسليم/اتسلّم وإلا بترجع قيد التجهيز. مفيش تخمين لحالة. لا يفشل أبدا."""
    if df is None or not hasattr(df, "columns"):
        return pd.DataFrame(columns=DISPATCH_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in DISPATCH_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[DISPATCH_COLS].copy()
    for c in DISPATCH_COLS:
        d[c] = d[c].apply(lambda v: "" if v is None else str(v).strip())
    d = d[(d["رقم الإذن"] != "") & (d["رقم الفاتورة"] != "")]
    d = d[~d.duplicated(subset=["رقم الإذن"], keep="first")]
    d["الحالة"] = d["الحالة"].apply(lambda s: s if s in DISPATCH_STATUSES else "قيد التجهيز")
    return d.reset_index(drop=True)

def next_dispatch_no(disp):
    """أول رقم إذن فاضل: أكبر رقم + 1، أو 1 لو مفيش أذون."""
    d = fix_dispatch(disp)
    nums = pd.to_numeric(d["رقم الإذن"], errors="coerce").dropna()
    return int(nums.max()) + 1 if len(nums) else 1

def dispatch_pick_lines(inv, inv_no):
    """سطور التجهيز لفاتورة: الصنف والتشغيلة والكمية من سطور الفاتورة نفسها. من غير سطور يرجع جدول فاضي."""
    d = fix_sales_inv(inv)
    d = d[d["رقم الفاتورة"].astype(str).str.strip() == str(inv_no).strip()]
    cols = ["الصنف", "التشغيلة", "الكمية"]
    return d[cols].reset_index(drop=True) if len(d) else pd.DataFrame(columns=cols)

def create_dispatch(disp, inv, inv_no, date_str="", notes=""):
    """ينشئ إذن تجهيز من فاتورة موجودة. فشل مغلق: فاتورة من غير سطور يرجع (الجدول زي ما هو، 0).
    الإذن الجديد حالته «قيد التجهيز» دايما."""
    d = fix_dispatch(disp)
    lines = dispatch_pick_lines(inv, inv_no)
    if not len(lines):
        return d, 0
    iv = fix_sales_inv(inv)
    iv = iv[iv["رقم الفاتورة"].astype(str).str.strip() == str(inv_no).strip()]
    customer = str(iv.iloc[0]["العميل"] or "").strip()
    no = next_dispatch_no(d)
    row = {c: "" for c in DISPATCH_COLS}
    row["رقم الإذن"] = str(no)
    row["التاريخ"] = str(date_str or "").strip() or pd.Timestamp.now().strftime("%Y-%m-%d")
    row["رقم الفاتورة"] = str(inv_no).strip()
    row["العميل"] = customer
    row["الحالة"] = "قيد التجهيز"
    row["ملاحظات"] = str(notes or "").strip()
    return pd.concat([d, pd.DataFrame([row], columns=DISPATCH_COLS)], ignore_index=True), no

def advance_dispatch(disp, dsp_no, receiver="", signature="", when=""):
    """يحرك إذن خطوة واحدة لقدام بس: قيد التجهيز -> خرج للتسليم -> اتسلّم.
    الوصول لـ «اتسلّم» لازم اسم مستلم وتوقيع نصي، ووقت التسليم بيتسجل تلقائي. مفيش رجوع ولا تخطي.
    يرجع (الجدول، اتغير؟، رسالة). لا يفشل باستثناء."""
    d = fix_dispatch(disp)
    idx = d.index[d["رقم الإذن"] == str(dsp_no).strip()]
    if not len(idx):
        return d, False, "الإذن مش موجود"
    i = idx[0]
    cur = d.at[i, "الحالة"]
    if cur == "اتسلّم":
        return d, False, "الإذن اتسلّم خلاص"
    if cur == "قيد التجهيز":
        d.at[i, "الحالة"] = "خرج للتسليم"
        return d, True, "اتسجل خروج للتسليم"
    r = str(receiver or "").strip()
    s = str(signature or "").strip()
    if not r or not s:
        return d, False, "تسجيل التسليم محتاج اسم المستلم والتوقيع النصي"
    d.at[i, "الحالة"] = "اتسلّم"
    d.at[i, "المستلم"] = r
    d.at[i, "التوقيع"] = s
    d.at[i, "وقت التسليم"] = str(when or "").strip() or pd.Timestamp.now().strftime("%Y-%m-%d %H:%M")
    return d, True, "اتسجل التسليم"

def _inv_amounts(inv):
    """سطور فواتير البيع بإجمالي وربح كل سطر. الصافي = الكمية × السعر بعد الخصم.
    الربح بيتحسب بس لما التكلفة مسجلة (فشل مغلق: من غير تكلفة الربح NaN مش صفر)."""
    d = fix_sales_inv(inv)
    if d.empty:
        d["_صافي"] = pd.Series(dtype=float)
        d["_ربح"] = pd.Series(dtype=float)
        return d
    d = d.copy()
    _unit = d["سعر البيع"].fillna(0) * (1 - d["الخصم %"].fillna(0) / 100.0)
    d["_صافي"] = d["الكمية"].fillna(0) * _unit
    d["_ربح"] = d["الكمية"].fillna(0) * (_unit - d["التكلفة"])
    return d

def sales_by_channel(inv):
    """إجمالي البيع والربح حسب القناة. القنوات من فواتيره هو، مش قائمة ثابتة."""
    d = _inv_amounts(inv)
    if d.empty:
        return pd.DataFrame(columns=["القناة", "عدد الفواتير", "إجمالي البيع", "الربح"])
    d = d.copy()
    d["القناة"] = d["القناة"].replace("", "غير محددة")
    g = d.groupby("القناة").agg(**{"عدد الفواتير": ("رقم الفاتورة", "nunique"), "إجمالي البيع": ("_صافي", "sum")}).reset_index()
    p = d.groupby("القناة")["_ربح"].sum(min_count=1).reset_index().rename(columns={"_ربح": "الربح"})
    return g.merge(p, on="القناة").sort_values("إجمالي البيع", ascending=False)

def sales_by_customer(inv):
    """إجمالي البيع والربح حسب العميل، الأعلى بيعا الأول."""
    d = _inv_amounts(inv)
    if d.empty:
        return pd.DataFrame(columns=["العميل", "عدد الفواتير", "إجمالي البيع", "الربح"])
    d = d.copy()
    d["العميل"] = d["العميل"].replace("", "غير مسمى")
    g = d.groupby("العميل").agg(**{"عدد الفواتير": ("رقم الفاتورة", "nunique"), "إجمالي البيع": ("_صافي", "sum")}).reset_index()
    p = d.groupby("العميل")["_ربح"].sum(min_count=1).reset_index().rename(columns={"_ربح": "الربح"})
    return g.merge(p, on="العميل").sort_values("إجمالي البيع", ascending=False)

def sales_top_items(inv, n=10):
    """أكتر الأصناف بيعا بالكمية، مع إجمالي البيع."""
    d = _inv_amounts(inv)
    if d.empty:
        return pd.DataFrame(columns=["الصنف", "الكمية المباعة", "إجمالي البيع"])
    g = (d.groupby("الصنف")
           .agg(**{"الكمية المباعة": ("الكمية", "sum"), "إجمالي البيع": ("_صافي", "sum")})
           .reset_index().sort_values(["الكمية المباعة", "إجمالي البيع"], ascending=False))
    return g.head(int(n)).reset_index(drop=True)

def sales_totals(inv, day=None):
    """(عدد الفواتير، إجمالي البيع، الربح، عدد السطور الناقصة تكلفة) ليوم معين أو للكل.
    الربح بيتجمع من السطور اللي ليها تكلفة بس، وعدد الناقص بيتقال بصراحة."""
    d = _inv_amounts(inv)
    if day is not None and not d.empty:
        d = d[_pdt(d["التاريخ"]) == pd.Timestamp(day)]
    if d.empty:
        return 0, 0.0, None, 0
    no_cost = int(d["التكلفة"].isna().sum())
    prof = None if no_cost == len(d) else float(d["_ربح"].sum(min_count=1))
    return int(d["رقم الفاتورة"].nunique()), float(d["_صافي"].sum()), prof, no_cost


# ---------------- مرتجعات العملاء والفاقد (v175) ----------------

CUSTRET_COLS = ["رقم المرتجع", "التاريخ", "رقم الإذن", "رقم الفاتورة", "العميل", "الصنف", "التشغيلة",
                "الكمية المرتجعة", "صالح يرجع للمخزون", "تالف (فاقد)", "السبب", "تكلفة الوحدة", "قيمة الفاقد"]

def fix_custreturns(df):
    """يفضّي شيت مرتجعات العملاء: صف من غير رقم مرتجع أو إذن أو صنف بيتشال، الكميات بتتقري رقم،
    الصالح + التالف لازم يساوا الكمية المرتجعة وإلا الصف بيتشال (مفيش تخمين للتقسيم). لا يفشل أبدا."""
    if df is None or not hasattr(df, "columns"):
        return pd.DataFrame(columns=CUSTRET_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in CUSTRET_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[CUSTRET_COLS].copy()
    for c in ("رقم المرتجع", "التاريخ", "رقم الإذن", "رقم الفاتورة", "العميل", "الصنف", "التشغيلة", "السبب"):
        d[c] = d[c].apply(lambda v: "" if v is None else str(v).strip()).replace({"nan": "", "None": "", "NaT": ""})
    for c in ("الكمية المرتجعة", "صالح يرجع للمخزون", "تالف (فاقد)", "تكلفة الوحدة", "قيمة الفاقد"):
        d[c] = _pn(d[c], errors="coerce")
    d = d[(d["رقم المرتجع"] != "") & (d["رقم الإذن"] != "") & (d["الصنف"] != "")]
    d = d[d["الكمية المرتجعة"].fillna(0) > 0]
    _good = d["صالح يرجع للمخزون"].fillna(0)
    _bad = d["تالف (فاقد)"].fillna(0)
    d = d[(_good + _bad - d["الكمية المرتجعة"]).abs() < 0.001]
    d = d[~d.duplicated(subset=["رقم المرتجع", "الصنف", "التشغيلة"], keep="first")]
    return d.reset_index(drop=True)

def next_custret_no(cre):
    """أول رقم مرتجع فاضل: أكبر رقم + 1، أو 1 لو مفيش مرتجعات."""
    d = fix_custreturns(cre)
    nums = pd.to_numeric(d["رقم المرتجع"], errors="coerce").dropna()
    return int(nums.max()) + 1 if len(nums) else 1

def returnable_lines(inv, disp, cre, dsp_no):
    """السطور القابلة للارتجاع من إذن اتسلّم: سطور فاتورته ناقص اللي اترجع قبل كده لنفس الإذن.
    يرجع جدول: الصنف، التشغيلة، الكمية المصروفة، المرتجع قبل كده، المتبقي، التكلفة.
    فشل مغلق: إذن مش موجود أو مش مسلّم أو مفيهوش سطور يرجع جدول فاضي."""
    cols = ["الصنف", "التشغيلة", "الكمية المصروفة", "المرتجع قبل كده", "المتبقي", "التكلفة"]
    out0 = pd.DataFrame(columns=cols)
    d = fix_dispatch(disp)
    row = d[d["رقم الإذن"] == str(dsp_no).strip()]
    if row.empty or str(row.iloc[0]["الحالة"]).strip() != "اتسلّم":
        return out0
    inv_no = str(row.iloc[0]["رقم الفاتورة"]).strip()
    iv = fix_sales_inv(inv)
    iv = iv[iv["رقم الفاتورة"].astype(str).str.strip() == inv_no]
    if iv.empty:
        return out0
    cr = fix_custreturns(cre)
    cr = cr[cr["رقم الإذن"] == str(dsp_no).strip()]
    ret = cr.groupby(["الصنف", "التشغيلة"])["الكمية المرتجعة"].sum() if not cr.empty else None
    lines = []
    for _, r in iv.iterrows():
        key = (str(r["الصنف"]).strip(), str(r["التشغيلة"]).strip())
        already = float(ret.get(key, 0.0)) if ret is not None else 0.0
        remain = float(r["الكمية"]) - already
        if remain > 0:
            lines.append({"الصنف": key[0], "التشغيلة": key[1], "الكمية المصروفة": float(r["الكمية"]),
                          "المرتجع قبل كده": already, "المتبقي": remain,
                          "التكلفة": (float(r["التكلفة"]) if pd.notna(r["التكلفة"]) else None)})
    return pd.DataFrame(lines, columns=cols) if lines else out0

def create_custreturn(cre, inv, disp, dsp_no, lines, date_str=""):
    """يسجل مرتجع عميل من إذن اتسلّم. lines: قائمة قواميس {الصنف، التشغيلة، الكمية، صالح، تالف، السبب}.
    فشل مغلق: الإذن لازم يكون موجود ومتسلّم، كل سطر لازم صنف موجود في المتبقي وكمية أكبر من صفر
    وصالح+تالف = الكمية ولا يتعدى المتبقي، والسبب إجباري. أي غلطة بترجع كل الأخطاء ومبيتسجلش حاجة.
    قيمة الفاقد = تالف × تكلفة الوحدة، ولو التكلفة مش مسجلة بتفضل فاضية (مش صفر). لا يفشل باستثناء.
    يرجع (الجدول الجديد، رقم المرتجع أو 0، قائمة أخطاء)."""
    errs = []
    d0 = fix_custreturns(cre)
    dd = fix_dispatch(disp)
    row = dd[dd["رقم الإذن"] == str(dsp_no).strip()]
    if row.empty:
        return d0, 0, ["الإذن مش موجود"]
    if str(row.iloc[0]["الحالة"]).strip() != "اتسلّم":
        return d0, 0, ["المرتجع بيتسجل بس من إذن اتسلّم"]
    avail = returnable_lines(inv, disp, cre, dsp_no)
    if not isinstance(lines, (list, tuple)) or not len(lines):
        return d0, 0, ["مفيش سطور مرتجع"]
    no = next_custret_no(d0)
    new_rows = []
    for ln in lines:
        item = str((ln or {}).get("الصنف") or "").strip()
        batch = str((ln or {}).get("التشغيلة") or "").strip()
        reason = str((ln or {}).get("السبب") or "").strip()
        try:
            qty = float((ln or {}).get("الكمية") or 0)
            good = float((ln or {}).get("صالح") or 0)
            bad = float((ln or {}).get("تالف") or 0)
        except (TypeError, ValueError):
            errs.append(f"كمية مش مفهومة للصنف {item or '؟'}")
            continue
        if not reason:
            errs.append(f"اكتب سبب المرتجع للصنف {item or '؟'}")
            continue
        if qty <= 0:
            errs.append(f"الكمية المرتجعة لازم تكون أكبر من صفر ({item})")
            continue
        if good < 0 or bad < 0 or abs(good + bad - qty) > 0.001:
            errs.append(f"صالح + تالف لازم يساوا الكمية المرتجعة بالظبط ({item})")
            continue
        m = avail[(avail["الصنف"] == item) & (avail["التشغيلة"] == batch)]
        if m.empty:
            errs.append(f"{item} مش من سطور الإذن ده أو اترجع كله قبل كده")
            continue
        remain = float(m.iloc[0]["المتبقي"])
        if qty > remain + 0.001:
            errs.append(f"المرتجع من {item} أكبر من المتبقي ({remain:g})")
            continue
        cost = m.iloc[0]["التكلفة"]
        new_rows.append({"رقم المرتجع": str(no), "التاريخ": str(date_str or "").strip() or pd.Timestamp.now().strftime("%Y-%m-%d"),
                         "رقم الإذن": str(dsp_no).strip(), "رقم الفاتورة": str(row.iloc[0]["رقم الفاتورة"]).strip(),
                         "العميل": str(row.iloc[0]["العميل"]).strip(), "الصنف": item, "التشغيلة": batch,
                         "الكمية المرتجعة": qty, "صالح يرجع للمخزون": good, "تالف (فاقد)": bad,
                         "السبب": reason, "تكلفة الوحدة": (float(cost) if cost is not None and pd.notna(cost) else None),
                         "قيمة الفاقد": (round(bad * float(cost), 4) if bad > 0 and cost is not None and pd.notna(cost) else None)})
    if errs:
        return d0, 0, errs
    out = pd.concat([d0, pd.DataFrame(new_rows, columns=CUSTRET_COLS)], ignore_index=True)
    return fix_custreturns(out), no, []

def apply_return_to_stock(stock, item, batch, qty):
    """يرجّع كمية صالحة للمخزون: بيدور على الصنف بالاسم المتطابق (وبالتشغيلة لو الشيت فيه تشغيلة
    وهي متطابقة) ويزود الكمية. فشل مغلق: مفيش صف مطابق يرجع (الجدول زي ما هو، False) ومش بيضيف صف جديد.
    يرجع (الجدول، اتضاف؟). لا يفشل باستثناء."""
    try:
        q = float(qty)
    except (TypeError, ValueError):
        return stock, False
    if stock is None or not hasattr(stock, "columns") or stock.empty or q <= 0:
        return stock, False
    if "الصنف" not in stock.columns or "الكمية" not in stock.columns:
        return stock, False
    s = stock.copy()
    it = norm(item)
    mask = s["الصنف"].apply(lambda v: norm(v) == it)
    if batch and "التشغيلة" in s.columns and any(str(x).strip() for x in s["التشغيلة"]):
        bmask = s["التشغيلة"].apply(lambda v: str(v).strip() == str(batch).strip())
        if bmask.any():
            mask = mask & bmask
    idx = s.index[mask]
    if not len(idx):
        return stock, False
    i = idx[0]
    cur = _pn(pd.Series([s.at[i, "الكمية"]]), errors="coerce").iloc[0]
    if pd.isna(cur):
        return stock, False
    s.at[i, "الكمية"] = cur + q
    if "إجمالي الكمية" in s.columns:
        tq = _pn(pd.Series([s.at[i, "إجمالي الكمية"]]), errors="coerce").iloc[0]
        if pd.notna(tq):
            s.at[i, "إجمالي الكمية"] = tq + q
    return s, True


# ---------------- v176: مؤشرات اللوجستيك ----------------

def logistics_metrics(inv, disp, cre, trips):
    """مؤشرات لوجستيك مجمعة من السجلات المحفوظة بس (فواتير البيع وأذون الصرف ومرتجعات العملاء ورحلات التوزيع).
    فشل مغلق: أي رقم مش مسجل مبيتحسبش ولا بيتخمّن، والمجاميع اللي مالهاش بيانات بترجع None.
    يرجع قاموس: عدد الأذون الكلي ولكل حالة ونسبة التسليم، إجمالي الكمية المصروفة في فواتير الأذون
    المسلّمة، عدد المرتجعات وإجمالي الكمية المرتجعة والتالف وقيمة الفاقد المحسوبة وعدد سطور التالف
    اللي من غير تكلفة، نسبة الارتجاع من المصروف، وعدد الرحلات وإجمالي الكم والتكاليف وصافي الربح.
    لا يفشل باستثناء."""
    out = {"dsp_total": 0, "dsp_pending": 0, "dsp_out": 0, "dsp_done": 0, "dsp_rate": None,
           "shipped_qty": None, "ret_count": 0, "ret_qty": 0.0, "ret_bad": 0.0,
           "ret_loss": None, "ret_loss_unknown": 0, "ret_rate": None,
           "trip_count": 0, "trip_km": None, "trip_cost": None, "trip_profit": None}
    try:
        dd = fix_dispatch(disp)
        if not dd.empty:
            out["dsp_total"] = int(len(dd))
            stt = dd["الحالة"].astype(str).str.strip()
            out["dsp_pending"] = int((stt == "قيد التجهيز").sum())
            out["dsp_out"] = int((stt == "خرج للتسليم").sum())
            out["dsp_done"] = int((stt == "اتسلّم").sum())
            if out["dsp_total"]:
                out["dsp_rate"] = out["dsp_done"] / out["dsp_total"]
            inv_done = set(dd.loc[stt == "اتسلّم", "رقم الفاتورة"].astype(str).str.strip())
            if inv_done:
                iv = fix_sales_inv(inv)
                iv = iv[iv["رقم الفاتورة"].astype(str).str.strip().isin(inv_done)]
                if not iv.empty:
                    out["shipped_qty"] = float(pd.to_numeric(iv["الكمية"], errors="coerce").fillna(0).sum())
        cr = fix_custreturns(cre)
        if not cr.empty:
            out["ret_count"] = int(len(cr))
            out["ret_qty"] = float(pd.to_numeric(cr["الكمية المرتجعة"], errors="coerce").fillna(0).sum())
            bad = pd.to_numeric(cr["تالف (فاقد)"], errors="coerce").fillna(0)
            out["ret_bad"] = float(bad.sum())
            badrows = cr[bad > 0]
            if not badrows.empty:
                lv = pd.to_numeric(badrows["قيمة الفاقد"], errors="coerce")
                out["ret_loss_unknown"] = int(lv.isna().sum())
                if lv.notna().any():
                    out["ret_loss"] = float(lv.dropna().sum())
        if out["shipped_qty"]:
            out["ret_rate"] = out["ret_qty"] / out["shipped_qty"]
        tr = fix_trips(trips)
        if not tr.empty:
            out["trip_count"] = int(len(tr))
            km = pd.to_numeric(tr["المسافة كم"], errors="coerce")
            tc = pd.to_numeric(tr["إجمالي التكاليف"], errors="coerce")
            pf = pd.to_numeric(tr["صافي الربح"], errors="coerce")
            if km.notna().any():
                out["trip_km"] = float(km.sum())
            if tc.notna().any():
                out["trip_cost"] = float(tc.sum())
            if pf.notna().any():
                out["trip_profit"] = float(pf.sum())
    except Exception:
        pass
    return out


# ---------------- v176: إفراج الجودة (قرار موثّق قبل ما يبقى أي محجوز أو مرتجع متاح للبيع) ----------------

QREL_COLS = ["التاريخ", "النوع", "المرجع", "الصنف", "التشغيلة", "الكمية", "القرار", "قرار بواسطة", "التعليل", "ملاحظة"]
QREL_TYPES = ["استلام", "مرتجع عميل"]
QREL_DECISIONS = ["إفراج للمخزون", "رفض وإعدام"]

def fix_qrel(df):
    """Normalize a إفراجات الجودة sheet. Never raises; missing columns become empty,
    rows without صنف or قرار dropped. سجل قرارات الجودة: مين قرر وإيه وإمتى وليه."""
    if df is None or df.empty:
        return pd.DataFrame(columns=QREL_COLS)
    d = df.copy()
    d.columns = [str(c).strip() for c in d.columns]
    for c in QREL_COLS:
        if c not in d.columns:
            d[c] = ""
    d = d[QREL_COLS]
    for c in ("التاريخ", "النوع", "المرجع", "الصنف", "التشغيلة", "القرار", "قرار بواسطة", "التعليل", "ملاحظة"):
        d[c] = d[c].fillna("").astype(str).str.strip()
    d["الكمية"] = _tonum(d["الكمية"])
    d.loc[~d["النوع"].isin(QREL_TYPES), "النوع"] = ""
    d.loc[~d["القرار"].isin(QREL_DECISIONS), "القرار"] = ""
    return d[(d["الصنف"] != "") & (d["القرار"] != "")].reset_index(drop=True)

def record_quality_release(qrel, نوع, مرجع, صنف, تشغيلة, كمية, قرار, مسؤول, تعليل, ملاحظة="", date_str=""):
    """يسجل قرار جودة موثّق. فشل مغلق: النوع والقرار من القوائم المعروفة بس، واسم المسؤول
    والتعليل إجباريين (قرار من غير مين وليه مش بيتسجل)، والكمية أكبر من صفر، والصنف مطلوب.
    يرجع (الجدول الجديد، قائمة أخطاء). لا يفشل باستثناء."""
    errs = []
    صنف = str(صنف or "").strip()
    مسؤول = str(مسؤول or "").strip()
    تعليل = str(تعليل or "").strip()
    if not صنف:
        errs.append("الصنف مطلوب")
    if قرار not in QREL_DECISIONS:
        errs.append("قرار الجودة لازم يكون إفراج للمخزون أو رفض وإعدام")
    if not مسؤول:
        errs.append("اكتب اسم المسؤول عن القرار")
    if not تعليل:
        errs.append("اكتب تعليل القرار (مثلا بيانات الثبات أو نتيجة الفحص)")
    q = num(كمية)
    if q is None or q <= 0:
        errs.append("الكمية لازم تكون أكبر من صفر")
    if errs:
        return fix_qrel(qrel), errs
    row = {"التاريخ": date_str or _today_str(), "النوع": نوع if نوع in QREL_TYPES else "",
           "المرجع": str(مرجع or "").strip(), "الصنف": صنف, "التشغيلة": str(تشغيلة or "").strip(),
           "الكمية": q, "القرار": قرار, "قرار بواسطة": مسؤول, "التعليل": تعليل,
           "ملاحظة": str(ملاحظة or "").strip()}
    d = fix_qrel(qrel)
    nr = pd.DataFrame([row], columns=QREL_COLS)
    d = nr if d.empty else pd.concat([d, nr], ignore_index=True)
    return fix_qrel(d), []

def pending_return_releases(cre, qrel):
    """سطور مرتجعات العملاء اللي فيها كمية صالحة ولسه ماتاخدش فيها قرار جودة.
    فشل مغلق: أي سطر صالح ليه قرار مسجل (بنفس رقم المرتجع) مش بيظهر تاني، حتى بعد
    استرجاع نسخة احتياطية، لأن القرار محفوظ في شيت إفراجات الجودة جوه نفس الملف."""
    cols = ["رقم المرتجع", "التاريخ", "العميل", "الصنف", "التشغيلة", "الصالح تحت الفحص", "سبب المرتجع"]
    cr = fix_custreturns(cre)
    if cr.empty:
        return pd.DataFrame(columns=cols)
    good = pd.to_numeric(cr["صالح يرجع للمخزون"], errors="coerce").fillna(0)
    cr = cr[good > 0]
    if cr.empty:
        return pd.DataFrame(columns=cols)
    done = fix_qrel(qrel)
    refs = set(done.loc[done["النوع"] == "مرتجع عميل", "المرجع"]) if not done.empty else set()
    rows = []
    for _, r in cr.iterrows():
        ref = str(r["رقم المرتجع"]).strip()
        if ref in refs:
            continue
        rows.append({"رقم المرتجع": ref, "التاريخ": str(r["التاريخ"]).strip(), "العميل": str(r["العميل"]).strip(),
                     "الصنف": str(r["الصنف"]).strip(), "التشغيلة": str(r["التشغيلة"]).strip(),
                     "الصالح تحت الفحص": float(r["صالح يرجع للمخزون"]), "سبب المرتجع": str(r["السبب"]).strip()})
    return pd.DataFrame(rows, columns=cols) if rows else pd.DataFrame(columns=cols)

def release_recv_quarantine(recv, qrel, row_idx, new_status, مسؤول, تعليل, temp_c=None, notes="", date_str=""):
    """إخراج سطر استلام من حجر أو مرفوض لقبول: لازم قرار جودة موثّق (فشل مغلق).
    قراءة حرارة لاحقة جوه النطاق لوحدها مش بترجع الصنف متاح؛ الانحراف بيفضل مسجل
    وقرار الإفراج بينزل في شيت إفراجات الجودة باسم المسؤول والتعليل.
    يرجع (سجل الاستلام الجديد، سجل الإفراجات الجديد، الحالة القديمة، قائمة أخطاء)."""
    d = fix_recv(recv)
    q0 = fix_qrel(qrel)
    if row_idx is None or row_idx < 0 or row_idx >= len(d):
        return d, q0, None, ["سطر الاستلام مش موجود"]
    old = str(d.at[row_idx, "حالة الفحص"]).strip()
    if old not in ("حجر", "مرفوض") or new_status not in ("مقبول", "مقبول بملاحظات"):
        return d, q0, old, ["الإفراج ده مش خروج من حجر أو مرفوض لقبول"]
    q2, errs = record_quality_release(q0, "استلام", f"استلام {row_idx + 1}", d.at[row_idx, "الصنف"], "",
                                      (d.at[row_idx, "الكمية المستلمة"] if d.at[row_idx, "الكمية المستلمة"] == d.at[row_idx, "الكمية المستلمة"] else 0) +
                                      (d.at[row_idx, "البونص المستلم"] if d.at[row_idx, "البونص المستلم"] == d.at[row_idx, "البونص المستلم"] else 0),
                                      "إفراج للمخزون", مسؤول, تعليل, date_str=date_str)
    if errs:
        return d, q0, old, errs
    d2, _ = set_recv_inspection(d, row_idx, new_status, temp_c=temp_c, notes=notes)
    return d2, q2, old, []


# ---------------- استيراد تقارير اورجا (v181) ----------------
# تقارير اورجا بتطلع بترميز معكوس (cp1256 مقروء latin-1) وبعضها بدون صف عناوين.
# كل الدوال هنا لا تفشل أبدا: ملف مش متعرف عليه بيرجع kind=None وملاحظة.

ORGA_HEADER_TOKENS = {
    "PRODUCT DESCRIPTION", "PRODUCT CODE", "PRICE", "الشركه", "الباركود", "المصنع",
    "اجمالى الكميه", "إجمالى التكلفة", "الموقع", "الكود", "الكمية", "الصنف", "المرجح",
    "كمية الصنف", "الكميه الحاليه", "كود الصنف", "سعر ج", "شركة",
    "رقم العميل", "رقم الصنف", "العميل", "رقم الفاتورة", "التاريخ", "المنطقه", "المحافظه",
    "المندوب", "BARCODE_U", "PROD_NAME_EN", "STORE_ID",
}

def _orga_decode_val(v):
    """يصلح الترميز المعكوس لو لقى حروف latin-1 المميزة، وغير كده يسيب القيمة زي ما هي."""
    if not isinstance(v, str):
        return v
    if not any("\u00c0" <= ch <= "\u00ff" for ch in v):
        return v
    try:
        return v.encode("latin-1").decode("cp1256")
    except Exception:
        return v

def _orga_decode_df(d):
    for c in d.columns:
        if d[c].dtype == object or pd.api.types.is_string_dtype(d[c]):   # pandas 3 بيطلع الأعمدة النصية str dtype مش object
            d[c] = d[c].map(_orga_decode_val)
    return d


def _biff_old_rows(data):
    """قارئ مبسّط لملفات إكسيل القديمة جدًا (BIFF2/3/4، زي تقارير اورجا):
    بيفك سجلات الخلايا من غير مكتبات خارجية. يرجّع dict[(row,col)] = value أو None لو مش BIFF قديم."""
    import struct as _st
    if not data or len(data) < 8:
        return None
    sid0, len0 = _st.unpack_from("<HH", data, 0)
    if sid0 not in (0x0009, 0x0209, 0x0409) or len0 > len(data):
        return None   # مش بداية BOF لملف BIFF2/3/4 خام
    cells = {}
    pos = 0
    n = len(data)

    def _rk(v):
        mult = 0.01 if (v & 1) else 1.0
        if v & 2:
            r = v >> 2
            if r & 0x20000000:
                r -= 0x40000000
            return r * mult
        raw = _st.pack("<II", 0, v & 0xFFFFFFFC)
        return _st.unpack("<d", raw)[0] * mult

    while pos + 4 <= n:
        sid, ln = _st.unpack_from("<HH", data, pos)
        pos += 4
        rec = data[pos:pos + ln]
        pos += ln
        if sid == 0x000A:   # EOF
            break
        try:
            if sid == 0x0002 and ln >= 9:        # INTEGER (BIFF2)
                r, c = _st.unpack_from("<HH", rec, 0)
                cells[(r, c)] = _st.unpack_from("<h", rec, 6)[0]
            elif sid == 0x0003 and ln >= 15:     # NUMBER (BIFF2)
                r, c = _st.unpack_from("<HH", rec, 0)
                cells[(r, c)] = _st.unpack_from("<d", rec, 6)[0]
            elif sid == 0x0004 and ln >= 7:      # LABEL (BIFF2): طول النص بايت واحد
                r, c = _st.unpack_from("<HH", rec, 0)
                ll = rec[6]
                cells[(r, c)] = rec[7:7 + ll].decode("latin-1", errors="replace")
            elif sid == 0x0005 and ln >= 8:      # BOOLERR
                r, c = _st.unpack_from("<HH", rec, 0)
                cells[(r, c)] = bool(rec[6])
            elif sid == 0x0203 and ln >= 14:     # NUMBER (BIFF3+)
                r, c = _st.unpack_from("<HH", rec, 0)
                cells[(r, c)] = _st.unpack_from("<d", rec, 6)[0]
            elif sid == 0x0204 and ln >= 8:      # LABEL (BIFF3+): طول النص 2 بايت
                r, c = _st.unpack_from("<HH", rec, 0)
                ll = _st.unpack_from("<H", rec, 6)[0]
                cells[(r, c)] = rec[8:8 + ll].decode("latin-1", errors="replace")
            elif sid == 0x027E and ln >= 10:     # RK
                r, c = _st.unpack_from("<HH", rec, 0)
                cells[(r, c)] = _rk(_st.unpack_from("<I", rec, 6)[0])
            elif sid == 0x00BD and ln >= 10:     # MULRK
                r, cf = _st.unpack_from("<HH", rec, 0)
                cl = _st.unpack_from("<H", rec, ln - 2)[0]
                off = 4
                for c in range(cf, cl + 1):
                    cells[(r, c)] = _rk(_st.unpack_from("<I", rec, off + 2)[0])
                    off += 6
            elif sid in (0x0006, 0x0206) and ln >= 14:   # FORMULA: ناخد النتيجة الرقمية المحفوظة
                r, c = _st.unpack_from("<HH", rec, 0)
                val = rec[6:14]
                if val[6:8] != b"\xff\xff":   # مش نتيجة نصية/بوليانية معلّقة
                    cells[(r, c)] = _st.unpack("<d", val)[0]
        except Exception:
            continue
    return cells or None


def read_biff_old(data):
    """يرجّع DataFrame من ملف BIFF2/3/4 خام، أو None لو مش الصيغة دي. عمود/صف بأرقام زي pd.read_excel(header=None)."""
    cells = _biff_old_rows(data)
    if not cells:
        return None
    maxr = max(r for r, _c in cells)
    maxc = max(c for _r, c in cells)
    import numpy as _np
    grid = [[cells.get((r, c), _np.nan) for c in range(maxc + 1)] for r in range(maxr + 1)]
    return pd.DataFrame(grid)

def orga_read_report(name, data):
    """يقرأ ملف اورجا (xlsx) ويرجع (kind, df, note):
    kind في items / stock / sales_month / sales_detail / returns / None.
    يحدد صف العناوين لو موجود، ويصلح الترميز، ولا يفشل أبدا."""
    import io as _io
    try:
        raw = pd.read_excel(_io.BytesIO(data), header=None)
    except Exception:
        raw = read_biff_old(data)   # ملفات اورجا القديمة (BIFF2/3/4) مبتتقريش بالمكتبات العادية
        if raw is None:
            return None, None, "الملف مش إكسيل سليم أو مش متقري"
    if raw.empty:
        return None, None, "الملف فاضي"
    raw = _orga_decode_df(raw)
    hdr_row = None
    for i in range(min(5, len(raw))):
        vals = {str(v).strip() for v in raw.iloc[i].tolist() if isinstance(v, str)}
        if len(vals & ORGA_HEADER_TOKENS) >= 2:
            hdr_row = i
            break
    if hdr_row is not None:
        cols = [str(v).strip() if isinstance(v, str) else "" for v in raw.iloc[hdr_row].tolist()]
        d = raw.iloc[hdr_row + 1:].reset_index(drop=True)
        d.columns = cols
        d = d.loc[:, [c for c in d.columns if c != ""]]
    else:
        d = raw
    cols = set(d.columns) if hdr_row is not None else set()
    kind = None
    if hdr_row is not None:
        if "PRODUCT DESCRIPTION" in cols:
            kind = "items"
        elif "اجمالى الكميه" in cols and "المرجح" in cols:
            kind = "stock"
        elif "الكميه الحاليه" in cols or "كمية الصنف" in cols:
            kind = "sales_month"
        elif "رقم الفاتورة" in cols and "العميل" in cols:
            kind = "returns"
    else:
        # بدون عناوين: تفصيل بيع/حركة. العمود 2 تاريخ والعمود 4 اسم صنف.
        try:
            _dt = pd.to_datetime(d[2], format="%d/%m/%Y", errors="coerce")
            if _dt.notna().mean() > 0.8 and d[4].dtype == object:
                kind = "sales_detail"
        except Exception:
            kind = None
    if kind is None:
        return None, None, "نوع التقرير مش متعرف عليه (اختاره بنفسك من القايمة)"
    return kind, d, ""

def _orga_pick(d, *names):
    for n in names:
        if n in d.columns:
            return d[n]
    return pd.Series([""] * len(d), index=d.index)

def _orga_key(s):
    return " ".join(str(s or "").split()).strip()

def orga_build_public(d):
    """تقرير الأصناف -> شيت أسعار الجمهور."""
    out = pd.DataFrame()
    out["الصنف"] = _orga_pick(d, "PRODUCT DESCRIPTION", "الصنف").map(_orga_key)
    out["الشركة"] = _orga_pick(d, "الشركه", "الشركة").map(_orga_key)
    out["سعر الجمهور"] = pd.to_numeric(_orga_pick(d, "PRICE", "سعر الجمهور"), errors="coerce")
    out["الباركود"] = _orga_pick(d, "الباركود").map(_orga_key)
    out = out[out["الصنف"] != ""]
    return out.drop_duplicates(subset=["الصنف", "الشركة"], keep="first").reset_index(drop=True)

def orga_build_stock(d):
    """تقرير الأرصدة -> شيت المخزون (تجميع بالصنف+الشركة)."""
    g = pd.DataFrame()
    g["الصنف"] = _orga_pick(d, "الصنف").map(_orga_key)
    g["الشركة"] = _orga_pick(d, "الشركه", "الشركة").map(_orga_key)
    g["الكمية"] = pd.to_numeric(_orga_pick(d, "الكمية"), errors="coerce").fillna(0)
    g["الموقع"] = _orga_pick(d, "الموقع").map(_orga_key)
    g["الكود"] = _orga_pick(d, "الكود").map(lambda v: _orga_key(v).replace(".0", "") if _orga_key(v) else "")
    g["باركود"] = _orga_pick(d, "BARCODE_U", "الباركود").map(_orga_key)
    g["المرجح %"] = pd.to_numeric(_orga_pick(d, "المرجح"), errors="coerce")
    g["اخر خصم %"] = pd.to_numeric(_orga_pick(d, "اخر خصم"), errors="coerce")
    g["رصيد الكوته"] = pd.to_numeric(_orga_pick(d, "ك الكوته"), errors="coerce")
    g["إجمالي التكلفة"] = pd.to_numeric(_orga_pick(d, "إجمالى التكلفة"), errors="coerce")
    g = g[g["الصنف"] != ""]
    agg = g.groupby(["الصنف", "الشركة"], as_index=False).agg({
        "الكمية": "sum", "الموقع": "first", "الكود": "first", "باركود": "first",
        "المرجح %": "max", "اخر خصم %": "max", "رصيد الكوته": "sum", "إجمالي التكلفة": "sum"})
    return agg.reset_index(drop=True)

def orga_sales_by_month(kind, d):
    """تقرير مبيعات (مجمع شهري أو تفصيلي) -> جدول (الصنف, الشركة, الشهر, الكمية).
    الشهر بصيغة YYYY-MM. المجمع بدون تاريخ بياخد شهر من اسم الملف لو اتعرف، وإلا ''."""
    s = pd.DataFrame()
    if kind == "sales_month":
        s["الصنف"] = _orga_pick(d, "الصنف").map(_orga_key)
        s["الشركة"] = _orga_pick(d, "شركة", "الشركه", "الشركة").map(_orga_key)
        s["الكمية"] = pd.to_numeric(_orga_pick(d, "الكمية"), errors="coerce").fillna(0)
        s["الشهر"] = ""
    else:
        s["الصنف"] = _orga_pick(d, 4).map(_orga_key)
        s["الشركة"] = _orga_pick(d, 20).map(_orga_key)
        s["الكمية"] = pd.to_numeric(_orga_pick(d, 5), errors="coerce").fillna(0)
        _dt = pd.to_datetime(_orga_pick(d, 2), format="%d/%m/%Y", errors="coerce")
        s["الشهر"] = _dt.dt.strftime("%Y-%m").fillna("")
    s = s[(s["الصنف"] != "") & (s["الكمية"] > 0)]
    if s.empty:
        return s
    return s.groupby(["الصنف", "الشركة", "الشهر"], as_index=False)["الكمية"].sum().reset_index(drop=True)

def orga_build_returns(d):
    """تقرير المردودات -> شيت مرتجعات ونواقص (اسم العميل في خانة المورد لحد صفحة مرتجعات العملاء)."""
    out = pd.DataFrame()
    _dt = pd.to_datetime(_orga_pick(d, "التاريخ"), format="%d/%m/%Y", errors="coerce")
    out["التاريخ"] = _dt.dt.strftime("%Y-%m-%d").fillna("")
    out["الصنف"] = _orga_pick(d, "الصنف").map(_orga_key)
    out["المورد"] = _orga_pick(d, "العميل").map(_orga_key)
    out["الكمية"] = pd.to_numeric(_orga_pick(d, "الكمية"), errors="coerce")
    out["النوع"] = "مرتجع"
    _inv = pd.to_numeric(_orga_pick(d, "رقم الفاتورة"), errors="coerce")
    out["السبب"] = "مرتجع عميل - فاتورة " + _inv.fillna(0).astype(int).astype(str)
    out["الحالة"] = "مسودة"
    return out[(out["الصنف"] != "") & (out["الكمية"] > 0)].reset_index(drop=True)

def orga_apply_sales_to_stock(stock, sales, month):
    """يحط مبيعات شهر على شيت المخزون بربط تام بالاسم+الشركة (تسمية اورجا موحدة).
    يرجع (المخزون المحدث, عدد الأصناف اللي اتحددت, عدد سطور المبيعات اللي ملهاش صنف في المخزون)."""
    if stock is None or stock.empty or sales is None or sales.empty:
        return stock, 0, 0
    sm = sales[sales["الشهر"] == month] if month else sales
    if sm.empty:
        return stock, 0, 0
    sq = sm.groupby(["الصنف", "الشركة"])["الكمية"].sum().to_dict()
    st = stock.copy()
    keys = list(zip(st["الصنف"].map(_orga_key), st["الشركة"].map(_orga_key)))
    st["مبيعات الشهر"] = [sq.get(k, 0) for k in keys]
    matched_items = {k for k in sq if k in set(keys)}
    return st, len(matched_items), len(sq) - len(matched_items)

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
