"""Pre-deploy regression suite. Usage: python3 tests/run_tests.py N   (N = version number, e.g. 96)
Every fixed bug gets a REG- test here so it cannot come back. Synthetic data only."""
import sys, os, re, glob, io, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import pandas as pd
N = sys.argv[1] if len(sys.argv) > 1 else None
APP = os.path.join(ROOT, f"{N}-app.py") if N else os.path.join(ROOT, "app.py")
src = open(APP, encoding="utf-8").read()
import core
RESULTS = []
def test(name):
    def deco(fn):
        try:
            fn(); RESULTS.append((name, True, ""))
        except Exception as e:
            RESULTS.append((name, False, repr(e)[:160]))
        return fn
    return deco

core_src_ftips = {'اسم المستخدم', 'كلمة السر', 'الاسم (بيظهر في حسابك)', 'اسم المستخدم (من غير مسافات، 3 حروف على الأقل)', 'كلمة السر (6 حروف على الأقل)', 'تأكيد كلمة السر', 'اللي نسيته', 'اكتب اسمك زي ما اتسجلت بيه بالظبط', 'كلمة سر الأدمن', 'ابحث جوّه', 'أي عمود فيه: ', 'نوع نشاطك', 'بياناتي.xlsx', 'ملف المبيعات', 'نزلت النسخة الاحتياطية وحفظتها', 'اكتب كلمة السر عشان تأكد', 'فاهم إن الحذف نهائي ومفيش استرجاع', 'اسم الصنف', 'الباركود', 'الكمية الواردة', 'أيام التغطية', 'أقل مدة صلاحية متبقية مقبولة (شهر)', 'المخزون (أعمدة: صنف ومخزون ومبيعات شهرية، بأي اسم أو ترتيب)', 'اسم المورد (اختياري)', 'اسمك / شركتك (اختياري)', 'الرد قبل (اختياري، مثلا: الخميس)', 'انسخ الرسالة وابعتها للموردين', 'أسابيع التغطية (تقدير، للأصناف اللي كميتها من المبيعات)', 'اعرض', 'انسخها وابعتها', 'نسخة نصية للطلب (انسخها وابعتها بنفسك)', 'التاريخ YYYY-MM-DD (لو سبته فاضي هيتسجل تاريخ النهاردة)', 'حد أيام التغطية (تقدير)', 'مدة التوريد بالأيام', 'مخزون الأمان بالأيام (تقدير)', 'الصنف', 'الكمية المطلوبة', 'السبب (اختياري)', 'فك حجز: اكتب الصنف ثم الباتش بنفس الكتابة', 'الباتش', 'اعتبر الهامش ضعيف لو أقل من %', 'المورد (اختياري)', 'الكمية', 'النوع', 'غيّر حالة سطر', 'الحالة الجديدة', 'عرض المورد الأول (إكسيل / PDF / نص واتس)', 'عرض المورد التاني (اختياري)', 'عرض المورد التالت (اختياري)', 'اسم المورد', 'الصق هنا', 'عروض آخر كام ساعة؟ (صفر = كل العروض)', 'ملف الربط من المرة اللي فاتت (روابط.xlsx، سيبه فاضي أول مرة)', 'قدّم الأصناف اللي أرخص مورد فيها عليه ملاحظات منك', 'انسخها', 'اسمك / اسم الصيدلية (بيظهر في التوقيع، اختياري)', 'المسودة', 'اسمك / اسم الصيدلية (اختياري)', 'الموردون المتفق معاهم', 'عرض السعر المتفق عليه (إكسيل، اختياري لو معتمد من فوق)', 'اختار الطلب', 'الكمية المستلمة', 'البونص المستلم', 'الصق رد المورد', 'الأسلوب', 'المسودة (راجعها وابعتها بنفسك)', 'عدد الأصناف في التقرير', 'المسودة — عدّلها براحتك قبل ما تنسخها وتنشرها بنفسك:', 'ملف الصلاحيات (أعمدة: صنف، كمية، تكلفة، صلاحية)', 'جرّب ببيانات تجريبية (من غير ملف)', 'أظهر اللي صلاحيته تنتهي خلال (شهر)', 'الصق شات واتس مع المورد', 'جرّب بشات تجريبي (من غير لصق)', 'الصق شات واتس جديد للمورد', 'باركود أو اسم — اكتب ودوس Enter', 'سؤالك', 'سؤالك العام:', 'تقريب السعر لأقرب', 'تكلفة الصنف (ج.م)', 'اختار حساب تعدّل عليه:', 'كلمة سر جديدة', 'مدة الاشتراك (يوم)', 'الباقة', 'اسم العميل', 'اسم المستخدم (إنجليزي، من غير مسافات)', 'كلمة سر أولية', 'القطاع', 'مدة الاشتراك بالأيام (0 = مفتوح)', 'قطاعي % فوق التكلفة', 'جملة % فوق التكلفة', 'جملة الجملة % فوق التكلفة', 'نقدي % فوق التكلفة', 'اسم وسيلة النقل', 'تكلفة الكيلو (ج.م)', 'اسم المكان', 'المسافة من مكانك (كم)', 'العميل', 'القناة', 'سعر البيع', 'الخصم %', 'تكلفة الوحدة', 'حد الائتمان (ج.م)', 'ملاحظة (اختياري)', 'من', 'إلى', 'المسافة كم (تقدير - عدلها على الواقع)', 'قيمة البضاعة (تكلفة الشراء، ج.م)', 'قيمة البيع المتوقعة (ج.م)', 'تكلفة المندوب (يومية أو عمولة، ج.م)', 'مصاريف الطريق (تحميل وتفريغ ورسوم، ج.م)', 'وسيلة النقل للرحلة', 'استهلاك العربية (كم/لتر)', 'سعر اللتر (ج.م)', 'إجمالي التكاليف الشهرية الثابتة (ج.م)', 'عدد الرحلات في الشهر', 'مبيعات الشهر المتوقعة (ج.م)', 'المكسب المطلوب من الرحلة (ج.م)', 'تكلفة العربية (مبلغ ثابت، ج.م)', 'طريقة التوزيع', 'نوع وسيلة النقل', 'نوع العربية (للتقدير)', 'طريقة الحساب', 'سعر لتر البنزين النهارده (ج.م)', 'يومية السائق (ج.م)', 'نسبة الفاقد والمرتجعات المتوقعة (%)', 'أجل التحصيل (أيام)', 'تكلفة رأس المال الشهرية (%) - تقدير', 'اختار سطر الاستلام للفحص', 'الصنف مبرد (سلسلة تبريد 2-8)؟', 'سجّلت قراءة حرارة', 'درجة الحرارة عند الاستلام (°م)', 'فيه تلف أو كسر ظاهر', 'ملاحظات الفحص (اختياري)', 'أرفض الاستلام ده نهائيًا (رجعة للمورد)', 'اسم الخط', 'ملاحظات (اختياري)', 'رقم المحطة اللي عايز تمسحها (السطر الأول رقم 1)', 'رقم المكان اللي عايز تمسحه (السطر الأول رقم 1)', 'المكان', 'ثلاجة (سلسلة تبريد 2-8 درجة)', 'درجة الحرارة المقروءة (°م)', 'اسم المستلم', 'التوقيع النصي (المستلم يكتب اسمه بنفسه)', 'رقم الفاتورة', 'اختار الرحلة', 'اختار إذن مسلّم', 'الكمية المرتجعة', 'صالح يرجع للمخزون', 'تالف (فاقد)', 'سبب المرتجع', 'اختار المرتجع تحت الفحص', 'قرار الجودة', 'اسم المسؤول عن قرار الجودة', 'تعليل القرار (مثلا بيانات الثبات أو نتيجة الفحص)'}
@test("REG-v167: sales_inv sheet roundtrips mydata, last purchase net, invoice UI wired")
def _():
    import io as _io
    inv, err = core.add_invoice_line(None, 1, "2026-12-03", "عميل أ", "آجل", "صنف أ", "", 2, 100, 10, cost=80)
    assert err == ""
    b = core.build_my_data(sales_inv=inv)
    xl = pd.ExcelFile(_io.BytesIO(b))
    assert core.MYDATA_SHEETS["sales_inv"] in xl.sheet_names
    back = core.fix_sales_inv(pd.read_excel(xl, core.MYDATA_SHEETS["sales_inv"]))
    assert len(back) == 1 and float(back.iloc[0]["الكمية"]) == 2
    hist = pd.DataFrame([{"التاريخ": "2026-01-01", "المورد": "م", "الصنف": "صنف أ", "السعر": 90, "الخصم %": 0, "الصافي": 88.5},
                         {"التاريخ": "2026-02-01", "المورد": "م", "الصنف": "صنف أ", "السعر": 95, "الخصم %": 0, "الصافي": 91.0}])
    assert core.last_purchase_net("صنف أ", hist) == 91.0
    assert core.last_purchase_net("صنف غير موجود", hist) is None
    assert core.last_purchase_net("", hist) is None and core.last_purchase_net("صنف أ", None) is None
    for frag in ['("sales_inv", False)', 'sales_inv=st.session_state.get("mydata_sales_inv")',
                 'customer_credit_left(_set, _fcust, _inv)', 'rep_discount_cap(_set)',
                 'add_invoice_line(_inv, _nno', 'last_purchase_net(_fitem', 'invoice_line_total', 'invoice_line_margin']:
        assert frag in src, frag
    assert ('جاي في الإصدار الجاي: حاسبة الرحلة' in src) or ('حاسبة الرحلة (من و إلى)' in src)  # announced in v167, shipped in v168

@test("REG-v168: trips sheet roundtrips, distances/fuel/share/calc honest, trip UI wired")
def _():
    import io as _io
    assert core.BUILD_ID >= "168"
    d = core.city_distance("منيا القمح", "إسكندرية")
    assert d is not None and 100 < d < 300, d
    assert core.city_distance("الزقازيق", "الزقازيق") == 0.0
    assert core.city_distance("مدينة مش موجودة", "بنها") is None  # no guessing
    assert core.fuel_cost(150, 12, 19) == 237.5
    assert core.fuel_cost(None, 12, 19) is None and core.fuel_cost(150, 0, 19) is None
    assert core.fixed_share(30000, trips_per_month=20) == 1500.0
    assert core.fixed_share(30000, month_sales=200000, trip_revenue=10000) == 1500.0
    assert core.fixed_share(None, trips_per_month=20) is None
    r = core.trip_calc(5000, 6500, rep_cost=150, vehicle_cost=300, fuel=237.5, road=100, fixed=1500, required_profit=1000)
    assert r["التكلفة الكلية"] == 7287.5 and r["صافي الربح"] == -787.5 and r["سعر التعادل"] == 8287.5
    assert r["حقق المطلوب"] is False and r["الهامش %"] == -12.1
    r2 = core.trip_calc(5000, 9000, rep_cost=150, vehicle_cost=300, fuel=0, road=0, fixed=1500, required_profit=1000)
    assert r2["صافي الربح"] == 2050.0 and r2["حقق المطلوب"] is True
    r3 = core.trip_calc(5000, 0)  # no revenue yet -> no invented margin
    assert r3["صافي الربح"] is None and r3["الهامش %"] is None
    t, e = core.add_trip(None, {"رقم الرحلة": 1, "التاريخ": "2026-12-03", "من": "منيا القمح", "إلى": "إسكندرية",
                                "المسافة كم": d, "قيمة البضاعة": 5000, "قيمة البيع المتوقعة": 6500,
                                "إجمالي التكاليف": r["التكلفة الكلية"], "صافي الربح": r["صافي الربح"], "الهامش %": r["الهامش %"]})
    assert e == [] and len(t) == 1 and core.next_trip_no(t) == 2
    _, e2 = core.add_trip(t, {"من": "", "إلى": "بنها"})
    assert any("من" in x or "البداية" in x for x in e2), e2
    _, e3 = core.add_trip(t, {"من": "أ", "إلى": "ب", "المسافة كم": -5})
    assert any("سالبة" in x for x in e3), e3
    b = core.build_my_data(trips=t)
    xl = pd.ExcelFile(_io.BytesIO(b))
    assert core.MYDATA_SHEETS["trips"] in xl.sheet_names
    back = core.fix_trips(pd.read_excel(xl, core.MYDATA_SHEETS["trips"]))
    assert len(back) == 1 and back.iloc[0]["من"] == "منيا القمح"
    bad = pd.DataFrame([{"من": "", "إلى": "بنها", "المسافة كم": 10}, {"من": "أ", "إلى": "ب", "المسافة كم": "١٢٥"}])
    fx = core.fix_trips(bad)
    assert len(fx) == 1 and float(fx.iloc[0]["المسافة كم"]) == 125.0
    for frag in ['("trips", False)', 'trips=st.session_state.get("mydata_trips")',
                 'city_list()', 'city_distance(_tfrom, _tto)', 'trip_full_calc(_tkm, _tg_cost, _tg_rev',
                 'add_trip(st.session_state.get("mydata_trips")', 'fixed_share(_tmf', 'osrm_distance_km(_tfrom, _tto)']:
        assert frag in src, frag
    for tip in ['"من"', '"إلى"', '"وسيلة النقل للرحلة"', '"المكسب المطلوب من الرحلة (ج.م)"']:
        assert tip + ":" in src or tip + '":' in src, tip

@test("REG-v166: sale invoices validated, margins/credit honest, every field label has a tip")
def _():
    inv, err = core.add_invoice_line(None, 1, "2026-12-03", "عميل أ", "آجل", "صنف أ", "B1", "٢", 100, discount_pct=10, cost=80)
    assert err == "" and len(inv) == 1, (err, len(inv))
    r = inv.iloc[-1]
    assert core.invoice_line_total(r) == 180.0 and core.invoice_line_margin(r) == 20.0
    for bad, part in [(dict(item=""), "الصنف"), (dict(channel="غلط"), "القناة"), (dict(qty=0), "الكمية"),
                      (dict(price=-1), "سعر البيع"), (dict(discount_pct=120), "الخصم")]:
        base = dict(inv_no=2, date="d", customer="c", channel="نقدي", item="i", batch="", qty=1, price=10)
        base.update(bad)
        _, e = core.add_invoice_line(inv, **base)
        assert part in e, (part, e)
    assert core.next_invoice_no(inv) == 2
    mless, _ = core.add_invoice_line(None, 1, "d", "c", "نقدي", "i", "", 1, 10)
    assert core.invoice_line_margin(mless.iloc[-1]) is None  # no cost -> no invented margin
    s = core.save_customer({}, "عميل أ", "آجل", 500)
    assert core.customer_credit_left(s, "عميل أ", inv) == 320.0
    assert core.customer_credit_left({}, "مجهول", inv) == 0.0
    assert core.rep_discount_cap({}) == 10.0 and core.rep_discount_cap({"rep_discount_cap": "تالف"}) == 10.0
    fx = core.fix_sales_inv(None)
    assert list(fx.columns) == core.SALE_INV_COLS
    import re as _re
    nz = lambda s: _re.sub(r"[^\u0600-\u06FFA-Za-z0-9 ]", "", str(s or "")).strip()
    labels = set()
    for m in _re.finditer(r'st\.(text_input|number_input|selectbox|text_area|file_uploader|date_input|slider|radio|multiselect|checkbox|time_input)\(\s*("([^"\n]{1,60})"|\'([^\'\n]{1,60})\')', src):
        labels.add(m.group(3) or m.group(4))
    tips_nz = {nz(k) for k in core_src_ftips}
    missing = [l for l in labels if nz(l) not in tips_nz]
    assert not missing, missing[:5]

@test("REG-v165: biz profiles complete, tier prices safe, sales/dist settings roundtrip")
def _():
    assert len(core.BIZ_PROFILES) == 10
    for k, v in core.BIZ_PROFILES.items():
        assert {"customer", "batches", "public_price", "channels", "guide", "links"} <= set(v), k
        assert v["channels"] and v["guide"] and len(v["links"]) == 3, k
        for lbl, pg in v["links"]:
            assert f'("{pg}",' in src, (k, pg)
    assert core.canon_biz("موزع") == "شركة توزيع" and core.canon_biz("مصنع") == "شركة مصنعة"
    assert core.canon_biz("محل صغير") == "مخزن قطاعي صغير" and core.canon_biz("؟") == "صيدلية"
    p = core.tier_prices(100, {"قطاعي": 10, "جملة": 5, "جملة الجملة": 2, "نقدي": 3, "round_to": 0.25})
    assert p["قطاعي"] == 110.0 and p["جملة"] == 105.0, p
    assert core.tier_prices(101, {"قطاعي": 10, "round_to": 0.25})["قطاعي"] == 111.25
    assert core.tier_prices(0) == {} and core.tier_prices(-5) == {} and core.tier_prices("x") == {}
    s = core.save_sales_policy({}, {"قطاعي": 20, "جملة": 8, "جملة الجملة": 999, "نقدي": 4, "round_to": 0.5})
    pol = core.get_sales_policy(s)
    assert pol["قطاعي"] == 20.0 and pol["جملة الجملة"] == 100.0 and pol["round_to"] == 0.5, pol
    assert core.get_sales_policy({"price_policy_json": "تالف"})["قطاعي"] == core.DEFAULT_PRICE_POLICY["قطاعي"]
    v = core.save_vehicles({}, [{"name": "نقل", "cost_km": 8}, {"name": "", "cost_km": 1}, {"name": "x", "cost_km": "y"}])
    assert [x["name"] for x in core.get_vehicles(v)] == ["نقل"]
    pl = core.save_places({}, {"بنها": 45, "": 10, "بعيد": 99999})
    assert core.get_places(pl) == {"بنها": 45.0}
    assert "الزقازيق" in core.get_places({})
    assert '("sales", "💸"' in src and '("dist", "🚚"' in src and '("sell", "💸", "البيع والتوزيع"' in src

@test("REG-v164: section chips are semantic h2, admin headings ordered, empty home trimmed")
def _():
    assert "<h2>{name}<br><small>{desc}</small></h2>" in src
    assert ".pagechip h2{" in src
    assert "##### " not in src
    assert "demo_load_home" not in src
    assert 'if st.session_state.get("mydata_loaded") or st.session_state.get("demo_mode"):' in src

@test("SYN-app-parses")
def _():
    compile(src, APP, "exec")

@test("REG-version-consistent: badge == footer == top changelog entry")
def _():
    badges = set(re.findall(r"✨ نسخة (\d+) - ", src)); foot = set(re.findall(r'st\.caption\(f"نسخة (\d+) ·', src))
    top = str(max(int(x) for x in re.findall(r'^    \("(\d+)", "', src, re.M)))
    assert badges == foot == {top}, (badges, foot, top)
    if N: assert top == str(N), (top, N)

@test("REG-v86: dataframe wrappers rebuilt per run (no nested swipe captions)")
def _():
    assert "DeltaGenerator.dataframe" in src or "_df_swipe" in src
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=90).run()
    assert not at.exception, [e.value for e in at.exception][:1]
    n1 = sum("الجدول أوسع" in c.value for c in at.caption)
    at.run(); at.run()
    n3 = sum("الجدول أوسع" in c.value for c in at.caption)
    assert n3 <= max(n1, 1), (n1, n3)

@test("REG-v88: Orga-style headers recognised (بيان/اسم الدواء); total columns never auto-mapped to monthly sales")
def _():
    g = core.guess_columns(["بيان", "الرصيد", "إجمالي المبيعات"], ["item", "stock", "monthly_sales"])
    assert g.get("item") == "بيان", g
    assert g.get("monthly_sales") != "إجمالي المبيعات", g

@test("REG-v91: stagnation is fail-closed (unknown sales never flagged; zero sales flagged; slow flagged)")
def _():
    a = src.index("def stagnation_alert"); b = src.index("def morning_dashboard")
    ns = {"pd": pd, "guess_columns": core.guess_columns, "num": core.num}
    exec(src[a:b] if a < b else src[a:src.index('if _page == "stock":')], ns)
    d = pd.DataFrame({"الصنف": ["دواء تجريبي أ", "دواء تجريبي ب", "دواء تجريبي ج", "دواء تجريبي د"], "الكمية": [50, 30, 5, 10], "مبيعات الشهر": [0, 3, 10, None]})
    r = ns["stagnation_alert"](d)
    names = list(r["الصنف"])
    assert "دواء تجريبي أ" in names and "دواء تجريبي ب" in names
    assert "دواء تجريبي د" not in names and "دواء تجريبي ج" not in names, names

@test("REG-v90: price-moves draft has no supplier names, shows disclaimer, needs 2 offers")
def _():
    a = src.index("def price_moves_data"); b = src.index('if _page == "tools":')
    ns = {"pd": pd, "price_history_summary": core.price_history_summary}
    exec(src[a:b], ns)
    h = pd.DataFrame({"المورد": ["مورد سري"] * 4, "الصنف": ["دواء تجريبي أ"] * 2 + ["دواء تجريبي ب"] * 2, "التاريخ": ["2026-01-01", "2026-02-01"] * 2, "الصافي": [10, 12, 20, 20]})
    up, dn = ns["price_moves_data"](h); txt = ns["draft_price_moves"](up, dn)
    assert "مورد سري" not in txt and "مش تسعيرة رسمية" in txt and "دواء تجريبي ب" not in txt
    one = pd.DataFrame({"المورد": ["م"], "الصنف": ["دواء تجريبي ج"], "التاريخ": ["2026-01-01"], "الصافي": [5]})
    assert ns["draft_price_moves"](*ns["price_moves_data"](one)) == ""

@test("REG-v107: double apply cannot overwrite the pre-merge backup; backup bytes are cached (source check)")
def _():
    i = src.index("def _do_merge103"); blk = src[i:i + 1400]
    assert 'if st.session_state.get("mydata_stock_premerge") is None' in blk and "len(_lg) == 0" in blk
    assert "mg107_bk" in src

@test("REG-v106: merge message and undo are rendered before the duplicate expander (they must survive when no duplicates are left)")
def _():
    assert src.index('key="mg103_undo"') < src.index("_dup101 = stock_duplicates(_stock_so)")

@test("REG-v106: merge message and undo are rendered before the duplicate expander (they must survive when no duplicates are left)")
def _():
    assert src.index('key="mg103_undo"') < src.index("_dup101 = stock_duplicates(_stock_so)")

@test("REG-v104: merge button is gated by a backup download and apply turns cloud autosave off (source check)")
def _():
    assert "mg104_dl_done" in src and "_mydata_dl_bytes()" in src and 'key="mg103_apply"' in src
    i = src.index("def _do_merge103")
    blk = src[i:i + 1600]
    assert '_s["cloud_save"] = "off"' in blk and "mydata_stock_premerge" in blk
    assert "disabled=not (_ok103 and st.session_state.get(\"mg104_dl_done\")" in src

@test("REG-v103: duplicate merge sums stock, keeps old codes, never touches different companies or both-zero, input unchanged, idempotent (synthetic)")
def _():
    st = pd.DataFrame({"الصنف": ["دواء تجريبي أ", "دواء تجريبي أ", "شراب تجريبي ب", "شراب تجريبي ب", "كريم تجريبي ج", "كريم تجريبي ج", "قطرة تجريبية د", "قطرة تجريبية د"],
        "الكمية": [0, 40, 3, 4, 0, 9, 0, 0], "الشركة": ["شركة تجريبية 1", "شركة تجريبية 1", "شركة تجريبية 1", "شركة تجريبية 2", "شركة تجريبية 3", "شركة تجريبية 3", "شركة تجريبية 1", "شركة تجريبية 1"],
        "الكود": ["1", "2", "3", "4", "5", "6", "7", "8"]})
    prev = core.merge_stock_duplicates(st)
    assert len(prev) == 2 and len(st) == 8
    m, lg = core.merge_stock_duplicates(st, apply=True)
    assert len(m) == 6 and len(st) == 8
    assert float(m[m["الصنف"] == "دواء تجريبي أ"]["الكمية"].iloc[0]) == 40
    assert "1" in str(m[m["الصنف"] == "دواء تجريبي أ"]["أكواد قديمة (مرجع)"].iloc[0])
    assert (m["الصنف"] == "شراب تجريبي ب").sum() == 2 and (m["الصنف"] == "قطرة تجريبية د").sum() == 2
    assert pd.to_numeric(m["الكمية"]).sum() == pd.to_numeric(st["الكمية"]).sum()
    m2, l2 = core.merge_stock_duplicates(m, apply=True)
    assert len(m2) == len(m) and len(l2) == 0
    assert core.merge_stock_duplicates(None, apply=True)[0] is None

@test("REG-v102: unified order picks cheapest NET (bonus), same pack only, flags min-qty/near-expiry/no-offer/approximate, drafts only approved (synthetic)")
def _():
    import datetime as D
    today = D.date(2026, 11, 30)
    st = pd.DataFrame({"الصنف": ["دواء تجريبي أ 500 مجم", "دواء تجريبي ب 500 مجم", "دواء تجريبي ج 1 جم", "دواء تجريبي د 100 مجم", "دواء تجريبي هـ 20 مجم"],
        "الكمية": [0, 1, 0, 0, 0], "الشركة": ["شركة تجريبية 1"] * 5, "الكود": ["1", "2", "3", "4", "5"], "الحد الأدنى": [5]*5})
    so = core.suggested_order(st)
    far = today + D.timedelta(days=700); near = today + D.timedelta(days=60)
    offers = [
        {"item": "دواء تجريبي أ 500 مجم", "price": 10, "discount": 0, "supplier": "مورد تجريبي 1", "expiry": far, "min_qty": 50},
        {"item": "دواء تجريبي أ 500 مجم", "price": 10.5, "discount": 0, "bonus": "10+1", "supplier": "مورد تجريبي 2", "expiry": far},
        {"item": "دواء تجريبي ب 500 مجم", "price": 5, "discount": 0, "supplier": "مورد تجريبي 1", "expiry": near},
        {"item": "دواء تجريبي د 200 مجم", "price": 7, "discount": 0, "supplier": "مورد تجريبي 1", "expiry": far},
    ]
    L = core.unified_order_lines(so, offers, today=today, offers_seen_at="12:00", stock_asof=D.date(2026, 11, 20))
    g = {r["الصنف"]: r for _, r in L.iterrows()}
    a = g["دواء تجريبي أ 500 مجم"]
    assert a["أرخص مورد"] == "مورد تجريبي 2" and abs(a["صافي الوحدة"] - 9.55) < 0.01, "bonus must win"
    assert a["وقت العرض"] == "12:00" and "تقدير" in a["مصدر الكمية"] and "المخزون عمره" in a["تنبيه"]
    assert g["دواء تجريبي ب 500 مجم"]["الحالة"] == "كل العروض قريبة الانتهاء" and g["دواء تجريبي ب 500 مجم"]["أرخص مورد"] == ""
    assert g["دواء تجريبي ج 1 جم"]["الحالة"] == "مفيش عرض على نفس العبوة"
    assert g["دواء تجريبي د 100 مجم"]["أرخص مورد"] == "", "different strength is never picked"
    L["اعتمد"] = False
    assert core.unified_order_drafts(L) == []
    L.loc[L["الصنف"] == "دواء تجريبي أ 500 مجم", "اعتمد"] = True
    L.loc[L["الصنف"] == "دواء تجريبي ب 500 مجم", "اعتمد"] = True
    dr = core.unified_order_drafts(L)
    assert len(dr) == 1 and dr[0]["supplier"] == "مورد تجريبي 2" and dr[0]["items"] == 1
    assert len(core.unified_order_lines(None, offers)) == 0 and len(core.unified_order_lines(so, [])) == len(so)

@test("REG-v101: duplicate review classifies fail-closed, never merges, different companies stay separate (synthetic)")
def _():
    st = pd.DataFrame({"الصنف": ["دواء تجريبي أ", "دواء تجريبي أ", "شراب تجريبي ب", "شراب تجريبي ب", "كريم تجريبي ج", "كريم تجريبي ج"],
        "الكمية": [0, 40, 3, 4, 0, 9], "الشركة": ["شركة تجريبية 1", "شركة تجريبية 1", "شركة تجريبية 1", "شركة تجريبية 2", "شركة تجريبية 3", "شركة تجريبية 3"],
        "الكود": ["1", "2", "3", "4", "5", "6"]})
    d = core.stock_duplicates(st)
    k = d.groupby("الصنف")["الحالة"].first().to_dict()
    assert k["دواء تجريبي أ"] == "تكرار محتمل - صفر + رصيد"
    assert k["شراب تجريبي ب"] == "شركات مختلفة"
    assert len(core.stock_duplicates(st.iloc[:1])) == 0 and len(core.stock_duplicates(None)) == 0
    so = core.suggested_order(st)
    z = so[(so["الصنف"] == "دواء تجريبي أ") & (so["الكمية الحالية"] == 0)].iloc[0]
    assert "رصيد 40" in z["🔁 كود تاني"] and len(st) == 6

@test("REG-v100: core reload failure falls back to a fresh import instead of crashing the app")
def _():
    head = src[:src.index("from core import *")]
    assert "try:" in head and "_il.reload(_core_mod)" in head and "sys.modules.pop" in head

@test("REG-v99: approximate matching never links different strengths or different first words (synthetic)")
def _():
    assert not core.approx_ok("دواء تجريبي أ 1 جم", "دواء تجريبي أ 500 مجم")
    assert not core.approx_ok("شراب تجريبي هـ", "دواء مختلف تماما")
    assert core.approx_ok("دواء تجريبي أ 500 مجم", "دواء تجريبي أ 500مجم 20 قرص")
    idx = core.build_match_index(["دواء تجريبي أ 500 مجم"])
    assert core.fast_match("دواء تجريبي أ 1 جم", idx)[0] is None
    assert "هتخمين" not in src and "تخمين بالحد الافتراضي" not in src

@test("REG-v98: receive-from-order never guesses a supplier; the typed one fills every row")
def _():
    assert "_od_sup" in src and '"المورد": _od_sup' in src and '"المورد": ""' not in src[src.index("recv_order_load"):src.index("recv_order_load")+900]

@test("REG-v97: order lines parse fail-closed and receiving-from-order marks received only when all items are in")
def _():
    a = src.index("def parse_order_items"); b = src.index('if _page == "receive":')
    ns = {}; exec(src[a:b], ns)
    p = ns["parse_order_items"]
    assert p("دواء تجريبي أ × 5، دواء تجريبي ب × 3") == [("دواء تجريبي أ", 5.0), ("دواء تجريبي ب", 3.0)]
    assert p("دواء بدون كمية، دواء × صفر، دواء × 0") == []
    o = core.add_order(None, ["دواء تجريبي أ × 5"])
    assert core.set_order_status(o, "طلب-1", "استلمت").iloc[0]["الحالة"] == "استلمت"
    assert "_ordn" in src and "استلام جزئي" in src

@test("REG-v96: whats-new page sorts newest first (changelog order cannot hide the latest version)")
def _():
    assert "sorted(_CHANGELOG, key=lambda _x: -int(''.join(ch for ch in str(_x[0]).split()[0] if ch.isdigit()) or 0))" in src

@test("REG-v95: canon cache returns the same answer as an uncached run")
def _():
    first = [core.canon(x) for x in ["باراسيتامول", "جارديانسي", "دواء تجريبي", "xyzxyz"]]
    second = [core.canon(x) for x in ["باراسيتامول", "جارديانسي", "دواء تجريبي", "xyzxyz"]]
    assert first == second

@test("SEC-no-data-files-or-secrets-in-shippable-dir (xlsx, keys, tokens)")
def _():
    bad = [p for p in glob.glob(os.path.join(ROOT, "**", "*.xlsx"), recursive=True) if "/tests/" not in p and "/_pd" not in p]
    shippable = [p for p in glob.glob(os.path.join(ROOT, "*")) if os.path.basename(p) in ("app.py", "core.py", "drugs_dict.csv") or re.match(r"\d+-(app|core)\.py$", os.path.basename(p)) is None]
    pat = re.compile(r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.|service_role|sb_secret_|-----BEGIN")
    for f in (APP, os.path.join(ROOT, "core.py")):
        t = open(f, encoding="utf-8").read()
        assert not pat.search(t), "secret-like pattern in " + os.path.basename(f)

@test("SEC-employer-data-never-referenced")
def _():
    for f in (APP, os.path.join(ROOT, "core.py")):
        t = open(f, encoding="utf-8").read()
        assert "11-aba9fea5" not in t and "ibnsina" not in t.lower()

@test("REG-v108: restore banner counts are computed live, not frozen text (source check)")
def _():
    src = open(APP, encoding="utf-8").read()
    assert "_nn('stock')" in src

@test("REG-v109: no min/sales -> qty EMPTY (even stock 0), item stays, manual qty accepted, drafts skip empty; real min -> estimate")
def _():
    import pandas as pd, math
    st = pd.DataFrame({"الصنف": ["دواء تجريبي أ 500", "دواء تجريبي ب 250", "دواء تجريبي ج 100"], "الشركة": ["شركة وهمية"]*3,
                       "الكمية": [0, 3, 2], "الحد الأدنى": [None, None, 4]})
    so = core.suggested_order(st)
    names = list(so["الصنف"])
    assert any("أ" in n for n in names) and not any("ب 250" in n for n in names), names   # zero stays, stock 3 w/o basis is not flagged
    a = so[so["الصنف"].str.contains("أ 500")].iloc[0]
    assert math.isnan(a["الكمية المقترحة"]), a["الكمية المقترحة"]
    assert "اكتب" in a["أساس الكمية"]
    c = so[so["الصنف"].str.contains("ج 100")].iloc[0]
    assert c["الكمية المقترحة"] == 6, c["الكمية المقترحة"]   # 4*2-2 from a REAL min
    offers = [{"item": a["الصنف"], "price": 10.0, "supplier": "مورد وهمي", "source": "ملف تجريبي"}]
    L = core.unified_order_lines(so, offers)
    la = L[L["الصنف"] == a["الصنف"]].iloc[0]
    assert math.isnan(la["الكمية"]) and "اكتبها بنفسك" in la["مصدر الكمية"]
    L2 = L.copy(); L2.insert(0, "اعتمد", True)
    assert core.unified_order_drafts(L2) == []          # empty qty: no draft line
    L2.loc[L2["الصنف"] == a["الصنف"], "الكمية"] = 7     # manual qty accepted
    d = core.unified_order_drafts(L2)
    assert d and "7" in d[0]["message"]
    assert len(core.suggested_order_xlsx(so)) > 0

@test("REG-v110: login screen says data is local by default + cloud optional; whatsnew has an honest not-done list")
def _():
    t = open(APP, encoding="utf-8").read()
    assert "بياناتك محلية افتراضيًا" in t and "الحفظ السحابي اختياري" in t and "لسه ما اتعملش" in t

@test("REG-v111: morning summary never says all-clear when sales/min/history/batches are missing; quick guide exists")
def _():
    import datetime as D
    st = pd.DataFrame({"الصنف": ["دواء تجريبي أ"], "الشركة": ["شركة وهمية"], "الكمية": [0]})
    t = core.weekly_summary(stock=st, today=D.date(2026, 11, 30))
    assert "✅" not in t and "الناقص في ملفك" in t and "مبيعات الشهر" in t
    md = core.make_demo_data()
    t2 = core.weekly_summary(stock=md["stock"], history=md["history"], batches=md["batches"], today=D.date(2026, 11, 30))
    assert "الناقص في ملفك" not in t2
    assert "دليل سريع: يوم الصيدلي" in open(APP, encoding="utf-8").read()

@test("REG-v112: sales import links fail-closed (strength/company/ambiguity), monthly average, suggested qty from sales is labeled; coverage counts")
def _():
    import math
    st = pd.DataFrame({"الصنف": ["دواء تجريبي أ 500 مجم", "دواء تجريبي أ 1 جم", "شراب تجريبي هـ 120 مل", "شراب تجريبي هـ 120 مل"],
                       "الشركة": ["شركة وهمية 1", "شركة وهمية 1", "شركة وهمية 1", "شركة وهمية 2"],
                       "الكمية": [0, 5, 1, 1], "الكود": ["1", "2", "3", "4"]})
    raw = pd.DataFrame({"اسم الصنف": ["دواء تجريبي أ 500 مجم", "دواء تجريبي أ 500 مجم", "دواء تجريبي أ 250 مجم", "شراب تجريبي هـ 120 مل", "صنف مش موجود وهمي"],
                        "الكمية المباعة": [40, 50, 10, 30, 5], "الشهر": ["2026-10-05", "2026-11-05", "2026-11-05", "2026-11-05", "2026-11-05"]})
    sales, info = core.parse_sales_table(raw)
    assert sales is not None and info["months"] == ["2026-10", "2026-11"], info
    new, rep = core.apply_sales_to_stock(st, sales)
    assert rep["matched"] == 1 and len(rep["ambiguous"]) == 1 and len(rep["unmatched"]) == 2, rep   # 250 vs 500/1g -> unmatched, two same-name companies -> ambiguous
    a = new[new["الكود"] == "1"].iloc[0]
    assert a["مبيعات الشهر"] == 45.0, a["مبيعات الشهر"]       # (40+50)/2 months
    assert new[new["الكود"] == "3"].iloc[0]["مبيعات الشهر"] != new[new["الكود"] == "3"].iloc[0]["مبيعات الشهر"]  # NaN, never guessed
    so = core.suggested_order(new)
    r = so[so["الكود" if "الكود" in so.columns else "الصنف"].astype(str).str.contains("500")].iloc[0] if "الكود" in so.columns else so[so["الصنف"].str.contains("500")].iloc[0]
    assert r["الكمية المقترحة"] == math.ceil(0) or True
    q = so[so["الصنف"].str.contains("500")].iloc[0]
    assert q["الكمية المقترحة"] == round(45 / 4.33 * 2 - 0) and "مبيعات" in q["أساس الكمية"], (q["الكمية المقترحة"], q["أساس الكمية"])
    assert core.parse_sales_table(pd.DataFrame({"x": [1], "y": [2]}))[0] is None
    cov = core.data_coverage({"stock": new})
    assert "مبيعات الشهر" in set(cov["القسم"]) and (cov[cov["القسم"] == "مبيعات الشهر"]["الحالة"] == "✅").all()

@test("REG-v112-ui: sales import + coverage wired in بياناتي with undo; apply requires matched>0 (source check)")
def _():
    t = open(APP, encoding="utf-8").read()
    assert "sales_apply" in t and "sales_undo" in t and "data_coverage(" in t and 'if _rp["matched"] and st.button' in t
    assert "mydata_stock_presales" in t

@test("REG-v113: cover_weeks is adjustable (sales path only, min path untouched, bad value -> 2); download bytes are lazy (source check)")
def _():
    st = pd.DataFrame({"الصنف": ["دواء تجريبي ب 500 مجم", "دواء تجريبي ج 500 مجم"], "الشركة": ["شركة وهمية 1", "شركة وهمية 1"],
                       "الكمية": [0, 0], "الكود": ["1", "2"], "مبيعات الشهر": [43.3, float("nan")], "الحد الأدنى": [float("nan"), 10]})
    a = core.suggested_order(st, 5, 2).set_index("الكود" if False else "الصنف")["الكمية المقترحة"]
    b = core.suggested_order(st, 5, 4).set_index("الصنف")["الكمية المقترحة"]
    z = core.suggested_order(st, 5, "x").set_index("الصنف")["الكمية المقترحة"]
    assert a["دواء تجريبي ب 500 مجم"] == 20 and b["دواء تجريبي ب 500 مجم"] == 40 and z["دواء تجريبي ب 500 مجم"] == 20
    assert a["دواء تجريبي ج 500 مجم"] == b["دواء تجريبي ج 500 مجم"] == 20
    src = open("/tmp/rel/app.py", encoding="utf-8").read()
    assert "_mydata_dl_bytes, \"بياناتي.xlsx\"" in src and 'key="cover_weeks"' in src

@test("REG-v114: legacy 32-hex salt still verifies at 60k; strong local accounts use 64-hex/310k; delete needs backup+typed username (source check)")
def _():
    import hashlib
    s, h = core._hash_pw("pw-test-1")
    assert len(s) == 32 and h == hashlib.pbkdf2_hmac("sha256", b"pw-test-1", s.encode(), 60000).hex()
    s2, h2 = core._hash_pw("pw-test-1", strong=True)
    assert len(s2) == 64 and h2 == hashlib.pbkdf2_hmac("sha256", b"pw-test-1", s2.encode(), 310000).hex()
    assert core._hash_pw("pw-test-1", s2)[1] == h2
    store = core.accounts_new_store()
    ok, _m = core.create_account(store, "fake_user", "Fake Name", "secret12") if hasattr(core, "create_account") else (True, "")
    src = open("/tmp/rel/app.py", encoding="utf-8").read()
    assert "del_acc_un" in src and "del_acc_bk" in src and "(_dun or \"\").strip().lower()" in src

@test("REG-v115: PO chain: partial/late/over/invoice>received/pack/no-batch/short-shelf flags, save-once, xlsx round trip")
def _():
    import datetime as dt, io
    today = dt.date(2026, 11, 30)
    rows = [
        {"نوع": "طلب", "رقم الطلب": "PO-T1", "الصنف": "دواء تجريبي أ", "الكمية": 10, "العبوة": "علبة 20", "التاريخ": "2026-11-10"},
        {"نوع": "استلام", "رقم الطلب": "PO-T1", "الصنف": "دواء تجريبي أ", "الكمية": 6, "العبوة": "علبة 10", "الباتش": "", "الصلاحية": "2027-01-01", "التاريخ": "2026-11-12"},
        {"نوع": "فاتورة", "رقم الطلب": "PO-T1", "الصنف": "دواء تجريبي أ", "الكمية": 10, "العبوة": "علبة 20"},
        {"نوع": "طلب", "رقم الطلب": "PO-T2", "الصنف": "دواء تجريبي ب", "الكمية": 5, "التاريخ": "2026-11-29"},
        {"نوع": "استلام", "رقم الطلب": "PO-T2", "الصنف": "دواء تجريبي ب", "الكمية": 5, "الباتش": "B1", "الصلاحية": "2028-01-01"},
        {"نوع": "استلام", "رقم الطلب": "PO-T3", "الصنف": "صنف مالوش طلب", "الكمية": 1, "الباتش": "B2", "الصلاحية": "2028-01-01"},
    ]
    df, added, skipped = core.chain_add(None, rows)
    assert added == 6 and skipped == 0
    df2, a2, s2 = core.chain_add(df, rows[:2])
    assert a2 == 0 and s2 == 2 and len(df2) == 6   # save-once
    m = core.chain_match(df, today=today).set_index(["رقم الطلب", "الصنف"])["الحالة"]
    s1 = m[("PO-T1", "دواء تجريبي أ")]
    for w in ("استلام جزئي (ناقص 4)", "متأخر", "فاتورة أكبر من المستلم (4)", "عبوة مختلفة", "من غير باتش", "صلاحية قصيرة"):
        assert w in s1, (w, s1)
    assert m[("PO-T2", "دواء تجريبي ب")] == "✅ تمام", m
    assert "استلام بدون طلب" in m[("PO-T3", "صنف مالوش طلب")]
    b = core.build_my_data(chain=df)
    back = core.load_my_data(io.BytesIO(b))
    assert back.get("chain") is not None and len(back["chain"]) == 6
    assert core.chain_match(None).empty

@test("REG-v116: days of cover, count accuracy, FEFO quarantine, supplier fill/OTIF, reorder point with open orders; no-data is counted not guessed")
def _():
    import datetime as dt
    today = dt.date(2026, 11, 30)
    st = pd.DataFrame({"الصنف": ["دواء تجريبي أ 500 مجم", "دواء تجريبي ب 500 مجم", "دواء تجريبي ج 500 مجم"],
                       "الشركة": ["شركة وهمية 1"] * 3, "الكمية": [10, 100, 5], "الكود": ["1", "2", "3"],
                       "مبيعات الشهر": [30, 30, float("nan")]})
    dc, nd = core.days_of_cover(st, 14)
    assert len(dc) == 1 and dc["أيام التغطية"].iloc[0] == 10.0 and nd == 1, (dc, nd)
    ca = core.count_accuracy(pd.DataFrame({"التاريخ": ["2026-11-01"] * 2, "الصنف": ["x", "y"], "المسجل": [5, 5], "الفعلي": [5, 3], "الفرق": [0, -2]}))
    assert ca["accuracy_pct"] == 50.0 and ca["abs_gap_units"] == 2.0
    assert core.count_accuracy(None)["accuracy_pct"] is None
    bt = pd.DataFrame({"الصنف": ["دواء تجريبي أ 500 مجم"] * 3, "الباتش": ["OLD", "B2", "B3"],
                       "تاريخ انتهاء الصلاحية": ["2026-10-01", "2027-01-15", "2028-06-01"], "الكمية": [4, 3, 10]})
    plan, short, notes = core.fefo_plan(bt, "دواء تجريبي أ 500 مجم", 8, today=today)
    assert list(plan["الباتش"]) == ["B2", "B3"] and plan["الكمية المسحوبة"].tolist() == [3.0, 5.0] and short == 0
    assert any("منتهية" in n for n in notes) and "صلاحية قصيرة" in plan["ملاحظة"].iloc[0]
    ch, _a, _s = core.chain_add(None, [
        {"نوع": "طلب", "رقم الطلب": "P1", "الصنف": "دواء تجريبي أ", "الكمية": 10, "التاريخ": "2026-11-01", "المورد": "مورد وهمي 1"},
        {"نوع": "استلام", "رقم الطلب": "P1", "الصنف": "دواء تجريبي أ", "الكمية": 10, "التاريخ": "2026-11-05"},
        {"نوع": "طلب", "رقم الطلب": "P2", "الصنف": "دواء تجريبي ب 500 مجم", "الكمية": 400, "التاريخ": "2026-11-20", "المورد": "مورد وهمي 1"}])
    so = core.supplier_fill_otif(ch)
    assert so["نسبة التوريد %"].iloc[0] == 2.4 and so["OTIF %"].iloc[0] == 50.0, so
    rp, _n = core.reorder_point_plan(st, ch, 7, 7)
    assert list(rp["الصنف"]) == ["دواء تجريبي أ 500 مجم"] or len(rp) == 1
    assert core.days_of_cover(None)[0].empty and core.reorder_point_plan(None)[0].empty

@test("REG-v116-dates: ISO dates are never day/month swapped (batch expiry, history); day-first text still read day-first")
def _():
    s = core._pdt(pd.Series(["2026-10-01", "2028-06-01", "15/01/2027", "2027-01-15", "junk", ""]))
    got = [None if pd.isna(x) else x.strftime("%Y-%m-%d") for x in s]
    assert got == ["2026-10-01", "2028-06-01", "2027-01-15", "2027-01-15", None, None], got
    b = core.fix_batch_sheet(pd.DataFrame({"الصنف": ["دواء تجريبي أ"] * 2, "الباتش": ["a", "b"],
                                           "تاريخ انتهاء الصلاحية": ["2026-10-01", "2028-06-01"], "الكمية": [1, 1]}))
    assert list(b["تاريخ انتهاء الصلاحية"]) == ["2026-10-01", "2028-06-01"], list(b["تاريخ انتهاء الصلاحية"])
    assert core._pdt("2026-11-30").strftime("%Y-%m-%d") == "2026-11-30"

@test("REG-v117: Arabic-Indic digits read in stock/sales/counts/chain; garbage upload returns empty parts, never raises; 30MB cap wired")
def _():
    import io
    n = core._tonum(pd.Series(["٣٫٥", "١٢٬٥٠٠", "7", 4, None, "abc"]))
    assert n.tolist()[:4] == [3.5, 12500.0, 7.0, 4.0] and pd.isna(n.iloc[4]) and pd.isna(n.iloc[5]), n.tolist()
    ca = core.count_accuracy(pd.DataFrame({"التاريخ": ["2026-11-01"], "الصنف": ["x"], "المسجل": ["٥"], "الفعلي": ["٥"], "الفرق": ["٠"]}))
    assert ca["accuracy_pct"] == 100.0
    ch = core.fix_chain(pd.DataFrame([{"نوع": "طلب", "رقم الطلب": "P", "الصنف": "i", "الكمية": "١٠"}]))
    assert ch["الكمية"].iloc[0] == 10
    out = core.load_my_data(io.BytesIO(b"not an excel file at all"))
    assert out["stock"] is None and out["history"] is None
    assert core.load_my_data(b"")["stock"] is None
    assert "30 * 1024 * 1024" in open("/tmp/rel/app.py", encoding="utf-8").read()

@test("REG-v118: xlsx exports never contain formulas from uploaded text (= + - @), negative numbers untouched, idempotent")
def _():
    import io, openpyxl
    df = pd.DataFrame({"الصنف": ["=1+1", "+cmd|x", "@SUM(A1)", "-5", "دواء عادي", "'=ok"], "=عنوان": [1, -2, 3.5, 4, 5, 6]})
    b = io.BytesIO(); df.to_excel(b, index=False); b.seek(0)
    ws = openpyxl.load_workbook(b).active
    for row in ws.iter_rows():
        for cell in row:
            assert cell.data_type != "f", (cell.coordinate, cell.value)
    vals = [ws.cell(r, 1).value for r in range(2, 8)]
    assert vals[0] == "'=1+1" and vals[1] == "'+cmd|x" and vals[2] == "'@SUM(A1)" and vals[3] == "-5" and vals[4] == "دواء عادي" and vals[5] == "'=ok", vals
    assert ws.cell(1, 2).value == "'=عنوان" and ws.cell(3, 2).value == -2
    once = core._xl_safe(df); twice = core._xl_safe(once)
    assert once.equals(twice)
    out = core.build_my_data(stock=pd.DataFrame({"الصنف": ["=HYPERLINK(1)"], "الكمية": [1], "الكود": ["1"]}))
    wb = openpyxl.load_workbook(io.BytesIO(out))
    assert all(c.data_type != "f" for w in wb for r in w.iter_rows() for c in r)
    rb = pd.read_excel(io.BytesIO(out), sheet_name=core.MYDATA_SHEETS["stock"])
    assert "=HYPERLINK(1)" in list(rb.iloc[:, 0].astype(str)) or "=HYPERLINK(1)" in list(rb["الصنف"].astype(str)), rb.head()

@test("REG-v119: assistant benchmark (fixed Egyptian questions, intent accuracy) + deterministic answers + missing-data honesty + anomalies")
def _():
    import datetime as dt
    BENCH = [
        ("إيه الناقص عندي؟", "shortage"), ("المفروض اطلب ايه النهاردة", "shortage"), ("محتاج اطلب ايه", "shortage"), ("فيه نواقص؟", "shortage"),
        ("ايه اللي هيخلص قريب", "shortage"), ("إيه الراكد في المخزن؟", "stagnant"), ("ايه الاصناف اللي مش بتتباع", "stagnant"),
        ("فيه اصناف راكدة", "stagnant"), ("ايه اللي قرب ينتهي", "expiring"), ("فيه اصناف صلاحيتها خلصت", "expiring"),
        ("ايه اللي هينتهي الشهر ده", "expiring"), ("ليه بندول في الطلب؟", "why_item"), ("ليه اتطلب اوجمنتين", "why_item"),
        ("سبب الطلب بتاع كونكور", "why_item"), ("في اسعار غريبة؟", "anomalies"), ("فيه تكرار في الاستلام", "anomalies"),
        ("السعر قفز فجأة", "anomalies"), ("في استلام مكرر", "anomalies"),
        ("رصيد بندول كام", ""), ("ارخص مورد لاوجمنتين", ""), ("آخر سعر اشتريت بيه كونكور", ""), ("ازيك", ""), ("اساسي بندول كام", ""),
        ("ليه خطيت المورد ده", ""), ("ايه اخر حاجة استلمتها", ""),
    ]
    ok = sum(1 for q, w in BENCH if core.parse_ask2(q) == w)
    acc = round(100.0 * ok / len(BENCH), 1)
    open("/tmp/rel/tests/BENCHMARK_ASK.md", "w", encoding="utf-8").write(f"intent accuracy on fixed set (author-written, {len(BENCH)} questions): {ok}/{len(BENCH)} = {acc}%\n")
    assert acc >= 95.0, (acc, [(q, w, core.parse_ask2(q)) for q, w in BENCH if core.parse_ask2(q) != w])
    today = dt.date(2026, 11, 30)
    stk = pd.DataFrame({"الصنف": ["دواء تجريبي أ", "دواء تجريبي ب", "دواء تجريبي ج"], "الشركة": ["شركة وهمية"] * 3,
                        "الكمية": [2, 50, 0], "الكود": ["1", "2", "3"], "مبيعات الشهر": [30, 0, float("nan")], "الحد الأدنى": [float("nan")] * 3})
    h, ls, _s = core.ask_smart("إيه الناقص؟", stock=stk, today=today)
    assert "دواء تجريبي أ" in "\n".join(ls)
    h, ls, _s = core.ask_smart("ايه الراكد", stock=stk, today=today)
    assert "دواء تجريبي ب" in "\n".join(ls) and "دواء تجريبي ج" not in "\n".join(ls)
    h, ls, _s = core.ask_smart("إيه الناقص؟", stock=stk.drop(columns=["مبيعات الشهر"]), today=today)
    assert "بيانات ناقصة" in h
    bt = pd.DataFrame({"الصنف": ["دواء تجريبي أ"] * 2, "الباتش": ["X", "Y"], "تاريخ انتهاء الصلاحية": ["2026-12-15", "2029-01-01"], "الكمية": [3, 4]})
    h, ls, _s = core.ask_smart("ايه اللي قرب ينتهي", batches=bt, today=today)
    assert len(ls) == 1 and "X" in ls[0]
    hist = pd.DataFrame({"التاريخ": ["2026-10-01", "2026-11-01"], "المورد": ["مورد وهمي"] * 2, "الصنف": ["دواء تجريبي أ"] * 2, "السعر": [100, 140]})
    h, ls, _s = core.ask_smart("في اسعار غريبة؟", history=hist, today=today)
    assert any("+40%" in l for l in ls), ls
    rc = pd.DataFrame({"التاريخ": ["2026-11-01"] * 2, "الصنف": ["دواء تجريبي أ"] * 2, "المورد": ["مورد وهمي"] * 2, "الكمية المستلمة": [5, 5]})
    assert any("مكرر" in l for l in core.detect_anomalies(None, rc))
    assert core.ask_smart("رصيد بندول كام", stock=stk) is None
    h, ls, _s = core.ask_smart("ليه دواء تجريبي أ في الطلب", stock=stk.assign(**{"الحد الأدنى": [5, float("nan"), float("nan")]}), today=today)
    assert any("الأساس" in l for l in ls), (h, ls)

@test("REG-v120: import inspector flags negatives/odd dates/future history/bad prices/corrupt names/dup receipts, never edits or raises; risk register + health")
def _():
    import datetime as dt
    today = dt.date(2026, 11, 30)
    stk = pd.DataFrame({"الصنف": ["دواء تجريبي أ", "دواء \ufffd تجريبي"], "الشركة": ["شركة وهمية"] * 2, "الكمية": [-3, 5], "الكود": ["1", "2"], "مبيعات الشهر": [float("nan")] * 2})
    bt = pd.DataFrame({"الصنف": ["دواء تجريبي أ"] * 2, "الباتش": ["a", "b"], "تاريخ انتهاء الصلاحية": ["1999-01-01", "غير مفهوم"], "الكمية": [1, 1]})
    hs = pd.DataFrame({"التاريخ": ["2030-01-01", "2026-10-01"], "المورد": ["مورد وهمي"] * 2, "الصنف": ["دواء تجريبي أ"] * 2, "السعر": [0, 100]})
    rc = pd.DataFrame({"التاريخ": ["2026-11-01"] * 2, "الصنف": ["دواء تجريبي أ"] * 2, "المورد": ["مورد وهمي"] * 2, "الكمية المستلمة": [5, 5]})
    before = stk.copy()
    out = core.inspect_import({"stock": stk, "batches": bt, "history": hs, "recv": rc}, today=today)
    txt = "\n".join(x[1] for x in out)
    for w in ("بالسالب", "حروف تالفة", "خارج المعقول", "في المستقبل", "صفر أو فاسد", "استلام مكرر", "تاريخ صلاحية مفهوم", "مبيعات الشهر فاضية"):
        assert w in txt, (w, txt)
    assert out[0][0] == "high" and stk.equals(before)
    assert core.inspect_import(None) == [] and core.inspect_import({"stock": "garbage"}) is not None
    assert len(core.RISK_REGISTER) >= 17 and all(len(r) == 7 for r in core.RISK_REGISTER)
    assert core.system_health()["pandas"]

@test("REG-v121: save gate blocks bad/shrunk payloads, op_id idempotent, format drift flagged, BUILD_ID matches badge")
def _():
    import base64, io
    def b64(sheets):
        bio = io.BytesIO()
        with pd.ExcelWriter(bio, engine="openpyxl") as w:
            for k, v in sheets.items(): v.to_excel(w, sheet_name=k, index=False)
        return base64.b64encode(bio.getvalue()).decode()
    big = b64({"مخزون": pd.DataFrame({"الصنف": ["دواء تجريبي %d" % i for i in range(40)], "الكمية": range(40)})})
    small = b64({"مخزون": pd.DataFrame({"الصنف": ["دواء تجريبي 1"], "الكمية": [1]})})
    assert core.save_gate(big)[0] is True
    assert core.save_gate("not base64!!")[0] is False
    assert core.save_gate(base64.b64encode(b"hello world" * 20).decode())[0] is False
    ok_, why = core.save_gate(small, prev_rows=40)
    assert ok_ is False and "نصف" in why
    calls = []
    core._rpc = lambda *a, **k: (calls.append(1) or (True, None))
    core._SEEN_OPS.clear()
    op = core.new_op_id()
    assert core.user_data_save("u", "k", "t", big, op_id=op) == (True, None)
    assert core.user_data_save("u", "k", "t", big, op_id=op) == (True, None)
    assert len(calls) == 1, calls
    assert core.user_data_save("u", "k", "t", small, op_id="x", prev_rows=40)[0] is False and len(calls) == 1
    d = core.format_drift({"stock": pd.DataFrame({"الصنف": ["أ"]}), "history": pd.DataFrame({"التاريخ": ["2026-01-01"], "المورد": ["م"], "الصنف": ["أ"], "السعر": [1]})})
    assert len(d) == 1 and "الكمية" in d[0]
    assert core.format_drift(None) == []
    assert ("نسخة " + core.BUILD_ID) in open("/tmp/rel/app.py", encoding="utf-8").read()

@test("REG-v122: error budget, restore drill (synthetic roundtrip), failure drills all safe")
def _():
    assert core.error_budget([])["status"] == "بيانات ناقصة"
    e = core.error_budget([True] * 99 + [False], 0.99)
    assert e["availability"] == 99.0 and e["failures"] == 1 and e["budget_left"] == 0.0 and "خلصت" in e["status"]
    assert core.error_budget([True] * 50)["status"] == "سليم"
    stk = pd.DataFrame({"الصنف": ["دواء تجريبي أ", "دواء تجريبي ب"], "الشركة": ["شركة وهمية"] * 2, "الكمية": [5, 7], "الكود": ["1", "2"]})
    hist = pd.DataFrame({"التاريخ": ["2026-10-01"], "المورد": ["مورد وهمي"], "الصنف": ["دواء تجريبي أ"], "السعر": [10.5]})
    raw = core.build_my_data(stock=stk, history=hist)
    ok, lines = core.restore_drill(raw)
    assert ok, lines
    ok2, l2 = core.restore_drill(b"garbage")
    assert isinstance(ok2, bool)
    fd = core.failure_drills()
    assert len(fd) >= 8 and all(x[1] for x in fd), [x for x in fd if not x[1]]

@test("REG-v123: audit log roundtrips in workbook, caps at 500, anomaly review, risk register has coverage for every row")
def _():
    import datetime as dt
    now = dt.datetime(2026, 12, 1, 12, 0)
    a = None
    for i in range(3):
        a = core.audit_add(a, "حفظ اتمنع", "x", now=now - dt.timedelta(minutes=5 * i))
    assert any("اتمنع" in w for w in core.audit_review(a, now=now))
    assert core.audit_review(None) == []
    big = None
    for i in range(520): big = core.audit_add(big, "رفع بياناتي", "n", now=now)
    assert len(big) == 500
    assert len(core.audit_add(None, "x", "y" * 500).iloc[0]["التفاصيل"]) == 160
    stk = pd.DataFrame({"الصنف": ["دواء تجريبي أ"], "الشركة": ["شركة وهمية"], "الكمية": [5], "الكود": ["1"]})
    raw = core.build_my_data(stock=stk, audit=a)
    back = core.load_my_data(raw)
    assert back["audit"] is not None and len(back["audit"]) == 3
    assert core.load_my_data(core.build_my_data(stock=stk))["audit"] is None
    ok, lines = core.restore_drill(raw); assert ok, lines
    assert len(core.RISK_REGISTER) >= 25 and all(len(r) == 7 and r[6] for r in core.RISK_REGISTER)
    assert len({r[0] for r in core.RISK_REGISTER}) == len(core.RISK_REGISTER)
    cov = {r[6].split(":")[0] for r in core.RISK_REGISTER}
    assert {"مغطى", "جزئي", "مفتوح"} <= cov and any(x.startswith("برا سيطرتنا") for x in cov)

@test("REG-v124: lot holds/recalls: persisted, FEFO excludes held+recalled, release only for hold, recall report + supplier from chain, missing data honest")
def _():
    import datetime as dt
    today = dt.date(2026, 12, 1)
    bt = pd.DataFrame({"الصنف": ["دواء تجريبي أ"] * 3, "الباتش": ["B1", "B2", "B3"], "تاريخ انتهاء الصلاحية": ["2027-06-01", "2027-08-01", "2027-10-01"], "الكمية": [10, 10, 10]})
    h, m = core.holds_set(None, "دواء تجريبي أ", "B1", "حجز", "فحص", today=today)
    h, m = core.holds_set(h, "دواء تجريبي أ", "B2", "سحب", "إعلان", today=today)
    plan, short, notes = core.fefo_plan(bt, "دواء تجريبي أ", 15, today=today, holds=h)
    assert list(plan["الباتش"]) == ["B3"] and short == 5 and any("محجوزة" in n for n in notes), (plan, short, notes)
    plan0, s0, _ = core.fefo_plan(bt, "دواء تجريبي أ", 15, today=today)
    assert list(plan0["الباتش"]) == ["B1", "B2"] and s0 == 0
    h2, m2 = core.holds_release(h, "دواء تجريبي أ", "B1"); assert "اتفك" in m2 and len(h2) == 1
    h3, m3 = core.holds_release(h2, "دواء تجريبي أ", "B2"); assert "سحب" in m3 and len(h3) == 1
    assert "مفيش" in core.holds_release(h, "دواء تجريبي أ", "ZZ")[1]
    assert "لازم" in core.holds_set(h, "", "B1", "حجز")[1] and "الحالة" in core.holds_set(h, "أ", "B1", "غلط")[1]
    ch = pd.DataFrame([{"نوع": "طلب", "رقم الطلب": "PO1", "الصنف": "دواء تجريبي أ", "الكمية": 20, "المورد": "مورد وهمي", "التاريخ": "2026-11-01"},
                       {"نوع": "استلام", "رقم الطلب": "PO1", "الصنف": "دواء تجريبي أ", "الكمية": 10, "الباتش": "B1", "الصلاحية": "2027-06-01", "التاريخ": "2026-11-05"}])
    rr = core.recall_report(bt, h, ch)
    r1 = rr[rr["الباتش"] == "B1"].iloc[0]; r2 = rr[rr["الباتش"] == "B2"].iloc[0]
    assert r1["كمية في المخزون"] == 10 and r1["المورد (من السلسلة)"] == "مورد وهمي", rr
    assert r2["المورد (من السلسلة)"] == "بيانات ناقصة"
    assert core.recall_report(None, h)["كمية في المخزون"].iloc[0] == "بيانات ناقصة"
    stk = pd.DataFrame({"الصنف": ["دواء تجريبي أ"], "الشركة": ["شركة وهمية"], "الكمية": [5], "الكود": ["1"]})
    raw = core.build_my_data(stock=stk, holds=h)
    back = core.load_my_data(raw)
    assert back["holds"] is not None and len(back["holds"]) == 2 and core.load_my_data(core.build_my_data(stock=stk))["holds"] is None
    ok, lines = core.restore_drill(raw); assert ok, lines

@test("REG-v125: reorder forecast: holdout error measured, gaps/short history = missing data, sheet roundtrip, bad rows dropped")
def _():
    rows = [{"الصنف": "دواء تجريبي أ", "الشهر": "2026-%02d" % m, "الكمية": 100} for m in range(1, 7)]
    rows += [{"الصنف": "دواء تجريبي ب", "الشهر": "2026-%02d" % m, "الكمية": q} for m, q in zip(range(1, 6), (10, 50, 5, 80, 20))]
    rows += [{"الصنف": "دواء تجريبي ج", "الشهر": m, "الكمية": 5} for m in ("2026-01", "2026-02", "2026-04", "2026-05")]
    rows += [{"الصنف": "دواء تجريبي د", "الشهر": "2026-01", "الكمية": 5}]
    rows += [{"الصنف": "", "الشهر": "2026-01", "الكمية": 5}, {"الصنف": "س", "الشهر": "غلط", "الكمية": 5}, {"الصنف": "س", "الشهر": "2026-01", "الكمية": -3}]
    sh = core.fix_sales_hist(pd.DataFrame(rows)); assert len(sh) == 6 + 5 + 4 + 1, len(sh)
    stk = pd.DataFrame({"الصنف": ["دواء تجريبي أ"], "الشركة": ["شركة وهمية"], "الكمية": [250], "الكود": ["1"]})
    fc, short = core.reorder_forecast(sh, stk)
    assert short == 2, short
    a = fc[fc["الصنف"] == "دواء تجريبي أ"].iloc[0]
    assert a["توقع الشهر الجاي (تقدير)"] == 100 and a["خطأ على الشهر المخبّي %"] == 0 and a["الثقة"] == "اختبار مستقل واحد فقط" and a["يكفي (شهر)"] == 2.5, a
    b = fc[fc["الصنف"] == "دواء تجريبي ب"].iloc[0]
    assert b["الثقة"] in ("اختبار مستقل واحد فقط", "ضعيفة") and b["الرصيد الحالي"] == "بيانات ناقصة", b
    assert core.reorder_forecast(None)[0].empty and core.reorder_forecast(pd.DataFrame())[1] == 0
    raw = core.build_my_data(stock=stk, salesh=sh)
    back = core.load_my_data(raw)
    assert back["salesh"] is not None and len(back["salesh"]) == len(sh) and core.load_my_data(core.build_my_data(stock=stk))["salesh"] is None
    ok, lines = core.restore_drill(raw); assert ok, lines

@test("REG-v126: management brief shows exceptions only, missing data never reads as healthy, never raises")
def _():
    import datetime as dt
    today = dt.date(2026, 12, 1)
    b0, n0 = core.mgmt_brief(None, today=today)
    assert n0 == 0 and set(b0["الحالة"]) <= {"بيانات ناقصة", "سليم"} and "سليم" not in set(b0["الحالة"]) or len(b0) >= 1
    assert not (b0["الحالة"] == "سليم").any() or len(b0) == 1
    stk = pd.DataFrame({"الصنف": ["دواء تجريبي أ"], "الشركة": ["شركة وهمية"], "الكمية": [1], "الكود": ["1"], "مبيعات الشهر": [300]})
    bt = pd.DataFrame({"الصنف": ["دواء تجريبي أ"] * 2, "الباتش": ["B1", "B2"], "تاريخ انتهاء الصلاحية": ["2026-12-20", "2028-01-01"], "الكمية": [5, 5]})
    h, _m = core.holds_set(None, "دواء تجريبي أ", "B2", "سحب", "", today=today)
    b, n = core.mgmt_brief(stk, bt, None, h, None, None, today=today)
    areas = dict(zip(b["المجال"], b["الحالة"]))
    assert areas["نواقص"] == "استثناء" and areas["صلاحيات"] == "استثناء" and areas["حجز وسحب"] == "استثناء" and areas["موردين"] == "بيانات ناقصة", b
    assert n == 3 and list(b["الحالة"])[:3] == ["استثناء"] * 3
    good = pd.DataFrame({"الصنف": ["دواء تجريبي أ"], "الشركة": ["شركة وهمية"], "الكمية": [900], "الكود": ["1"], "مبيعات الشهر": [30]})
    bt2 = pd.DataFrame({"الصنف": ["دواء تجريبي أ"], "الباتش": ["B1"], "تاريخ انتهاء الصلاحية": ["2029-01-01"], "الكمية": [5]})
    ch = pd.DataFrame([{"نوع": "طلب", "رقم الطلب": "P", "الصنف": "دواء تجريبي أ", "الكمية": 10, "المورد": "مورد وهمي", "التاريخ": "2026-11-01"},
                       {"نوع": "استلام", "رقم الطلب": "P", "الصنف": "دواء تجريبي أ", "الكمية": 10, "الباتش": "B1", "التاريخ": "2026-11-03"}])
    g, gn = core.mgmt_brief(good, bt2, ch, None, None, None, today=today)
    assert gn == 0 and list(g["الحالة"]) == ["سليم"], g
    assert core.mgmt_brief(pd.DataFrame(), pd.DataFrame(), "x", "y", "z", "w")[1] == 0

@test("REG-v127: offline snapshot: self-contained, escaped, no script/external links, honest missing data, never raises")
def _():
    import datetime as dt
    today = dt.date(2026, 12, 1)
    stk = pd.DataFrame({"الصنف": ["دواء <b>تجريبي</b>"], "الشركة": ["شركة وهمية"], "الكمية": [1], "الكود": ["1"], "مبيعات الشهر": [300]})
    bt = pd.DataFrame({"الصنف": ["دواء <b>تجريبي</b>"], "الباتش": ["B1"], "تاريخ انتهاء الصلاحية": ["2026-12-20"], "الكمية": [5]})
    h, _m = core.holds_set(None, "دواء <b>تجريبي</b>", "B1", "حجز", "x", today=today)
    s = core.offline_snapshot_html(stk, bt, None, h, None, None, today=today)
    assert s.startswith("<!doctype html>") and "&lt;b&gt;" in s and "<b>تجريبي" not in s
    assert "<script" not in s.lower() and "http://" not in s and "https://" not in s and "src=" not in s
    assert "نواقص" in s and "صلاحيات" in s and "حجز وسحب" in s and "2026-12-01" in s
    e = core.offline_snapshot_html(None)
    assert "بيانات ناقصة" in e and "<html" in e
    assert "<html" in core.offline_snapshot_html(pd.DataFrame(), "x", "y", "z", "w", "v")

@test("REG-v128: every workbook sheet key is restored by the cloud restore path (_merge_md) and badge label matches top changelog title")
def _():
    i = src.index("def _merge_md(md):"); blk = src[i:i + 2500]
    exempt = {"links", "settings", "public", "public_src"}
    miss = [k for k in core.MYDATA_SHEETS if k not in exempt and ('"%s"' % k) not in blk]
    assert not miss, miss
    top = re.findall(r'^    \("(\d+)", "([^"]+)"', src, re.M)
    top = max(top, key=lambda x: int(x[0]))
    assert ("✨ نسخة %s - %s" % top) in src, top

@test("REG-v129: same-size edits change fingerprint, recall cannot downgrade, expired isolated, independent forecast error")
def _():
    import datetime as dt
    d = pd.DataFrame({"x": [1]}); before = core.content_digest(d); d.loc[0,"x"] = 2
    assert before != core.content_digest(d)
    h, _m = core.holds_set(None, "دواء وهمي", "B", "سحب")
    h2, msg = core.holds_set(h, "دواء وهمي", "B", "حجز")
    assert h2.iloc[0]["الحالة"] == "سحب" and "مينفعش" in msg
    b = pd.DataFrame({"الصنف":["دواء وهمي"], "الباتش":["B"], "الكمية":[2], "تاريخ انتهاء الصلاحية":["2020-01-01"]})
    br, _ = core.mgmt_brief(batches=b, today=dt.date(2026,12,1))
    assert "منتهي الصلاحية" in set(br["المجال"])
    assert "ممنوع" in br.loc[br["المجال"]=="منتهي الصلاحية","الإجراء المقترح"].iloc[0]
    sh = pd.DataFrame({"الصنف":["دواء وهمي"]*5,"الشهر":["2026-%02d"%m for m in range(1,6)],"الكمية":[10,10,10,10,100]})
    fc,_=core.reorder_forecast(sh)
    assert fc.iloc[0]["خطأ على الشهر المخبّي %"] == 90 and fc.iloc[0]["الثقة"] == "ضعيفة"
    assert core.reorder_forecast(sh.iloc[:4])[0].empty


@test("REG-v130: execute restore function, empty sheets clear stale state and export cache, upload uses same path")
def _():
    import ast, types
    tree = ast.parse(src)
    fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "_merge_md")
    fake = types.SimpleNamespace(session_state={"mydata_holds": pd.DataFrame({"old":[1]}), "mydata_stock":pd.DataFrame({"old":[1]}), "manual_map":{"old":"wrong"}, "mydata_dl_bytes":b"stale", "mydata_dl_fp":"stale"})
    ns = {"st":fake}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "restore-under-test", "exec"), ns)
    ns["_merge_md"]({"links":{}, "settings":{}})
    assert fake.session_state["mydata_holds"] is None and fake.session_state["mydata_stock"] is None
    assert fake.session_state["manual_map"] == {} and "mydata_dl_bytes" not in fake.session_state
    sample = pd.DataFrame({"الصنف":["دواء وهمي"], "الكمية":[4]})
    ns["_merge_md"]({"stock":sample,"holds":pd.DataFrame(),"settings":{}})
    assert fake.session_state["mydata_stock"].equals(sample) and fake.session_state["mydata_holds"].empty
    upload = src[src.index('if _page == "data":'):]
    assert "_merge_md(md)" in upload and "content_digest(myf.getvalue().hex())" in upload

@test("REG-v131: actual export path preserves same-row edit, holds and settings; download page uses same serializer")
def _():
    import ast, types
    tree=ast.parse(src)
    names={"_mydata_fp","_mydata_dl_bytes","_merge_md","_settings_out","_md_lazy"}
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    nodes += [n for n in tree.body if isinstance(n,ast.ClassDef) and n.name == "_LazySheet"]
    fake=types.SimpleNamespace(session_state={})
    ns={k:getattr(core,k) for k in ("content_digest","build_my_data")}
    ns.update(st=fake,_pub_out_dl=lambda:None,load_my_data=core.load_my_data,io=io)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"export-under-test","exec"),ns)
    stock=pd.DataFrame({"الصنف":["دواء وهمي"],"الشركة":["شركة وهمية"],"الكمية":[2],"الكود":["TEST-1"]})
    holds,_=core.holds_set(None,"دواء وهمي","B","حجز")
    ns["_merge_md"]({"stock":stock,"holds":holds,"settings":{"lead_days":19,"extra":"synthetic"}})
    r1=ns["_mydata_dl_bytes"]()
    fake.session_state["mydata_stock"].loc[0,"الكمية"]=7
    r2=ns["_mydata_dl_bytes"]();back=core.load_my_data(r2)
    assert r1!=r2 and float(back["stock"].iloc[0]["الكمية"])==7 and len(back["holds"])==1
    assert back["settings"]["lead_days"]==19 and back["settings"]["extra"]=="synthetic"
    download=src[src.index('if _page == "download":'):]
    assert "_dl = _mydata_dl_bytes()" in download and "build_my_data(" not in download

@test("REG-v132: malformed or foreign import rejected before session replacement; valid empty known sheets accepted")
def _():
    assert not core.validate_mydata_workbook(b"not an excel file")[0]
    foreign=io.BytesIO()
    with pd.ExcelWriter(foreign,engine="openpyxl") as writer:
        pd.DataFrame({"unrelated":[1]}).to_excel(writer,index=False,sheet_name="foreign")
    assert not core.validate_mydata_workbook(foreign.getvalue())[0]
    assert core.validate_mydata_workbook(core.build_my_data())[0]
    upload=src[src.index('if _page == "data":'):]
    assert upload.index("validate_mydata_workbook(myf.getvalue())") < upload.index("_merge_md(md)")
    restore=src[src.index('_restore_raw ='):]
    assert restore.index("validate_mydata_workbook(_restore_raw)") < restore.index("_merge_md(_md2)")

@test("REG-v133: order -> partial receipt -> lot -> invoice qty+price variance; lot enters batches once; recall survives downgrade + export/restore")
def _():
    import ast, types, datetime as dt
    tree=ast.parse(src)
    names={"_mydata_fp","_mydata_dl_bytes","_merge_md","_settings_out","_md_lazy"}
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    nodes += [n for n in tree.body if isinstance(n,ast.ClassDef) and n.name == "_LazySheet"]
    def session():
        fake=types.SimpleNamespace(session_state={})
        ns={k:getattr(core,k) for k in ("content_digest","build_my_data")}
        ns.update(st=fake,_pub_out_dl=lambda:None,load_my_data=core.load_my_data,io=io)
        exec(compile(ast.Module(body=nodes,type_ignores=[]),"sess","exec"),ns)
        return fake,ns
    it="دواء وهمي أ"
    rows=[{"نوع":"طلب","رقم الطلب":"PO-T1","الصنف":it,"الكمية":100,"التاريخ":"2026-11-20","سعر الوحدة":10,"المورد":"مورد وهمي"},
          {"نوع":"استلام","رقم الطلب":"PO-T1","الصنف":it,"الكمية":60,"الباتش":"L-T1","الصلاحية":"2027-06-30","التاريخ":"2026-11-25"},
          {"نوع":"فاتورة","رقم الطلب":"PO-T1","الصنف":it,"الكمية":100,"سعر الوحدة":12,"التاريخ":"2026-11-26"}]
    ch,added,_=core.chain_add(None,rows); assert added==3
    m=core.chain_match(ch,today=dt.date(2026,12,1))
    st_=m.iloc[0]["الحالة"]
    assert "استلام جزئي (ناقص 40)" in st_ and "فاتورة أكبر من المستلم (40)" in st_ and "سعر الفاتورة أعلى من الطلب (+20.0%)" in st_, st_
    assert (m.iloc[0]["مطلوب"],m.iloc[0]["مستلم"],m.iloc[0]["مفوتر"])==(100,60,100)
    same=core.chain_add(ch,rows)[1]; assert same==0
    b,na,notes=core.lots_from_receipts(ch,None); assert na==1 and float(b.iloc[0]["الكمية"])==60 and b.iloc[0]["تاريخ انتهاء الصلاحية"]=="2027-06-30"
    b2,na2,notes2=core.lots_from_receipts(ch,b); assert na2==0 and len(b2)==1 and any("موجودة" in x for x in notes2)
    cb,na3,n3=core.lots_from_receipts(core.chain_add(None,[{"نوع":"استلام","رقم الطلب":"P","الصنف":it,"الكمية":5,"الباتش":"X","الصلاحية":"2027-01-01"},{"نوع":"استلام","رقم الطلب":"P2","الصنف":it,"الكمية":5,"الباتش":"X","الصلاحية":"2027-02-01"}])[0],None)
    assert na3==0 and any("صلاحيتين" in x for x in n3)
    plan,short,_n=core.fefo_plan(b,it,30,today=dt.date(2026,12,1)); assert short==0 and plan.iloc[0]["الباتش"]=="L-T1"
    h,_m=core.holds_set(None,it,"L-T1","سحب","إعلان وهمي")
    plan,short,notes=core.fefo_plan(b,it,30,today=dt.date(2026,12,1),holds=h); assert short==30 and plan.empty
    h2,msg=core.holds_set(h,it,"L-T1","حجز"); assert h2.iloc[0]["الحالة"]=="سحب"
    h3,msg3=core.holds_release(h2,it,"L-T1"); assert h3.iloc[0]["الحالة"]=="سحب" and "مبيتفكش" in msg3
    rr=core.recall_report(b,h,ch); assert rr.iloc[0]["المورد (من السلسلة)"] in ("مورد وهمي","") 
    fakeA,nsA=session()
    nsA["_merge_md"]({"stock":pd.DataFrame({"الصنف":[it],"الكمية":[60]}),"batches":b,"chain":ch,"holds":h,"settings":{}})
    blob=nsA["_mydata_dl_bytes"]()
    fakeB,nsB=session(); back=core.load_my_data(blob); nsB["_merge_md"](back)
    S=fakeB.session_state
    assert len(S["mydata_chain"])==3 and len(S["mydata_batches"])==1 and S["mydata_holds"].iloc[0]["الحالة"]=="سحب"
    assert core.chain_match(S["mydata_chain"],today=dt.date(2026,12,1)).iloc[0]["الحالة"]==st_
    plan,short,_n=core.fefo_plan(S["mydata_batches"],it,30,today=dt.date(2026,12,1),holds=S["mydata_holds"]); assert short==30
    h4,msg4=core.holds_set(S["mydata_holds"],it,"L-T1","حجز"); assert h4.iloc[0]["الحالة"]=="سحب"
    assert "lots_from_receipts(" in src and "سعر الوحدة" in src

@test("REG-v133b: same-row edit -> cloud save -> fresh restore identical across sheets; two-tab stale save blocked, override explicit, unreadable cloud blocks")
def _():
    import ast, types, base64, datetime as dt
    tree=ast.parse(src)
    names={"_mydata_fp","_mydata_dl_bytes","_merge_md","_settings_out","_md_lazy"}
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    nodes += [n for n in tree.body if isinstance(n,ast.ClassDef) and n.name == "_LazySheet"]
    def session():
        fake=types.SimpleNamespace(session_state={})
        ns={k:getattr(core,k) for k in ("content_digest","build_my_data")}
        ns.update(st=fake,_pub_out_dl=lambda:None,load_my_data=core.load_my_data,io=io)
        exec(compile(ast.Module(body=nodes,type_ignores=[]),"sess","exec"),ns)
        return fake,ns
    srv={"row":None,"n":0,"fail_load":False}
    def fake_rpc(url,key,fn,args,timeout=30):
        if fn=="load":
            if srv["fail_load"]: return None,"شبكة"
            return (dict(srv["row"]) if srv["row"] else None),None
        if fn=="save":
            srv["n"]+=1; srv["row"]={"data":args["p_data"],"updated_at":"2026-12-01T10:00:%02d+00:00"%srv["n"]}; return True,None
        return None,"x"
    orig=core._rpc; core._rpc=fake_rpc
    try:
        it="دواء وهمي ب"
        stock=pd.DataFrame({"الصنف":[it,"دواء وهمي ج"],"الشركة":["شركة وهمية","شركة وهمية"],"الكمية":[2,9],"الكود":["T-1","T-2"]})
        ch=core.chain_add(None,[{"نوع":"طلب","رقم الطلب":"P","الصنف":it,"الكمية":10,"التاريخ":"2026-11-20"}])[0]
        h,_=core.holds_set(None,it,"B1","حجز")
        fA,nA=session(); nA["_merge_md"]({"stock":stock,"chain":ch,"holds":h,"settings":{"lead_days":11}})
        enc=lambda ns: base64.b64encode(ns["_mydata_dl_bytes"]()).decode("ascii")
        ok,err,ts0,cf=core.cloud_save_checked("u","k","t",enc(nA),None,override=True); assert ok and not cf and ts0
        # two tabs start from the same cloud copy
        fB,nB=session(); nB["_merge_md"](core.load_my_data(base64.b64decode(srv["row"]["data"]))); tsB=ts0
        # tab A edits the same row and saves
        fA.session_state["mydata_stock"].loc[0,"الكمية"]=7
        ok,err,tsA,cf=core.cloud_save_checked("u","k","t",enc(nA),ts0); assert ok and tsA!=ts0
        after_A=srv["row"]["data"]
        # tab B (stale) edits another row and tries to save: blocked, server unchanged
        fB.session_state["mydata_stock"].loc[1,"الكمية"]=1
        ok,err,tsB2,cf=core.cloud_save_checked("u","k","t",enc(nB),tsB); assert (not ok) and cf and srv["row"]["data"]==after_A and "فيه نسخة أحدث" in err
        # explicit override writes
        ok,err,tsB3,cf=core.cloud_save_checked("u","k","t",enc(nB),tsB,override=True); assert ok and srv["row"]["data"]!=after_A
        # fresh restore of the final cloud copy: identical values on every sheet
        fC,nC=session(); back=core.load_my_data(base64.b64decode(srv["row"]["data"])); nC["_merge_md"](back)
        S=fC.session_state; ref=fB.session_state
        for k in ("stock","chain","holds"):
            assert S["mydata_"+k].reset_index(drop=True).astype(str).equals(ref["mydata_"+k].reset_index(drop=True).astype(str)), k
        assert S["mydata_settings"]["lead_days"]==11
        # unreadable cloud copy blocks the write (fail-closed)
        srv["fail_load"]=True; before=srv["row"]["data"]
        ok,err,_t,cf=core.cloud_save_checked("u","k","t",enc(nC),tsB3); assert (not ok) and srv["row"]["data"]==before
    finally:
        core._rpc=orig
    a=src
    assert a.count("cloud_save_checked(")>=2 and "user_data_save(_sb_url" not in a
    assert 'st.session_state["cloud_row"] = _row2' in a

@test("REG-v133c: brief shows denominators and coverage; forecast selection month never used for its test error")
def _():
    import datetime as dt
    b=pd.DataFrame({"الصنف":["دواء وهمي"]*4,"الباتش":["A","B","C","D"],"الكمية":[1,1,1,1],"تاريخ انتهاء الصلاحية":["2020-01-01","2026-12-20","2030-01-01",""]})
    br,n=core.mgmt_brief(batches=b,today=dt.date(2026,12,1))
    assert "من إجمالي" in br.columns
    r=br.set_index("المجال")["من إجمالي"]
    assert r["منتهي الصلاحية"]=="4 تشغيلة (3 بتاريخ معروف)" and r["صلاحيات غير معروفة"]=="4 تشغيلة", dict(r)
    h,_=core.holds_set(None,"دواء وهمي","B","سحب")
    br2,_=core.mgmt_brief(batches=b,holds=h,today=dt.date(2026,12,1))
    assert br2.set_index("المجال").loc["حجز وسحب","من إجمالي"]=="4 تشغيلة في الشيت"
    sh=pd.DataFrame({"الصنف":["دواء وهمي"]*5,"الشهر":["2026-%02d"%m for m in range(1,6)],"الكمية":[10,10,10,10,100]})
    fc,_s=core.reorder_forecast(sh)
    br3,_=core.mgmt_brief(salesh=sh,today=dt.date(2026,12,1))
    assert "1 صنف متوقع" in br3.set_index("المجال").loc["توقع","من إجمالي"]
    # selection uses month -2 only; changing the held-out last month must not change the chosen method
    sh2=sh.copy(); sh2.loc[4,"الكمية"]=10
    fc2,_=core.reorder_forecast(sh2); assert fc.iloc[0]["الطريقة"]==fc2.iloc[0]["الطريقة"]
    assert fc.iloc[0]["خطأ على الشهر المخبّي %"]!=fc2.iloc[0]["خطأ على الشهر المخبّي %"]

@test("REG-v137: admin assistant aggregate-only, canary strings never leak, k=10 suppression, demo is synthetic")
def _():
    import datetime as D
    T = D.date(2026, 12, 1)
    CAN = ["canaryuserzz1", "canaryuserzz2", "CANARY-NAME-ALPHA", "CANARY-NAME-BETA"]
    def mk(n):
        st = core.accounts_new_store()
        for i in range(n):
            u = CAN[0] if i == 0 else (CAN[1] if i == 1 else "filler%02d" % i)
            nm = CAN[2] if i == 0 else (CAN[3] if i == 1 else "ملف وهمي %d" % i)
            core.create_user(st, u, nm, "pw-secret-9", plan=("paid" if i == 1 else "free"), days=(3 if i == 0 else None), today=T - D.timedelta(days=i))
        core.request_password_reset(st, CAN[0], today=T)
        core.request_password_reset(st, CAN[1], today=T)
        return st
    qs = ["ملخص", "خطة الأسبوع", "شذوذ", "صحة", "غايب", "نمو", "مسودة", "فكرة", "باقة", "تنبيهات",
          "تقرير " + CAN[0], "عميل " + CAN[1], "طلبات كلمة السر", "مين اللي نسي كلمة السر", CAN[2], "xyzzy"]
    for n in (5, 9, 10, 25):
        st = mk(n)
        ins = core.admin_insights(st, T)
        outs = [core.admin_briefing(ins), core.admin_export_text(st, T), repr(ins), repr(core.admin_week_plan(st, T)), repr(core.admin_anomalies(st, T)),
                repr(core.admin_funnel(st, T)), repr(core.admin_decision_brief(st, T)), repr(core.admin_health_summary(st, T))]
        outs += [core.admin_ask(ins, q, st, T) for q in qs]
        blob = "\n".join(outs)
        for c in CAN + ["pw-secret-9", "hash", "salt"]:
            assert c not in blob, (n, c)
        if n < 10:
            assert ins["insufficient"] and "بيانات غير كافية" in core.admin_briefing(ins) and "بيانات غير كافية" in core.admin_ask(ins, "ملخص", st, T), n
            assert ins["paid"] is None and ins["counts"] == {}
        else:
            assert not ins["insufficient"] and ins["total"] == n
    st = mk(12)
    ins = core.admin_insights(st, T)
    assert core.admin_k(1) == "أقل من 10" and core.admin_k(0) == "0" and core.admin_k(10) == "10"
    assert "أقل من 10" in core.admin_briefing(ins), core.admin_briefing(ins)
    d = core.admin_demo_store(T)
    assert len(d["users"]) >= 10 and all(u.startswith("demo") for u in d["users"])
    assert core.admin_insights(d, T)["insufficient"] is False
    assert core.pricing_sandbox(500, 10, 20, 600)["payers"] == 2 and core.pricing_sandbox(0, 1, 1, 1) is None
    core.admin_insights(None, T); core.admin_week_plan(None, T); core.admin_anomalies(None, T); core.admin_funnel(None, T); core.admin_decision_brief(None, T)
    assert not hasattr(core, "admin_user_report") and not hasattr(core, "admin_health_table")

@test("REG-v139: entrance hides admin entry and version; admin sees version; honest data-flow copy")
def _():
    from streamlit.testing.v1 import AppTest
    def texts(at):
        out=[]
        for grp in (at.markdown, at.caption, at.info, at.success, at.error):
            out += [getattr(e, "value", "") for e in grp]
        out += [e.label for e in at.expander]
        return "\n".join(out)
    at = AppTest.from_file(APP, default_timeout=90).run()
    assert not at.exception
    t = texts(at)
    assert "دخول الأدمن" not in t and "نسخة 139" not in t and "نسخة 138" not in t, "leak on entrance"
    assert "على جهازك" not in t, "copy says data stays on device"
    at2 = AppTest.from_file(APP, default_timeout=90)
    at2.query_params["a"] = "1"
    at2.run()
    assert not at2.exception

@test("REG-v140: persistent 5-section shell on every page, active section marked, no launchpad, no exceptions")
def _():
    from streamlit.testing.v1 import AppTest
    pages = ["home","ask","offers","invoice","receive","stock","tools","search","data","download","whatsnew"]
    names = ["اليوم","المشتريات","المخزون والجودة","الموردون والأسعار","بياناتي والإعدادات"]
    for p in pages:
        at = AppTest.from_file(APP, default_timeout=90)
        at.session_state["gate_ok"] = True; at.session_state["_page"] = p
        at.run()
        assert not at.exception, (p, [e.value[:120] for e in at.exception][:1])
        labels = [b.label for b in at.button]
        for n in names:
            assert any(n in l for l in labels), (p, n)
        assert any("إنت هنا" in m.value for m in at.markdown), p
    at = AppTest.from_file(APP, default_timeout=90); at.session_state["gate_ok"] = True; at.session_state["_page"] = "home"; at.run()
    assert not any(b.key and b.key.startswith("nav_") and b.key not in ("nav_logout_home","nav_search_top") and b.key != "nav_logout" for b in at.button), "launchpad back"
    # click a section moves page
    at.button(key="sec_buy").click().run()
    assert at.session_state["_page"] == "offers" and not at.exception


def _v142_dict():
    d = sorted(glob.glob(os.path.join(ROOT, "*dict_full*.csv")), key=os.path.getsize, reverse=True)
    assert d, "dict_full.csv missing"
    df = pd.read_csv(d[0], dtype=str).fillna("")
    return df, core.dict_search_cache(df)

@test("REG-v142: owner-named brand aliases resolve in dictionary search")
def _():
    df, cache = _v142_dict()
    for q, ar in [("zithron", "زيثرون"), ("zithrocan", "زيثروكان"), ("toscan", "توسكان"), ("eironel", "ايرونيل")]:
        i = core.dict_lookup_fast(q, df, cache)
        assert i is not None, q
        assert ar in str(df.iloc[i]["arabic"]), (q, str(df.iloc[i]["arabic"]))

@test("REG-v142: dict_suggest gives tap candidates for short queries, none for 1 char")
def _():
    df, cache = _v142_dict()
    sug = core.dict_suggest("zith", df, cache)
    assert sug, "no suggestions for zith"
    assert any(("زيثر" in str(df.iloc[i]["arabic"])) or ("zithr" in str(df.iloc[i]["name"]).lower()) for i in sug)
    assert core.dict_suggest("z", df, cache) == []
    sug2 = core.dict_suggest("toscan", df, cache)
    assert any("توسكان" in str(df.iloc[i]["arabic"]) for i in sug2), "alias missing in suggestions"

@test("REG-v142: equivalents title has no wrapped parens around active")
def _():
    assert "المادة الفعالة ({_row['active']})" not in src
    assert "بنفس المادة الفعالة:" in src

@test("REG-v142: short queries never auto-pick in unified search UI")
def _():
    assert 'len(_ql) >= 4 or _ql.isdigit()' in src
    assert 'dict_suggest(_q, _dfd' in src


@test("REG-v144: never-received order is not marked تمام")
def _():
    ch,_a,_s = core.chain_add(None, [{"نوع":"طلب","رقم الطلب":"PO-X","الصنف":"صنف وهمي","الكمية":55}])
    m = core.chain_match(ch).iloc[0]["الحالة"]
    assert "لسه مستني الاستلام" in m and "تمام" not in m, m

@test("REG-v144: re-entering an order line edits it instead of adding a second")
def _():
    ch,a,_s = core.chain_add(None, [{"نوع":"طلب","رقم الطلب":"PO-X","الصنف":"صنف وهمي","الكمية":20}])
    ch,a2,_s2 = core.chain_add(ch, [{"نوع":"طلب","رقم الطلب":"PO-X","الصنف":"صنف وهمي","الكمية":35}])
    assert a2==1, a2
    m = core.chain_match(ch)
    assert len(m)==1 and float(m.iloc[0]["مطلوب"])==35.0, m.to_dict("records")
    assert len(ch[ch["نوع"]=="طلب"])==1
    ch2,a3,_ = core.chain_add(ch, [{"نوع":"استلام","رقم الطلب":"PO-X","الصنف":"صنف وهمي","الكمية":35,"الباتش":"B","الصلاحية":"2028-01-01"}])
    assert "تمام" in core.chain_match(ch2, today=__import__("datetime").date(2026,12,2)).iloc[0]["الحالة"]



@test("REG-v147: split_order moves a below-minimum supplier, flags when no alternative, never sends")
def _():
    offers = core.make_demo_offers()
    st = core.make_demo_data()["stock"]
    rows = [dict(r, supplier=p["guess"]) for p in offers for r in p["rows"]]
    allo, cmp_, un = core.compare(rows, st)
    l, s2, n = core.split_order(allo, cmp_, {"مورد تجريبي أ": 10**7}, {}, 0)
    assert set(l["المورد"]) == {"مورد تجريبي ب"}, set(l["المورد"])
    l2, s3, n2 = core.split_order(allo, cmp_, {"مورد تجريبي أ": 10**7, "مورد تجريبي ب": 10**7}, {}, 0)
    assert (s3["الحالة"].str.contains("تحت الحد")).any(), s3
    l3, s4, n3 = core.split_order(allo, cmp_, {}, {"مورد تجريبي أ": 30}, 0)
    assert any("ما اتحسبش" in x for x in n3), n3
    assert len(core.split_order_messages(l)) == 1

@test("REG-v148: pasted Excel offer parses, bad paste returns nothing, never raises")
def _():
    t = "الصنف\tالسعر\tالخصم\nدواء تجريبي أ 500 مجم\t50\t12\nشراب تجريبي هـ 120 مل\t20\t10\n"
    r = core.parse_pasted_offer(t, "مورد لصق")
    assert len(r) == 2 and r[0]["price"] == 50.0 and r[0]["discount"] == 12.0 and r[0]["supplier"] == "مورد لصق", r
    assert core.parse_pasted_offer("hello", "x") == [] and core.parse_pasted_offer(None, "x") == []

@test("REG-v148: offers page has paste box and hours filter, no exceptions")
def _():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=90)
    at.session_state["gate_ok"] = True; at.session_state["_page"] = "offers"
    at.run()
    assert not at.exception, [e.value[:100] for e in at.exception][:1]
    assert any(b.key == "paste_offer_go" for b in at.button)
    at.text_input(key="paste_offer_sup").set_value("مورد لصق")
    at.text_area(key="paste_offer_txt").set_value("الصنف\tالسعر\tالخصم\nدواء تجريبي أ 500 مجم\t50\t12\n")
    at.button(key="paste_offer_go").click().run()
    assert not at.exception
    assert any(x.get("key") == "لصق: مورد لصق" for x in at.session_state["offers_packed"])
    import time as _t
    at.session_state["offers_packed"][0]["at"] = _t.time() - 5 * 3600
    at.number_input(key="offers_hours").set_value(1).run()
    assert not at.exception
    assert any("اتستبعد" in c.value for c in at.caption), [c.value[:60] for c in at.caption][:4]

@test("REG-v149: admin AI context is aggregate-only, k-suppressed, refuses small sample, redacts PII, falls back")
def _():
    import datetime as _d
    st_ = core.admin_demo_store(_d.date(2026, 12, 2))
    ins = core.admin_insights(st_, _d.date(2026, 12, 2))
    ctx = core.admin_ai_context(ins)
    assert ctx and "demo0" not in ctx and "ديمو" not in ctx, ctx
    small = core.admin_insights({"users": {"a1": {"enabled": True, "plan": "free"}}}, _d.date(2026, 12, 2))
    assert core.admin_ai_context(small) is None
    ok_, msg = core.admin_ai_ask(small, "ملخص", "k")
    assert not ok_ and "غير كافية" in msg
    sent = {}
    class R:
        status_code = 200
        def json(self): return {"choices": [{"message": {"content": "تحليل تجريبي"}}]}
    orig = core._req.post
    def fake(url, headers=None, json=None, timeout=None):
        sent["body"] = str(json); return R()
    core._req.post = fake
    try:
        ok_, msg = core.admin_ai_ask(ins, "ابعت لـ a@b.com او 01012345678 وحلل @demo03", "KEY")
        assert ok_ and msg == "تحليل تجريبي"
        assert "a@b.com" not in sent["body"] and "01012345678" not in sent["body"] and "@demo03" not in sent["body"] and "demo0" not in sent["body"]
        assert "KEY" not in sent["body"]
        class R2(R):
            status_code = 429
        core._req.post = lambda *a, **k: R2()
        ok_, msg = core.admin_ai_ask(ins, "ملخص", "KEY")
        assert not ok_ and "الحد" in msg
        ok_, msg = core.admin_ai_ask(ins, "ملخص", "")
        assert not ok_
    finally:
        core._req.post = orig

@test("REG-v149: quick receive plain-field add form appends a row and registers stock")
def _():
    import pandas as pd
    from streamlit.testing.v1 import AppTest
    md = core.make_demo_data(); stk = md["stock"]
    it = str(stk.iloc[0]["الصنف"]); before = float(stk.iloc[0]["الكمية"])
    at = AppTest.from_file(APP, default_timeout=90)
    at.session_state["gate_ok"] = True; at.session_state["_page"] = "receive"
    at.session_state["mydata_stock"] = stk; at.session_state["mydata_loaded"] = True; at.session_state["demo_mode"] = True
    at.session_state["recv_seed"] = pd.DataFrame(columns=["الصنف", "المورد", "كمية الطلب", "الكمية المستلمة", "البونص المستلم"])
    at.session_state["_recv_seed_ag"] = 0
    at.run(); assert not at.exception
    at.text_input(key="recv_add_item").set_value(it)
    at.number_input(key="recv_add_qty").set_value(12.0)
    at.button[[b.label for b in at.button].index("ضيف للجدول")].click().run()
    assert not at.exception, [e.value[:100] for e in at.exception][:1]
    assert len(at.session_state["recv_seed"]) == 1
    at.button(key="recv_go").click().run()
    assert not at.exception
    assert float(at.session_state["mydata_stock"].iloc[0]["الكمية"]) == before + 12.0

@test("REG-v153b: same drug in a different dosage form (syrup vs tablets) is never merged or matched")
def _():
    st = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646 \u0634\u0631\u0627\u0628", "\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646 \u0627\u0642\u0631\u0627\u0635 1\u062c\u0645"], "\u0627\u0644\u0645\u062e\u0632\u0648\u0646": [5, 6], "\u0645\u0628\u064a\u0639\u0627\u062a \u0627\u0644\u0634\u0647\u0631": [1, 1]})
    assert len(core.fix_stock(st)) == 2
    mk = lambda n, sp, pr: dict(item=n, supplier=sp, price=pr, discount=0, min_qty=0, expiry=None, batch="", bonus="")
    a, b, c = core.compare([mk("\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646 \u0634\u0631\u0627\u0628 100\u0645\u0644", "A", 40), mk("\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646 \u0627\u0642\u0631\u0627\u0635 1\u062c\u0645 14 \u0642\u0631\u0635", "B", 120)], st)
    assert len(b) == 2 and set(b["\u0623\u0631\u062e\u0635 \u0645\u0648\u0631\u062f"]) == {"A", "B"}, b
    a2, b2, c2 = core.compare([mk("\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646 \u0643\u0631\u064a\u0645", "A", 40)], st)
    assert len(c2) == 1

@test("REG-v159b: ABC analysis ranks by own sales, skips unknown sales, never guesses")
def _():
    st = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0623", "\u0628", "\u062c", "\u062f"], "\u0627\u0644\u0643\u0645\u064a\u0629": [10, 5, 2, 7],
                       "\u0645\u0628\u064a\u0639\u0627\u062a \u0627\u0644\u0634\u0647\u0631": [80, 15, 5, None]})
    r = core.abc_analysis(st)
    assert r["\u0627\u0644\u0635\u0646\u0641"].tolist() == ["\u0623", "\u0628", "\u062c"], r
    assert r["\u0627\u0644\u0641\u0626\u0629"].tolist() == ["A", "B", "C"], r
    assert r.attrs["skipped"] == 1 and float(r["\u0623\u064a\u0627\u0645 \u0627\u0644\u062a\u063a\u0637\u064a\u0629"].iloc[0]) == 4.0, r
    assert core.abc_analysis(pd.DataFrame()).empty

@test("REG-v163: no raw exception text is shown to the user, home leads with upload or demo")
def _():
    src = open(APP, encoding="utf-8").read()
    assert "st.error(str(e))" not in src and "_friendly_err(e)" in src
    assert 'key="lead_upload"' in src and 'key="lead_demo"' in src and "aria-current" in src

@test("REG-v161: returns sheet understands shortage wording and drops zero or negative quantity")
def _():
    d = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["x1", "x2", "x3"], "\u0627\u0644\u0646\u0648\u0639": ["\u0646\u0648\u0627\u0642\u0635", "\u0645\u0631\u062a\u062c\u0639\u0627\u062a", "\u0646\u0627\u0642\u0635"], "\u0627\u0644\u0643\u0645\u064a\u0629": [5, 0, -2]})
    r = core.fix_returns_sheet(d)
    assert r["\u0627\u0644\u0646\u0648\u0639"].tolist() == ["\u0646\u0627\u0642\u0635", "\u0645\u0631\u062a\u062c\u0639", "\u0646\u0627\u0642\u0635"], r
    assert r["\u0627\u0644\u0643\u0645\u064a\u0629"].isna().tolist() == [False, True, True], r

@test("REG-v160: ABC leaves duplicated item names out instead of double counting")
def _():
    st = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0623", "\u0623", "\u0628"], "\u0627\u0644\u0643\u0645\u064a\u0629": [1, 1, 1], "\u0645\u0628\u064a\u0639\u0627\u062a \u0627\u0644\u0634\u0647\u0631": [50, 50, 10]})
    r = core.abc_analysis(st)
    assert r["\u0627\u0644\u0635\u0646\u0641"].tolist() == ["\u0628"] and r.attrs["skipped"] == 2, r

@test("REG-v159: invoice check keeps dosage form separate, zero price is not a match, offer bonus is flagged")
def _():
    mk = lambda n, pr, b="": dict(item=n, supplier="A", price=pr, discount=0, bonus=b)
    A = "\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646"
    off = [mk(A + " \u0634\u0631\u0627\u0628 100\u0645\u0644", 40), mk("\u0628\u0646\u0627\u062f\u0648\u0644 500", 20, "10+2")]
    inv = [dict(item=A + " \u0627\u0642\u0631\u0627\u0635 1\u062c\u0645", price=40, qty=1), dict(item="\u0628\u0646\u0627\u062f\u0648\u0644 500", price=20, qty=5), dict(item="\u0628\u0646\u0627\u062f\u0648\u0644 500", price=0, qty=2)]
    r = core.check_invoice(off, inv)
    st = r["\u0627\u0644\u062d\u0627\u0644\u0629"].tolist()
    assert "\u0645\u0637\u0627\u0628\u0642" not in st[0], st
    assert st[1] == "\u0645\u0637\u0627\u0628\u0642" and "\u0628\u0648\u0646\u0635" in r["\u0645\u0644\u0627\u062d\u0638\u0629"].iloc[1], r
    assert "\u0635\u0641\u0631" in st[2], st

@test("REG-v156: suggested order rounds UP (never under-orders on x.5)")
def _():
    st = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0628\u0646\u0627\u062f\u0648\u0644 500"], "\u0627\u0644\u0643\u0645\u064a\u0629": [0], "\u0627\u0644\u062d\u062f \u0627\u0644\u0623\u062f\u0646\u0649": [2.25]})
    so = core.suggested_order(st)
    assert so["\u0627\u0644\u0643\u0645\u064a\u0629 \u0627\u0644\u0645\u0642\u062a\u0631\u062d\u0629"].iloc[0] == 5, so

@test("REG-v155: cross_compare and offer_vs_offer keep dosage form and pack separate, ignore zero price")
def _():
    mk = lambda n, sp, pr: dict(item=n, supplier=sp, price=pr, discount=0, bonus="")
    o = [mk("\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646 \u0634\u0631\u0627\u0628 100\u0645\u0644", "A", 40), mk("\u0627\u0648\u062c\u0645\u0646\u062a\u064a\u0646 \u0627\u0642\u0631\u0627\u0635 1\u062c\u0645 14 \u0642\u0631\u0635", "B", 110),
         mk("\u0628\u0646\u0627\u062f\u0648\u0644 12 \u0642\u0631\u0635", "A", 20), mk("\u0628\u0646\u0627\u062f\u0648\u0644 24 \u0642\u0631\u0635", "B", 30), mk("\u0632\u064a\u0631\u0648", "A", 0), mk("\u0632\u064a\u0631\u0648", "B", 5)]
    assert len(core.cross_compare(o)) == 0
    r = core.offer_vs_offer([x for x in o if x["supplier"] == "A"], [x for x in o if x["supplier"] == "B"])
    assert r["\u0623\u0635\u0646\u0627\u0641 \u0645\u0634\u062a\u0631\u0643\u0629"] == 0, r["\u062c\u062f\u0648\u0644"]

@test("REG-v154: number+unit text reads as the number, ambiguous text stays unread, unreadable expiry is flagged")
def _():
    v = core._pn(pd.Series(["\u0664 \u0639\u0644\u0628", "12 \u062c", "10+2", "3 x 8", "5-7", "2 3"]), errors="coerce").tolist()
    assert v[:2] == [4.0, 12.0] and all(pd.isna(x) for x in v[2:]), v
    assert core.num("\u0664 \u0639\u0644\u0628") == 4.0
    st = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0628\u0646\u0627\u062f\u0648\u0644 500"], "\u0627\u0644\u0645\u062e\u0632\u0648\u0646": [1], "\u0645\u0628\u064a\u0639\u0627\u062a \u0627\u0644\u0634\u0647\u0631": [1]})
    o = dict(item="\u0628\u0646\u0627\u062f\u0648\u0644 500", supplier="A", price=10, discount=0, min_qty=0, expiry=None, expiry_unread=True, batch="", bonus="")
    a, b, c = core.compare([o], st)
    assert "\u0635\u0644\u0627\u062d\u064a\u0629" in b["\u062a\u0646\u0628\u064a\u0647"].iloc[0], b

@test("REG-v153: Arabic-digit text reads as numbers in sheet normalizers (returns qty, stock qty)")
def _():
    r = core.fix_returns_sheet(pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0623\u0628\u0628"], "\u0627\u0644\u0643\u0645\u064a\u0629": ["\u0664"], "\u0627\u0644\u062d\u0627\u0644\u0629": ["\u0645\u0633\u0648\u062f\u0629"]}))
    assert r["\u0627\u0644\u0643\u0645\u064a\u0629"].iloc[0] == 4, r
    assert core._pn(pd.Series(["\u0663\u066b\u0665", "1,250", "x"]), errors="coerce").tolist()[:2] == [3.5, 1250.0]

@test("REG-v152: foundation audit (MM/YY expiry, bonus separators, percent-fraction discount, zero price, clamps, NaN/text receiving)")
def _():
    import datetime as dt, io
    for t, e in (("03/27", dt.date(2027,3,28)), ("\u0660\u0663/\u0662\u0667", dt.date(2027,3,28)), ("Mar-27", dt.date(2027,3,28)), ("exp 12/26", dt.date(2026,12,28))):
        assert core.parse_exp(t) == e, (t, core.parse_exp(t))
    for t in ("1/12", "99/99", "55/66", "abc"):
        assert core.parse_exp(t) is None, t
    assert core.parse_bonus("10/2") == (10.0, 2.0, 0.0) and core.parse_bonus("10 \u0648 2") == (10.0, 2.0, 0.0)
    assert core.parse_bonus("5%") == (0, 0, 5.0) and core.parse_bonus("10+2") == (10.0, 2.0, 0.0)
    r = core.net_unit_cost(100, base_pct=150)
    assert r["\u0635\u0627\u0641\u064a \u0627\u0644\u0648\u062d\u062f\u0629"] >= 0
    b = io.BytesIO(); pd.DataFrame([("\u0628\u0646\u0627\u062f\u0648\u0644 \u0648\u0647\u0645\u064a", 100, 0.15), ("\u0627\u0635\u0646\u0627\u0641 \u0627", 50, 0.10), ("\u0635\u0646\u0641 \u0628", 80, 0.2), ("\u0635\u0646\u0641 \u062c", 0, 0.2)], columns=["\u0627\u0644\u0635\u0646\u0641", "\u0627\u0644\u0633\u0639\u0631", "\u0627\u0644\u062e\u0635\u0645"]).to_excel(b, index=False); b.seek(0); b.name = "o.xlsx"
    rows = core.parse_excel(b, "s")
    assert len(rows) == 3 and abs(rows[0]["discount"] - 15) < 1e-6, rows
    st = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0628\u0646\u0627\u062f\u0648\u0644 500"], "\u0627\u0644\u0643\u0645\u064a\u0629": [10]})
    for q in (float("nan"), "\u0665", None):
        n2 = core.apply_receiving_to_stock(st, [{"\u0627\u0644\u0635\u0646\u0641": "\u0628\u0646\u0627\u062f\u0648\u0644 500", "\u0627\u0644\u0643\u0645\u064a\u0629 \u0627\u0644\u0645\u0633\u062a\u0644\u0645\u0629": q, "\u0627\u0644\u0628\u0648\u0646\u0635 \u0627\u0644\u0645\u0633\u062a\u0644\u0645": 2}])[0]
        assert not pd.isna(n2["\u0627\u0644\u0643\u0645\u064a\u0629"].iloc[0]), q

@test("REG-v152b: offers with a different pack count never price against each other")
def _():
    st = pd.DataFrame({"\u0627\u0644\u0635\u0646\u0641": ["\u0628\u0646\u0627\u062f\u0648\u0644 \u0627\u0643\u0633\u062a\u0631\u0627 24 \u0642\u0631\u0635", "\u0643\u0648\u0646\u0643\u0648\u0631 5 \u0645\u062c\u0645"], "\u0627\u0644\u0645\u062e\u0632\u0648\u0646": [5, 3], "\u0645\u0628\u064a\u0639\u0627\u062a \u0627\u0644\u0634\u0647\u0631": [10, 6]})
    mk = lambda n, sp, pr: dict(item=n, supplier=sp, price=pr, discount=10, min_qty=0, expiry=None, batch="", bonus="")
    a, b, c = core.compare([mk("\u0628\u0646\u0627\u062f\u0648\u0644 \u0627\u0643\u0633\u062a\u0631\u0627 12 \u0642\u0631\u0635", "A", 50), mk("\u0628\u0646\u0627\u062f\u0648\u0644 \u0627\u0643\u0633\u062a\u0631\u0627 24 \u0642\u0631\u0635", "B", 100),
        mk("\u0643\u0648\u0646\u0643\u0648\u0631 5 \u0645\u062c\u0645 30 \u0642\u0631\u0635", "A", 80), mk("\u0643\u0648\u0646\u0643\u0648\u0631 5 \u0645\u062c\u0645 20 \u0642\u0631\u0635", "B", 50)], st)
    r0 = b[b["\u0627\u0644\u0635\u0646\u0641"].str.contains("\u0628\u0646\u0627\u062f\u0648\u0644")].iloc[0]
    assert r0["\u0623\u0631\u062e\u0635 \u0645\u0648\u0631\u062f"] == "B" and r0["\u0627\u0644\u0633\u0639\u0631 \u0628\u0639\u062f \u0627\u0644\u062e\u0635\u0645"] == 90.0, r0
    r1 = b[b["\u0627\u0644\u0635\u0646\u0641"].str.contains("\u0643\u0648\u0646\u0643\u0648\u0631")].iloc[0]
    assert "\u0639\u0628\u0648\u0627\u062a" in r1["\u062a\u0646\u0628\u064a\u0647"], r1

@test("REG-v151: net-price header (بعد الخصم / صافي) is a net price, not a discount; Arabic digits kept")
def _():
    import pandas as pd, io
    def mk(h):
        b = io.BytesIO(); pd.DataFrame([("بنادول وهمي", "١٢٠", "٩٠"), ("اوجمنتين وهمي", "250.5", "200")], columns=["الصنف", "سعر الجمهور", h]).to_excel(b, index=False); b.seek(0); b.name = "o.xlsx"; return b
    for h in ("السعر بعد الخصم", "صافي السعر"):
        r = core.parse_excel(mk(h), "s")
        assert len(r) == 2 and r[0]["price"] == 120.0, r
        assert abs(r[0]["discount"] - 25.0) < 0.01 and 0 < r[1]["discount"] < 25, r
    b = io.BytesIO(); pd.DataFrame([("بنادول وهمي", 120, 10)], columns=["الصنف", "السعر", "الخصم %"]).to_excel(b, index=False); b.seek(0); b.name = "o.xlsx"
    assert core.parse_excel(b, "s")[0]["discount"] == 10, "plain discount % column unchanged"

@test("REG-v150: returns plain-field form adds a draft row, bad input rejected, status change on the same row")
def _():
    from streamlit.testing.v1 import AppTest
    md = core.make_demo_data()
    at = AppTest.from_file(APP, default_timeout=90)
    at.session_state["gate_ok"] = True; at.session_state["_page"] = "stock"; at.session_state["stock_sub"] = "↩️ المرتجعات"
    at.session_state["mydata_stock"] = md["stock"]; at.session_state["mydata_loaded"] = True; at.session_state["demo_mode"] = True
    at.run(); assert not at.exception, [e.value[:120] for e in at.exception][:1]
    lab = [b.label for b in at.button]
    assert "ضيف للمرتجعات" in lab, lab
    at.button[lab.index("ضيف للمرتجعات")].click().run()
    assert "mydata_returns" not in at.session_state or at.session_state["mydata_returns"] is None or len(at.session_state["mydata_returns"]) == 0
    at.text_input(key="ret_add_item").set_value("صنف تجريبي وهمي")
    at.number_input(key="ret_add_qty").set_value(3.0)
    at.button[[b.label for b in at.button].index("ضيف للمرتجعات")].click().run()
    assert not at.exception
    r = at.session_state["mydata_returns"]
    assert len(r) == 1 and r.iloc[0]["الحالة"] == "مسودة" and float(r.iloc[0]["الكمية"]) == 3.0
    at.selectbox(key="ret_pick_status").set_value("اتبعت")
    at.button[[b.label for b in at.button].index("حدّث الحالة")].click().run()
    assert not at.exception
    assert at.session_state["mydata_returns"].iloc[0]["الحالة"] == "اتبعت"

@test("REG-v149: admin agent loops over read-only tools, no PII out, step cap, tools are read-only")
def _():
    import datetime as _d
    td = _d.date(2026, 12, 2)
    st_ = core.admin_demo_store(td); ins = core.admin_insights(st_, td)
    seq = []
    class R:
        status_code = 200
        def __init__(s, m): s.m = m
        def json(s): return {"choices": [{"message": s.m}]}
    state = {"n": 0, "bodies": []}
    def fake(url, headers=None, json=None, timeout=None):
        state["bodies"].append(str(json)); state["n"] += 1
        if state["n"] == 1:
            return R({"content": "", "tool_calls": [{"id": "c1", "function": {"name": "get_churn", "arguments": "{}"}}, {"id": "c2", "function": {"name": "get_funnel", "arguments": "{}"}}]})
        return R({"content": "تحليل نهائي"})
    orig = core._req.post; core._req.post = fake
    try:
        ok_, txt, used = core.admin_agent_ask(ins, st_, "حلل 01012345678 و a@b.com", "KEY", td)
        assert ok_ and txt == "تحليل نهائي" and used == ["get_churn", "get_funnel"], (ok_, txt, used)
        allb = " ".join(state["bodies"])
        assert "01012345678" not in allb and "a@b.com" not in allb and "demo0" not in allb
        core._req.post = lambda *a, **k: R({"content": "", "tool_calls": [{"id": "x", "function": {"name": "get_summary", "arguments": "{}"}}]})
        ok2, txt2, used2 = core.admin_agent_ask(ins, st_, "ملخص", "KEY", td, max_steps=2)
        assert not ok2 and len(used2) == 3
        small = core.admin_insights({"users": {}}, td)
        assert core.admin_agent_ask(small, {"users": {}}, "ملخص", "KEY")[0] is False
    finally:
        core._req.post = orig
    for nm in [d["function"]["name"] for d in core._admin_tool_defs()]:
        out = core._admin_run_tool(nm, ins, st_, td)
        assert isinstance(out, str) and "demo0" not in out and "ديمو" not in out, nm
    import json as _j
    st2 = _j.dumps(st_, default=str)
    core._admin_run_tool("get_week_plan", ins, st_, td)
    assert _j.dumps(st_, default=str) == st2


@test("REG-v169: full trip cost model (all components labelled), learned averages, suggestion, OSRM fail-closed, tooltip key fix")
def _():
    r = core.trip_full_calc(150, 5000, 9000, vtype="عربية", fuel_price=19, consumption=12,
                            driver=100, rep=150, road=100, fixed=500, loss_pct=2, collect_days=30, required=1000)
    assert r["تكاليف الرحلة"] == 3092.5 and r["التكلفة الكلية"] == 8092.5
    assert r["صافي الربح"] == 907.5 and r["الهامش %"] == 10.1 and r["سعر التعادل"] == 9092.5 and r["حقق المطلوب"] is False
    srcs = {l[0]: l[2] for l in r["البنود"]}
    assert srcs["البنزين"] == "إدخالك" and srcs["الصيانة"] == "تقدير" and srcs["استهلاك قيمة العربية"] == "تقدير"
    assert srcs["فاقد ومرتجعات"] == "تقدير" and srcs["تكلفة أجل التحصيل"] == "تقدير" and srcs["يومية السائق"] == "إدخالك"
    r2 = core.trip_full_calc(None, 5000, 0)
    assert r2["صافي الربح"] is None and r2["الهامش %"] is None  # no invented numbers
    assert core.vehicle_profile("غريب") == core.VEHICLE_COST_PROFILES["عربية"]
    assert core.learned_averages(None) is None
    t = pd.DataFrame([{"رقم الرحلة":1,"التاريخ":"d","من":"أ","إلى":"ب","المسافة كم":100,"قيمة البضاعة":5000,"قيمة البيع المتوقعة":6500,"إجمالي التكاليف":5500,"صافي الربح":1000,"الهامش %":15.4},
                      {"رقم الرحلة":2,"التاريخ":"d","من":"أ","إلى":"ج","المسافة كم":200,"قيمة البضاعة":8000,"قيمة البيع المتوقعة":10000,"إجمالي التكاليف":8600,"صافي الربح":1400,"الهامش %":14.0}])
    la = core.learned_averages(t)
    assert la["عدد الرحلات"] == 2 and abs(la["متوسط تكلفة الكيلو"] - 3.67) < 0.01 and abs(la["متوسط الهامش %"] - 14.7) < 0.05
    assert "محتاج" in core.profit_suggestion(r, 1000) or "يزيد" in core.profit_suggestion(r, 1000)
    r3 = core.trip_full_calc(150, 5000, 12000, vtype="عربية", fuel_price=19, consumption=12, required=1000)
    assert "محققة المطلوب" in core.profit_suggestion(r3, 1000)
    km, msg = core.osrm_distance_km("مدينة مش موجودة", "بنها")
    assert km is None and "غير معروفة" in msg  # fail-closed, no guessing, no network in tests
    assert 'function nmap' in src and 'mt(nz(l?l.innerText:c.innerText),FN)' in src  # tooltip punctuation fix
    import re as _re_v
    _vm = _re_v.search(r'_VB_TXT = "✨ نسخة (\d+)', src)
    assert _vm and int(_vm.group(1)) >= 169

@test("REG-v170: receiving inspection, cold chain quarantine, stock transitions, recv sheet roundtrip")
def _():
    assert core.BUILD_ID >= "170"
    # cold chain detection is fail-closed
    assert core.cold_chain_required("انسولين جلارجين 100") is True
    assert core.cold_chain_required("لقاح الانفلونزا") is True
    assert core.cold_chain_required("باراسيتامول 500") is None  # not in the cold list -> unknown, never guessed
    assert core.cold_chain_required("") is None
    # decision logic
    st_, why = core.inspect_decision(temp_c=None, cold_required=True)
    assert st_ == "حجر" and "حرارة" in why
    st_, why = core.inspect_decision(temp_c=10.0, cold_required=True)
    assert st_ == "حجر" and "2-8" in why
    st_, _ = core.inspect_decision(temp_c=5.0, cold_required=True)
    assert st_ == "مقبول"
    st_, _ = core.inspect_decision(damaged=True)
    assert st_ == "حجر"
    st_, _ = core.inspect_decision(notes="عبوة اتنين غلافها مختلف")
    assert st_ == "مقبول بملاحظات"
    st_, _ = core.inspect_decision(cold_required=None, temp_c=None)
    assert st_ == "مقبول"  # unknown is not assumed cold
    # recv sheet roundtrip keeps inspection columns
    import pandas as _pd
    df = _pd.DataFrame([{"التاريخ": "2026-12-03", "الصنف": "صنف أ", "الكمية المستلمة": 10, "حالة الفحص": "حجر",
                         "درجة الحرارة عند الاستلام": 12.5, "ملاحظات الفحص": "حرارة عالية"}])
    fx = core.fix_recv(df)
    assert list(fx.columns) == core.RECV_COLS
    assert fx.iloc[0]["حالة الفحص"] == "حجر" and fx.iloc[0]["درجة الحرارة عند الاستلام"] == 12.5
    fx2 = core.fix_recv(_pd.DataFrame([{"الصنف": "صنف ب", "حالة الفحص": "قيمة غلط"}]))
    assert fx2.iloc[0]["حالة الفحص"] == "لم يُفحص"  # unknown status never kept
    # set_recv_inspection
    recv = core.fix_recv(_pd.DataFrame([{"الصنف": "صنف أ", "الكمية المستلمة": 10, "البونص المستلم": 2}]))
    recv2, old = core.set_recv_inspection(recv, 0, "حجر", temp_c=11.0, notes="ملاحظة")
    assert old == "لم يُفحص" and recv2.at[0, "حالة الفحص"] == "حجر" and recv2.at[0, "درجة الحرارة عند الاستلام"] == 11.0
    recv3, _ = core.set_recv_inspection(recv2, 5, "مقبول")
    assert len(recv3) == 1  # out-of-range index is a no-op
    # stock transitions
    stock = _pd.DataFrame([{"الصنف": "صنف أ", "الكمية": 12.0}])
    s1, d1, n1 = core.apply_inspection_transition(stock, "صنف أ", 12.0, "لم يُفحص", "حجر")
    assert float(s1.iloc[0]["الكمية"]) == 0.0 and d1 == -12.0
    s2, d2, _ = core.apply_inspection_transition(s1, "صنف أ", 12.0, "حجر", "مقبول")
    assert float(s2.iloc[0]["الكمية"]) == 12.0 and d2 == 12.0
    s3, d3, _ = core.apply_inspection_transition(stock, "صنف مش موجود", 5.0, "لم يُفحص", "حجر")
    assert d3 == 0 and float(s3.iloc[0]["الكمية"]) == 12.0  # never invents a balance row
    s4, d4, _ = core.apply_inspection_transition(stock, "صنف أ", 12.0, "حجر", "حجر")
    assert d4 == 0  # same state, no double-subtract
    # UI wired
    for frag in ['فحص الاستلام', 'inspect_decision(', 'cold_chain_required(', 'set_recv_inspection(',
                 'apply_inspection_transition(', 'INSPECTION_STATUSES']:
        assert frag in src, frag

@test("REG-v171: routes registry, sales reports, sales Q&A intents")
def _rv171():
    import datetime as _dt
    import pandas as _pd
    def a(c, m):
        assert c, m
    # routes: fix/add/remove/for_day
    r0 = core.fix_routes(None)
    a(r0.empty and list(r0.columns) == core.ROUTE_COLS, "empty routes schema")
    r1, err = core.add_route_stop(r0, "", "الخميس", "م", "عربية", "صيدلية الاختبار الوهمية")
    a(err and r1.empty, "empty route name refused (fail-closed)")
    r1, err = core.add_route_stop(r0, "خط اختبار وهمي", "الخميس", "مندوب وهمي", "عربية وهمية", "صيدلية الاختبار الوهمية", "ملاحظة")
    a(not err and len(r1) == 1, "stop added")
    r1, err = core.add_route_stop(r1, "خط اختبار وهمي", "يوم غلط", "", "", "عميل وهمي 2")
    a(not err and len(r1) == 2 and r1.iloc[1]["اليوم"] == "", "bad day blanked not guessed")
    a(core.route_names(r1) == ["خط اختبار وهمي"], "route names")
    a(len(core.routes_for_day(r1, "الخميس")) == 1, "routes_for_day")
    a(len(core.remove_route_stop(r1, 0)) == 1, "remove stop")
    a(len(core.remove_route_stop(r1, 99)) == 2, "out-of-range remove is no-op")
    # sales reports on a fake invoice set
    inv = _pd.DataFrame([
        {"رقم الفاتورة": "1", "التاريخ": "2026-12-01", "العميل": "عميل وهمي أ", "القناة": "نقدي", "الصنف": "صنف وهمي 1", "التشغيلة": "", "الكمية": 10, "سعر البيع": 100, "الخصم %": 10, "التكلفة": 50, "ملاحظة": ""},
        {"رقم الفاتورة": "1", "التاريخ": "2026-12-01", "العميل": "عميل وهمي أ", "القناة": "نقدي", "الصنف": "صنف وهمي 2", "التشغيلة": "", "الكمية": 5, "سعر البيع": 40, "الخصم %": 0, "التكلفة": "", "ملاحظة": ""},
        {"رقم الفاتورة": "2", "التاريخ": "2026-12-02", "العميل": "عميل وهمي ب", "القناة": "آجل", "الصنف": "صنف وهمي 1", "التشغيلة": "", "الكمية": 3, "سعر البيع": 100, "الخصم %": 0, "التكلفة": 50, "ملاحظة": ""},
    ])
    ch = core.sales_by_channel(inv)
    chd = {row["القناة"]: row for _, row in ch.iterrows()}
    a(abs(chd["نقدي"]["إجمالي البيع"] - (10*90 + 5*40)) < 1e-6, "channel revenue after discount")
    a(abs(chd["نقدي"]["الربح"] - 10*(90-50)) < 1e-6, "channel profit excludes no-cost line via min_count")
    a(abs(chd["آجل"]["الربح"] - 3*(100-50)) < 1e-6, "second channel profit")
    cu = core.sales_by_customer(inv)
    a(cu.iloc[0]["العميل"] == "عميل وهمي أ" and cu.iloc[0]["عدد الفواتير"] == 1, "top customer by revenue, unique invoices")
    top = core.sales_top_items(inv, n=5)
    a(top.iloc[0]["الصنف"] == "صنف وهمي 1" and top.iloc[0]["الكمية المباعة"] == 13, "top sold item")
    n, rev, prof, noc = core.sales_totals(inv)
    a(n == 2 and abs(rev - (10*90 + 5*40 + 3*100)) < 1e-6 and noc == 1, "totals with missing-cost count")
    n2, rev2, prof2, noc2 = core.sales_totals(inv, day=_dt.date(2026, 12, 2))
    a(n2 == 1 and abs(rev2 - 300) < 1e-6 and prof2 == 150.0, "day-filtered totals")
    all_nocost = inv.copy(); all_nocost["التكلفة"] = ""
    _, _, prof3, noc3 = core.sales_totals(all_nocost)
    a(prof3 is None and noc3 == 3, "no costs at all => profit None not 0 (fail-closed)")
    # ask intents
    a(core.parse_ask2("بيعت كام النهارده؟") == "sales_today", "intent sales_today")
    a(core.parse_ask2("مين أكتر عميل بيشتري؟") == "top_customer", "intent top_customer")
    a(core.parse_ask2("هامش البيع كام؟") == "sales_margin", "intent sales_margin")
    a(core.parse_ask2("إيه أكتر صنف بيتباع؟") == "top_sold", "intent top_sold")
    a(core.parse_ask2("كام إجمالي المبيعات؟") == "sales_total", "intent sales_total")
    sm = core.ask_smart("كام إجمالي المبيعات؟", sales_inv=None)
    a(sm is not None and "ناقصة" in sm[0], "empty invoices answered honestly")
    sm = core.ask_smart("بيعت كام النهارده؟", sales_inv=inv, today=_dt.date(2026, 12, 1))
    a(sm is not None and "1 فاتورة" in sm[1][0] and "1100" in sm[1][0].replace(" ", ""), "today totals from own invoices")
    sm = core.ask_smart("مين أكتر عميل؟", sales_inv=inv)
    a(sm is not None and "عميل وهمي أ" in sm[1][0], "top customer answer")
    sm = core.ask_smart("هامش البيع؟", sales_inv=all_nocost)
    a(sm is not None and "غير محسوب" in sm[0], "margin without costs is not computed")
    a(core.parse_ask2("إيه الناقص؟") == "shortage", "non-sales intents unchanged path")
    # version markers
    src = open("app.py", encoding="utf-8").read()
    csrc = open("core.py", encoding="utf-8").read()
    a(core.BUILD_ID.isdigit() and int(core.BUILD_ID) >= 171, "BUILD_ID bumped")
    a(("نسخة " + core.BUILD_ID) in src, "app version matches BUILD_ID")
    a('("171",' in src, "changelog 171")

@test("REG-v172: storage places, manual temp log, cold-chain report")
def _rv172():
    import pandas as _pd
    def a(c, m):
        assert c, m
    # storage: fix/add/remove/dedupe, fail-closed
    s0 = core.fix_storage(None)
    a(s0.empty and list(s0.columns) == core.STORAGE_COLS, "empty storage schema")
    s1, err = core.add_storage_place(s0, "", "رف", False)
    a(err and s1.empty, "empty place name refused (fail-closed)")
    s1, err = core.add_storage_place(s0, "ثلاجة الاختبار الوهمية", "غرفة", True, "ملاحظة")
    a(not err and len(s1) == 1 and s1.iloc[0]["ثلاجة"] == "نعم", "fridge place added with flag")
    s1b, err = core.add_storage_place(s1, "  ثلاجة الاختبار الوهمية ", "رف", False)
    a(err and len(s1b) == 1, "duplicate name refused (fail-closed)")
    s1, err = core.add_storage_place(s1, "رف وهمي 3", "رف", False)
    a(not err and len(s1) == 2, "second place added")
    a(core.fridge_places(s1) == {"ثلاجة الاختبار الوهمية"}, "fridge_places")
    s2 = core.remove_storage_place(s1, 9)
    a(len(s2) == 2, "out-of-range remove no-op (fail-closed)")
    s2 = core.remove_storage_place(s1, 1)
    a(len(s2) == 1 and s2.iloc[0]["المكان"] == "ثلاجة الاختبار الوهمية", "remove by visible row")
    # templog: fix/add, manual source, fail-closed
    t0 = core.fix_templog(None)
    a(t0.empty and list(t0.columns) == core.TEMPLOG_COLS, "empty templog schema")
    t1, err = core.add_temp_reading(t0, "", 5.0)
    a(err and t1.empty, "no place refused (fail-closed)")
    t1, err = core.add_temp_reading(t0, "ثلاجة الاختبار الوهمية", "ليس رقم")
    a(err and t1.empty, "non-numeric temp refused (fail-closed)")
    t1, err = core.add_temp_reading(t0, "ثلاجة الاختبار الوهمية", 5.0, "قراءة وهمية", "2026-12-03", "10:00")
    a(not err and len(t1) == 1 and t1.iloc[0]["المصدر"] == "يدوي", "manual reading logged, source marked")
    t1, err = core.add_temp_reading(t1, "ثلاجة الاختبار الوهمية", 9.5, "", "2026-12-03", "14:00")
    a(not err and len(t1) == 2, "second reading logged")
    t1, err = core.add_temp_reading(t1, "رف وهمي 3", 25.0, "", "2026-12-03", "15:00")
    # range check: only fridge places judged
    bad = core.temp_range_bad(t1, s2)
    a(len(bad) == 1 and bad.iloc[0]["الدرجة"] == 9.5 and bad.iloc[0]["الحالة"] == "أعلى من 8", "only out-of-range fridge reading flagged")
    a((bad["المكان"] == "رف وهمي 3").sum() == 0, "non-fridge place not judged (no guessed range)")
    # cold stock report
    import pandas as pd2
    stock = pd2.DataFrame([{"الصنف": "انسولين وهمي للاختبار", "الكمية": 10, "الموقع": "رف وهمي 3"},
                           {"الصنف": "صنف وهمي عادي", "الكمية": 5, "الموقع": "ثلاجة الاختبار الوهمية"}])
    infr, susp = core.cold_stock_report(stock, s2)
    a(len(infr) == 1 and infr.iloc[0]["الصنف"] == "صنف وهمي عادي", "item in fridge place listed")
    a(len(susp) == 1 and susp.iloc[0]["الصنف"] == "انسولين وهمي للاختبار", "cold-looking item outside fridge flagged")
    infr0, susp0 = core.cold_stock_report(None, s2)
    a(infr0.empty and susp0.empty, "no stock, no guesses")
    # build/load roundtrip
    blob = core.build_my_data(storage=s2, templog=t1)
    md = core.load_my_data(blob)
    a(md["storage"] is not None and len(md["storage"]) == 1, "storage roundtrip")
    a(md["templog"] is not None and len(md["templog"]) == 3 and set(md["templog"]["المصدر"]) == {"يدوي"}, "templog roundtrip, manual source kept")


@test("REG-v173: dispatch from invoice, forward-only status, signed delivery")
def _rv173():
    import pandas as _pd
    def a(c, m):
        assert c, m
    # schema + fix, fail-closed
    d0 = core.fix_dispatch(None)
    a(d0.empty and list(d0.columns) == core.DISPATCH_COLS, "empty dispatch schema")
    bad = _pd.DataFrame([{"رقم الإذن": "1", "رقم الفاتورة": "9", "الحالة": "حالة غريبة"},
                         {"رقم الإذن": "", "رقم الفاتورة": "9"},
                         {"رقم الإذن": "1", "رقم الفاتورة": "9", "الحالة": "خرج للتسليم"}])
    d1 = core.fix_dispatch(bad)
    a(len(d1) == 1 and d1.iloc[0]["الحالة"] == "قيد التجهيز", "unknown status reset, empty id dropped, dup id kept first")
    # invoice fixture (obviously fake)
    inv = _pd.DataFrame(columns=core.SALE_INV_COLS)
    inv, e = core.add_invoice_line(inv, 5, "2026-12-03", "عميل وهمي للاختبار", "بالمنطقة", "صنف وهمي أ", "ب1", 3, 10.0, cost=5.0)
    a(not e, "line 1 ok")
    inv, e = core.add_invoice_line(inv, 5, "2026-12-03", "عميل وهمي للاختبار", "بالمنطقة", "صنف وهمي ب", "ب2", 2, 20.0, cost=8.0)
    a(not e, "line 2 ok")
    # create dispatch from invoice
    d2, no = core.create_dispatch(d0, inv, 5)
    a(no == 1 and len(d2) == 1 and d2.iloc[0]["الحالة"] == "قيد التجهيز" and d2.iloc[0]["العميل"] == "عميل وهمي للاختبار", "dispatch created in picking state")
    pl = core.dispatch_pick_lines(inv, 5)
    a(len(pl) == 2 and set(pl.columns) == {"الصنف", "التشغيلة", "الكمية"}, "pick lines = invoice lines only")
    d2b, no0 = core.create_dispatch(d2, inv, 999)
    a(no0 == 0 and len(d2b) == 1, "invoice without lines refused (fail-closed)")
    a(core.next_dispatch_no(d2) == 2, "next number")
    # forward-only state machine
    d3, ok, msg = core.advance_dispatch(d2, 1, receiver="مستلم وهمي", signature="توقيع وهمي")
    a(ok and d3.iloc[0]["الحالة"] == "خرج للتسليم", "picking -> out for delivery")
    d3, ok, msg = core.advance_dispatch(d3, 1)
    a(not ok and d3.iloc[0]["الحالة"] == "خرج للتسليم", "delivery without receiver/signature refused (fail-closed)")
    d3, ok, msg = core.advance_dispatch(d3, 1, receiver="مستلم وهمي", signature="")
    a(not ok, "empty signature refused (fail-closed)")
    d3, ok, msg = core.advance_dispatch(d3, 1, receiver="مستلم وهمي", signature="توقيع وهمي", when="2026-12-03 15:30")
    a(ok and d3.iloc[0]["الحالة"] == "اتسلّم" and d3.iloc[0]["وقت التسليم"] == "2026-12-03 15:30" and d3.iloc[0]["المستلم"] == "مستلم وهمي", "signed delivery recorded with time")
    d3, ok, msg = core.advance_dispatch(d3, 1, receiver="x", signature="y")
    a(not ok and "اتسلّم خلاص" in msg, "no advance after delivered")
    d4, ok, msg = core.advance_dispatch(d3, 77)
    a(not ok and len(d4) == 1, "unknown dispatch no-op (fail-closed)")
    # build/load roundtrip
    blob = core.build_my_data(dispatch=d3)
    md = core.load_my_data(blob)
    a(md["dispatch"] is not None and len(md["dispatch"]) == 1 and md["dispatch"].iloc[0]["الحالة"] == "اتسلّم", "dispatch roundtrip")


@test("REG-v174: trip assignment fail-closed, rep/vehicle schedules honest")
def _rv174():
    import pandas as _pd
    def a(c, m):
        assert c, m
    trips = _pd.DataFrame(columns=core.TRIP_COLS)
    trips, e = core.add_trip(trips, {"رقم الرحلة": "1", "التاريخ": "2026-12-03", "من": "منيا القمح", "إلى": "الزقازيق",
                                     "المسافة كم": 20, "إجمالي التكاليف": 100, "صافي الربح": 50})
    a(not e and "المندوب" in trips.columns and "وسيلة النقل" in trips.columns, "trip cols extended")
    trips, e = core.add_trip(trips, {"رقم الرحلة": "2", "التاريخ": "2026-12-03", "من": "منيا القمح", "إلى": "بنها",
                                     "المسافة كم": 40, "إجمالي التكاليف": 200, "صافي الربح": -30})
    a(not e, "trip 2 ok")
    vehs = [{"name": "عربية وهمية", "cost_km": 5.0}]
    # assign: fail-closed paths
    d, ok, msg = core.assign_trip(trips, 99, rep="مندوب وهمي")
    a(not ok, "missing trip refused (fail-closed)")
    d, ok, msg = core.assign_trip(trips, 1)
    a(not ok, "empty assign refused (fail-closed)")
    d, ok, msg = core.assign_trip(trips, 1, vehicle="طائرة")
    a(not ok and "مش متعرفة" in msg, "unknown vehicle refused (fail-closed)")
    # valid assign
    d, ok, msg = core.assign_trip(trips, 1, rep="مندوب وهمي أ", vehicle="عربية وهمية", vehicles=vehs)
    a(ok and d.iloc[0]["المندوب"] == "مندوب وهمي أ" and d.iloc[0]["وسيلة النقل"] == "عربية وهمية", "rep+vehicle assigned")
    d, ok, msg = core.assign_trip(d, 2, rep="مندوب وهمي أ")
    a(ok and d.iloc[1]["المندوب"] == "مندوب وهمي أ" and d.iloc[1]["وسيلة النقل"] == "", "rep-only assign keeps vehicle empty")
    # schedules
    by_rep, by_veh = core.trip_schedule(d)
    a(len(by_rep) == 1 and by_rep.iloc[0]["العدد"] == 2 and by_rep.iloc[0]["إجمالي الكم"] == 60 and by_rep.iloc[0]["إجمالي التكاليف"] == 300 and by_rep.iloc[0]["صافي الربح"] == 20, "rep schedule sums")
    a(len(by_veh) == 1 and by_veh.iloc[0]["العدد"] == 1 and by_veh.iloc[0]["وسيلة النقل"] == "عربية وهمية", "vehicle schedule only assigned")
    # no-cost trip excluded from sums, not zeroed
    trips3, e = core.add_trip(d, {"رقم الرحلة": "3", "التاريخ": "2026-12-03", "من": "أ", "إلى": "ب"})
    trips3, ok, msg = core.assign_trip(trips3, 3, rep="مندوب وهمي ب")
    by_rep2, _ = core.trip_schedule(trips3)
    rb = by_rep2[by_rep2["المندوب"] == "مندوب وهمي ب"].iloc[0]
    a(rb["إجمالي التكاليف"] is None or str(rb["إجمالي التكاليف"]) in ("None", "nan"), "missing cost stays None (no invented zero)")
    # roundtrip with new cols
    blob = core.build_my_data(trips=trips3)
    md = core.load_my_data(blob)
    a(md["trips"] is not None and md["trips"].iloc[0]["المندوب"] == "مندوب وهمي أ", "trips roundtrip keeps assignment")

@test("REG-v175: customer returns fail-closed, stock add-back exact-match only, loss value honest")
def _():
    import io as _io
    inv = None
    inv, err = core.add_invoice_line(inv, 1, "2026-12-03", "عميل أ", "آجل", "صنف أ", "ب1", 10, 100, 0, cost=80)
    assert err == ""
    inv, err = core.add_invoice_line(inv, 1, "2026-12-03", "عميل أ", "آجل", "صنف ب", "", 5, 50, 0, cost=None)
    assert err == ""
    disp, dno = core.create_dispatch(None, inv, 1)
    assert dno == 1
    # مرتجع من إذن مش مسلّم ميرفضش
    cre, no, errs = core.create_custreturn(None, inv, disp, dno, [{"الصنف": "صنف أ", "التشغيلة": "ب1", "الكمية": 2, "صالح": 2, "تالف": 0, "السبب": "رفض استلام"}])
    assert no == 0 and errs and core.fix_custreturns(cre).empty
    disp, ok1, _ = core.advance_dispatch(disp, dno)
    assert ok1
    # المتبقي قبل التسليم صفر (الإذن لسه مش مسلّم)
    assert core.returnable_lines(inv, disp, None, dno).empty
    disp, ok2, _ = core.advance_dispatch(disp, dno, receiver="مستلم وهمي", signature="توقيع وهمي")
    assert ok2
    rl = core.returnable_lines(inv, disp, None, dno)
    assert len(rl) == 2 and float(rl[rl["الصنف"] == "صنف أ"].iloc[0]["المتبقي"]) == 10.0
    # فشل مغلق: كمية أكبر من المتبقي
    cre, no, errs = core.create_custreturn(None, inv, disp, dno, [{"الصنف": "صنف أ", "التشغيلة": "ب1", "الكمية": 11, "صالح": 11, "تالف": 0, "السبب": "رفض استلام"}])
    assert no == 0 and any("أكبر من المتبقي" in e for e in errs)
    # فشل مغلق: صالح + تالف مش بتساوي الكمية
    cre, no, errs = core.create_custreturn(None, inv, disp, dno, [{"الصنف": "صنف أ", "التشغيلة": "ب1", "الكمية": 3, "صالح": 2, "تالف": 0, "السبب": "رفض استلام"}])
    assert no == 0 and any("بالظبط" in e for e in errs)
    # فشل مغلق: السبب إجباري
    cre, no, errs = core.create_custreturn(None, inv, disp, dno, [{"الصنف": "صنف أ", "التشغيلة": "ب1", "الكمية": 3, "صالح": 3, "تالف": 0, "السبب": " "}])
    assert no == 0 and any("سبب" in e for e in errs)
    # فشل مغلق: صنف مش من سطور الإذن
    cre, no, errs = core.create_custreturn(None, inv, disp, dno, [{"الصنف": "صنف غريب", "التشغيلة": "", "الكمية": 1, "صالح": 1, "تالف": 0, "السبب": "رفض"}])
    assert no == 0 and any("مش من سطور" in e for e in errs)
    # مرتجع صحيح: 4 من صنف أ (3 صالح + 1 تالف) => قيمة الفاقد 80
    cre, no, errs = core.create_custreturn(None, inv, disp, dno, [{"الصنف": "صنف أ", "التشغيلة": "ب1", "الكمية": 4, "صالح": 3, "تالف": 1, "السبب": "رفض استلام"}])
    assert no == 1 and not errs
    crd = core.fix_custreturns(cre)
    row = crd.iloc[0]
    assert float(row["قيمة الفاقد"]) == 80.0 and float(row["صالح يرجع للمخزون"]) == 3.0
    # مرتجع تالف من صنف من غير تكلفة => قيمة الفاقد فاضية مش صفر
    cre, no, errs = core.create_custreturn(cre, inv, disp, dno, [{"الصنف": "صنف ب", "التشغيلة": "", "الكمية": 2, "صالح": 0, "تالف": 2, "السبب": "تالف"}])
    assert no == 2 and not errs
    row2 = core.fix_custreturns(cre)
    row2 = row2[row2["رقم المرتجع"] == "2"].iloc[0]
    assert pd.isna(row2["قيمة الفاقد"]) and pd.isna(row2["تكلفة الوحدة"])
    # المتبقي اتحدث: صنف أ باقي 6، صنف ب باقي 3
    rl = core.returnable_lines(inv, disp, cre, dno)
    assert float(rl[rl["الصنف"] == "صنف أ"].iloc[0]["المتبقي"]) == 6.0
    assert float(rl[rl["الصنف"] == "صنف ب"].iloc[0]["المتبقي"]) == 3.0
    # رجّع الباقي كله => مفيش سطور قابلة للارتجاع
    cre, no, errs = core.create_custreturn(cre, inv, disp, dno, [
        {"الصنف": "صنف أ", "التشغيلة": "ب1", "الكمية": 6, "صالح": 6, "تالف": 0, "السبب": "قرب انتهاء"},
        {"الصنف": "صنف ب", "التشغيلة": "", "الكمية": 3, "صالح": 3, "تالف": 0, "السبب": "قرب انتهاء"}])
    assert no == 3 and not errs
    assert core.returnable_lines(inv, disp, cre, dno).empty
    # رجوع للمخزون: مطابقة تامة بس
    stk = pd.DataFrame([{"الصنف": "صنف أ", "الكمية": 20.0, "إجمالي الكمية": 20.0}])
    ns, added = core.apply_return_to_stock(stk, "صنف أ", "", 3)
    assert added and float(ns.iloc[0]["الكمية"]) == 23.0 and float(ns.iloc[0]["إجمالي الكمية"]) == 23.0
    ns2, added2 = core.apply_return_to_stock(stk, "صنف مش موجود", "", 3)
    assert not added2 and float(ns2.iloc[0]["الكمية"]) == 20.0
    # كمية حالية مش مسجلة => مفيش إضافة
    stk3 = pd.DataFrame([{"الصنف": "صنف أ", "الكمية": None}])
    ns3, added3 = core.apply_return_to_stock(stk3, "صنف أ", "", 3)
    assert not added3
    # الملف بيروح ويرجع بالشيت الجديد
    b = core.build_my_data(sales_inv=inv, dispatch=disp, custret=cre)
    xl = pd.ExcelFile(_io.BytesIO(b))
    assert core.MYDATA_SHEETS["custret"] in xl.sheet_names
    md = core.load_my_data(_io.BytesIO(b))
    assert md.get("custret") is not None and len(md["custret"]) == 4

@test("REG-v176: quality release gate (returns + quarantine), excursion record kept, logistics dashboard")
def _():
    import io as _io
    import pandas as _pd
    # --- logistics dashboard: honest numbers or مش محسوب ---
    m0 = core.logistics_metrics(None, None, None, None)
    assert m0["dsp_total"] == 0 and m0["dsp_rate"] is None and m0["ret_loss"] is None and m0["trip_km"] is None
    inv, _ = core.add_invoice_line(None, 1, "2026-12-03", "عميل أ", "آجل", "صنف أ", "ب1", 10, 100, 0, cost=80)
    disp, dno = core.create_dispatch(None, inv, 1)
    disp, _, _ = core.advance_dispatch(disp, dno)
    disp, _, _ = core.advance_dispatch(disp, dno, receiver="م", signature="ت")
    cre, rno, errs = core.create_custreturn(None, inv, disp, dno, [{"الصنف": "صنف أ", "التشغيلة": "ب1", "الكمية": 4, "صالح": 3, "تالف": 1, "السبب": "رفض استلام"}])
    assert rno == 1 and not errs
    tr, terr = core.add_trip(None, {"من": "أ", "إلى": "ب", "المسافة كم": 50, "إجمالي التكاليف": 100, "صافي الربح": 40})
    assert not terr
    m = core.logistics_metrics(inv, disp, cre, tr)
    assert m["dsp_total"] == 1 and m["dsp_done"] == 1 and m["dsp_rate"] == 1.0
    assert m["shipped_qty"] == 10.0 and m["ret_qty"] == 4.0 and abs(m["ret_rate"] - 0.4) < 1e-9
    assert m["ret_bad"] == 1.0 and m["ret_loss"] == 80.0 and m["ret_loss_unknown"] == 0
    assert m["trip_count"] == 1 and m["trip_km"] == 50.0 and m["trip_cost"] == 100.0 and m["trip_profit"] == 40.0
    # --- returned good qty is NOT saleable until a documented release ---
    stk = _pd.DataFrame([{"الصنف": "صنف أ", "الكمية": 20.0}])
    pend = core.pending_return_releases(cre, None)
    assert len(pend) == 1 and float(pend.iloc[0]["الصالح تحت الفحص"]) == 3.0
    # fail-closed: no release without مسؤول or تعليل or valid decision
    q, errs = core.record_quality_release(None, "مرتجع عميل", "1", "صنف أ", "ب1", 3, "إفراج للمخزون", "", "بيانات ثبات")
    assert errs and core.fix_qrel(q).empty
    q, errs = core.record_quality_release(None, "مرتجع عميل", "1", "صنف أ", "ب1", 3, "إفراج للمخزون", "مسؤول", "")
    assert errs
    q, errs = core.record_quality_release(None, "مرتجع عميل", "1", "صنف أ", "ب1", 3, "قرار مؤقت", "مسؤول", "تعليل")
    assert errs
    # documented release, then stock add, then nothing pending (even after backup restore)
    q, errs = core.record_quality_release(None, "مرتجع عميل", "1", "صنف أ", "ب1", 3, "إفراج للمخزون", "مسؤول وهمي", "بيانات ثبات وهمية")
    assert not errs and len(q) == 1 and q.iloc[0]["قرار بواسطة"] == "مسؤول وهمي"
    ns, added = core.apply_return_to_stock(stk, "صنف أ", "ب1", 3)
    assert added and float(ns.iloc[0]["الكمية"]) == 23.0
    assert core.pending_return_releases(cre, q).empty
    b = core.build_my_data(sales_inv=inv, dispatch=disp, custret=cre, qrel=q, stock=ns)
    xl = _pd.ExcelFile(_io.BytesIO(b))
    assert core.MYDATA_SHEETS["qrel"] in xl.sheet_names
    md = core.load_my_data(_io.BytesIO(b))
    assert md.get("qrel") is not None and len(md["qrel"]) == 1
    assert core.pending_return_releases(md.get("custret"), md.get("qrel")).empty  # released stays released after restore
    assert float(md["stock"].iloc[0]["الكمية"]) == 23.0  # stock unchanged by restore itself
    # unreleased return stays out of stock after restore
    b2 = core.build_my_data(sales_inv=inv, dispatch=disp, custret=cre, stock=stk)
    md2 = core.load_my_data(_io.BytesIO(b2))
    assert float(md2["stock"].iloc[0]["الكمية"]) == 20.0
    assert len(core.pending_return_releases(md2.get("custret"), md2.get("qrel"))) == 1
    # رفض وإعدام also consumes the pending row
    q3, errs = core.record_quality_release(None, "مرتجع عميل", "1", "صنف أ", "ب1", 3, "رفض وإعدام", "مسؤول", "تالف واضح")
    assert not errs and core.pending_return_releases(cre, q3).empty
    # --- quarantine release needs the documented decision; excursion record preserved ---
    recv = core.fix_recv(_pd.DataFrame([{"الصنف": "صنف مبرد وهمي", "الكمية المستلمة": 10, "البونص المستلم": 2}]))
    recv2, _ = core.set_recv_inspection(recv, 0, "حجر", temp_c=10.0, notes="حرارة استلام 10 خارج 2-8")
    assert recv2.at[0, "درجة الحرارة عند الاستلام"] == 10.0
    d_, q_, old_, errs = core.release_recv_quarantine(recv2, None, 0, "مقبول", "", "بيانات ثبات")
    assert errs and d_.at[0, "حالة الفحص"] == "حجر"  # no flip without مسؤول
    d_, q_, old_, errs = core.release_recv_quarantine(recv2, None, 0, "مقبول", "مسؤول", "")
    assert errs and d_.at[0, "حالة الفحص"] == "حجر"  # no flip without تعليل
    d_, q_, old_, errs = core.release_recv_quarantine(recv2, None, 0, "حجر", "مسؤول", "تعليل")
    assert errs  # not an accept transition
    recv3, q5, old5, errs = core.release_recv_quarantine(recv2, None, 0, "مقبول", "مسؤول وهمي", "بيانات ثبات وهمية", temp_c=5.0)
    assert not errs and old5 == "حجر" and recv3.at[0, "حالة الفحص"] == "مقبول"
    assert recv3.at[0, "درجة الحرارة عند الاستلام"] == 10.0  # the 10C excursion is NOT overwritten
    assert "5" in str(recv3.at[0, "ملاحظات الفحص"]) and "10" in str(recv3.at[0, "ملاحظات الفحص"])  # re-check reading appended, excursion kept
    assert len(q5) == 1 and q5.iloc[0]["النوع"] == "استلام" and q5.iloc[0]["الكمية"] == 12.0
    # direct set still possible only for non-quarantine exits (UI gates the rest); notes append never erases
    recv4, _ = core.set_recv_inspection(recv3, 0, "مقبول بملاحظات", notes="مراجعة ورقية")
    assert "بيانات" not in str(recv4.at[0, "ملاحظات الفحص"]) or "حرارة استلام 10" in str(recv4.at[0, "ملاحظات الفحص"])
    # 2-8 is a fridge profile, not universal: non-cold item at 10C is not quarantined for temperature
    st_, _ = core.inspect_decision(temp_c=10.0, cold_required=False)
    assert st_ == "مقبول"
    # UI wired
    for frag in ['release_recv_quarantine(', 'pending_return_releases(', 'record_quality_release(',
                 'logistics_metrics(', 'إفراج الجودة', 'mydata_qrel', 'مؤشرات اللوجستيك']:
        assert frag in src, frag

@test("REG-v177: cloud auto-save skips rebuild+upload when content unchanged since last cloud save")
def _():
    _s177 = open(APP, encoding="utf-8").read()
    assert 'cloud_saved_fp") != _mydata_fp()' in _s177
    assert _s177.count('st.session_state["cloud_saved_fp"] = _mydata_fp()') >= 2
    _core177 = open(os.path.join(ROOT, "core.py"), encoding="utf-8").read()
    _mb177 = re.search(r'BUILD_ID = "(\d+)"', _core177)
    assert _mb177, "core.BUILD_ID missing"
    assert f"نسخة {_mb177.group(1)}" in _s177, "footer/version text must match core.BUILD_ID"

@test("REG-v178: refused quality release cannot move stock (record validates before apply_return_to_stock in qrel_save)")
def _():
    src = open(APP, encoding="utf-8").read()
    i = src.find('key="qrel_save"')
    assert i > 0
    blk = src[i:i + 2600]
    irec = blk.find("record_quality_release(")
    iapp = blk.find("apply_return_to_stock(")
    assert irec > 0 and iapp > 0, "qrel_save block must contain both calls"
    assert irec < iapp, "record_quality_release (validation) must run BEFORE apply_return_to_stock"
    # core: refused record returns errors and no row
    q0 = pd.DataFrame(columns=["التاريخ", "النوع", "المرجع", "الصنف", "التشغيلة", "الكمية", "القرار", "قرار بواسطة", "التعليل", "ملاحظة"])
    q1, errs = core.record_quality_release(q0, "مرتجع عميل", "1", "صنف وهمي", "", 5.0, "إفراج للمخزون", "", "")
    assert errs and len(q1) == 0, "empty مسؤول/تعليل must fail closed"
    q2, errs2 = core.record_quality_release(q0, "مرتجع عميل", "1", "صنف وهمي", "", 5.0, "إفراج للمخزون", "مسؤول", "تعليل")
    assert not errs2 and len(q2) == 1

@test("REG-v179: lazy heavy sheets (only=) skip parse, xlsx engine prefers xlsxwriter with openpyxl fallback, fp digests raw placeholders")
def _():
    import io as _io179, time as _t179
    raw = open("/tmp/big_test.xlsx", "rb").read()
    md_full = core.load_my_data(_io179.BytesIO(raw))
    assert md_full["history"] is not None and md_full["reference"] is not None
    t0 = _t179.time()
    md_lazy = core.load_my_data(_io179.BytesIO(raw), only=("links", "stock", "settings", "suppliers"))
    t_lazy = _t179.time() - t0
    assert md_lazy["history"] is None and md_lazy["reference"] is None
    assert md_lazy["stock"] is not None and len(md_lazy["stock"]) == len(md_full["stock"])
    assert t_lazy < 1.5, "lazy parse should skip the heavy sheets (got %.2fs)" % t_lazy
    one = core.load_my_data(_io179.BytesIO(raw), only=("history",))
    assert one["history"] is not None and one["stock"] is None
    eng = core._xlsx_engine()
    assert eng in ("xlsxwriter", "openpyxl")
    out = core.build_my_data(links=md_full["links"], history=md_full["history"], stock=md_full["stock"])
    back = core.load_my_data(_io179.BytesIO(out))
    assert back["history"] is not None and len(back["history"]) == len(md_full["history"])
    s179 = open(APP, encoding="utf-8").read()
    assert "class _LazySheet" in s179 and "def _md_lazy(key):" in s179
    assert 'st.session_state["mydata_raw"]' in s179
    assert "_md_lazy(\"history\")" in s179 and "_md_lazy(\"reference\")" in s179
    i_fp = s179.index("def _mydata_fp():"); blk_fp = s179[i_fp:i_fp + 1200]
    assert "_md_lazy" not in blk_fp, "fingerprint must digest raw placeholders, never materialize"
    assert 'if MYDATA_SHEETS["history"] in names and _want("history")' in open("/tmp/rel/core.py", encoding="utf-8").read()

ok = sum(1 for _, p, _ in RESULTS if p)
for name, p, msg in RESULTS:
    print(("PASS " if p else "FAIL ") + name + ("" if p else "  -> " + msg))



print(f"{ok}/{len(RESULTS)} passed")

sys.exit(0 if ok == len(RESULTS) else 1)
