import streamlit as st, pandas as pd, io
import importlib as _il, core as _core_mod
try:
    _il.reload(_core_mod)
except Exception:  # v100: reload can fail when another session is mid-reload ("module 'core' not in sys.modules"): re-import fresh instead of crashing
    import sys as _sys
    _sys.modules.pop("core", None)
    import core as _core_mod
# Streamlit Cloud reuses the process across pushes; reload picks up the deployed core.py every rerun.
from core import *
from core import _canon_fast, _pdt, _pn
st.set_page_config(page_title="مساعد الصيدلي", page_icon="icon_32.png", layout="wide")


# ---------- v66: تلميح سحب موحّد تحت كل جدول (الموبايل بيقص الجداول العريضة) ----------
from streamlit.delta_generator import DeltaGenerator as _DG
if True:
    _st_dataframe_orig = lambda *a, **kw: _DG.dataframe(st._main, *a, **kw)
    def _df_swipe(*a, **kw):
        try:
            if a and isinstance(a[0], pd.DataFrame):
                _d = a[0].copy()
                for _c in _d.columns:
                    if _d[_c].dtype == object:
                        _d[_c] = _d[_c].where(_d[_c].notna(), "—")
                a = (_d,) + tuple(a[1:])
        except Exception:
            pass
        _r = _st_dataframe_orig(*a, **kw)
        st.caption("الجدول أوسع من الشاشة: اسحبه يمين وشمال عشان تشوف باقي الأعمدة.")
        return _r
    _df_swipe._v66_swipe = True
    st.dataframe = _df_swipe
if True:
    _st_de_orig = lambda *a, **kw: _DG.data_editor(st._main, *a, **kw)
    def _de_swipe(*a, **kw):
        _r = _st_de_orig(*a, **kw)
        st.caption("الجدول أوسع من الشاشة: اسحبه يمين وشمال عشان تشوف باقي الأعمدة.")
        return _r
    _de_swipe._v66_swipe = True
    st.data_editor = _de_swipe
st.markdown("""<style>
[data-testid="stDataFrame"]{padding-top:30px;background:transparent;border-radius:12px}

body,.stApp{direction:rtl;text-align:right;font-family:'Cairo',system-ui,-apple-system,'Segoe UI',Tahoma,sans-serif}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"],.stDeployButton,[data-testid="stHeader"]{display:none!important}
.brand{background:linear-gradient(135deg,#0d7377,#14919b);-webkit-background-clip:text;background-clip:text;color:transparent;font-size:2.1rem;font-weight:800;margin:0}
.brand-sub{color:#46585a;margin-top:-4px;font-weight:600}
.block-container{padding-bottom:7rem;max-width:1100px}
h1,h2,h3{font-family:inherit!important;font-weight:800!important}
.stButton>button,.stDownloadButton>button,.stLinkButton>a{border-radius:12px!important;min-height:46px;font-weight:700!important;font-family:inherit!important;border:1.5px solid rgba(13,115,119,.35)!important;transition:all .15s ease}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#0d7377!important;box-shadow:0 2px 8px rgba(13,115,119,.12)}
.stButton>button[kind="primary"]{background:linear-gradient(135deg,#0d7377,#14919b)!important;border:none!important;color:#fff!important}
div[role="radiogroup"] label,[data-testid="stPills"] button{border-radius:999px!important}
div[role="radiogroup"] button,[data-testid="stPills"] button{min-height:42px!important;font-weight:600!important}
.stTextInput input,.stNumberInput input,.stTextArea textarea,div[data-baseweb="select"]>div{border-radius:10px!important}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:14px!important;border:1px solid rgba(13,115,119,.22)!important;box-shadow:0 2px 10px rgba(15,40,40,.07)}
[data-testid="stExpander"]{border-radius:12px!important;border:1px solid rgba(13,115,119,.22)!important;overflow:hidden}
[data-testid="stAlert"]{border-radius:12px!important}
[data-testid="stMetric"]{background:rgba(13,115,119,.07);border-radius:12px;padding:.6rem .9rem}
@media (max-width:640px){.block-container{padding-left:.9rem;padding-right:.9rem;padding-top:1.2rem}.brand{font-size:1.7rem}.stButton>button,.stDownloadButton>button{min-height:52px;font-size:1.02rem}}
/* ---------- v126: وصول وموبايل ---------- */
:focus-visible{outline:3px solid #0d7377!important;outline-offset:2px!important}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media (max-width:420px){[data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:.4rem!important}[data-testid="stColumn"],[data-testid="column"]{min-width:calc(50% - .4rem)!important;flex:1 1 calc(50% - .4rem)!important}div[role="radiogroup"],[data-testid="stPills"] div{flex-wrap:wrap!important}}
@media (max-width:640px){html{font-size:17px}.stButton>button,.stDownloadButton>button,div[role="radiogroup"] button,[data-testid="stPills"] button{min-height:48px!important}[data-testid="stDataFrame"]{overflow-x:auto}}
/* ---------- v46: هوية أقوى وحركة ---------- */
@keyframes heroShift{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes shine{0%{transform:translateX(160%) skewX(-18deg)}100%{transform:translateX(-260%) skewX(-18deg)}}
.hero{position:relative;overflow:hidden;border-radius:18px;padding:1.6rem 1.4rem 1.4rem;background:linear-gradient(135deg,#0d7377,#0f7a63);box-shadow:0 6px 20px rgba(13,115,119,.22);margin-bottom:1.1rem}
.hero::after{content:none}
.hero h1{color:#fff!important;font-size:2.2rem!important;font-weight:800!important;margin:0!important;text-shadow:0 2px 8px rgba(0,0,0,.18)}
.hero p{color:#fff;margin:.3rem 0 0;font-weight:600}
.hero-badge{display:inline-block;background:rgba(0,0,0,.24);color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:.18rem .75rem;font-size:.8rem;font-weight:700;margin-bottom:.5rem}
/* v182: هدوء بصري — مفيش حركات زخرفية */
.pagechip{display:flex;align-items:center;gap:.6rem;border-radius:14px;padding:.55rem 1rem;font-weight:800;font-size:1.2rem;color:#fff;margin:.2rem 0 .6rem;box-shadow:0 4px 14px rgba(15,40,40,.20)}
.pagechip small{font-weight:600;font-size:.8rem;opacity:.92}
.pagechip h2{margin:0!important;padding:0!important;border:none!important;font-size:1.2rem!important;font-weight:800!important;color:#fff!important;line-height:1.3}
@media (prefers-reduced-motion:reduce){.hero,.hero::after,[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stExpander"],[data-testid="stAlert"],[data-testid="stMetric"]{animation:none!important}}
@media (max-width:640px){.hero{padding:1.1rem 1rem}.hero h1{font-size:1.55rem!important}}
@media (max-width:640px){
  [data-testid="stHorizontalBlock"]:has(> div:nth-child(4)) > div{min-width:calc(50% - .5rem)!important;flex:1 1 calc(50% - .5rem)!important}
  [data-testid="stHorizontalBlock"]:has(> div:nth-child(3):last-child) > div{min-width:calc(33% - .5rem)!important;flex:1 1 calc(33% - .5rem)!important}
}
.st-key-topnav [data-testid="stHorizontalBlock"],.st-key-subnav [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:.35rem!important;overflow-x:auto;scrollbar-width:none}
.st-key-topnav [data-testid="stColumn"],.st-key-subnav [data-testid="stColumn"]{min-width:0!important;flex:1 1 0!important}
.st-key-topnav button{min-height:50px!important;padding:.25rem .3rem!important;font-size:.9rem!important;white-space:normal;line-height:1.25}
.st-key-subnav button{min-height:40px!important;padding:.15rem .4rem!important;font-size:.82rem!important;font-weight:600!important;border-radius:999px!important}
.st-key-topnav{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.92);backdrop-filter:blur(8px);padding:.4rem 0;margin-bottom:.3rem;border-bottom:1px solid var(--pa-line)}
.crumb{color:#46585a;font-weight:700;font-size:.9rem;padding:.4rem .2rem}
@media (max-width:640px){.st-key-topnav button{font-size:.72rem!important;min-height:56px!important}.st-key-subnav button{font-size:.74rem!important}}
/* ---------- v138: صقل بصري عالمي ---------- */
[data-testid="stCaptionContainer"],.stCaption{color:#46585a!important;opacity:1!important}
/* ---------- v189: 1.4.3 تباين و2.4.7 حلقة تركيز ---------- */
[data-testid="stCaptionContainer"] *,.stCaption *{color:#46585a!important}
.stMarkdown small,.stMarkdown .small{color:#46585a!important}
[data-testid="stWidgetLabel"] small,[data-testid="stWidgetLabel"] p,[data-testid="stWidgetLabel"] label{color:#0f2b2c!important}
[data-testid="stTooltipIcon"] svg,[data-testid="stTooltipIcon"] svg *{color:#46585a!important;fill:#46585a!important}
[data-testid="stTooltipContent"]{background:#fff!important}
[data-testid="stTooltipContent"],[data-testid="stTooltipContent"] *{color:#0f2b2c!important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{color:#0f2b2c!important}
input::placeholder,textarea::placeholder{color:#5a6b6b!important;opacity:1!important}
[data-testid="stMetricLabel"]{color:#46585a!important}
:focus-visible,button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible,[role="tab"]:focus-visible,summary:focus-visible,.stButton>button:focus-visible,.stDownloadButton>button:focus-visible,.stLinkButton>a:focus-visible,[data-testid="stPills"] button:focus-visible,div[role="radiogroup"] button:focus-visible{outline:3px solid #0d7377!important;outline-offset:2px!important}
.tok{direction:ltr;unicode-bidi:isolate;display:inline-block}
:root{--pa-ink:#0f2b2c;--pa-mute:#5a6b6b;--pa-line:rgba(13,115,119,.16);--pa-bg:#f5fafa;--pa-card:#ffffff;--pa-r:16px;--pa-sh:0 1px 2px rgba(15,40,40,.05),0 8px 24px rgba(15,40,40,.07)}
html{-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;scroll-behavior:smooth}
.stApp{background:radial-gradient(1200px 500px at 85% -10%,rgba(20,145,155,.10),transparent 60%),linear-gradient(180deg,var(--pa-bg),#fff 420px)}
.block-container{line-height:1.75}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{line-height:1.8}
h1,h2,h3{letter-spacing:-.01em;color:var(--pa-ink)}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:var(--pa-r)!important;border:1px solid var(--pa-line)!important;box-shadow:var(--pa-sh)!important;background:var(--pa-card)}
[data-testid="stMetric"]{border:1px solid var(--pa-line);background:linear-gradient(180deg,rgba(13,115,119,.06),rgba(13,115,119,.02))}
[data-testid="stMetricValue"],[data-testid="stDataFrame"],td,th{font-variant-numeric:tabular-nums}
[data-testid="stMetricValue"]{font-weight:800;color:#0d7377}
.stButton>button,.stDownloadButton>button{transition:transform .18s cubic-bezier(.2,.7,.2,1),box-shadow .18s ease,border-color .18s ease}
.stButton>button:active,.stDownloadButton>button:active{transform:translateY(0) scale(.985)}
.stButton>button[kind="primary"]{box-shadow:0 6px 18px rgba(13,115,119,.32)}
.stButton>button[kind="primary"]:hover{filter:brightness(1.06);box-shadow:0 10px 26px rgba(13,115,119,.38)}
.stTextInput input:focus,.stNumberInput input:focus,.stTextArea textarea:focus{border-color:#0d7377!important;box-shadow:0 0 0 3px rgba(13,115,119,.18)!important}
button[role="tab"]{font-weight:700!important;border-radius:10px 10px 0 0;transition:background .18s ease,color .18s ease}
button[role="tab"][aria-selected="true"]{color:#0d7377!important}
div[data-baseweb="tab-list"]{gap:.25rem;border-bottom:1px solid var(--pa-line);overflow-x:auto;scrollbar-width:none}
div[data-baseweb="tab-list"]::-webkit-scrollbar{display:none}
div[data-baseweb="tab-highlight"]{background:linear-gradient(90deg,#0d7377,#14919b)!important;height:3px!important;border-radius:3px}
[data-testid="stDataFrame"]{border:1px solid var(--pa-line);box-shadow:var(--pa-sh)}
[data-testid="stAlert"]{border:1px solid var(--pa-line)}
::selection{background:rgba(20,145,155,.25)}
@media (min-width:900px){.block-container{padding-top:2rem}}
@media (max-width:640px){.block-container{padding-bottom:6rem}[data-testid="stVerticalBlockBorderWrapper"]{box-shadow:0 1px 6px rgba(15,40,40,.08)!important}}
</style>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap">
<link rel="apple-touch-icon" href="https://raw.githubusercontent.com/mohmedabothabet-ui/-procurementcopilot-/main/icon_180.png">
<meta name="theme-color" content="#0d7377">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="مساعد الصيدلي">
""", unsafe_allow_html=True)
import streamlit.components.v1 as _cmp
try:
    _cmp.html("<script>try{var d=window.parent.document.documentElement;d.setAttribute('lang','ar');d.setAttribute('dir','rtl');}catch(e){}</script>", height=0)
except Exception: pass
# v156: hover (desktop) / long-press (touch) explanations on every section button, pill and tab
_TIPS = {
 "اليوم": "ليه: تبدأ يومك بصورة واحدة. بيعمل: يجمع نواقصك وصلاحياتك القريبة وقرار الصبح. وراه: ملف بياناتي بس. بتكسب: متفتحش 5 شاشات.",
 "المشتريات": "ليه: قرار الشراء كله في مكان. بيعمل: مقارنة عروض الموردين ومطابقة الفاتورة والاستلام. وراه: عروضك ومخزونك. بتكسب: أرخص سعر صافي على نفس الصنف والعبوة.",
 "المخزون والجودة": "ليه: متخسرش دوا منتهي أو ناقص. بيعمل: تنبيه النواقص والطلب المقترح والمرتجعات والجرد. وراه: مخزونك ومبيعاتك. بتكسب: طلب أدق ومرتجع قبل ما يضيع.",
 "الموردون والأسعار": "ليه: تعرف مين بيديك أحسن. بيعمل: رادار أسعار وتغيراتها وحاسبة تكلفة ومساعد تفاوض. وراه: عروضك وسجلك. بتكسب: قوة في التفاوض.",
 "بياناتي والإعدادات": "ليه: كل الأدوات بتقرا من ملف واحد. بيعمل: رفع الملف وضبط المدد والخصومات وتحميل النسخة المحدثة. وراه: ملفك في الذاكرة بس. بتكسب: بيانات مرة واحدة.",
 "المخزون والتنبيه": "ليه: تشوف النواقص قبل ما تخلص. بيعمل: يرتب الأصناف تحت حدها الأدنى. وراه: عمود الكمية والحد الأدنى. بتكسب: متبقاش من غير صنف.",
 "الطلب المقترح": "ليه: توفر وقت حساب الكميات. بيعمل: يقترح كمية من حدك الأدنى أو مبيعاتك (تقدير بيتعلّم). وراه: مخزونك. بتكسب: قائمة جاهزة تراجعها.",
 "طلباتي": "ليه: متنساش طلب اتبعت ومجاش. بيعمل: يسجل الطلبات وحالتها وينبه على المتأخر. وراه: سجل طلباتك. بتكسب: متابعة بدون ورق.",
 "إعلانات رسمية": "ليه: تعرف سحب أو نقص رسمي بسرعة. بيعمل: يربط الإعلان بأصنافك. وراه: إعلانات بتضيفها إنت. بتكسب: أمان للمريض.",
 "المواد المخدرة": "ليه: جرد الأصناف الخاضعة للرقابة. بيعمل: يطابق الدفتر بالرصيد. وراه: دفترك. بتكسب: فرق ظاهر قبل التفتيش.",
 "صائد الهامش": "ليه: تلاقي الأصناف اللي هامشها ضعيف. بيعمل: يحسب هامش كل صنف. وراه: سعر الجمهور وتكلفتك. بتكسب: تعرف تفاوض على إيه.",
 "المرتجعات": "ليه: متخسرش أصناف قربت تنتهي. بيعمل: مسودة مرتجع بحالة بتتغير. وراه: صلاحياتك. بتكسب: استرداد قبل الفوات.",
 "وضع الجرد": "ليه: تقارن الرف بالسجل. بيعمل: يحسب فرق العد الفعلي. وراه: كمياتك. بتكسب: كشف فقد.",
 "تحليل أبج": "ليه: تعرف مين الأصناف اللي بتشيل مبيعاتك. بيعمل: يرتب أصنافك أ/ب/ج حسب مبيعاتها ويحسب أيام التغطية (تقدير). وراه: مبيعات الشهر من ملفك. بتكسب: تركّز فلوسك ومتابعتك على الأهم.",
 "الراكد": "ليه: فلوس واقفة على الرف. بيعمل: يطلع الأصناف بلا مبيعات أو رصيد كتير. وراه: مبيعات الشهر (اللي مش مسجلة بتتجاهل). بتكسب: وقف طلب بلا لازمة.",
 "سلسلة الطلب": "ليه: تشوف الطلب من الاقتراح للاستلام. بيعمل: يربط الخطوات. وراه: طلباتك واستلامك. بتكسب: صورة كاملة.",
 "مؤشرات الجودة": "ليه: تتأكد إن ملفك سليم. بيعمل: يفحص النواقص والتكرار. وراه: ملفك. بتكسب: ثقة في الأرقام.",
 "مدة التوريد": "ليه: الطلب يحسب أيام توصيل كل مورد. بيعمل: يسجل المدة. وراه: إعداداتك. بتكسب: تنبيه نواقص في وقته.",
 "خصومات الأصناف": "ليه: خصم المورد بيغير السعر الصافي. بيعمل: يسجل خصم كل صنف. وراه: ملفك. بتكسب: مقارنة صافية.",
 "الأساسي المتعلم": "ليه: تقدير سعر الصيدلي. بيعمل: يتعلم أساس كل صنف من أسعارك. وراه: سعر الجمهور وعروضك. بتكسب: تقدير معلّم تخمين لا سعر رسمي.",
 "أسعار الجمهور": "ليه: مرجع سعر رسمي. بيعمل: بحث بالاسم. وراه: قائمة الأسعار في ملفك. بتكسب: مقارنة بسرعة.",
 "تحليلات الموردين": "ليه: تقيّم الموردين من أرقامك. بيعمل: يلخص أسعارهم. وراه: عروضك. بتكسب: قرار شراء أوضح.",
 "رادار الأسعار": "ليه: تلاحظ الفرق بين الموردين. بيعمل: يقارن عروضك. وراه: عروضك المرفوعة. بتكسب: تلاقي الأرخص.",
 "تغيرات الأسعار": "ليه: تعرف مين غلّى. بيعمل: يقارن عرض بعرض سابق. وراه: سجل الأسعار. بتكسب: تفاوض أو تحويل.",
 "حاسبة التكلفة": "ليه: التكلفة الحقيقية بعد الخصم والبونص. بيعمل: يحسب صافي الوحدة. وراه: سعرك وخصمك. بتكسب: رقم صريح.",
 "مساعد التفاوض": "ليه: كلام جاهز من أرقامك. بيعمل: مسودة رسالة (إنت اللي بتبعتها). وراه: عروضك. بتكسب: تفاوض بلا مبالغة.",
 "قريب الانتهاء": "ليه: صلاحية قريبة. بيعمل: يرتب حسب الأقرب. وراه: عمود الصلاحية. بتكسب: بيع أو مرتجع بدري.",
 "ذاكرة واتس": "ليه: تحتفظ بعروض بتوصلك نص. بيعمل: يقرأ النص ويحفظه. وراه: اللي إنت بتلصقه. بتكسب: متكتبش تاني.",
 "سجل الأسعار": "ليه: تاريخ السعر. بيعمل: يعرض كل مرة اتسجل. وراه: بياناتك. بتكسب: تعرف الاتجاه.",
 "تصحيح الشركات": "ليه: اسم الشركة بيتكتب مختلف. بيعمل: يوحدها بموافقتك. وراه: أسماء ملفك. بتكسب: تجميع أدق.",
 "استوديو التقارير": "ليه: تقرير جاهز. بيعمل: يجهز ملخصات. وراه: بياناتك. بتكسب: وقت.",
 "العروض والمقارنة": "ليه: تقارن بدل ما تحسب بإيدك. بيعمل: يقرأ الأعمدة ويحسب الصافي ويفصل حسب الشكل الدوائي والعبوة. وراه: ملفات الموردين في الذاكرة بس. بتكسب: أرخص مورد لكل صنف.",
 "مطابقة الفاتورة": "ليه: تتأكد إن الفاتورة على سعر العرض. بيعمل: يقارن بند ببند. وراه: الفاتورة والعرض. بتكسب: كشف فرق السعر.",
 "استلام سريع": "ليه: المخزون يتحدث وقت الاستلام. بيعمل: يضيف الكميات. وراه: مخزونك. بتكسب: رصيد صحيح.",
 "الصفحة الرئيسية": "ليه: نقطة البداية. بيعمل: يعرض حالة ملفك وأرقامك الأساسية. وراه: ملف بياناتي. بتكسب: تعرف ناقصك إيه من أول نظرة.",
 "اسأل التطبيق": "ليه: تسأل بالعربي بدل ما تدور. بيعمل: يجاوب من ملفك بس وباسم الشيت. وراه: بياناتك المرفوعة. بتكسب: إجابة سريعة بمصدرها.",
 "سجل الأسعار وذاكرة المورد والتفاوض": "ليه: أدوات الموردين في مكان. بيعمل: رادار وتغيرات وتكلفة وتفاوض. وراه: عروضك وسجلك. بتكسب: قرار شراء أوضح.",
 "المخزون والطلبات": "ليه: النواقص والطلب والمرتجعات في مكان. بيعمل: تنبيه وطلب مقترح وجرد. وراه: مخزونك ومبيعاتك. بتكسب: متفوتش صنف ولا صلاحية.",
 "ما الجديد": "ليه: تعرف إيه اتغير. بيعمل: يسرد كل نسخة وتغييراتها. وراه: سجل الإصدارات. بتكسب: تعرف إصلاحات وأدوات جديدة.",
 "تحميل بياناتك": "ليه: بياناتك ليك. بيعمل: ينزل ملف بياناتي المحدث. وراه: اللي في الذاكرة دلوقتي. بتكسب: نسخة محفوظة عندك.",
 "بياناتي": "ليه: كل الأدوات بتقرا من ملف واحد. بيعمل: يرفع ويعرض ويظبط الملف. وراه: ملفك في الذاكرة بس. بتكسب: بيانات مرة واحدة.",
 "الحسابات والاشتراكات": "ليه: إدارة المستخدمين. بيعمل: حسابات وباقات للأدمن بس. وراه: قاعدة الحسابات. بتكسب: تحكم.",
 "قارن العروض": "بيشغّل المقارنة على الملفات المرفوعة. مفيش حاجة بتتبعت لحد.",
 "بحث": "بحث موحد عن أي صنف: سعره وبدائله.",
 "خروج": "يقفل الجلسة. ملفك في الذاكرة بس فبيتمسح.",
}

# v166: hover (desktop) / long-press (touch) explanations on every input field
_FTIPS = {
 "اختار إذن مسلّم": "المرتجع بيتسجل بس من إذن صرف وصل لحالة اتسلّم. اختار الإذن اللي العميل رجّع منه.",
 "الكمية المرتجعة": "إجمالي الكمية اللي رجعت من العميل. لازم تساوي صالح + تالف وميتعدّيش المتبقي من الإذن.",
 "صالح يرجع للمخزون": "الكمية السليمة اللي هترجع تتباع تاني. بتتضاف لشيت المخزون تلقائي لو الصنف موجود فيه.",
 "تالف (فاقد)": "الكمية التالفة اللي مش هتنفع للبيع. قيمتها بتحسب من تكلفة الوحدة المسجلة في الفاتورة.",
 "سبب المرتجع": "ليه العميل رجّع الصنف: رفض استلام، تالف، قرب انتهاء، زيادة. حقل إجباري.",
 "اختار المرتجع تحت الفحص": "سطور المرتجعات اللي فيها كمية صالحة لسه مستنية قرار جودة. السطر بيختفي من هنا أول ما قراره يتسجل.",
 "قرار الجودة": "إفراج للمخزون: الكمية بترجع متاحة للبيع (لو الصنف موجود في شيت المخزون). رفض وإعدام: الكمية متبقاش متاحة أبدا. القرار مش بيترجع فيه.",
 "اسم المسؤول عن قرار الجودة": "اسم اللي اتخذ القرار فعلا. حقل إجباري — قرار من غير مسؤول مش بيتسجل.",
 "تعليل القرار (مثلا بيانات الثبات أو نتيجة الفحص)": "سبب القرار ومرجعه (بيانات ثبات، نتيجة فحص، خطاب شركة). حقل إجباري — قرار من غير تعليل مش بيتسجل.",
 "اختار الرحلة": "اختار رحلة محفوظة من سجل الرحلات. التعيين بيتحفظ على الرحلة نفسها.",
 "اسم المستلم": "اسم اللي استلم الطلب فعلا. بيتسجل مع وقت التسليم في إذن الصرف.",
 "التوقيع النصي (المستلم يكتب اسمه بنفسه)": "المستلم يكتب اسمه بنفسه كإثبات استلام. ميرضاش يتسجل التسليم من غيره.",
 "رقم الفاتورة": "اختار فاتورة بيع مسجلة. إذن التجهيز بياخد سطورها (الصنف والتشغيلة والكمية) زي ما هي من غير تعديل.",
 "اسم المكان": "اسم واضح للرف أو المنطقة (مثال: رف 3 أو ثلاجة اللقاحات). الموقع في شيت المخزون بيتكتب بنفس الاسم علشان الربط يتم.",
 "النوع": "نوع المكان: رف أو منطقة أو درج أو غرفة. للتنظيم بس ومبيأثرش في الحسابات.",
 "ثلاجة (سلسلة تبريد 2-8 درجة)": "علّمها لو المكان ثلاجة. قراءات الحرارة للأماكن المعلّمة بس اللي بتتراقب ضد نطاق 2-8 درجة.",
 "درجة الحرارة المقروءة (°م)": "القراءة اللي شفتها على الترمومتر. بتتسجل يدوي بالتاريخ والوقت، وأي قراءة لثلاجة خارج 2-8 بتظهر في تنبيه.",
 "رقم المكان اللي عايز تمسحه (السطر الأول رقم 1)": "اكتب رقم السطر من الجدول اللي فوق. لو المكان متسجل عليه قراءات حرارة، القراءات بتفضل في السجل.",
 "اسم المستخدم": "بتكتب اسم المستخدم اللي اتسجلت بيه. لو ناسيه اسأل الأدمن.",
 "كلمة السر": "كلمة سر حسابك. مبنشوفهاش ومبنتبعتش لحد.",
 "الاسم (بيظهر في حسابك)": "اسمك الحقيقي أو اسم الصيدلية — بيظهر ليك بس جوّه حسابك.",
 "اسم المستخدم (من غير مسافات، 3 حروف على الأقل)": "اختار اسم دخول من غير مسافات. هتدخل بيه كل مرة.",
 "كلمة السر (12 حرف على الأقل، ومش كلمة شائعة)": "اختار جملة سهلة عليك طويلة: 12 حرف على الأقل. الكلمات الشائعة والمتسلسلة واسم المستخدم مرفوضين. متشاركهاش مع حد.",
 "تأكيد كلمة السر": "اكتب نفس كلمة السر تاني للتأكيد. لازم الاتنين يطابقوا.",
 "اللي نسيته": "اختار إيه اللي نسيته (اسم المستخدم أو كلمة السر) والتطبيق يقولك تعمل إيه.",
 "اكتب اسمك زي ما اتسجلت بيه بالظبط": "اكتب اسمك بنفس الهجاء اللي اتسجلت بيه علشان نلاقي حسابك.",
 "كلمة سر الأدمن": "للأدمن بس. كلمة سر الإدارة بتتخزن في إعدادات التطبيق.",
 "ابحث جوّه": "بحث سريع جوّه الصفحة الحالية. اكتب أي كلمة والنتايج بتظهر على طول.",
 "أي عمود فيه: ": "اختار عمود من ملفك يطابق المطلوب. التطبيق بيخمّن وإنت تأكد أو تغير.",
 "نوع نشاطك": "نوع نشاطك بيظبط قنوات البيع والحسابات على طبيعة شغلك. بيتغير في أي وقت.",
 "بياناتي.xlsx": "ارفع ملف بياناتك الأساسي. كل الأدوات بتقرا منه، ومبيروحش لأي سيرفر بره التطبيق.",
 "ملف المبيعات": "ارفع ملف مبيعاتك لو منفصل عن بياناتي. الأعمدة بتتعرف تلقائي وإنت تراجع.",
 "نزلت النسخة الاحتياطية وحفظتها": "علّم هنا بعد ما تنزل النسخة. ده تأكيد إن عندك نسخة قبل أي تعديل كبير.",
 "اكتب كلمة السر عشان تأكد": "خطوة أمان قبل الإجراء الخطير. اكتب كلمة سرك علشان يتنفذ.",
 "فاهم إن الحذف نهائي ومفيش استرجاع": "لازم تعلّم موافقتك قبل الحذف. الحذف مبيتلغيش.",
 "اسم الصنف": "اسم الصنف زي ما هو في ملفك. كتابته الصح بتخلي الربط أدق.",
 "الباركود": "باركود الصنف لو موجود. بيسرّع الربط والبحث.",
 "الكمية الواردة": "الكمية اللي دخلت فعلا في الشحنة أو الاستلام ده.",
 "أيام التغطية": "كم يوم المخزون الحالي بيكفي على معدل مبيعاتك. رقم تقديري بتتحكم فيه.",
 "أقل مدة صلاحية متبقية مقبولة (شهر)": "أقل صلاحية تقبلها في البضاعة الواردة. اللي أقل منها بيظهرلك تحذير.",
 "المخزون (أعمدة: صنف ومخزون ومبيعات شهرية، بأي اسم أو ترتيب)": "ارفع ملف مخزونك. التطبيق بيتعرف على الأعمدة لوحده وإنت تراجع الربط.",
 "اسم المورد (اختياري)": "اسم المورد صاحب العرض ده. بيساعد التقارير والتفاوض بعدين.",
 "اسمك / شركتك (اختياري)": "اسمك اللي هيظهر في الرسالة. سيبه فاضي لو مش عايز.",
 "الرد قبل (اختياري، مثلا: الخميس)": "آخر معاد تستنى فيه رد المورد. بيتحط في نص الرسالة.",
 "انسخ الرسالة وابعتها للموردين": "الرسالة جاهزة تتنسخ. التطبيق مبيبعتش حاجة — إنت اللي بتبعت بنفسك.",
 "أسابيع التغطية (تقدير، للأصناف اللي كميتها من المبيعات)": "عدد الأسابيع اللي الطلب المقترح بيغطيها. قللها لو الكاش ضيق.",
 "اعرض": "اختار نوع العرض اللي عايز تشوفه من القايمة.",
 "انسخها وابعتها": "انسخ النص وابعته بنفسك من واتس أو أي وسيلة. مفيش إرسال تلقائي.",
 "نسخة نصية للطلب (انسخها وابعتها بنفسك)": "الطلب بصيغة نصية جاهزة للنسخ. إنت اللي بتبعته، مش التطبيق.",
 "التاريخ YYYY-MM-DD (لو سبته فاضي هيتسجل تاريخ النهاردة)": "تاريخ الحركة. سيبه فاضي لو الحركة اتعملت النهاردة.",
 "حد أيام التغطية (تقدير)": "لو مبيعات صنف مش مسجلة، التطبيق يستخدم الرقم ده كتقدير.",
 "مدة التوريد بالأيام": "المورد بياخد كام يوم يوصل بعد الطلب. بتدخل في حساب تنبيه النواقص.",
 "مخزون الأمان بالأيام (تقدير)": "مخزون احتياطي بعدد الأيام ده فوق المتوقع. زوّده للأصناف المهمة.",
 "الصنف": "اسم الصنف المطلوب. اكتبه زي ما هو في ملفك.",
 "الكمية المطلوبة": "الكمية اللي عايز تطلبها أو تسجلها للصنف ده.",
 "السبب (اختياري)": "سبب الحركة (تالف، مرتجع، هدية...). بيفيد في المراجعة بعدين.",
 "فك حجز: اكتب الصنف ثم الباتش بنفس الكتابة": "اكتب الصنف والباتش بالظبط زي ما متسجلين علشان الحجز يتفك صح.",
 "الباتش": "رقم التشغيلة (الباتش) زي ما هو على العبوة أو في سجلك.",
 "اعتبر الهامش ضعيف لو أقل من %": "حدك لضعف الهامش. الأصناف اللي تحته بتظهر في صائد الهامش.",
 "المورد (اختياري)": "اسم المورد اللي الكلام عنه. سيبه فاضي للبحث في الكل.",
 "الكمية": "العدد المطلوب أو المستلم من الصنف.",
 "النوع": "نوع الحركة أو السطر. اختار من القايمة.",
 "غيّر حالة سطر": "اختار السطر اللي عايز تغير حالته من القايمة.",
 "الحالة الجديدة": "الحالة الجديدة للسطر (تم، متأخر، ملغي...).",
 "عرض المورد الأول (إكسيل / PDF / نص واتس)": "ارفع عرض المورد الأول بأي صيغة. التطبيق يقرأه في الذاكرة بس.",
 "عرض المورد التاني (اختياري)": "عرض المورد التاني للمقارنة. سيبه فاضي لو عندك عرض واحد.",
 "عرض المورد التالت (اختياري)": "عرض تالت لو بتقارن 3 موردين مع بعض.",
 "اسم المورد": "اسم المورد اللي جالك الشات أو العرض منه.",
 "الصق هنا": "الصق نص العرض أو الشات هنا زي ما وصلك. التطبيق يقرأه ويحفظه في ملفك.",
 "عروض آخر كام ساعة؟ (صفر = كل العروض)": "قيّد العروض بآخر كام ساعة. صفر يعني كل العروض المسجلة.",
 "ملف الربط من المرة اللي فاتت (روابط.xlsx، سيبه فاضي أول مرة)": "لو عملت ربط قبل كده ارفعه هنا يتبنى عليه. أول مرة سيبه فاضي.",
 "قدّم الأصناف اللي أرخص مورد فيها عليه ملاحظات منك": "علّم هنا لو عايز الأصناف اللي ليك عليها ملاحظات تظهر الأول في المقارنة.",
 "انسخها": "انسخ النص الجاهز. الإرسال دايما بيكون منك إنت.",
 "اسمك / اسم الصيدلية (بيظهر في التوقيع، اختياري)": "الاسم اللي بينزل في توقيع المسودة. اختياري.",
 "المسودة": "نص المسودة. عدّله براحتك — التطبيق مبيبعتش، إنت بتراجع وتبعت.",
 "اسمك / اسم الصيدلية (اختياري)": "اسمك اللي يظهر في الرسالة. سيبه فاضي لو مش عايز.",
 "الموردون المتفق معاهم": "قايمة الموردين اللي اتفقت معاهم في العرض ده.",
 "عرض السعر المتفق عليه (إكسيل، اختياري لو معتمد من فوق)": "ارفع ملف الأسعار المتفق عليها لو موجود بصيغة إكسيل.",
 "اختار الطلب": "اختار الطلب اللي عايز تشوفه أو تعدل عليه من سجل طلباتك.",
 "الكمية المستلمة": "الكمية اللي استلمتها فعلا من الطلب — مش اللي اتطلبت.",
 "البونص المستلم": "قطع البونص اللي جات مع الاستلام. بتدخل في حساب صافي التكلفة.",
 "الصق رد المورد": "الصق رد المورد على تفاوضك. التطبيق يلخصه ويحفظه في ذاكرة المورد.",
 "الأسلوب": "أسلوب صياغة المسودة (رسمي، ودّي، مختصر...). اختار اللي يناسب المورد.",
 "المسودة (راجعها وابعتها بنفسك)": "المسودة جاهزة. راجعها وعدّلها وابعتها بنفسك — التطبيق مبيبعتش.",
 "عدد الأصناف في التقرير": "كام صنف يظهر في التقرير. قلّل الرقم لتقرير أخف.",
 "المسودة — عدّلها براحتك قبل ما تنسخها وتنشرها بنفسك:": "النص الجاهز. عدّل براحتك، انسخ، وانشر بنفسك. مفيش نشر تلقائي.",
 "ملف الصلاحيات (أعمدة: صنف، كمية، تكلفة، صلاحية)": "ارفع ملف تواريخ الصلاحية. التطبيق يتعرف على الأعمدة لوحده.",
 "جرّب ببيانات تجريبية (من غير ملف)": "شغّل الأداة ببيانات وهمية عشان تجربها قبل ما ترفع ملفك.",
 "أظهر اللي صلاحيته تنتهي خلال (شهر)": "حدد المدة بالشهور: الأصناف اللي صلاحيتها جوّه المدة دي بتظهر في التحذير.",
 "الصق شات واتس مع المورد": "الصق الشات زي ما هو. التطبيق يستخرج الأسعار والاتفاقات ويحفظها.",
 "جرّب بشات تجريبي (من غير لصق)": "شغّل القراءة على شات وهمي عشان تشوف النتيجة قبل ما تلصق شات حقيقي.",
 "الصق شات واتس جديد للمورد": "شات جديد مع نفس المورد. بيتحفظ مع ذاكرته القديمة.",
 "باركود أو اسم — اكتب ودوس Enter": "امسح الباركود أو اكتب اسم الصنف ودوس Enter. السطر بيتسجل على طول.",
 "سؤالك": "اسأل بالعربي عن بياناتك: نواقص، أسعار، موردين. الإجابة من ملفك بس وباسم الشيت.",
 "سؤالك العام:": "سؤال عام مش محتاج ملفك (صياغة، شرح، فكرة).",
 "تقريب السعر لأقرب": "الأسعار المحسوبة بتتقرب لأقرب خطوة من دي. اختار اللي يريحك في التعامل.",
 "تكلفة الصنف (ج.م)": "صافي تكلفة الصنف بعد الخصم والبونص. منها بتتحسب أسعار البيع.",
 "اختار حساب تعدّل عليه:": "للأدمن: اختار الحساب اللي عايز تغير باقته أو كلمة سره.",
 "كلمة سر جديدة": "كلمة السر الجديدة للحساب. المستخدم هيدخل بيها من أول مرة جاية.",
 "مدة الاشتراك (يوم)": "عدد أيام الاشتراك. صفر يعني اشتراك مفتوح من غير انتهاء.",
 "الباقة": "باقة الحساب (مجاني، أساسي، كامل). الباقة بتحدد الأدوات المتاحة.",
 "اسم العميل": "للأدمن: اسم العميل صاحب الحساب الجديد.",
 "اسم المستخدم (إنجليزي، من غير مسافات)": "اسم دخول الحساب الجديد بالحروف الإنجليزية من غير مسافات.",
 "كلمة سر أولية": "كلمة سر مؤقتة للحساب الجديد. المستخدم يغيرها أول ما يدخل.",
 "القطاع": "قطاع شغل العميل (صيدلية، مخزن، مستشفى...). بيظبط الحسابات الافتراضية.",
 "مدة الاشتراك بالأيام (0 = مفتوح)": "عدد أيام اشتراك الحساب. صفر يعني مفتوح من غير تاريخ انتهاء.",
 "قطاعي % فوق التكلفة": "نسبة زيادتك على التكلفة للبيع قطاعي. مثال: 15 يعني سعر البيع = التكلفة زائد 15%.",
 "جملة % فوق التكلفة": "نسبة زيادتك على التكلفة للبيع جملة. عادة أقل من القطاعي.",
 "جملة الجملة % فوق التكلفة": "نسبة زيادتك للبيع بالجملة الكبيرة (لموزعين). أقل نسبة عادة.",
 "نقدي % فوق التكلفة": "نسبة زيادتك للبيع نقدي كاش. التقريب بيطبق عليها زي الباقي.",
 "اسم وسيلة النقل": "اسم العربية أو الموتوسيكل زي ما بتحب تناديه. بيظهر في حاسبة الرحلة.",
 "اسم الخط": "اسم خط التوزيع زي ما بتناديه (مثال: خط أبو كبير الخميس). كل المحطات اللي ليها نفس الاسم بتتجمع في خط واحد.",
 "رقم المحطة اللي عايز تمسحها (السطر الأول رقم 1)": "رقم السطر في جدول الخطوط اللي فوق. اكتب 0 لو مش عايز تمسح حاجة.",
 "ملاحظات (اختياري)": "أي حاجة تفيدك عن المحطة زي «بيفتح بعد الضهر». بتظهر في جدول الخطوط بس.",
 "اليوم": "يوم الخط في الأسبوع. المحطة بتظهر في شارة خطوط النهارده لما ييجي يومها.",
 "المندوب": "اسم المندوب المسؤول عن الخط. اختياري، بيظهر في جدول الخطوط.",
 "وسيلة النقل": "عربية أو موتوسيكل الخط. اختياري، بيظهر في جدول الخطوط.",
 "تكلفة الكيلو (ج.م)": "تكلفة الكيلومتر الواحد: بنزين وصيانة واستهلاك مقسومين على الكيلو.",
 "اسم المكان": "اسم المنطقة أو المدينة اللي بتوزع لها.",
 "المسافة من مكانك (كم)": "المسافة بالكيلو من مكانك للمكان ده. حاسبة الرحلة بتستخدمها.",
 "العميل": "اسم عميل البيع (صيدلية أو مخزن بتوزع له). سجّله مرة وبعدين اختاره من القايمة.",
 "القناة": "طريقة البيع: بالمنطقة، بالمندوب، نقدي، أو آجل. الآجل بيتفحص ضد حد ائتمان العميل.",
 "من": "مدينة بداية الرحلة (مكان شراء البضاعة). اخترها من قائمة مدن مصر الجاهزة.",
 "إلى": "مدينة نهاية الرحلة (مكان البيع). المسافة بين المدينتين بتتملى تقريبية وتقدر تعدلها.",
 "المسافة كم (تقدير - عدلها على الواقع)": "مسافة الرحلة بالكيلو. بتتملى تلقائي (تقدير) من جدول المدن — عدلها مرة على الواقع وبتتثبت.",
 "قيمة البضاعة (تكلفة الشراء، ج.م)": "إجمالي تكلفة البضاعة الرايحة في الرحلة من ملفك بعد الخصومات والبونص.",
 "قيمة البيع المتوقعة (ج.م)": "الإجمالي اللي متوقع تبيع بيه بضاعة الرحلة. الحاسبة بتقارنه بكل التكاليف.",
 "تكلفة المندوب (يومية أو عمولة، ج.م)": "تكلفة المندوب للرحلة دي: يومية ثابتة أو عمولتك المحسوبة، بالجنيه.",
 "مصاريف الطريق (تحميل وتفريغ ورسوم، ج.م)": "أي مصاريف طريق تانية: تحميل وتفريغ، كارتة، رسوم.",
 "وسيلة النقل للرحلة": "اختار عربية من اللي سجلتها فوق فتتحسب تكلفتها من تكلفة الكيلو، أو اكتب مبلغ ثابت.",
 "استهلاك العربية (كم/لتر)": "كيلومتر لكل لتر بنزين. سيبه صفر لو تكلفة الكيلو بتاعتك شاملة البنزين.",
 "سعر اللتر (ج.م)": "سعر لتر البنزين الحالي اللي بتحسب بيه.",
 "إجمالي التكاليف الشهرية الثابتة (ج.م)": "مرتبات وإيجار ونفقات ثابتة في الشهر كله — بتوزع نصيب منها على الرحلة (تقدير).",
 "عدد الرحلات في الشهر": "عدد رحلاتك التقريبي في الشهر — التكاليف الثابتة بتتوزع عليه.",
 "مبيعات الشهر المتوقعة (ج.م)": "إجمالي مبيعاتك في الشهر — التكاليف الثابتة بتوزع بنسبة قيمة الرحلة منها.",
    "اختار سطر الاستلام للفحص": "كل استلام جديد بيظهر هنا «لم يُفحص». اختار السطر اللي هتفحصه.",
    "الصنف مبرد (سلسلة تبريد 2-8)؟": "الأصناف المبردة (زي الانسولين واللقاحات) لازم تتحفظ 2-8 درجة. لو مش متأكد سيبها «مش متأكد» ومش هنفترض.",
    "سجّلت قراءة حرارة": "علّم لو قست حرارة الشحنة بالترمومتر عند الاستلام — مطلوبة للأصناف المبردة.",
    "درجة الحرارة عند الاستلام (°م)": "قراءة ترمومتر الشحنة وقت الاستلام. النطاق المقبول للمبرد 2-8 درجة، وخارجه حجر.",
    "فيه تلف أو كسر ظاهر": "علّم لو فيه عبوات مكسورة أو مبلولة أو بايظة شكلًا — بتروح حجر لحد قرارك.",
    "ملاحظات الفحص (اختياري)": "أي ملاحظة على الاستلام (نقص عبوات، غلاف مختلف...) بتتحفظ في سجل الاستلام.",
    "أرفض الاستلام ده نهائيًا (رجعة للمورد)": "الرفض النهائي بيشيل الكمية من الرصيد وبيسجلها مرفوضة — رتّب الرجعة مع المورد.",
    "نوع وسيلة النقل": "اختار نوع العربية عشان نقدّر تكاليفها من صيانة وكاوتش واستهلاك قيمة لو مفيش تكلفة كيلو مسجلة.",
    "نوع العربية (للتقدير)": "نوع وسيلة النقل لما ميكونش فيه عربية مسجلة — بنقدّر منه الصيانة والكاوتش والاستهلاك. كل التقديرات معلّمة وتقدر تعدلها.",
    "طريقة الحساب": "الوضع السهل يسأل 4 أسئلة بس والباقي بقيم مقترحة تقدر تعدلها. المتقدم يفتح كل تفاصيل التكاليف.",
    "سعر لتر البنزين النهارده (ج.م)": "اكتب سعر اللتر الحقيقي من محطة البنزين — مفيش مصدر مجاني موثوق بيتجدد، فمش بنقترحه.",
    "يومية السائق (ج.م)": "يومية أو أجر السائق في الرحلة دي، لو فيه سائق غيرك.",
    "نسبة الفاقد والمرتجعات المتوقعة (%)": "نسبة تقديرية من قيمة البضاعة للتالف والمرتجعات — المعتاد 1 إلى 3% والقيمة المبدئية 1% تقدير.",
    "أجل التحصيل (أيام)": "عدد الأيام اللي فلوس البيع بتوصلك بعدها. التأخير ليه تكلفة رأس مال.",
    "تكلفة رأس المال الشهرية (%) - تقدير": "تكلفة الفلوس اللي بتصرفها وتستنى ترجعها (فايدة أو فرصة) — المبدئي 2% شهري تقدير، عدله على واقعك.",
    "استهلاك العربية (كم/لتر)": "كم كيلو بتمشيه العربية باللتر الواحد. لو سيبته صفر بنستخدم تقدير نوع العربية.",
    "سعر اللتر (ج.م)": "اكتب سعر اللتر الحقيقي من محطة البنزين — مفيش مصدر مجاني موثوق بيتجدد، فمش بنقترحه.",
 "المكسب المطلوب من الرحلة (ج.م)": "أقل مكسب تقبله من الرحلة. سعر التعادل بيضيفه على التكاليف.",
 "تكلفة العربية (مبلغ ثابت، ج.م)": "تكلفة عربية الرحلة كمبلغ ثابت لو مش مسجلها في وسائل النقل فوق.",
 "طريقة التوزيع": "إزاي يتوزع نصيب التكاليف الثابتة على الرحلة: على عدد الرحلات في الشهر، أو على نسبة قيمة الرحلة من مبيعات الشهر. الاتنين تقدير.",
 "سعر البيع": "سعر القطعة اللي بتبيع بيها قبل الخصم. التطبيق يحذرك لو تحت تكلفتك المسجلة.",
 "الخصم %": "خصم على سطر الفاتورة. لو أكبر من سقف المندوب هيظهر تحذير.",
 "تكلفة الوحدة": "تكلفة شراء القطعة. بتتملى لوحدها من آخر شراء مسجل لو موجود، وعدّلها براحتك.",
 "حد الائتمان (ج.م)": "أقصى مبلغ آجل مسموح للعميل ده. صفر يعني نقدي بس، ممنوع آجل.",
 "ملاحظة (اختياري)": "أي ملاحظة على السطر بتفيدك في المراجعة.",
}

import json as _json
try:
    _cmp.html("<script>(function(){try{var P=window.parent,D=P.document,T=" + _json.dumps(_TIPS, ensure_ascii=False) + ",F=" + _json.dumps(_FTIPS, ensure_ascii=False) + ";P.__pharmaTips=T;P.__pharmaFieldTips=F;"
      "if(!P.__pharmaTipInit2){P.__pharmaTipInit2=1;var b=D.getElementById('ph-tip');if(!b){b=D.createElement('div');b.id='ph-tip';D.body.appendChild(b)}b.style.cssText='position:fixed;z-index:99999;max-width:300px;background:#0f3d3e;color:#fff;padding:8px 10px;border-radius:8px;font:13px Cairo,sans-serif;line-height:1.6;direction:rtl;display:none;pointer-events:none;box-shadow:0 4px 14px rgba(0,0,0,.3)';"
      "function nz(t){return (t||'').replace(/[^\\u0600-\\u06FFA-Za-z0-9 ]/g,'').trim()}"
      "function nmap(M){var R={},k;for(k in M){R[nz(k)]=M[k]}return R}var TN=nmap(T),FN=nmap(F);"\
      "function mt(t,M){if(M[t])return M[t];for(var k in M){if(t===k||(t.length>3&&t.indexOf(k)===0))return M[k]}return null}"
      "function find(el){if(!el||!el.closest)return null;var n=el.closest('button,[role=tab],[role=button]');if(n){var m=mt(nz(n.innerText),TN);if(m)return m}"
      "var c=el.closest('[data-testid=stTextInput],[data-testid=stNumberInput],[data-testid=stSelectbox],[data-testid=stTextArea],[data-testid=stFileUploader],[data-testid=stDateInput],[data-testid=stSlider],[data-testid=stRadio],[data-testid=stMultiSelect],[data-testid=stCheckbox],[data-testid=stTimeInput]');"
      "if(c){var l=c.querySelector('label');var m2=mt(nz(l?l.innerText:c.innerText),FN);if(m2)return m2}return null}"
      "function show(e,x,y){var m=find(e.target);if(!m){b.style.display='none';return}b.textContent=m;b.style.display='block';var w=b.offsetWidth;b.style.left=Math.max(8,Math.min(P.innerWidth-w-8,x-w/2))+'px';b.style.top=Math.min(P.innerHeight-b.offsetHeight-8,y+18)+'px'}"
      "D.addEventListener('mouseover',function(e){show(e,e.clientX,e.clientY)});D.addEventListener('mouseout',function(){b.style.display='none'});"
      "var tm;D.addEventListener('touchstart',function(e){var t=e.touches[0],tg=e.target;tm=setTimeout(function(){show({target:tg},t.clientX,t.clientY);setTimeout(function(){b.style.display='none'},5000)},500)},{passive:true});"
      "D.addEventListener('touchend',function(){clearTimeout(tm)});D.addEventListener('touchmove',function(){clearTimeout(tm)});}"
      "}catch(e){}})();</script>", height=0)
except Exception: pass

try:
    _cmp.html("<script>(function(){try{var P=window.parent,D=P.document;if(P.__pharmaA11y)return;P.__pharmaA11y=1;"
      "function fix(){try{var m=D.querySelector('[data-testid=stMain]');if(m&&!m.getAttribute('role'))m.setAttribute('role','main');"
      "var n=D.querySelector('.st-key-topnav');if(n){n.setAttribute('role','navigation');n.setAttribute('aria-label','أقسام التطبيق');"
      "n.querySelectorAll('button').forEach(function(b){var p=(b.getAttribute('data-testid')||'').indexOf('primary')>-1||b.getAttribute('kind')==='primary';if(p)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')})}"
      "D.querySelectorAll('[data-testid=stPills] button').forEach(function(b){if(b.getAttribute('aria-checked')==='true'||b.getAttribute('aria-pressed')==='true')b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')})}catch(e){}}"
      "var t;new MutationObserver(function(){clearTimeout(t);t=setTimeout(fix,150)}).observe(D.body,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-checked','aria-pressed','data-testid']});fix();"
      "}catch(e){}})();</script>", height=0)
except Exception: pass

def _tip_for(label):
    import re as _re
    t = _re.sub(r"[^\u0600-\u06FFA-Za-z0-9 ]", "", str(label or "")).strip()
    if t in _TIPS: return _TIPS[t]
    for k, v in _TIPS.items():
        if len(t) > 3 and t.startswith(k): return v
    return ""
def _tipcap(label):
    """v157: visible help line under a section/pill. Plain text, so it works on touch and with no hover."""
    _t = _tip_for(label)
    if _t: st.caption("ℹ️ " + _t)
_bc1,_bc2 = st.columns([1,11])
with _bc1:
    try:
        import os as _os
        st.image(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "icon_180.png"), width=72)
    except Exception: pass
with _bc2:
    st.markdown('<p class="brand">مساعد الصيدلي</p><p class="brand-sub">أداة المشتريات والأسعار لصيدليتك - بياناتك ليك، والحفظ السحابي اختياري</p>', unsafe_allow_html=True)
try:
    _app_pw = str(st.secrets.get("app_password", "") or "")
except Exception:
    _app_pw = ""
# ---------- v71: بوابة دخول كاملة (حسابات حقيقية + إنشاء حساب + استرجاع + دخول أدمن) ----------
def _clear_user_data_keys():
    """v77: مسح كل بيانات المستخدم من الجلسة (الذاكرة) — بتتنده عند الخروج وتبديل الحساب
    عشان بيانات حساب متظهرش لحساب تاني على نفس الجهاز/الجلسة."""
    _n0 = st.session_state.get("up_n", 0)
    for _k in list(st.session_state.keys()):
        if _k.startswith("mydata_") or (_k.startswith("up_") and _k != "up_n"):
            st.session_state.pop(_k, None)
    st.session_state["up_n"] = _n0 + 1  # v77: مفتاح رفع جديد = الملف القديم مبيرجعش

def _cairo_hm():
    """الساعة بتوقيت القاهرة (السيرفر بيشتغل UTC)."""
    import datetime as _dz
    try:
        from zoneinfo import ZoneInfo as _ZI
        return _dz.datetime.now(_ZI("Africa/Cairo")).strftime("%H:%M")
    except Exception:
        return (_dz.datetime.utcnow() + _dz.timedelta(hours=2)).strftime("%H:%M")

def _cairo_str(iso):
    """يحوّل وقت ISO (UTC) من السيرفر لتوقيت القاهرة بصيغة YYYY-MM-DD HH:MM."""
    import datetime as _dz
    try:
        _d = _dz.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
        if _d.tzinfo is None:
            _d = _d.replace(tzinfo=_dz.timezone.utc)
        try:
            from zoneinfo import ZoneInfo as _ZI
            _d = _d.astimezone(_ZI("Africa/Cairo"))
        except Exception:
            _d = _d + _dz.timedelta(hours=2)
        return _d.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return str(iso)[:16].replace("T", " ")

def _do_logout():
    try:
        _lu_, _lk_ = sb_config(st.secrets.get)
        if _lu_ and st.session_state.get("cloud_token"):
            rpc_logout(_lu_, _lk_, st.session_state.get("cloud_token"))
    except Exception:
        pass
    _clear_user_data_keys()
    for _k in ("gate_ok", "admin_ok", "admin_h", "restore_banner", "cloud_token", "cloud_user", "cloud_row", "user_name", "cloud_autoload_done", "cloud_autoload_note"):  # v185: عشان الدخول اللي بعده يحمّل النسخة تلقائيًا تاني
        st.session_state.pop(_k, None)

def _cloud_health():
    """فحص اتصال السحابة مرة واحدة في الجلسة (v72). True/False، أو None لو مفيش سحابة متظبطة.
    لما الاتصال شغال بيحدّث مخزن الحسابات المشترك كمان."""
    if "cloud_health" in st.session_state:
        return st.session_state["cloud_health"]
    try:
        _u, _k = sb_config(st.secrets.get)
    except Exception:
        _u = _k = None
    if not _u:
        st.session_state["cloud_health"] = None
        return None
    try:
        st.session_state["cloud_health"] = bool(rpc_ping(_u, _k))
    except Exception:
        st.session_state["cloud_health"] = False
    return st.session_state["cloud_health"]

def _open_reset_requests():
    """أسماء الحسابات اللي ليها طلبات إعادة تعيين مفتوحة (من المخزن المشترك)."""
    try:
        _st_ = st.session_state.get("acc_store") or {}
        return [r["username"] for r in _st_.get("reset_requests", [])]
    except Exception:
        return []

_VB_TXT = "✨ نسخة 187 - حفظ أخف وبيوصل كامل"
def _vb():
    return ("<span class='hero-badge'>"+_VB_TXT+"</span>") if st.session_state.get('admin_ok') else "<span class='hero-badge'>✨ مساعد الصيدلي</span>"

def _entrance_screen():
    """بوابة التطبيق: دخول بحساب / إنشاء حساب / استرجاع بيانات / دخول أدمن. كلمة سر واحدة للكل خلاص مفيش."""
    st.markdown("""<div class='hero'>@@VB@@
<h1>مساعد الصيدلي</h1>
<p>مشتريات صيدليتك في مكان واحد: المخزون، العروض، المقارنة، والأسعار. الملف بتشيله إنت من جهازك وبيتعالج في ذاكرة جلستك على سيرفر التطبيق، ومبيتخزنش هناك. التخزين السحابي اختياري وبتفتحه إنت.</p>
</div>""".replace("@@VB@@", _vb()), unsafe_allow_html=True)
    _sb_url, _sb_key = sb_config(st.secrets.get)
    if st.session_state.pop("acc_deleted_msg", False):
        st.success("اتمسح حسابك ونسختك من السيرفر نهائيًا ✅")
    _t1, _t2, _t3 = st.tabs(["🔑 تسجيل الدخول", "🆕 حساب جديد", "❓ نسيت بياناتك"])
    with _t1:
        with st.form("login_form"):
            _lu = st.text_input("اسم المستخدم", key="login_u")
            _lp = st.text_input("كلمة السر", type="password", key="login_p")
            _go = st.form_submit_button("دخول", use_container_width=True, type="primary")
        st.caption("الحساب بيحفظ اسمك وكلمة السر بس. بيانات صيدليتك (بياناتي.xlsx) بتفضل عندك، ومش بتتخزن على السيرفر إلا لو فتحت الحفظ السحابي بنفسك من صفحة «بياناتي».")
        if _go:
            if not _sb_url:
                st.error("خدمة الحسابات مش متاحة دلوقتي — جرّب بعد شوية.")
            else:
                _res, _err = rpc_login(_sb_url, _sb_key, _lu, _lp)
                if _res is None:
                    st.error(_err)
                else:
                    _u = (_lu or "").strip().lower()
                    if st.session_state.get("cloud_user") != _u:
                        _clear_user_data_keys()  # v77: تبديل حساب = مسح بيانات الحساب السابق من الذاكرة
                    st.session_state["gate_ok"] = True
                    st.session_state["cloud_user"] = _u
                    st.session_state["cloud_token"] = _res["token"]
                    st.session_state["user_name"] = _res.get("name") or _u
                    _row0, _ = user_data_load(_sb_url, _sb_key, _res["token"])
                    st.session_state["cloud_row"] = _row0
                    st.rerun()
        st.caption("أول مرة هنا؟ اعمل حساب من تبويب «حساب جديد» — مجاني وبيتعمل في ثواني.")
    with _t2:
        with st.form("signup_form"):
            _sn = st.text_input("الاسم (بيظهر في حسابك)", key="su_name")
            _su = st.text_input("اسم المستخدم (من غير مسافات، 3 حروف على الأقل)", key="su_user")
            _sp1 = st.text_input("كلمة السر (12 حرف على الأقل، ومش كلمة شائعة)", type="password", key="su_p1")
            _sp2 = st.text_input("تأكيد كلمة السر", type="password", key="su_p2")
            _mk = st.form_submit_button("إنشاء الحساب", use_container_width=True, type="primary")
        if _mk:
            if _sp1 != _sp2:
                st.error("كلمة السر وتأكيدها مش متطابقين — اكتبهم تاني.")
            elif not _sb_url:
                st.error("خدمة الحسابات مش متاحة دلوقتي — جرّب بعد شوية.")
            else:
                _ok, _msg = rpc_signup(_sb_url, _sb_key, _su, _sn, _sp1)
                if _ok:
                    st.success(_msg + " دلوقتي سجّل دخول من تبويب «تسجيل الدخول».")
                else:
                    st.error(_msg)
        st.caption("ملفك بيفضل عندك — الحساب بيفتح ليك التطبيق وبيشغّل ☁️ الحفظ السحابي الاختياري بتاعك.")
    with _t3:
        st.caption("اختار اللي نسيته بالظبط:")
        _mode = st.radio("اللي نسيته", ["نسيت كلمة السر", "نسيت اسم المستخدم"], key="fp_mode", horizontal=True, label_visibility="collapsed")
        if _mode == "نسيت اسم المستخدم":
            with st.form("fu_form"):
                _fn = st.text_input("اكتب اسمك زي ما اتسجلت بيه بالظبط", key="fu_name")
                _fgo = st.form_submit_button("دوّر على حسابي", use_container_width=True, type="primary")
            if _fgo:
                if not _sb_url:
                    st.error("خدمة الحسابات مش متاحة دلوقتي — جرّب بعد شوية.")
                else:
                    _hits, _err = rpc_find_by_name(_sb_url, _sb_key, _fn)
                    if _hits is None:
                        st.error(_err)
                        _hits = []
                    else:
                        if len(_hits) == 1:
                            st.success("لقينا حسابك ✅ اسم المستخدم بتاعك: @" + _hits[0])
                            st.caption("لو ناسي كلمة السر كمان، ارجع لاختيار «نسيت كلمة السر» فوق.")
                        elif len(_hits) > 1:
                            st.info("فيه أكتر من حساب بنفس الاسم — كلم الأدمن يظبطلك حسابك.")
                        else:
                            st.error("مفيش حساب بالاسم ده — اتأكد من الإملاء زي ما اتسجلت بيه، أو اعمل حساب جديد.")
        else:
            with st.form("fp_form"):
                _fu = st.text_input("اسم المستخدم", key="fp_user")
                _fgo2 = st.form_submit_button("سجّل طلب إعادة تعيين كلمة السر", use_container_width=True, type="primary")
            if _fgo2:
                if not _sb_url:
                    st.error("خدمة الحسابات مش متاحة دلوقتي — جرّب بعد شوية.")
                else:
                    _ok, _e3 = rpc_request_reset(_sb_url, _sb_key, _fu)
                    if not _ok:
                        st.error("الطلب ماتسجّلش على السيرفر: " + (_e3 or "") + " — جرّب تاني.")
                    else:
                        if _ok:
                            st.success("لو الحساب ده موجود، الطلب اتسجّل ✅ وبيظهر للأدمن فورًا في صفحة «الحسابات والاشتراكات» يجهزلك كلمة سر جديدة.")
                        st.caption("لو إنت الأدمن ونسيت كلمة سر حسابك الشخصي: ادخل بمدخل الأدمن الخاص بيك وغيّرها بنفسك من صفحة الحسابات.")
    if _app_pw and ("a" in st.query_params):
        with st.expander("🔐️ دخول الأدمن"):
            with st.form("admin_form"):
                _ap = st.text_input("كلمة سر الأدمن", type="password", key="admin_pw_in")
                _ago = st.form_submit_button("دخول كأدمن", use_container_width=True)
            if _ago:
                if _ap == _app_pw:
                    _ah_ = admin_hash(_ap)
                    try:
                        _bu_, _bk_ = sb_config(st.secrets.get)
                        if _bu_:
                            admin_bootstrap(_bu_, _bk_, _ah_)
                    except Exception:
                        pass
                    st.session_state["admin_h"] = _ah_
                    st.session_state["gate_ok"] = True
                    st.session_state["admin_ok"] = True
                    st.rerun()
                else:
                    st.error("كلمة سر الأدمن غلط.")
    st.info("🔒 الملف بيتعالج في ذاكرة جلستك على سيرفر التطبيق ومبيتخزنش هناك، ومبيتبعتش لأي طرف تاني. الحساب بيفتح التطبيق وبيشغّل ☁️ الحفظ السحابي الاختياري بتاعك.")

if not st.session_state.get("gate_ok"):
    _entrance_screen()
    st.stop()
st.caption("الملفات بتتعالج في الذاكرة بس ومبتتخزنش. استخدم بيانات تجريبية لحد ما تتأكد.")
st.caption("اختار الأداة من الرئيسية — كل الأدوات مربوطة ببعضها من ملف بياناتي الواحد.")

@st.cache_data
def _load_drug_dict():
    try:
        return extend_aliases(pd.read_csv("drugs_dict.csv"))
    except Exception:
        return 0
_nd = _load_drug_dict()
if _nd: st.caption(f"الربط التلقائي شغال بقاموس {_nd:,} دواء مصري (عربي/إنجليزي). مصدر القاموس: eg-drugs — CC BY 4.0.")


FIELDS_AR = {"item": "الصنف", "stock": "المخزون / الكمية", "monthly_sales": "مبيعات الشهر",
             "expiry": "تاريخ الصلاحية", "cost": "تكلفة الوحدة"}

# ---------- v45: أوامر الجداول المكتوبة + طبقة "تفكر قبلك" + شارة الباتش/الصلاحية ----------
def table_actions(df, key, label="الجدول"):
    """شريط أوامر مكتوب فوق أي جدول: بحث، تنزيل Excel، عرض مكبّر. يرجع DataFrame بعد الفلترة."""
    import io as _io
    _c1, _c2, _c3 = st.columns([3, 1, 1])
    with _c1:
        _q = st.text_input("🔍 ابحث جوّه " + label + " (اكتب أي جزء)", key=f"ta_q_{key}")
    out = df
    if _q:
        _m = pd.Series(False, index=df.index)
        for _c in df.columns:
            _m = _m | df[_c].astype(str).str.contains(str(_q), case=False, na=False)
        out = df[_m]
        st.caption(f"نتايج البحث: {len(out)} من {len(df)}")
    with _c2:
        _b = _io.BytesIO()
        with pd.ExcelWriter(_b, engine="openpyxl") as _xw:
            out.to_excel(_xw, index=False, sheet_name="data")
        st.download_button("⬇️ نزّل Excel", _b.getvalue(), file_name=f"{label}.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           key=f"ta_dl_{key}", use_container_width=True, help="بيحمّل الجدول اللي قدامك كملف إكسيل على جهازك")
    with _c3:
        if st.button("🖥️ اعرض مكبّر", key=f"ta_big_{key}", use_container_width=True,
                     help="يفتح الجدول كبير تحت في نفس الصفحة"):
            st.session_state[f"ta_showbig_{key}"] = not st.session_state.get(f"ta_showbig_{key}")
    if st.session_state.get(f"ta_showbig_{key}"):
        st.caption(_TBL_HINT)
        st.dataframe(out, use_container_width=True, height=560)
    return out

def _norm_ar(s):
    return re.sub(r"[أإآ]", "ا", re.sub(r"[ةه]$", "ه", str(s).strip())).lower()

def expiry_badge(item_name):
    """شارة الباتش/الصلاحية تظهر تلقائي جنب اسم الصنف في أي شاشة. ترجع '' لو مفيش بيانات."""
    try:
        _bt = st.session_state.get("mydata_batches")
        if _bt is None or _bt.empty or "الصنف" not in _bt.columns:
            return ""
        _t = _norm_ar(item_name)
        _hit = _bt[_bt["الصنف"].astype(str).map(_norm_ar).str.contains(_t, na=False)]
        if _hit.empty:
            return ""
        _d = pd.to_datetime(_hit["تاريخ انتهاء الصلاحية"], errors="coerce").dropna()
        if not _d.empty:
            _days = int((_d.min() - pd.Timestamp.now()).days)
            if _days < 0:
                return " ⛔ منتهي الصلاحية"
            if _days <= 90:
                return f" ⚠ صلاحية قريبة ({_days} يوم)"
            return f" 📅 صلاحية {_d.min().strftime('%Y-%m')}"
    except Exception:
        pass
    return ""

def _qty_col(df):
    """عمود الكمية الفعلي في شيت المخزون (يتسامح مع التسميتين)."""
    if df is None: return None
    for c in ("الكمية", "المخزون / الكمية", "المخزون"):
        if c in df.columns: return c
    return None


def stagnation_alert(stock, slow_months=6):
    """Items with stock but no/very slow sales. Fail-closed: unknown monthly sales are never flagged."""
    if stock is None or len(stock) == 0:
        return pd.DataFrame()
    try:
        g = guess_columns(list(stock.columns), ["item", "monthly_sales", "stock"])
    except Exception:
        return pd.DataFrame()
    if not all(k in g for k in ("item", "monthly_sales", "stock")):
        return pd.DataFrame()
    d = pd.DataFrame({"item": stock[g["item"]], "q": stock[g["stock"]].map(num), "m": stock[g["monthly_sales"]].map(num)})
    rows = []
    for _, r in d.iterrows():
        q, m = r["q"], r["m"]
        if pd.isna(q) or pd.isna(m) or q <= 0 or not str(r["item"]).strip():
            continue
        if m <= 0:
            rows.append({"الصنف": r["item"], "المخزون": q, "مبيعات الشهر": m, "يكفي (شهر)": None, "الحالة": "❄ راكد: مفيش مبيعات", "_k": 1e9})
        elif q / m >= slow_months:
            rows.append({"الصنف": r["item"], "المخزون": q, "مبيعات الشهر": m, "يكفي (شهر)": round(q / m, 1), "الحالة": "🐢 بطيء: مخزون زيادة", "_k": q / m})
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).sort_values("_k", ascending=False).drop(columns="_k").reset_index(drop=True)


def morning_dashboard():
    """🌅 لوحة المتابعة على الرئيسية: أهم أرقام النهاردة من ملفه + زرار يوصله للقسم.
    محلي 100%، ميعرضش حاجة من غير بيانات، وكل رقم معروض زي ما هو (وصف مش توصية)."""
    _ms = st.session_state.get("mydata_stock")
    _bt = st.session_state.get("mydata_batches")
    _hist = _md_lazy("history")
    _has = any(x is not None and hasattr(x, "__len__") and len(x)
               for x in (_ms, _bt, _hist))
    if not _has:
        return
    try:
        _low = None
        if _ms is not None and not _ms.empty and "الصنف" in _ms.columns and _qty_col(_ms):
            _q = _pn(_ms[_qty_col(_ms)], errors="coerce")
            _m = _pn(_ms.get("مبيعات الشهر"), errors="coerce")
            _low = int(((_m > 0) & (_q / _m * 30 <= 14)).sum())
        _soon = None
        if _bt is not None and not _bt.empty and "تاريخ انتهاء الصلاحية" in _bt.columns:
            _d = pd.to_datetime(_bt["تاريخ انتهاء الصلاحية"], errors="coerce")
            _soon = int((_d.notna() & (_d <= pd.Timestamp.now() + pd.DateOffset(days=90))).sum())
        _chg = None
        if _hist is not None and not _hist.empty:
            _ps = price_history_summary(_hist)
            if "التغير عن السابق %" in _ps.columns:
                _chg = int((_ps["التغير عن السابق %"].fillna(0) != 0).sum())
        _apn = None
        _ap = fix_approved(st.session_state.get("mydata_approved"))
        if not _ap.empty and "تاريخ السريان" in _ap.columns:
            _ad = pd.to_datetime(_ap["تاريخ السريان"], errors="coerce")
            _apn = int((_ad.notna() & (_ad <= pd.Timestamp.now() + pd.DateOffset(days=30))).sum())
        _sgn = None
        try:
            if _ms is not None and len(_ms):
                _sgd = stagnation_alert(_ms)
                _sgn = int(len(_sgd))
        except Exception:
            _sgn = None
        st.markdown("**🌅 لوحة المتابعة — أهم حاجة النهاردة**")
        _prio = []
        if _soon:
            _prio.append((f"⚠ ابدأ بـ{_soon} تشغيلة قربت تنتهي خلال 90 يوم: ارجعها أو اعمل عليها عرض قبل ما تقع", "stock", "↩️ المرتجعات"))
        if _low:
            _prio.append((f"📉 {_low} صنف مخزونه يكفي 14 يوم أو أقل: راجع الطلب المقترح", "stock", "📝 الطلب المقترح"))
        if _chg:
            _prio.append((f"💹 {_chg} صنف سعره اتغيّر في عروضك: راجعهم قبل ما تطلب", "tools", "💹 تغيرات الأسعار"))
        if _sgn:
            _prio.append((f"❄ {_sgn} صنف راكد أو بطيء: ماتطلبهمش تاني وفكّر في تصفيتهم", "stock", "❄ الراكد"))
        if _prio:
            _ptxt, _ppage, _psub = _prio[0]
            with st.container(border=True):
                st.markdown("**🎯 ابدأ من هنا**")
                st.markdown(_ptxt)
                if len(_prio) > 1:
                    st.caption("وبعده: " + " · ".join(p[2] for p in _prio[1:]))
                def _go_prio(_p=_ppage, _sb=_psub):
                    st.session_state["stock_sub" if _p == "stock" else "tools_sub"] = _sb
                    _go(_p)
                st.button("افتحه دلوقتي ←", key="dash_prio_go", use_container_width=True, on_click=_go_prio, help="يفتح الصفحة دي على طول")
        _fmt = lambda v: "—" if v is None else (f"{v}" if v else "0 ✅")
        _c1, _c2, _c3, _c4 = st.columns(4)
        with _c1:
            st.metric("📉 نواقص محتملة", _fmt(_low), help="عدد الأصناف اللي مخزونها مش هيكفي لحد ما يوصل الطلب الجاي")
            st.button("📦 المخزون والتنبيه", key="dash_stock", use_container_width=True, on_click=_go, args=("stock",), help="يفتح صفحة المخزون: أرصدة الأصناف وتنبيهات النواقص")
        with _c2:
            st.metric("⚠ قربت تخلص (90 يوم)", _fmt(_soon), help="أصناف مبيعاتها أعلى من مخزونها خلال 90 يوم — راجعها في الطلب الجاي")
            st.button("↩️ المرتجعات", key="dash_exp", use_container_width=True, on_click=_go, args=("stock",), help="يفتح صفحة المرتجعات والنواقص")
        with _c3:
            st.metric("💹 أسعار اتغيرت", _fmt(_chg), help="أصناف سعرها اتغير عن آخر مرة سجلتها")
            st.button("💹 تغيرات الأسعار", key="dash_chg", use_container_width=True, on_click=_go, args=("tools",), help="يفتح صفحة متابعة تغيّر أسعار الموردين")
        with _c4:
            st.metric("✅ تغييرات معتمدة سارية", _fmt(_apn), help="تغييرات الأسعار اللي اعتمدتها وشغالة دلوقتي")
            st.button("📡 رادار الأسعار", key="dash_ap", use_container_width=True, on_click=_go, args=("tools",), help="يفتح رادار الأسعار: بيرصد الأصناف وأسعارها من ملفاتك")
        _rvn = None
        _rv = st.session_state.get("mydata_recv")
        if _rv is not None and not _rv.empty and "التاريخ" in _rv.columns:
            _rd = _pdt(_rv["التاريخ"])
            _rvn = int((_rd.notna() & (_rd >= pd.Timestamp.now() - pd.Timedelta(days=7))).sum())
        _rzn = None
        _rz = st.session_state.get("mydata_reasons")
        if _rz is not None and not _rz.empty:
            _rzn = int(len(_rz))
        if _rvn is not None or _rzn is not None:
            _c5, _c6 = st.columns(2)
            with _c5:
                st.metric("📥 استلام آخر 7 أيام", _fmt(_rvn), help="عدد الاستلامات المسجلة في آخر أسبوع")
                st.button("📥 استلام سريع", key="dash_recv", use_container_width=True, on_click=_go, args=("receive",), help="يسجّل وصول بضاعة للمخزون بسرعة")
            with _c6:
                st.metric("💡 أسباب قرار مسجلة", _fmt(_rzn), help="قراراتك المسجلة بسببها — تفيدك تراجع ليه أخدت كل قرار")
                st.button("💬 اسأل التطبيق", key="dash_ask", use_container_width=True, on_click=_go, args=("ask",), help="اسأل سؤال عن أرقامك والتطبيق يجاوب من بياناتك")
        if _sgn is not None:
            _c7, _c8 = st.columns(2)
            with _c7:
                st.metric("❄ راكد / بطيء", _fmt(_sgn), help="أصناف مبيعاتها قليلة جدًا مقارنة بمخزونها")
                def _go_sg():
                    st.session_state["stock_sub"] = "❄ الراكد"
                    _go("stock")
                st.button("❄ الراكد", key="dash_stag", use_container_width=True, on_click=_go_sg, help="يعرض الأصناف الراكدة اللي مبتتباعش")
        st.caption("الأرقام دي من ملفك إنت: وصف للي موجود، مش توصية شراء.")
    except Exception:
        pass

def think_ahead(context_item=None, page=None):
    """طبقة 'تفكر قبلك': تقرأ إشارات أرقامه المحلية وتعرض الاقتراح في مكانه. محلي 100%."""
    notes = []
    try:
        if context_item:
            _t = _norm_ar(context_item)
            _ms = st.session_state.get("mydata_stock")
            if _ms is not None and not _ms.empty and "الصنف" in _ms.columns:
                _hit = _ms[_ms["الصنف"].astype(str).map(_norm_ar).str.contains(_t, na=False)]
                if not _hit.empty:
                    _r = _hit.iloc[0]
                    _q = _pn(_r.get(_qty_col(_ms)), errors="coerce") if _qty_col(_ms) else None
                    _m = _pn(_r.get("مبيعات الشهر"), errors="coerce")
                    if _q is not None and pd.notna(_q) and pd.notna(_m) and _m > 0 and _q / _m * 30 <= 14:
                        notes.append(f"📉 **{_r['الصنف']}**: مخزونه يكفي حوالي {int(_q/_m*30)} يوم بس — يتحط في الطلب المقترح")
            _bd = expiry_badge(context_item)
            if "⚠" in _bd or "⛔" in _bd:
                notes.append(f"📅 **{context_item}**:{_bd} — راجعه في المخزون قبل ما تطلب")
            _hist = _md_lazy("history")
            if _hist is not None and not _hist.empty and "الصنف" in _hist.columns:
                _hh = _hist[_hist["الصنف"].astype(str).map(_norm_ar).str.contains(_t, na=False)]
                if not _hh.empty:
                    _net = _pn(_hh.get("الصافي"), errors="coerce")
                    if _net.notna().any():
                        _i = _net.idxmin()
                        _sup = _hh.loc[_i].get("المورد", "")
                        _v = _hh.loc[_i].get("الصافي", "")
                        notes.append(f"💰 **{context_item}**: أقل صافي شفته في عروضك {_v} عند **{_sup}** — قارنه بالعرض الحالي")
        elif page == "offers":
            _hist = _md_lazy("history")
            if _hist is not None and not _hist.empty:
                _ps = price_history_summary(_hist)
                if "التغير عن السابق %" in _ps.columns:
                    _nc = int((_ps["التغير عن السابق %"].fillna(0) != 0).sum())
                    if _nc:
                        notes.append(f"💹 في **{_nc}** صنف اتغيّر سعرهم في سجل عروضك — راجع «تغيرات الأسعار» في الأدوات قبل ما تقرر")
        elif page == "home":
            _ms = st.session_state.get("mydata_stock")
            if _ms is not None and not _ms.empty and "الصنف" in _ms.columns and _qty_col(_ms):
                _q = _pn(_ms[_qty_col(_ms)], errors="coerce")
                _m = _pn(_ms.get("مبيعات الشهر"), errors="coerce")
                _low = int(((_m > 0) & (_q / _m * 30 <= 14)).sum())
                if _low:
                    notes.append(f"📉 في **{_low}** صنف مخزونهم يكفي أقل من أسبوعين — افتح «المخزون والتنبيه»")
            for _ic, _tx in anticipation_notes(st.session_state.get("mydata_stock"),
                                               _md_lazy("history"),
                                               st.session_state.get("mydata_batches"))[:2]:
                notes.append(f"{_ic} {_tx}")
            _bt = st.session_state.get("mydata_batches")
            if _bt is not None and not _bt.empty and "تاريخ انتهاء الصلاحية" in _bt.columns:
                _d = pd.to_datetime(_bt["تاريخ انتهاء الصلاحية"], errors="coerce")
                _soon = int((_d.notna() & (_d <= pd.Timestamp.now() + pd.DateOffset(days=90))).sum())
                if _soon:
                    notes.append(f"⚠ في **{_soon}** تشغيلة صلاحيتها خلال 90 يوم — افتح «المرتجعات»")
        elif page == "data":
            if st.session_state.get("mydata_stock") is None:
                notes.append("📥 شيت المخزون مش موجود في ملفك — من غيره مفيش تنبيه نواقص ولا طلب مقترح")
            if _md_lazy("history") is None:
                notes.append("📜 سجل الأسعار مش موجود — من غيره مفيش «نمط السعر» ولا إشارات الزيادات المتكررة")
            if st.session_state.get("mydata_offer_log") is None:
                notes.append("📄 سجل العروض مش موجود — من غيره مفيش أرشيف بالعروض اللي وصلتك على مدار الوقت")
            if st.session_state.get("mydata_batches") is None:
                notes.append("📅 شيت التشغيلات مش موجود — من غيره مفيش إنذار قرب الانتهاء")
            if (st.session_state.get("data_sub") or "").startswith("📊"):
                _ssa = supplier_stats(_md_lazy("history"))
                if not _ssa.empty:
                    _old = pd.to_datetime(_ssa["آخر عرض"], errors="coerce")
                    _stale = int((_old.notna() & (_old <= pd.Timestamp.now() - pd.DateOffset(days=60))).sum())
                    if _stale:
                        notes.append(f"📊 **{_stale}** مورد آخر عرض مسجل ليهم أقدم من 60 يوم — التحليلات عنهم وصف لتاريخ قديم، مش صورة دلوقتي")
            _ln2 = len(st.session_state.get("manual_map") or {})
            if _ln2:
                notes.append(f"🔗 عندك **{_ln2}** صنف مربوطين بقاموس الأدوية — الربط بيخلي المقارنة والبحث أدق")
            for _ic, _tx in anticipation_notes(st.session_state.get("mydata_stock"),
                                               _md_lazy("history"),
                                               st.session_state.get("mydata_batches"))[:2]:
                notes.append(f"{_ic} {_tx}")
        elif page == "stock":
            _sub2 = st.session_state.get("stock_sub") or ""
            _ms = st.session_state.get("mydata_stock")
            if _sub2.startswith("📦") or not _sub2:
                for _ic, _tx in anticipation_notes(_ms, _md_lazy("history"),
                                                   st.session_state.get("mydata_batches"))[:3]:
                    notes.append(f"{_ic} {_tx}")
            elif _sub2.startswith("📝"):
                _hist2 = _md_lazy("history")
                if _hist2 is not None and not _hist2.empty:
                    _cyc = offer_cycle_notes(_hist2)
                    _nr = sum(1 for v in _cyc.values() if v.startswith("⬆"))
                    if _nr:
                        notes.append(f"📈 **{_nr}** صنف سعرهم زاد متتالي في سجل عروضك — ده وصف للي حصل مش توقّع، راجعهم في «رادار الأسعار» قبل ما تعتمد الطلب")
                _bt2 = st.session_state.get("mydata_batches")
                if _bt2 is not None and not _bt2.empty and "تاريخ انتهاء الصلاحية" in _bt2.columns:
                    _d2 = pd.to_datetime(_bt2["تاريخ انتهاء الصلاحية"], errors="coerce")
                    _s2 = int((_d2.notna() & (_d2 <= pd.Timestamp.now() + pd.DateOffset(days=90))).sum())
                    if _s2:
                        notes.append(f"⚠ **{_s2}** تشغيلة صلاحيتها خلال 90 يوم — راجع إن الطلب المقترح ميكبّرش رصيدها")
            elif _sub2.startswith("📋"):
                _odp = orders_pending_receipt(st.session_state.get("mydata_orders"), days=3)
                if not _odp.empty:
                    notes.append(f"📤 **{len(_odp)}** طلب متعلّم «اتبعت» من 3 أيام أو أكتر وماتعلّمش استلام — الأولوية لمتابعتهم مع المورد")
                _odq = fix_orders(st.session_state.get("mydata_orders"))
                _nw = int((_odq["الحالة"] == "قيد الانتظار").sum()) if not _odq.empty else 0
                if _nw:
                    notes.append(f"🕓 **{_nw}** مسودة قيد الانتظار — لو بعتّها خلاص علّمها «اتبعت» علشان المتابعة تفضل صح")
            elif _sub2.startswith("⚠️"):
                _anm2 = match_announcements_to_stock(st.session_state.get("mydata_announcements"), st.session_state.get("mydata_stock"))
                if not _anm2.empty:
                    notes.append(f"⚠️ **{len(_anm2)}** تطابق بين إعلانات رسمية مسجلة ومخزونك — راجع المنشور الأصلي على موقع هيئة الدواء بنفسك")
                else:
                    notes.append("💡 سجّل أي إعلان سحب أو إيقاف بتشوفه على موقع هيئة الدواء edaegypt.gov.eg والتطبيق هيطابقه مع مخزونك أول بأول")
            elif _sub2.startswith("💉"):
                _csm2 = controlled_vs_stock(st.session_state.get("mydata_controlled"), st.session_state.get("mydata_stock"))
                if not _csm2.empty:
                    _bad2 = int((_csm2["الفرق"].fillna(0) != 0).sum())
                    if _bad2:
                        notes.append(f"💉 **{_bad2}** صنف في سجل المواد المخدرة رصيده مختلف عن المخزون — راجعهم بنفسك")
                    else:
                        notes.append("💉 سجل المواد المخدرة مطابق للمخزون في كل الأصناف المسجلة")
                else:
                    notes.append("💡 سجّل حركة الأصناف الخاضعة للرقابة (واردة/منصرفة لكل تشغيلة) والتطبيق يحسب الرصيد ويقارنه بالمخزون")
            elif _sub2.startswith("💸"):
                notes.append("💡 القائمة بتحسب هامشك من الأساسي المتعلم من عروضك وفواتيرك — لو أساسي صنف اتفاوض جديد، حدّثه من «بياناتي ← خصومات الأصناف» علشان الصائد يفضل دقيق")
            elif _sub2.startswith("↩️"):
                _bt3 = st.session_state.get("mydata_batches")
                if _bt3 is not None and not _bt3.empty and "تاريخ انتهاء الصلاحية" in _bt3.columns:
                    _d3 = pd.to_datetime(_bt3["تاريخ انتهاء الصلاحية"], errors="coerce")
                    _x3 = int((_d3.notna() & (_d3 <= pd.Timestamp.now())).sum())
                    if _x3:
                        notes.append(f"⛔ **{_x3}** تشغيلة عدّت تاريخ صلاحيتها — افصلها عن البيع وسجّلها مرتجع")
                    else:
                        notes.append("✅ مفيش تشغيلات عدّت تاريخها — أي تشغيلة توصل 90 يوم هتلاقيها هنا قبلها بوقت كافي")
                else:
                    notes.append("💡 ارفع شيت التشغيلات من «بياناتي» علشان إنذارات الصلاحية والمرتجعات تشتغل")
        elif page == "invoice":
            notes.append("💡 بعد ما ترفع الفاتورة، أي سطر سعره أعلى من آخر صافي مسجل عندك بيظهر في الجدول — قارنه قبل ما تعتمد")
        elif page == "tools":
            _ts2 = st.session_state.get("tools_sub") or ""
            if _ts2.startswith("📡") or not _ts2:
                notes.append("💡 تحت في الرادار: مؤشرات عامة مؤرخة بمصادرها + إشارات «من سجلك» + التغييرات المعتمدة — كل حاجة معروضة بمصدرها وتاريخها")
            elif _ts2.startswith("💹"):
                _hist3 = _md_lazy("history")
                if _hist3 is not None and not _hist3.empty:
                    _cyc2 = offer_cycle_notes(_hist3)
                    _nr2 = sum(1 for v in _cyc2.values() if v.startswith("⬆"))
                    _nf2 = sum(1 for v in _cyc2.values() if v.startswith("⬇"))
                    if _nr2 or _nf2:
                        notes.append(f"📊 في سجلك: **{_nr2}** صنف زادوا متتالي و**{_nf2}** نزلوا — وصف للي حصل مش توقّع")
            elif _ts2.startswith("🔢"):
                notes.append("💡 لو الصنف في سجل عروضك، حاسبة التكلفة بتقترح أقل صافي سجلته — استخدمه نقطة بداية للتفاوض")
            elif _ts2.startswith("👥"):
                notes.append("💡 قبل المكالمة: بص على «سجل الأسعار» للمورد ده — آخر خصم واتفاق سابق معاه أقوى ورقة تفاوض")
            elif _ts2.startswith("📅"):
                _bt4 = st.session_state.get("mydata_batches")
                if _bt4 is not None and not _bt4.empty and "تاريخ انتهاء الصلاحية" in _bt4.columns:
                    _d4 = pd.to_datetime(_bt4["تاريخ انتهاء الصلاحية"], errors="coerce")
                    _s4 = int((_d4.notna() & (_d4 <= pd.Timestamp.now() + pd.DateOffset(days=90))).sum())
                    if _s4:
                        notes.append(f"⚠ **{_s4}** تشغيلة صلاحيتها خلال 90 يوم — الأولوية للأقرب في الجدول")
            elif _ts2.startswith("💬"):
                notes.append("💡 ذاكرة واتس بتلخّص آخر ما اتفقت عليه مع كل مورد — راجعها قبل أي تفاوض جديد")
            elif _ts2.startswith("📜"):
                _hist4 = _md_lazy("history")
                if _hist4 is not None and not _hist4.empty:
                    _cyc3 = offer_cycle_notes(_hist4)
                    _nr3 = sum(1 for v in _cyc3.values() if v.startswith("⬆"))
                    if _nr3:
                        notes.append(f"📈 **{_nr3}** صنف عندهم زيادات متتالية مسجلة — اتعرض في «رادار الأسعار» مع باقي الإشارات")
            elif _ts2.startswith("🏢"):
                notes.append("💡 أي اسم شركة مش متعرف عليه بيستنى تصحيحك هنا — الاسم الصح بيخلي المقارنة والصائد أدق")
        elif page == "download":
            notes.append("💡 حمّل نسخة جديدة من «بياناتي.xlsx» بعد أي تعديل في التصحيحات أو التغييرات المعتمدة علشان تفضل محفوظة عندك")
    except Exception:
        pass
    if notes:
        with st.container(border=True):
            st.markdown("**💡 تفكر قبلك** — اقتراحات من أرقامك، محلي على جهازك")
            for _n in notes[:5]:
                st.markdown("- " + _n)
            _txt = " ".join(notes[:5])
            _tb = []
            if "المخزون" in _txt and page != "stock":
                _tb.append(("📦 افتح المخزون والتنبيه", "stock"))
            if ("تغيرات الأسعار" in _txt or "سعرهم" in _txt) and page != "tools":
                _tb.append(("💹 افتح تغيرات الأسعار", "tools"))
            if "المرتجعات" in _txt and page != "stock" and not any(t[1] == "stock" for t in _tb):
                _tb.append(("↩️ افتح المرتجعات", "stock"))
            if _tb:
                _tcols = st.columns(len(_tb))
                for _i, (_lbl, _dst) in enumerate(_tb):
                    with _tcols[_i]:
                        st.button(_lbl, key=f"ta_{page}_{_dst}_{_i}", use_container_width=True, on_click=_go, args=(_dst,), help="ينفّذ: ")




def page_chip(icon, name, desc, color1, color2):
    """شريط عنوان ملوّن متدرّج فوق كل صفحة - الهوية البصرية للقسم."""
    st.markdown(
        f"<div class='pagechip' style='background:linear-gradient(135deg,{color1},{color2})'>"
        f"<span style='font-size:1.5rem'>{icon}</span><h2>{name}<br><small>{desc}</small></h2></div>",
        unsafe_allow_html=True)

def map_excel_ui(df, fields, keyp, pre=None):
    """Auto-recognize columns; if any required field is unrecognized, show Arabic
selectboxes so the user maps them by hand. Returns the renamed df or None."""
    g = pre if pre is not None else guess_columns(list(df.columns), fields)
    missing = [f for f in fields if f not in g]
    if not missing:
        st.caption("ℹ️ التعرف على الأعمدة مبني على أسماء شائعة في برامج الصيدليات (زي أورجا) ومش متحقق على تصدير فعلي منها. راجع الربط قبل ما تعتمد على النتيجة.")
        return df.rename(columns={v: k for k, v in g.items()})
    st.caption("ℹ️ التعرف على الأعمدة مبني على أسماء شائعة في برامج الصيدليات (زي أورجا) ومش متحقق على تصدير فعلي منها.")
    st.warning("مش قادر أتعرف تلقائيًا على: " + "، ".join(FIELDS_AR[f] for f in missing) +
        ". اختار الأعمدة بنفسك من القوائم دي:")
    if any(str(c).startswith("Unnamed") for c in df.columns):
        st.info("الأعمدة ظاهرة بأسماء زي Unnamed: غالبًا الملف مفيهوش صف عناوين في أول سطر، أو العناوين مش في السطر الأول.")
    mapping = {}
    cols = list(df.columns)
    for f in fields:
        opts = ["—"] + cols
        idx = cols.index(g[f]) + 1 if f in g else 0
        ch = st.selectbox("أي عمود فيه: " + FIELDS_AR[f], opts, index=idx, key=f"{keyp}_{f}")
        if ch != "—": mapping[f] = ch
    if len(mapping) < len(fields):
        return None
    return df.rename(columns={v: k for k, v in mapping.items()})

def _ensure_suggested_order():
    """Compute the suggested order once per session if any page needs it (offers drafts)."""
    if "suggested_order_df" in st.session_state:
        return
    _ms = st.session_state.get("mydata_stock")
    if _ms is None:
        return
    try:
        _so = suggested_order(_ms, st.session_state.get("so_dmin", 5), st.session_state.get("cover_weeks", 2.0))
        if not _so.empty:
            st.session_state["suggested_order_df"] = _so
    except Exception:
        pass


# ---------------- pages & navigation (v43) ----------------
_PAGES = [
    ("data", "📁", "بياناتي", "ملفك الواحد فيه كل حاجة"),
    ("stock", "📦", "المخزون والطلبات", "التنبيه والطلب المقترح وصائد الهامش والمرتجعات"),
    ("offers", "💰", "العروض والمقارنة", "ارفع عروض الموردين وقارنها بمخزونك أو ببعضها"),
    ("invoice", "📄", "مطابقة الفاتورة", "طابق الفاتورة بعرض السعر"),
    ("receive", "📥", "استلام سريع", "سجّل اللي وصل وحدّث المخزون"),
    ("ask", "💬", "اسأل التطبيق", "اسأل بالعربي عن أسعارك ومخزونك"),
    ("sales", "💸", "البيع", "سياسات التسعير وحاسبة سعر البيع"),
    ("dist", "🚚", "التوزيع", "وسائل النقل والأماكن والمسافات"),
    ("tools", "🔧", "أدوات إضافية", "التفاوض والصلاحيات وذاكرة المورد وسجل الأسعار"),
    ("search", "🔎", "البحث الموحد", "أي صنف: سعره وبدائله وبياناته"),
    ("accounts", "👥", "الحسابات والاشتراكات", "مستخدمين وباقات - للأدمن"),
    ("download", "⬇️", "تحميل بياناتك", "حمّل بياناتي.xlsx المحدّث"),
    ("whatsnew", "🆕", "ما الجديد", "إيه اللي اتغير في كل نسخة"),
]
if "_page" not in st.session_state:
    st.session_state["_page"] = "home"
def _mydata_fp():
    """بصمة المحتوى الحالي للملف — بتتغير مع أي تعديل بيدخل الملف."""
    def _ln(x):
        return content_digest(x)
    return (st.session_state.get("md_salt", 0),
            _ln(st.session_state.get("manual_map")),
            _ln(st.session_state.get("mydata_history")),
            _ln(st.session_state.get("mydata_suppliers")),
            _ln(st.session_state.get("mydata_discounts")),
            _ln(st.session_state.get("mydata_public")),
            _ln(st.session_state.get("mydata_item_disc")),
            _ln(st.session_state.get("mydata_reference")),
            _ln(st.session_state.get("mydata_stock")),
            _ln(st.session_state.get("mydata_batches")),
            _ln(st.session_state.get("mydata_returns")),
            _ln(st.session_state.get("mydata_cofix")),
            _ln(st.session_state.get("mydata_approved")),
            _ln(st.session_state.get("mydata_orders")),
            _ln(st.session_state.get("mydata_announcements")),
            _ln(st.session_state.get("mydata_controlled")),
            _ln(st.session_state.get("mydata_recv")),
            _ln(st.session_state.get("mydata_ibarc")),
            _ln(st.session_state.get("mydata_reasons")),
            _ln(st.session_state.get("mydata_offer_log")),
            _ln(st.session_state.get("mydata_counts")),
           _ln(st.session_state.get("mydata_chain")),
           _ln(st.session_state.get("mydata_holds")),
           _ln(st.session_state.get("mydata_salesh")),
           _ln(st.session_state.get("mydata_trips")),
           _ln(st.session_state.get("mydata_routes")),
           _ln(st.session_state.get("mydata_storage")),
           _ln(st.session_state.get("mydata_templog")),
           _ln(st.session_state.get("mydata_dispatch")),
           _ln(st.session_state.get("mydata_custret")),
           _ln(st.session_state.get("mydata_qrel")),
           _ln(st.session_state.get("mydata_offers_arch")),
           _ln(st.session_state.get("mydata_audit")),
            repr(sorted((st.session_state.get("mydata_settings") or {}).items())),
            repr((st.session_state.get("obuyer_in") or st.session_state.get("buyer_in") or "",
                  st.session_state.get("days_in", 45), st.session_state.get("months_in", 6),
                  st.session_state.get("lead_in", 7), st.session_state.get("safety_in", 7))))

def _pub_out_dl():
    """أسعار الجمهور sheet for download, with per-company estimated pharmacy price
    columns refreshed from the current learned bases (estimates, marked as such)."""
    _p = st.session_state.get("mydata_public")
    if _p is None or not len(_p): return _p
    _p = _p.copy()
    _idf4 = st.session_state.get("mydata_item_disc")
    _p["سعر الصيدلي التقديري (متعلم)"] = _p.apply(lambda r: est_pharmacy_price(r["سعر الجمهور"], item_base(r["الصنف"], _idf4)), axis=1)
    def _g4(r):
        if item_base(r["الصنف"], _idf4) is not None: return None
        return est_pharmacy_price(r["سعر الجمهور"], company_median_base(r["الشركة"], _idf4))
    _p["تخمين تقريبي (متوسط الشركة)"] = _p.apply(_g4, axis=1)
    return _p

def _settings_out():
    out = dict(st.session_state.get("mydata_settings") or {})
    for sk, wk, default in (("cover_days", "days_in", 45), ("min_months", "months_in", 6), ("lead_days", "lead_in", 7), ("safety_days", "safety_in", 7)):
        out[sk] = st.session_state.get(wk, out.get(sk, default))
    out["buyer"] = st.session_state.get("obuyer_in", st.session_state.get("buyer_in", out.get("buyer", "")))
    return out

def _mydata_frames():
    """كل إطارات بياناتي في dict واحد: مصدر واحد لبناء الإكسيل وللحزمة السحابية (v187)."""
    return dict(
            links=st.session_state.get("manual_map"),
            history=_md_lazy("history"),
            suppliers=st.session_state.get("mydata_suppliers"),
            discounts=st.session_state.get("mydata_discounts"),
            public=_pub_out_dl(),
            public_src=st.session_state.get("mydata_public_src"),
            item_disc=st.session_state.get("mydata_item_disc"),
            reference=_md_lazy("reference"),
            stock=st.session_state.get("mydata_stock"),
            batches=st.session_state.get("mydata_batches"),
            returns=st.session_state.get("mydata_returns"),
            cofix=st.session_state.get("mydata_cofix"),
            approved=st.session_state.get("mydata_approved"),
            orders=st.session_state.get("mydata_orders"),
            announcements=st.session_state.get("mydata_announcements"),
            controlled=st.session_state.get("mydata_controlled"),
            recv=st.session_state.get("mydata_recv"),
            ibarc=st.session_state.get("mydata_ibarc"),
            reasons=st.session_state.get("mydata_reasons"),
            offer_log=st.session_state.get("mydata_offer_log"),
            counts=st.session_state.get("mydata_counts"),
            chain=st.session_state.get("mydata_chain"),
            audit=st.session_state.get("mydata_audit"),
            holds=st.session_state.get("mydata_holds"),
            salesh=st.session_state.get("mydata_salesh"),
            sales_inv=st.session_state.get("mydata_sales_inv"),
            trips=st.session_state.get("mydata_trips"),
            routes=st.session_state.get("mydata_routes"),
            storage=st.session_state.get("mydata_storage"),
            templog=st.session_state.get("mydata_templog"),
            dispatch=st.session_state.get("mydata_dispatch"),
            custret=st.session_state.get("mydata_custret"),
            qrel=st.session_state.get("mydata_qrel"),
            offers_arch=st.session_state.get("mydata_offers_arch"),
            settings=_settings_out())

def _record_frames():
    """إطارات الحزمة السحابية: كل حاجة ما عدا السجلات التلاتة اللي ليهم جدول لوحدهم (v192).
    لو الجلسة مش قادرة تقرا الجدول (logs_loaded مش True) السجلات بترجع جوه الحزمة زي الأول،
    عشان مفيش نسخة تتحفظ من غيرها ولا حد يضيّع سجله."""
    _f = _mydata_frames()
    if st.session_state.get("logs_loaded"):
        for _k in LOGS_PARTS:
            _f.pop(_k, None)
    return _f

def _logs_frames():
    """سجل الأسعار وسجل العروض والتشغيلات بس — دول اللي بيترحّلوا للجدول (v192)."""
    return split_logs(_mydata_frames())[1]

def _record_xlsx_bytes():
    """إكسيل من غير السجلات التلاتة — بديل الحفظ السحابي لو الحزمة كبرت."""
    return build_my_data(**_record_frames())

def _mydata_dl_bytes():
    """يبني/يكاشن بايتات بياناتي.xlsx المحدّث على البصمة الحالية."""
    _fp = _mydata_fp()
    if st.session_state.get("mydata_dl_fp") != _fp:
        st.session_state["mydata_dl_bytes"] = build_my_data(**_mydata_frames())
        st.session_state["mydata_dl_fp"] = _fp
    return st.session_state["mydata_dl_bytes"]

def _arch_xlsx_bytes():
    """عروض-الموردين.xlsx كملف لوحده (نسخة ينزّلها عندك)."""
    _d = fix_offers_arch(st.session_state.get("mydata_offers_arch"))
    _b = io.BytesIO()
    try:
        with pd.ExcelWriter(_b, engine="openpyxl") as _w:
            _d.to_excel(_w, sheet_name="عروض الموردين", index=False)
    except Exception:
        return b""
    return _b.getvalue()

def _cloud_payload():
    """بايتات الملف للحفظ السحابي + حماية الحجم.
    الملف لو قرب من حد السيرفر، بيقصّر أرشيف العروض من الأقدم (وبيرجّع ملاحظة توضّح كده)،
    ولو لسه كبير بيرجّع خطأ بدل ما يبعت طلب هيفشل. بيرجّع (b64 أو None, ملاحظة, خطأ)."""
    import base64 as _b64c
    _note = ""
    # v187: الحزمة المضغوطة الأول — نفس المحتوى، حجم أقل بكتير، ومن غير أي قص
    try:
        _pk = pack_frames(_record_frames())
        if _pk and (payload_b64_len(len(_pk)) + len(PACK_MAGIC)) <= SAVE_SAFE_B64:
            return PACK_MAGIC + _b64c.b64encode(_pk).decode("ascii"), _note, None
    except Exception:
        pass
    _b = _record_xlsx_bytes()
    _n = payload_b64_len(len(_b))
    if _n > SAVE_SAFE_B64:
        _arch = st.session_state.get("mydata_offers_arch")
        try:
            _rows = len(_arch)
        except Exception:
            _rows = 0
        _keep = _rows
        while _n > SAVE_SAFE_B64 and _keep > OFFERS_ARCH_MIN_ROWS:
            _keep = max(OFFERS_ARCH_MIN_ROWS, int(_keep * 0.75))
            _cut_df, _cut = trim_offers_arch(_arch, _keep)
            if _cut <= 0:
                break
            st.session_state["mydata_offers_arch"] = _cut_df
            _arch = _cut_df
            _b = _record_xlsx_bytes()
            _n = payload_b64_len(len(_b))
            _note = ("أرشيف العروض اتقصّر لـ %d عرض (اتشال %d صف أقدم) عشان الحفظ السحابي يفضل شغال. "
                     "الأرشيف الكامل بينزل معاك في «عروض-الموردين.xlsx» من صفحة بياناتي." % (len(_cut_df), _cut))
    if _n > SAVE_HARD_B64:
        return None, _note, ("الملف كبر أوي على الحفظ السحابي (%0.1f ميجا من الحد). نزّل نسخة احتياطية من صفحة «بياناتي» الأول، "
                             "وبعدين احفظ." % (_n / 1048576.0))
    return _b64c.b64encode(_b).decode("ascii"), _note, None

_LAZY_KEYS = ("history", "reference")

class _LazySheet:
    """شيت تقيل بيتقري أول ما صفحة تطلبه مش وقت الرفع (v179)."""
    def __init__(self, key):
        self.key = key
        self._df = None
    def materialize(self):
        if self._df is None:
            _raw = st.session_state.get("mydata_raw")
            if _raw is None:
                return None
            try:
                self._df = load_my_data(io.BytesIO(_raw), only=(self.key,)).get(self.key)
            except Exception:
                self._df = None
        return self._df
    def __len__(self):
        _d = self.materialize()
        return 0 if _d is None else len(_d)
    @property
    def empty(self):
        _d = self.materialize()
        return True if _d is None else bool(_d.empty)
    @property
    def columns(self):
        """أعمدة الشيت من هيدر الملف بس، من غير تحميل كامل: فحص شكل الملف وقت الرفع يشتغل مع التأجيل (v180)."""
        _raw = st.session_state.get("mydata_raw")
        if _raw is not None:
            try:
                _sn = MYDATA_SHEETS.get(self.key)
                if _sn:
                    return list(pd.read_excel(io.BytesIO(_raw), sheet_name=_sn, nrows=0).columns)
            except Exception:
                pass
        _d = self.materialize()
        return [] if _d is None else list(_d.columns)
    def __repr__(self):
        return "LazySheet(%s)" % self.key

def _md_lazy(key):
    """يرجع شيت من الجلسة، ولو لسه متأجل يقراه دلوقتي من غير ما البصمة تتقلب (v179)."""
    v = st.session_state.get("mydata_" + key)
    if isinstance(v, _LazySheet) or (v is not None and hasattr(v, "materialize") and not isinstance(v, pd.DataFrame)):  # v181: duck-typing — تعريف الكلاس بيتجدد مع كل rerun فـ isinstance لوحده بيفشل
        _pre = _mydata_fp()
        v = v.materialize()
        st.session_state["mydata_" + key] = v
        _post = _mydata_fp()
        for _fk in ("mydata_saved_fp", "cloud_saved_fp"):
            if st.session_state.get(_fk) == _pre:
                st.session_state[_fk] = _post
    return v

def _merge_md(md):
    """يدمّج محتوى load_my_data في الجلسة (نفس منطق رفع الملف — للاسترجاع من الحساب)."""
    if True:
        st.session_state["manual_map"] = dict(md.get("links") or {})
    for _k, _salt in (("history", True), ("suppliers", False), ("discounts", False), ("item_disc", True),
                      ("reference", True), ("stock", False), ("batches", False), ("returns", False),
                      ("cofix", False), ("approved", False), ("orders", False), ("announcements", False),
                      ("controlled", False), ("recv", False), ("ibarc", False), ("reasons", False),
                      ("offer_log", False), ("counts", False), ("chain", False), ("audit", False), ("holds", False), ("salesh", False), ("sales_inv", False), ("trips", False), ("routes", False), ("storage", False), ("templog", False), ("dispatch", False), ("custret", False), ("qrel", False), ("offers_arch", False)):
        st.session_state["mydata_" + _k] = md.get(_k)
        if _salt:
            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
    st.session_state["mydata_public"] = md.get("public")
    st.session_state["mydata_public_src"] = md.get("public_src")
    for _k2 in ("pub_index", "ref_index", "ref_barcodes", "ref_search", "mydata_dl_fp", "mydata_dl_bytes"):
        st.session_state.pop(_k2, None)
    st.session_state["mydata_settings"] = md.get("settings") or {}
    for wk in ("days_in", "months_in", "lead_in", "safety_in", "buyer_in", "obuyer_in"):
        st.session_state.pop(wk, None)
    st.session_state["mydata_loaded"] = ("restored", st.session_state.get("md_salt", 0))

def _load_demo():
    """يحمّل البيانات التجريبية الواضحة في الجلسة (v70)."""
    _merge_md(make_demo_data())
    st.session_state["mydata_loaded"] = ("demo", 0)
    st.session_state["mydata_saved_fp"] = _mydata_fp()
    st.session_state["demo_mode"] = True

def _clear_demo():
    """يمسح البيانات التجريبية ويرجع الوضع الحقيقي (v70)."""
    for _k in list(st.session_state.keys()):
        if _k.startswith("mydata_") or _k in ("manual_map", "demo_mode", "md_salt"):
            try: del st.session_state[_k]
            except Exception: pass

def _save_reminder(page):
    """تنبيه الحفظ في كل صفحة: لو في تعديلات مش منزّلة في الملف، زرار حفظ فوري + تحذير خروج."""
    if st.session_state.get("demo_mode"):
        st.info("⚗ **وضع التجربة شغال** — كل اللي شايفه بيانات تجريبية بأسماء وهمية، مش بياناتك الحقيقية. جرّب براحتك، ومن صفحة «بياناتي» تمسحها بزرار واحد.")
        return
    if page == "download" or not st.session_state.get("mydata_loaded"):
        _dirty = False
    else:
        _dirty = st.session_state.get("mydata_saved_fp") != _mydata_fp()
    if _dirty:
        st.warning("💾 عندك شغل اتعمل ومش محفوظ في الملف — حمّل النسخة المحدّثة دلوقتي عشان مجهودك ميروحش لو الصفحة اتقفلت.")
        if st.download_button("⬇️ حمّل بياناتي.xlsx المحدّث دلوقتي", _mydata_dl_bytes, "بياناتي.xlsx", key=f"save_any_{page}", help="يحمّل ملف بياناتك المحدّث بكل التعديلات — خزّنه عندك"):  # v113: lazy (built only on click)
            st.session_state["mydata_saved_fp"] = _mydata_fp()
        if (st.session_state.get("cloud_user")
                and (st.session_state.get("mydata_settings") or {}).get("cloud_save") == "on"):
            import time as _tm
            def _rows_(_k):
                try: return len(st.session_state.get("mydata_" + _k))
                except Exception: return 0
            _has_data_ = (_rows_("stock") + _rows_("reference") + _rows_("history")) > 0
            if not _has_data_ and st.session_state.get("cloud_row"):
                st.caption("☁️ الحفظ التلقائي واقف: الشاشة فاضية وفيه نسخة محفوظة في حسابك — استرجعها الأول عشان منكتبش فوقها.")
            elif _tm.time() - st.session_state.get("cloud_last_save", 0) > 300 and st.session_state.get("cloud_saved_fp") != _mydata_fp():  # v177: لارفع تاني لو مفيش تغيير من آخر حفظ سحابي
                _sb_url2, _sb_key2 = sb_config(st.secrets.get)
                if _sb_url2:
                    import base64 as _b64a
                    st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "محاولة حفظ سحابي", "بدأ الإرسال، النتيجة تظهر في الجلسة بعد الرد")
                    _pl2, _plnote2, _plerr2 = _cloud_payload()
                    if _plerr2:
                        _ok2, _err2, _nts2, _cf2 = False, _plerr2, None, False
                    else:
                        if _plnote2:
                            st.caption("☁️ " + _plnote2)
                        _ok2, _err2, _nts2, _cf2 = cloud_save_checked(_sb_url2, _sb_key2, st.session_state.get("cloud_token"),
                                                     _pl2, (st.session_state.get("cloud_row") or {}).get("updated_at"))
                    if _cf2: st.session_state["cloud_conflict"] = True
                    st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "حفظ سحابي" if _ok2 else "حفظ اتمنع", "ناجح" if _ok2 else str(_err2)[:100])
                    if _ok2:
                        _lok2, _lmsg2 = _logs_save_changed(_sb_url2, _sb_key2)
                        if _lok2:
                            st.session_state["cloud_saved_fp"] = _mydata_fp()
                            st.session_state["cloud_last_save"] = _tm.time()
                        else:
                            st.caption("☁️ السجلات التلاتة ماترفعتش: " + str(_lmsg2))
                        import datetime as _dtt
                        st.session_state["cloud_row"] = {"updated_at": _nts2}
                        st.caption("☁️ اتحفظت نسخة تلقائية في حسابك " + _cairo_hm())
                    else:
                        st.caption("☁️ الحفظ التلقائي ما ظبطش دلوقتي: " + (_err2 or ""))
    try:
        import streamlit.components.v1 as _stc
        _stc.html("<script>try{var d=" + ("true" if _dirty else "false") + ";"
                  "window.parent.__md_dirty=d;"
                  "if(!window.parent.__md_hooked){window.parent.__md_hooked=true;"
                  "window.parent.addEventListener('beforeunload',function(e){"
                  "if(window.parent.__md_dirty){e.preventDefault();e.returnValue='';}});}"
                  "}catch(err){}</script>", height=0)
    except Exception:
        pass

_page = st.session_state["_page"]
_save_reminder(_page)
_PAGE_NAMES = {k: f"{ic} {nm}" for k, ic, nm, _d in _PAGES}

_TBL_HINT = "ℹ️ تحكم في الجدول: دوس على عنوان أي عمود للترتيب، ومن قائمة العمود اللي بتظهر: ملء العرض (Autosize)، تثبيت (Pin)، إخفاء (Hide). القائمة دي من مكتبة الجداول نفسها وبالإنجليزي ومش بتتعرب من عندنا."
_CHANGELOG = [
    ("187", "حفظ أخف بكتير وبيوصل كامل", [
        "📦 بياناتك بقت بتترفع للسحابة في حزمة مضغوطة: نفس المحتوى بالحرف، وحجم أقل بأكتر من النص",
        "🎯 أرشيف عروض الموردين بيدخل كامل من غير أي قص، ومساحة الأمان بقت أوسع بكتير",
        "🛡️ لو الحزمة مش سليمة الحفظ بيوقف برسالة واضحة، مش بيكتب نسخة ناقصة",
        "↩️ النسخ القديمة المحفوظة في حسابك بتتقرا عادي، مفيش حاجة اتكسرت",
    ]),
    ("186", "عروض الموردين بتتحفظ في حسابك", [
        "📚 كل عرض مورد ترفعه بيتحفظ في أرشيفك جوه بياناتي.xlsx (ورقة «عروض الموردين»)، وبيرجع لوحده أول ما تدخل — مش محتاج ترفعه تاني",
        "🔎 شاشة العروض بقت تعرض أرشيفك المحفوظ، وزرار واحد بيحمّله في المقارنة مع بيان مصدر كل عرض وتاريخه",
        "🧮 الحفظ السحابي بقى بيقيس حجم الملف قبل ما يرفع: لو قرب من حد السيرفر بيقصّر أرشيف العروض من الأقدم (وبيقولك كده) بدل ما الحفظ يفشل",
        "🛠️ إصلاح: ملفات إكسيل بعناوين فيها خلايا فاضية متكررة (زي ملفات «مخزن النجوم») كانت بترفض — بقت تتقري عادي",
    ]),

    ("185", "بياناتك بترجع تلقائيًا بعد الدخول", [
        "☁️ أول ما تسجّل دخول، التطبيق بينزّل آخر نسخة محفوظة في حسابك ويحمّلها لوحده — مفيش أي زرار تدوسه",
        "🛡️ لو الشاشة فيها شغل مش محفوظ أو النسخة المحفوظة مش سليمة، مفيش أي حاجة بتتكتب فوقها وبيظهر تنبيه واضح",
    ]),

    ("184", "إكمال إصلاح قراءة ملفات الإكسيل القديمة", [
        "📥 على أحدث نسخ الاستضافة كان أول عمود نصي في الملف القديم بيفضل معكوس الترميز والتعرف التلقائي بيرفضه، دلوقتي كل الأعمدة بتتصلح مهما كانت نسخة بايثون",
    ]),

    ("183", "إصلاح قراءة ملفات الإكسيل القديمة بالعربي", [
        "📥 ملفات الإكسيل القديمة جدًا (BIFF2/3/4 زي تقارير اورجا الخام) اللي عناوينها بالعربي كانت بتترفض في شاشة الرفع العادية، بقت بتتقري وتتعرف على أعمدتها صح",
        "📥 استيراد تقارير اورجا في صفحة بياناتي بقى يقبل ملفات .xls مباشرة، مش لازم تحوّلها xlsx الأول",
    ]),

    ("181", "إصلاح الحفظ السحابي وتحميل الملف المحدّث", [
        "إصلاح لايف: الحفظ في الحساب وتحميل بياناتي.xlsx المحدّث كانوا بيقعوا بخطأ لملف فيه شيت مرجع أو سجل، بسبب التحميل المؤجل",
        "الشيت المؤجل دلوقتي بيتعرف عليه صح حتى بعد ما الصفحة تعيد التشغيل",
    ]),
    ("182", "استيراد اورجا كامل + قبول كل صيغ الملفات + شرح عربي شامل", [
        "📥 خانات الرفع كلها بتقبل ملفات .xls القديمة جنب xlsx وcsv، وتقارير اورجا القديمة جدًا (صيغة BIFF2) بقت بتتقري من جوه التطبيق من غير ما تحوّلها بنفسك",
        "🖱️ كل زرار ومقياس في التطبيق ليه شرح عربي بيظهر لما تقف عليه بالماوس، وفوق كل جدول سطر بيشرح الترتيب وقائمة الأعمدة (القائمة نفسها بالإنجليزي من مكتبة الجداول ومش بتتعرب)",
        "🎨 الأيقونات اللي كانت بتظهر مربعات فاضية على المتصفحات القديمة اتبدلت برموز بتشتغل في كل مكان",
        "📥 صفحة بياناتي فيها «استيراد تقارير اورجا»: ارفع تقارير الأصناف والأرصدة والمبيعات والمردودات زي ما طلعت من اورجا، والتطبيق بيعرف نوع كل تقرير من أعمدته وبيصلح الترميز المعكوس لوحده",
        "المبيعات بتتربط بالمخزون بالاسم والشركة ربط تام (تسمية اورجا موحدة)، وآخر شهر بيتسجل على المخزون، واللي ملوش صنف في المخزون بيتعدّ ويتقال عدده",
        "المردودات بتدخل شيت المرتجعات والنواقص باسم العميل ورقم الفاتورة والتاريخ",
        "مفيش تخمين: الملف اللي نوعه مش واضح مبيتحطش",
    ]),  # نهاية إصدار 182
    ("180", "إصلاح فحص شكل الملف مع التحميل المؤجل", [
        "إصلاح لايف: رفع الملف كان بيقع برسالة خطأ لأن فحص شكل الملف بيسأل الشيت المؤجل عن أعمدته قبل ما يتحمّل",
        "دلوقتي الفحص بيقرأ هيدر الشيت بس من غير تحميل كامل، والرفع بيفضل سريع زي ما هو",
    ]),
    ("179", "رفع أسرع للملف وبناء أخف", [
        "رفع بياناتي.xlsx بقى يقرأ الشيتات الأساسية بس في الأول: شيت سجل الأسعار ومرجع فارما أوفرسيز بيتحملوا أول ما تفتح صفحة محتاجاهم، مش كلهم مرة واحدة",
        "بناء ملف التحميل بيستخدم مكتبة أسرع بحوالي ٢٢٪ لو موجودة، ويرجع للقديمة تلقائي لو مش موجودة",
        "مفيش أي تغيير في الشكل أو السلوك أو أسماء الشيتات: نفس البيانات بتظهر في نفس الأماكن",
    ]),
    ("178", "فشل مغلق كامل في إفراج مرتجع العميل", [
        "🔒 إصلاح أمان لقيناه بالاختبار الحي: لو قرار إفراج المرتجع اترفض لأن اسم المسؤول أو التعليل ناقص، الكمية الصالحة كانت بتترجع للمخزون رغم إن القرار ماتسجلش",
        "دلوقتي التحقق وتسجيل القرار بيحصلوا الأول، ومفيش أي تغيير في رصيد المخزون غير بعد ما القرار يتقبل بالكامل",
        "اتجرب لايف: محاولة إفراج ناقصة البيانات مبقتش تغير الرصيد خالص، والإفراج الموثّق بيرجّع الكمية مرة واحدة بس",
    ]),
    ("177", "إصلاح أداء الحفظ السحابي التلقائي", [
        "الحفظ السحابي التلقائي كان بيعيد بناء الملف كله ورفعه كل ٥ دقايق طول ما في تعديلات مش منزّلة، حتى لو مفيش أي تغيير من آخر حفظة",
        "دلوقتي بيقارن البصمة: لو مفيش حاجة اتغيرت من آخر حفظ سحابي ناجح، مفيش بناء ولا رفع",
        "بيخفف تهنيج الصفحة اللي كان بيظهر كل شوية بعد أي تعديل، خصوصا مع ملفات كبيرة",
    ]),
    ("176", "إفراج الجودة ومؤشرات اللوجستيك", [
        "✅ إفراج الجودة: الكمية الصالحة من مرتجع العميل بتفضل «تحت فحص» ومش بترجع متاحة للبيع غير بقرار موثّق باسم مسؤول وتعليل، وقرار الإفراج أو الرفض والإعدام بيتسجل في شيت إفراجات الجودة في ملف بياناتي",
        "❄ خروج سطر محجوز أو مرفوض من فحص الاستلام لقبول بقى محتاج نفس قرار الجودة الموثّق، وقراءة الحرارة الأولى (الانحراف) متتكتبش فوقها — قراءة إعادة الفحص بتتسجل في الملاحظات (WHO TRS 1025 Annex 7)",
        "🔒 فشل مغلق: قرار من غير مسؤول أو تعليل ميرفضش، والإفراج عن صنف مش موجود في المخزون ميرفضش قبل تسجيل القرار، والسجل كله بيفضل محفوظ حتى بعد استرجاع نسخة احتياطية",
        "📊 لوحة مؤشرات في صفحة التوزيع: عدد الأذون ونسبة التسليم وعدد المرتجعات ونسبة الارتجاع من الكمية المصروفة",
        "↩️ الفاقد في لمحة: الكمية المرتجعة والتالف وقيمة الفاقد المحسوبة من التكلفة المسجلة",
        "🚚 الرحلات في اللوحة: عددها وإجمالي الكيلومترات والتكاليف وصافي الربح المسجلين",
        "🔒 فشل مغلق: اللي مالوش بيانات مسجلة بيظهر «مش محسوب»، وسطور التالف من غير تكلفة بتتقال عددها بصراحة",
    ]),
    ("175", "مرتجعات العملاء والفاقد من أذون التسليم", [
        "↩️ تسجيل مرتجع عميل من إذن صرف اتسلّم: تختار الإذن والصنف والكمية، وتقسّمها صالح يرجع للمخزون أو تالف (فاقد)",
        "📦 الكمية الصالحة بترجع للمخزون تلقائي لو الصنف موجود في شيت المخزون، وقيمة الفاقد بتحسب من تكلفة الوحدة المسجلة",
        "🔒 فشل مغلق: المرتجع ميعدّيش الكمية المصروفة، والسبب إجباري، وسطر من غير تكلفة مسجلة قيمة فاقده بتفضل فاضية مش صفر",
    ]),
    ("174", "جدولة المندوبين والعربيات على الرحلات", [
        "👤 تعيين كل رحلة محفوظة لمندوب ووسيلة نقل من اللي عرّفتهم في الإعدادات، من صفحة التوزيع",
        "📊 جدولة كل مندوب وكل وسيلة نقل: عدد الرحلات وإجمالي الكيلومترات وإجمالي التكاليف وصافي الربح",
        "🔒 فشل مغلق: وسيلة نقل مش متعرفة في الإعدادات مترفضش، ورحلة من غير تكاليف مسجلة مش بتتحسب في المجاميع",
    ]),
    ("173", "تجهيز وصرف الطلبات وإثبات التسليم", [
        "📦 إذن تجهيز من فاتورة بيع: سطور الفاتورة بتتحول لقائمة تجهيز فيها الصنف والتشغيلة والكمية والموقع من شيت المخزون",
        "🚚 حالة الإذن بتمشي لقدام بس: قيد التجهيز ثم خرج للتسليم ثم اتسلّم، ومفيش رجوع ولا تخطي",
        "✍️ إثبات التسليم: تسجيل «اتسلّم» ميرضاش من غير اسم المستلم والتوقيع النصي، ووقت التسليم بيتسجل تلقائي",
        "🔗 الأذون بتتحفظ في شيت أذون الصرف في ملف بياناتي المحدّث",
    ]),
    ("172", "مواقع التخزين وسلسلة التبريد", [
        "❄ أماكن التخزين في صفحة المخزون: عرّف أرففك ومناطقك وعلّم مكان «ثلاجة» (سلسلة تبريد 2-8 درجة)",
        "❄️ سجل قراءات الحرارة: قراءة يدوية لكل مكان بالتاريخ والوقت ومعلّمة «يدوي»، بتتحفظ في بياناتك",
        "⚠️ أي قراءة لمكان ثلاجة خارج 2-8 درجة بتظهر في تنبيه خاص بنطاق WHO GDP",
        "❄️ تقرير الأصناف المبردة: اللي في أماكن الثلاجة، وتحذير لأي صنف يبدو مبرد (زي الانسولين واللقاحات) وموقعه مش ثلاجة",
        "🔗 الموقع في شيت المخزون بيربط الصنف أو التشغيلة بالمكان اللي عرفته، والربط بالاسم نفسه",
    ]),
    ("171", "خطوط التوزيع المتكررة وتقارير البيع واسأل عن البيع", [
        "📍️ خطوط التوزيع في صفحة التوزيع: عرّف خطا باسمه ويومه ومندوبه ووسيلة نقله وضيف عملاءه محطة محطة، وشوف خطوط النهارده بشارة",
        "📈 تقارير البيع في صفحة التوزيع: إجمالي البيع والربح حسب القناة وحسب العميل وأكتر الأصناف بيعا بالكمية، كلها من فواتيرك المسجلة بس",
        "💬 اسأل عن البيع: بيعت كام النهارده؟ إجمالي المبيعات؟ أكتر عميل؟ هامش البيع؟ أكتر صنف بيتباع؟ وكل إجابة بتقول مصدرها",
        "🔒 فشل مغلق في الربح: سطر فاتورة من غير تكلفة مسجلة مش بيتدخل في الربح وعدده بيتقال بصراحة، ولو مفيش تكلفة خالص الربح «غير محسوب»",
        "🔧 إصلاح: بصمة ملف بياناتي كانت مش بتحسب شيت رحلات التوزيع، فتعديل الرحلات مكانش بينعكس في التحميل — اتصلح وهيحسب رحلات وخطوط",
    ]),
    ("170", "فحص الاستلام والحجر وسلسلة التبريد", [
        "فحص كل استلام قبل ما يتحسب متاح: تلف ظاهر أو حرارة مبرد خارج 2-8 يروحوا حجر",
        "الأصناف المبردة (انسولين ولقاحات وغيرها) بتتعلّم تلقائي (تقدير تعدله) ولازم قراءة حرارة",
        "الحجر مش رفض: بيشيل الكمية من الرصيد المتاح لحد قرارك، والقبول بيرجعها",
        "حالة الفحص ودرجة الحرارة وملاحظاته بتتحفظ في سجل الاستلام في بياناتك",
        "مبني على إرشادات التخزين الجيد WHO GDP وسلسلة التبريد 2-8 درجة",
    ]),
    ("169", "تكلفة التوزيع الكاملة ووضع الأسئلة السهلة", [
        "تكلفة العربية الكاملة: بنزين وصيانة وكاوتش وزيت واستهلاك قيمة، كل بند (تقدير) تعدله مرة واحدة",
        "فاقد ومرتجعات وتكلفة أجل التحصيل جوه حساب الرحلة",
        "وضع الأسئلة السهلة: 4 أسئلة بكلام عادي والباقي يتملى من افتراضاتك ورحلاتك",
        "زر تحقق من المسافة بالإنترنت (اختياري): أسماء مدن بس والمصدر OpenStreetMap/OSRM",
        "التطبيق بيتعلم متوسطاتك الحقيقية من رحلاتك المحفوظة ويقترحها",
        "إصلاح فقاعة الشرح للحقول اللي في اسمها أقواس",
    ]),
    ("168", "حاسبة الرحلة من و إلى وسجل الرحلات", [
        "🔢 حاسبة الرحلة في صفحة التوزيع: من و إلى من قائمة مدن مصر، والمسافة بتتملى تقريبية (تقدير) وتقدر تعدلها.",
        "💵 بتحسب صافي مكسب أو خسارة الرحلة بعد البضاعة والمندوب والعربية والبنزين ومصاريف الطريق ونصيب التكاليف الثابتة (المرتبات والإيجار، بطريقتين للتوزيع — تقدير).",
        "⚖️ سعر التعادل: أقل قيمة بيع تغطي كل التكاليف والمكسب المطلوب، ومقارنة الاتجاهين رايح جاي.",
        "🗂️ سجل رحلات محفوظ في ملف بياناتي المحدّث: كل رحلة بتفاصيلها ونتيجتها، وإجماليات وعدد الرحلات الخسرانة.",
    ]),
    ("167", "فواتير البيع بالقنوات والهامش وحدود الائتمان", [
        "📄 فواتير البيع في صفحة البيع: سجّل سطور الفاتورة بالعميل والقناة (بالمنطقة، بالمندوب، نقدي، آجل) والصنف والكمية والسعر والخصم. بتتحفظ في ملف بياناتي المحدّث.",
        "💰 هامش كل سطر بيتحسب من تكلفة الوحدة، اللي بتتملى لوحدها من آخر شراء مسجل للصنف. مفيش تكلفة مسجلة يبقى الهامش فاضي، مش تخمين.",
        "⚠️ تحذير فوري لو البيع بعد الخصم نزل تحت التكلفة، ولو خصم المندوب عدّى السقف المسموح.",
        "👥 سجل عملاء التوزيع بحدود الائتمان: البيع الآجل بيتفحص ضد المتبقي من حد العميل قبل ما يتسجل، وصفر يعني نقدي بس.",
    ]),
    ("166", "شرح كل خانة: وقّف بالماوس أو اضغط مطولا", [
        "💡 أي حقل إدخال في التطبيق (حوالي 100 خانة) بقى ليه شرح: وقّف بالماوس عليه في الكمبيوتر أو اضغط مطولا عليه في الموبايل يطلعلك بتكتب فيه إيه وبتشتغل بيه إزاي.",
        "💡 نفس شرح الأقسام والأزرار زي ما هو — دلوقتي الشرح بيغطي كل حاجة بتتكتب أو بتتختار.",
    ]),
    ("165", "قسم البيع والتوزيع: أنشطة أكتر وسياسة تسعير وإعدادات نقل", [
        "💸 قسم جديد «البيع والتوزيع» بأيقونتين: البيع والتوزيع.",
        "🏪 أنواع النشاط بقت ١٠: صيدلية، سلسلة صيدليات، مخزن قطاعي صغير وكبير، جملة، جملة الجملة، نقدي، بضاعة في بضاعة، شركة توزيع، شركة مصنعة، وكل نوع بيظبط قنواته ودليله.",
        "⚙️ سياسة تسعير بتحفظ في ملفك: نسبة كل فئة (قطاعي، جملة، جملة الجملة، نقدي) فوق التكلفة، وحاسبة سعر بيع فورية. النسب الأولى تقدير تعدله.",
        "🚚 إعدادات التوزيع: وسائل نقلك وتكلفة الكيلو، والأماكن والمسافات (بذور تقريبية تعدلها مرة).",
    ]),
    ("164", "ترتيب العناوين لقارئ الشاشة، ولوحة يوم فاضية أخف", [
        "♿ عناوين الصفحات بقت مرتبة صح لقارئ الشاشة: عنوان رئيسي للتطبيق، واسم القسم عنوان تاني، والعناوين الفرعية تحته من غير قفز في المستويات.",
        "🏠 لوحة اليوم الفاضية بقت أخف: عدادات ملفك بتظهر بس بعد ما ترفع بياناتك أو تجرّب الديمو، وزرار التجربة المكرر اتشال لأن زرار البداية فوق بيغطيه.",
    ]),
    ("163", "رسائل خطأ بلغة بسيطة، وتنقل لقارئ الشاشة، وبداية أوضح للوحة اليوم", [
        "🔧️ الأخطاء بقت بلغة بسيطة وفيها اقتراح إعادة محاولة، والتفاصيل الفنية في صندوق مقفول.",
        "♿ القسم الحالي معلّم لقارئ الشاشة (aria-current)، والشريط العلوي معلّم كتنقل، والمحتوى كمحتوى رئيسي.",
        "🏠 لوحة اليوم من غير بيانات بتبدأ بزرارين: ارفع بياناتي أو جرّب بيانات تجريبية.",
    ]),
    ("162", "استلام سريع: خطوة تالية واضحة، وتنقل أوضح على الموبايل", [
        "📥 استلام سريع من غير طلبية: بقى فيه زرارين واضحين (لاقي طلبي / افتح مسودة، وقارن واعتمد طلبية) وسطر بيوضح المسار كله لحد مطابقة الفاتورة.",
        "📱 على الشاشات الضيقة (حتى 320) الأزرار والأعمدة بتلف لسطر جديد بدل ما تتخبى.",
    ]),
    ("161", "المرتجعات والنواقص: النوع بيتفهم صح والكمية الصفر مش بتتسجل", [
        "🔧️ لو النوع اتكتب «نواقص» أو «نقص» بقى يتفهم ناقص بدل ما يتحول لمرتجع بالغلط. والكمية صفر أو سالبة بتتفضّى بدل ما تتسجل كرقم.",
    ]),
    ("160", "تحليل أ/ب/ج: الصنف المكرر بيتساب برا بدل ما يتحسب مرتين", [
        "🔧️ في تحليل أ/ب/ج لو نفس الصنف ظهر في أكتر من صف بيتساب برا ويتعد في «اتساب برا»، لأن مبيعاته ممكن تكون متكررة أو متقسمة ومش هنخمّن.",
    ]),
    ("159", "تحليل أ/ب/ج + فحص الفاتورة بالشكل والبونص", [
        "🅰️ تبويب جديد في المخزون: «تحليل أ/ب/ج». بيرتب أصنافك حسب مبيعاتها من ملفك (A أول 80% من المبيعات، B لحد 95%، والباقي C) وبيحسب أيام التغطية كتقدير. اللي مبيعاته مش مسجلة بيتساب برا ومش بيتخمن.",
        "🔧️ مطابقة الفاتورة: لو الفاتورة بشكل دوائي مختلف عن العرض (شراب مقابل أقراص) مبقتش بتتقارن. سعر صفر بقى «تحقق» بدل «مطابق». ولو العرض فيه بونص بتظهر ملاحظة تراجع إنه اتصرف.",
    ]),
    ("158", "إصلاح شرح تبويب الموردون والأسعار", [
        "🔧️ شرح تبويب «الموردون والأسعار» ما كانش بيظهر بالماوس بسبب كلمة مكتوبة غلط (الموردين بدل الموردون). اتصلح، وفحصت كل التبويبات الخمسة بماوس حقيقي.",
    ]),
    ("157", "شرح ظاهر تحت كل قسم (يشتغل على الموبايل)", [
        "💡 تحت كل قسم وكل قسم فرعي بقى فيه سطر شرح ظاهر دايما (ℹ️): ليه موجود، بيعمل إيه، وراه إيه، بتكسب إيه. شغال باللمس من غير ضغط مطول. والوقوف بالماوس على الكمبيوتر لسه بيطلع نفس الشرح.",
    ]),
    ("156", "شرح لكل أيقونة وقسم + تقريب الطلب لفوق", [
        "💡 مرّر الماوس على أي قسم أو زرار (أو اضغط مطولا على الموبايل) يطلع شرح: ليه موجود، بيعمل إيه، وراه إيه، وبتكسب إيه.",
        "🔧️ الكمية المقترحة في الطلب بقت بتتقرّب لفوق بدل التقريب العادي، عشان مفيش نقص بنص وحدة.",
    ]),
    ("155", "مقارنة العروض ببعضها بالشكل والعبوة", [
        "🔧️ جدول «أرخص مورد لكل صنف» ومقارنة عرض بعرض كانوا بيجمعوا نفس الدوا بأشكال أو عبوات مختلفة (شراب مع أقراص، 12 قرص مع 24) كأنه صنف واحد فتطلع فروق أسعار وهمية. دلوقتي كل شكل وعبوة صنف لوحده. على ملفاتك الحقيقية اختفت 4 من 5 فروق كبيرة كانت وهمية.",
        "وسعر صفر في الجدول ده ما بقاش يتحسب.",
    ]),
    ("154", "قراءة الأرقام مع الوحدات", [
        "🔧️ خلية زي «٤ علب» أو «12 ج» أو «30 قرص» بقت بتتقرا برقمها (4 و12 و30) بدل ما تتساب فاضية، في الكميات والمرتجعات والمخزون والمبيعات والاستلام.",
        "الغامض ما بيتخمنش: خلية فيها رقمين أو علامة زي «10+2» أو «3×8» أو «5-7» بتفضل فاضية. وصلاحية مكتوبة بصيغة مش مفهومة في العرض الأرخص بتظهر في خانة التنبيه بدل ما تتجاهل.",
    ]),
    ("153", "الشكل الدوائي والأرقام العربية", [
        "🔧️ لقينا إن أرقام عربية (٤، ٣٫٥) مكتوبة كنص في خانات الكمية والمرتجعات والمخزون والمبيعات والاستلام كانت بتتقرا فاضية في أماكن كتير. دلوقتي بتتقرا صح في كل الأماكن دي من نفس الدالة.",
        "🔧️ أهم إصلاح في المراجعة: التطبيق كان بيربط عرض أقراص بصنف شراب أو كريم أو نقط من نفس الدوا في المخزون (لقينا ده في ملفاتك الحقيقية: 18 ربط غلط من 872 سطر في ملف واحد)، فكان بيحسب الأرخص والكمية على صنف غلط. دلوقتي الشكل الدوائي (قرص/شراب/حقن/كريم/نقط/لبوس/بخاخ) لو معروف على الجانبين ومختلف، مش بيتربط. وفي المخزون صنف الشراب والأقراص من نفس الدوا بقوا سطرين منفصلين مش مجمعين.",
        "المحدود: اللي بيتقرأ ده الأرقام المكتوبة كنص. خلية فيها حروف مع الرقم (مثلاً «٤ علب») في الجداول دي لسه بتتقرا فاضية ومش بتتخمن.",
    ]),
    ("152", "مراجعة الأساس: تواريخ، بونص، عبوات", [
        "🔧️ مراجعة شاملة للأساس لقت أخطاء وصلحناها: تاريخ الصلاحية بصيغة شهر/سنة (03/27) كان بيتجاهل فالصنف القريب من الانتهاء مكانش بيتستبعد، وبقى بيتقرا (وكمان Mar-27 وأسماء الشهور).",
        "البونص المكتوب 10/2 أو «10 و 2» كان بيتقرا كخصم 10% غلط، وبقى بيتقرا 10 + 2 مجانًا.",
        "عمود الخصم المنسق كنسبة في إكسل (15% بتتقرا 0.15) بقى بيتقرا 15%. السعر صفر ما بقاش يطلع «أرخص». الخصم أكبر من 100 أو سالب ما بيعملش صافي سالب.",
        "استلام بكمية فاضية أو مكتوبة نص ما بقاش يبوّظ رصيد المخزون. وعروض نفس الدوا بعبوة مختلفة (12 قرص مقابل 24) ما بقيتش بتتقارن ببعض، ولو العبوات مختلفة بين العروض بيظهر تنبيه.",
        "المحدود: لو خانة الصلاحية فيها صيغة غريبة مش متعرفة بتتساب فاضية ومش بتتخمن. الملفات الحقيقية بتاعتك (29 ملف) نتيجتها ما اتغيرتش بالتعديلات دي.",
    ]),
    ("151", "قراءة صافي السعر في عروض الموردين", [
        "🔧️ صلحنا ثغرة لقيناها في اختبار لايف: عمود اسمه «السعر بعد الخصم» أو «صافي السعر» كان بيتقرا غلط كأنه نسبة خصم (فكان الصافي يطلع رقم صغير جدًا أو سالب). دلوقتي بيتقرا كسعر صافي ويتحسب منه الخصم الفعلي على سعر الجمهور.",
        "المحدود: لو الملف فيه أكتر من عمود اسمه صافي، التطبيق بياخد الأول. راجع أول صنف في المقارنة قبل ما تعتمد.",
    ]),
    ("150", "مرتجعات بحقول عادية", [
        "↩️ في المرتجعات: نموذج بحقول عادية لتسجيل مرتجع أو ناقص (أسهل على الموبايل)، ونموذج لتغيير حالة أي سطر (مسودة، اتبعت، اتسوّى) من غير ما تعدّل في الجدول.",
        "🔧 تصحيح داخلي: رقم النسخة الداخلي بقى مطابق للشارة.",
    ]),
    ("149", "مساعد الأدمن بالذكاء الاصطناعي", [
        "💡 في لوحة الأدمن: مفتاح «تحليل بالذكاء الاصطناعي» بيبعت لـ Groq ملخص أرقام مجمّعة بس ويرجع بتحليل وأولويات ومسودات عامة.",
        "🔒 مفيش أسماء حسابات ولا ملفات ولا طلبات فردية، والعدّادات الأقل من 10 متخفية، والسؤال بيتنضّف من إيميلات وأرقام تليفون. لو العينة أقل من 10 مفيش إرسال خالص.",
        "📥 استلام سريع: نموذج بحقول عادية لإضافة صنف مستلم (أسهل على الموبايل) جنب الجدول.",
        "⛔ المساعد مش بينفّذ حاجة: مفيش تغيير باقات ولا إرسال ولا تعطيل حسابات، وده بإيدك. لو الخدمة وقفت بيرجع لمساعد القواعد.",
    ]),
    ("148", "لصق العروض من إكسيل وفلتر الساعات", [
        "📋 في العروض والمقارنة: الصق عرض مورد منسوخ من إكسيل (السطر الأول عناوين الأعمدة) من غير ما تحفظ ملف، مع اسم المورد.",
        "⏱️ فلتر «عروض آخر X ساعة»: يقارن بالعروض اللي اترفعت أو اتلصقت في الفترة دي بس (صفر = الكل).",
        "📥 استلام سريع: الخانات الفاضية بقت فاضية بدل ما تظهر كلمة None، والكميات الفاضية صفر.",
    ]),
    ("147", "مسودة توزيع الطلبية على الموردين", [
        "🔌 في العروض والمقارنة: توزيع الطلبية المقترحة على أكتر من مورد، مع حد أدنى للطلبية لكل مورد وأيام الآجل. مورد تحت حده الأدنى بيتنقل لأرخص بديل لو كل أصنافه ليها بديل، وإلا بيفضل مع علامة.",
        "مسودة بس: مفيش إرسال ولا تواصل مع أي مورد. الآجل بيتحسب في السعر بس لو كتبت نسبة التمويل الشهرية بنفسك.",
    ]),
    ("146", "دليل بداية حسب نوع نشاطك", [
        "🏪 في الرئيسية: اختار نوع نشاطك (صيدلية، موزع، مصنع، محل صغير) يظهرلك ترتيب الشاشات الأنسب ليك وأزرار تفتحها بضغطة. الاختيار بيتحفظ مع إعداداتك.",
        "تنبيه: ده دليل بداية فقط. نفس الأدوات متاحة للكل، ومفيش شاشات منفصلة لكل نشاط لسه.",
    ]),
    ("145", "تعديل سطر الطلب بيتطبق فعلا", [
        "تعديل كمية نفس الطلب والصنف في «سلسلة الطلب» بقى بيتحفظ فعلا ويظهر «اتسجل» بدل رسالة «متسجل قبل كده».",
    ]),
    ("144", "حالة الطلب وتعديل سطر الطلب", [
        "في «سلسلة الطلب»: الطلب اللي لسه ما اتستلمش منه حاجة بقى مكتوب «لسه مستني الاستلام» بدل «تمام».",
        "لو سجّلت نفس الطلب ونفس الصنف تاني بكمية مختلفة، السطر بيتعدّل بدل ما يتضاف سطر تاني ويتجمع (تقدير).",
    ]),
    ("143", "إصلاح زرار الاسترجاع السحابي", [
        "لو دوست «احفظ نسخة دلوقتي» والشاشة فاضية وفيه نسخة محفوظة، بتظهر رسالة المنع وزرار «استرجع آخر نسخة» بيفضل ظاهر تحتها في نفس اللحظة (كان بيستخبى لحد ما الصفحة تتحدّث).",
    ]),
    ("142", "بحث أدق ودليل شامل", [
        "البحث الموحد: اكتب حرفين أو تلاتة من الاسم وتظهرلك اقتراحات تدوس على الصنف اللي تقصده - مفيش اختيار تلقائي لأسماء قصيرة.",
        "البحث بقى بيلاقي الأصناف بالتهجية التانية (زيثرون/xithrone، توسكان/tusskan، زيثروكان/zithrokan، ايرونيل/aironyl) وبتغييرات الحروف الشائعة.",
        "الدليل الشامل في «ما الجديد»: شرح كل قسم في التطبيق بيعمل إيه.",
        "إصلاح شكل عنوان المثائل (كانت بتظهر بأقواس متكررة).",
    ]),
    ("141", "نصائح عامة بمصدر", [
        "في «البحث الموحد»: لو المادة الفعالة للصنف مادة واحدة من 10 مواد شائعة، بتظهر نصايح عامة قصيرة ومعاها رابط المصدر (MedlinePlus). ومفيش جرعات.",
        "الأصناف المركبة أو اللي مش في القايمة ما بتظهرش لها نصايح، ومفيش تخمين.",
    ]),
    ("90", "استوديو تحركات الأسعار", [
        "📈 في «استوديو التقارير»: مسودة «تحركات الأسعار» (الأعلى ارتفاعًا والأعلى انخفاضًا) من سجل عروضك إنت — بتتجهز بس لو الصنف له عرضين بسعرين مختلفين، ومفيش أسماء موردين. تراجعها وتنشرها بنفسك.",
    ]),
    ("140", "تنقل ثابت بخمس أقسام", [
        "شريط فوق كل صفحة بخمس أقسام: اليوم، المشتريات، المخزون والجودة، الموردون والأسعار، بياناتي والإعدادات. القسم اللي إنت فيه متلون، وتحته صفحاته.",
        "سطر «إنت هنا» بيقولك القسم والصفحة، وزر بحث ثابت. لوحة الأزرار الـ11 في الرئيسية اتشالت.",
        "مفيش تغيير في المنطق ولا البيانات. الأدمن لسه منفصل ومجمّع.",
    ]),
    ("139", "أمان الدور وصدق النصوص وإتاحة العربي", [
        "مدخل الأدمن ورقم النسخة مبقوش ظاهرين في شاشة الدخول ولا للصيدلي. الأدمن بيدخل من مدخل خاص، والتحقق بكلمة السر زي ما هو.",
        "النصوص بقت مطابقة لمسار البيانات الفعلي: الملف بيتعالج في ذاكرة جلستك على سيرفر التطبيق ومبيتخزنش، والحفظ السحابي اختياري.",
        "الصفحة معلّمة عربي من اليمين لليسار لقارئات الشاشة، وتباين الشروحات الصغيرة بقى أعلى (من 3.97 لأكتر من 4.5 تقريبًا).",
    ]),
    ("138", "صقل بصري وتحميل أسرع", [
        "شكل أنضف: نظام ألوان وظلال موحّد، بطاقات وجداول بحدود ناعمة، أرقام بعرض ثابت، تبويبات بخط تحديد واضح، وتركيز لوحة المفاتيح أوضح.",
        "تحميل أسرع: الخط بقى يتحمّل بدون ما يوقف رسم الصفحة. الحركة هادية وبتتوقف لو جهازك مضبوط على تقليل الحركة.",
        "مفيش تغيير في المنطق ولا في البيانات.",
    ]),
    ("137", "مساعد الأدمن مجمّع فقط وبيانات غير كافية تحت 10", [
        "تصحيح: في v135 وv136 المساعد كان بيرجّع تقارير باسم الحساب وخطوات شخصية (طلب كلمة سر لعميل بعينه، ترحيب لعميل بعينه). اتشالوا. المساعد دلوقتي بيعرض أرقام مجمّعة بس.",
        "أي عدّاد أصغر من 10 بيظهر «أقل من 10». ولو عدد الحسابات أقل من 10 المساعد بيقول «بيانات غير كافية» وبيعرض ديمو بيانات مصنوعة لو شغّلته.",
        "الملخص والتنزيل والأسئلة كلهم مجمّعين: مفيش اسم حساب ولا طلب فردي ولا سؤال عن حساب بعينه. صفحة إدارة المستخدمين نفسها زي ما هي.",
    ]),
    ("136", "مساعد الأدمن: قرار الصبح وقمع التفعيل وصندوق التسعير", [
        "«قرار الصبح»: إجراء واحد موصى بيه ودليلين بمقاماتهم وتاريخهم، ومكسب ومخاطرة والفحص الجاي. قواعد مكتوب إنها تقدير.",
        "«قمع التفعيل»: سجّل، دخل، دخل آخر 7 أيام، مدفوع، من سجل الحسابات. أول استيراد وأول مسودة أوردر مكتوبين «مش متقاس» لأنهم مش متتبعين، ومفيش مقارنة على عينة صغيرة.",
        "«صندوق التسعير»: حاسبة افتراضية بالجنيه المصري بس (سعر، عدد حسابات، نسبة دفع، تكلفة شهرية). النتيجة افتراضية مش فعلية ومش بتغيّر باقات ولا بتبعت أسعار.",
    ]),
    ("135", "مساعد الأدمن: صحة العميل وخطة الأسبوع والشذوذ", [
        "جدول «صحة الحسابات»: درجة من 100 لكل حساب مرتبة من الأضعف، وسبب كل خصم مكتوب (غياب، انتهاء، طلب كلمة سر). الدرجة تقدير بقواعد معلنة مش تنبؤ.",
        "«خطة الأسبوع»: إجراءات مرتبة بالأولوية وكل إجراء معاه سببه ومقاسه، من سجل الحسابات بس.",
        "كشف شذوذ بقواعد بسيطة (تسجيل جماعي، أغلب الحسابات خاملة، طلبات كلمة سر كتير) وكل واحد بالرقم والمقام. لو مفيش شذوذ بيقول كده والعينة صغيرة.",
        "تقدر تسأل عن عميل بالاسم وتاخد تقرير حسابه (بياناته مش ملفاته)، وتنزّل الملخص والخطة كملف نصي.",
    ]),
    ("134", "مساعد الأدمن: ملخص يومي وتنبيهات ونمو ومسودات", [
        "في صفحة الحسابات تبويب جديد «💡 مساعد الأدمن» للأدمن بس: ملخص الصبح، تنبيهات مرتبة (طلبات كلمة سر، حسابات منتهية ومفعّلة، تجديدات قريبة، حسابات ما دخلتش أو غايبة)، واتجاه التسجيل الأسبوعي.",
        "كل رقم معاه مقامه (مثلا ٢ من ٥)، والتوقع مكتوب تقدير وعينته مكتوبة. مفيش أي سعر سوق أو ميزة مش موجودة.",
        "مسودات رسائل للعملاء (تذكير تجديد، ترحيب، سؤال عن الحال): مسودة بس، انت اللي تراجع وتبعت.",
        "مربع أسئلة بالعربي بيجاوب من سجل الحسابات بس، وبيقول لو السؤال بره اللي يعرفه. ده مساعد قواعد مش ذكاء توليدي.",
        "الخصوصية: المساعد مبيقراش أي ملف أو مخزون أو أسعار لأي مستخدم. بيحسب من اسم وباقة وتواريخ الحساب بس.",
    ]),
    ("133", "حماية من الكتابة فوق نسخة أحدث + استلام بباتش + سعر الفاتورة", [
        "الحفظ السحابي بيتأكد الأول إن النسخة المحفوظة هي نفسها اللي انت حمّلتها أو حفظتها. لو فتحت التطبيق في تابين أو جهازين وحفظت من واحد، التاني مش هيكتب فوقه من غير ما تأكد بنفسك.",
        "ملخص الإدارة بقى فيه عمود «من إجمالي»: كل رقم معاه المقام والتغطية (مثلا ٣ تشغيلة بتاريخ معروف من ٤)، وبيانات الناقصة بتتعدّ لوحدها.",
        "في «سلسلة الطلب» تقدر تسجل سعر الوحدة والمورد. لو سعر الفاتورة مختلف عن سعر الطلب (نص في المية أو أكتر) الحالة بتقولك الفرق بالنسبة.",
        "زر جديد بيضيف الاستلامات اللي فيها باتش وصلاحية لشيت التشغيلات عشان الصرف بالأقدم والسحب يشوفوها. اللي موجود أصلا في الشيت بيتخطّى ومبيتعدّش مرتين.",
    ]),
    ("132", "رفض الملف التالف قبل الاستبدال", [
        "الرفع والاسترجاع بيفحصوا الملف بالكامل قبل تبديل بيانات الشاشة. الملف التالف أو اللي مفيهوش ورقة معروفة بيتمنع من غير مسح بيانات الجلسة.",
        "الورقة المعروفة الفاضية في ملف سليم لسه بتفضي المحتوى القديم عن قصد عند الاسترجاع.",
    ]),
    ("131", "تصدير موحد وكامل", [
        "صفحة تحميل بياناتك والحفظ السحابي بقوا يستخدموا نفس مُصدّر الملف: الحجز والتدقيق وتاريخ المبيعات داخل النسخة.",
        "الإعدادات المسترجعة والمفاتيح الإضافية بتفضل محفوظة، وتعديل صف موجود يغيّر النسخة.",
    ]),
    ("130", "استرجاع بلا خلط", [
        "الاسترجاع والرفع بيستبدلوا محتوى الجلسة بالكامل: الورقة الفاضية مبقتش تسيب بيانات قديمة من ملف تاني.",
        "تغيير الملف بيتعرف من المحتوى حتى لو الاسم والحجم زي ما هما. محاولة الحفظ بتدخل النسخة المرسلة، والنتيجة بتظهر محليا بعد الرد، مش إثبات نجاح داخل نفس النسخة.",
    ]),
    ("129", "سلامة الحفظ والسحب", [
        "بصمة الحفظ بتراجع المحتوى، مش عدد الصفوف بس: تعديل كمية في صف موجود يدخل الملف الجديد.",
        "السحب المسجل مينفعش يتحول لحجز، والمنتهي له تحذير مستقل بالعزل ومنع الصرف.",
        "المبيعات والصلاحيات الناقصة جزئيا بتظهر كبيانات ناقصة بدل علامة سليم.",
        "التوقع محتاج 5 شهور: فصلنا شهر اختيار الطريقة عن شهر الاختبار المستقل، وشلنا وصف الثقة العالية من اختبار شهر واحد.",
    ]),
    ("128", "استرجاع كامل من الحساب", [
        "🔧️ صلحنا ثغرة لقيناها في اختبار لايف: الاسترجاع من حسابك كان بيرجّع كل شيء ما عدا ورقة «سجل التدقيق» و«حجز التشغيلات» و«تاريخ المبيعات». دلوقتي الاسترجاع بيرجّعهم.",
        "فيه اختبار جديد بيطابق كل ورقة في بياناتي.xlsx بمسار الاسترجاع عشان أي ورقة جديدة متتنساش.",
        "المحدود: نسخ اتحفظت قبل النسخة دي كانت بتحتوي الأوراق دي لو كانت موجودة وقتها: الاسترجاع الجديد بيرجّعها.",
    ]),
    ("127", "لقطة offline محمولة", [
        "📄 زرار في أول «مؤشرات الجودة» بينزّل ملف HTML واحد (ملخص الاستثناءات، النواقص، الصلاحيات القريبة، الحجز والسحب) بيتفتح من غير نت ولا الأداة وينفع يتطبع.",
        "لقطة ثابتة وقت الإنشاء مش بتتحدّث، وفيها بياناتك: احفظها عندك بس. مفيش سكريبت ولا روابط خارجية فيها.",
        "المحدود: للقراءة بس. مش بديل عن ملف بياناتي.xlsx للنسخ الاحتياطي.",
    ]),
    ("126", "ملخص الإدارة بالاستثناءات ووصول أفضل على الموبايل", [
        "📍 أول «مؤشرات الجودة»: جدول استثناءات بس (نواقص، صلاحيات، حجز وسحب، موردين، تدقيق، توقع ضعيف) بعدد وإجراء مقترح. مفيش استثناء = «سليم». مصدر ناقص = «بيانات ناقصة» مش سليم.",
        "وصول: إطار تركيز واضح للوحة المفاتيح، أزرار 48px على الموبايل، خط أكبر، وإيقاف الحركة لمن يفضّل كده.",
        "المحدود: ده تقدير تصميم، ما اتجربش على قارئ شاشة ولا موبايل حقيقي لسه.",
    ]),
    ("125", "توقع إعادة الطلب بحجز شهر للاختبار", [
        "📈 في «مؤشرات الجودة»: الصق مبيعات شهرية (صنف، شهر، كمية). لكل صنف عنده 4 شهور متتالية على الأقل، الأداة تخبّي آخر شهر وتجرّب 3 طرق (آخر شهر، متوسط 3 شهور، متوسط مرجّح) وتختار الأدق، وتعرض نسبة الخطأ الفعلية والثقة وكام شهر يكفي الرصيد.",
        "كله «تقدير»: مفيش ضمان ولا موسمية. فجوة في الشهور أو أقل من 4 شهور = «بيانات ناقصة» ومفيش توقع بيتخمّن.",
        "بيتحفظ في ورقة «تاريخ المبيعات» جوه بياناتي.xlsx.",
    ]),
    ("124", "حجز وسحب التشغيلات وتسجيل الحفظ في التدقيق", [
        "🚧 في «مؤشرات الجودة»: تحجز تشغيلة (مؤقت وبتفكه إنت) أو تسجّلها مسحوبة (مبتتفكش من هنا). الاتنين بيستبعدوها من سحب FEFO، وجدول «حجز وسحب» بيوضح الكمية الموجودة منها ومن أنهي مورد جت (من سلسلة الطلب لو مسجلة، وإلا «بيانات ناقصة»).",
        "الحجز والسحب بيتحفظوا في ورقة «حجز التشغيلات» جوه بياناتي.xlsx، وكل حجز/سحب/فك/حفظ سحابي (ناجح أو اتمنع) بيتسجل في سجل التدقيق.",
        "المحدود: مفيش ربط تلقائي بإعلانات هيئة الدواء، إنت اللي بتسجّل السحب. الحذف لسه مش في التدقيق.",
    ]),
    ("123", "سجل التدقيق ومراجعة الشذوذ وسجل مخاطر موسّع", [
        "📄 سجل تدقيق (وقت/حدث/تفاصيل ملخصة بأرقام بس، من غير أسماء أصناف أو أسعار) بيتسجل فيه رفع الملفات، وبيتحفظ في ورقة «سجل التدقيق» جوه بياناتي.xlsx، وبيظهر في صفحة صحة النظام مع تنبيهات: حفظ اتمنع مرتين في ساعة، رفع ملفات كتير، أو حذف.",
        "📋 سجل المخاطر بقى 27 خطر، وكل واحد له كاشف مبكر ووقاية أو بديل آمن وتغطية صريحة: مغطى، جزئي، أو برا سيطرتنا (انقطاع الاستضافة وتغيّر الموقع المصدر: نكتشف بدري ونخفف بس).",
        "المحدود: السجل بيسجل الرفع حاليًا، وتسجيل الحفظ والحذف بيتضاف في الإصدار الجاي.",
    ]),
    ("122", "تمارين الفشل والاسترجاع وميزانية الأخطاء", [
        "🚨 في صفحة صحة النظام (للأدمن): «تمارين الفشل» بتجرب 8 حالات سيئة على بيانات مصنوعة في الذاكرة (ملف تالف، ملف فاضي، حفظ فاسد، أرقام عربية، تاريخ ISO، صيغة إكسيل خبيثة، قطع الشبكة) وبتكتب سليم أو لا.",
        "♻️ «تمرين استرجاع على بياناتك»: بيبني ملفك من الذاكرة ويقراه تاني ويقارن كل ورقة بالعدد والمحتوى، من غير ما يلمس الأصل.",
        "🔌 «فحص Supabase»: نداء قراءة واحد وزمنه. ميزانية الأخطاء (error_budget) محسوبة للحارس الخارجي من عينات الفحص.",
        "المحدود: الذاكرة وحجم قاعدة البيانات الحقيقيين مش مقاسين من جوه التطبيق.",
    ]),
    ("121", "بوابة الأمان: حفظ آمن وتغيّر شكل الملف وبوابة الإصدار", [
        "🔐️ أي حفظ سحابي بيعدّي على بوابة قبل الكتابة: لازم الملف يتفك ويتقرأ وفيه أوراق، ومينفعش يكون أصغر من نصف النسخة السابقة (يتمنع برسالة واضحة). كمان كل عملية حفظ ليها معرّف، فالضغط المزدوج مبيكتبش مرتين.",
        "🔎 لو شكل الملف اتغير (عمود أساسي ناقص في المخزون أو السجل أو الاستلام) بيظهر في «مشاكل متوقعة» بعد الرفع.",
        "المحدود: تعارض جلستين بنفس الحساب لسه مفتوح (محتاج رقم نسخة في السيرفر وده تعديل قاعدة بيانات). بوابة الإصدار (قبل/بعد على ملف + رجوع) سكريبت محلي في scripts/release_gate.py مش جزء من التطبيق.",
    ]),
    ("120", "الحارس: فحص الاستيراد وسجل المخاطر", [
        "🔍 بعد كل استيراد لبياناتي.xlsx بيظهر «مشاكل متوقعة»: أرصدة بالسالب، تواريخ خارج المعقول أو في المستقبل، أسعار صفر أو فاسدة، أسماء بحروف تالفة، تكرارات، استلام مكرر، وتشغيلات من غير صلاحية. بيعلّم بس.",
        "✚ صفحة «صحة النظام وسجل المخاطر» للأدمن: إصدارات المكتبات، ذروة الذاكرة، و17 خطر بالاحتمال والأثر والكاشف والحالة (المفتوح مكتوب مفتوح).",
        "الفحص بيشتغل عند الاستيراد من ملف، مش عند الاسترجاع من السحابة (لسه). مراقبة الحياة المجدولة بتتم من خارج التطبيق كل 6 ساعات.",
    ]),
    ("119", "مساعد المشتريات (قواعد وبياناتك الأول)", [
        "⚙ في «اسأل»: «إيه الناقص؟»، «إيه الراكد؟»، «إيه اللي قرب ينتهي؟»، «ليه كذا في الطلب؟»، «في أسعار غريبة أو تكرار؟». الإجابات بتتحسب من شيتاتك بقواعد ثابتة (من غير نموذج لغوي ومن غير هلوسة)، وبتقول «بيانات ناقصة» لما الداتا مش كفاية.",
        "كشف الشذوذ بيعلّم بس: سعر اتغير 25% أو أكتر، كمية استلام أكبر من 10 أضعاف المعتاد، واستلام مكرر. الحدود دي تقدير.",
        "النموذج اللغوي اختياري وبيصيغ بس: لو مفيش مفتاح مجاني بيتحط في الخزنة، التطبيق بيشتغل بالكامل من غيره. مسودات التفاوض لسه على نفس القوالب القديمة.",
    ]),
    ("118", "حماية ملفات الإكسيل من الصيغ الخبيثة", [
        "🔐️ أي خلية في ملف مرفوع بتبدأ بـ = أو + أو - أو @ (ممكن تكون صيغة إكسيل خبيثة) بتتحمي بعلامة ' قبل ما تتكتب في أي ملف نزّله التطبيق (بياناتي، الطلبات، المسودات). الأرقام السالبة العادية مش بتتأثر. متغطي باختبار بيفتح الملف الناتج ويتأكد إن مفيش صيغة.",
        "المخاطر اللي لسه مفتوحة: نسخ احتياطية متعددة مجربة الاسترجاع (النسخة الليلية على Drive شغالة لكن اختبار الاسترجاع الدوري لسه ما اتعملش)، حسابات مالية (تقريب وضريبة) محتاجة مراجعة بند بند، عرض بيانات قديمة كحديثة (في تواريخ الأسعار)، اعتماد على خدمة واحدة.",
    ]),
    ("117", "سجل المخاطر: المخاطر المسدودة", [
        "🔢 الأرقام العربية (٣٫٥ و١٢٬٥٠٠) بتتقرأ صح في المخزون والتشغيلات والجرد والمبيعات والسلسلة. قبل كده كانت بتتحول لفاضي من غير ما تحس.",
        "🔐️ ملف أكبر من 30 ميجا بيترفض برسالة بدل ما يوقع التطبيق. ملف تالف بيرجع فاضي ومبيعملش خطأ (متغطي باختبار).",
        "المخاطر لسه مفتوحة وصريحة: تثبيت إصدارات المكتبات (pandas/openpyxl)، تعارض الحفظ لو جلستين بنفس الحساب (آخر حفظ بيكسب)، توقف Supabase بعد أسبوع خمول، تغيير شكل الموقع المصدر للأسعار، حد ذاكرة Streamlit المجاني.",
    ]),
    ("116", "مؤشرات الجودة", [
        "📊 تبويب «مؤشرات الجودة»: أيام التغطية (رصيد ÷ مبيعات اليوم)، نقطة الطلب مع خصم الطلبات المفتوحة من سلسلة الطلب، دقة الجرد من جلسات الجرد بتاعتك، سحب FEFO بالأقدم صلاحية (المنتهي بيتحجر ومش بيتصرف)، وأداء الموردين (نسبة التوريد وOTIF) من سلسلة الطلب.",
        "أي صنف من غير مبيعات الشهر بيتعد «بيانات ناقصة» ومش بيتقيم. الحدود (14 يوم، مدة توريد 7، أمان 7، صلاحية قصيرة 90) تقدير وقابلة للتعديل.",
        "مش اتعمل: حجر وسحب بإعلانات رسمية تلقائي (الإعلانات لسه بتتطابق بالاسم بس)، وأداء الموردين محتاج تسجيل المورد في سطر الطلب.",
    ]),
    ("115", "سلسلة الطلب ← استلام ← فاتورة", [
        "🔗 في «أدوات المخزون» تبويب «سلسلة الطلب»: سجّل الطلب والاستلام الجزئي (باتش وصلاحية وعبوة) والفاتورة بنفس رقم الطلب. الشاشة بتعلّم: ناقص، متأخر (بعد 7 أيام، تقدير)، زيادة، فاتورة أكبر من المستلم، فاتورة من غير استلام، عبوة مختلفة، استلام من غير باتش أو صلاحية، صلاحية قصيرة (أقل من 90 يوم، تقدير).",
        "زر الحفظ مرة واحدة: لو ضغطت مرتين مش بيتكرر الصف. بيتحفظ في بياناتي.xlsx وبيتسترجع من السحابة.",
        "مش اتعمل: ربط تلقائي بالطلبات القديمة في «طلباتي» (دي نص مش أسطر)، فالسلسلة بتتسجل بإيدك لحد ما نقرر ندخل أسطر منظمة.",
    ]),
    ("114", "أمان كلمات السر وتأكيد حذف الحساب", [
        "🔐 الحسابات الجديدة في الإدارة المحلية بتتخزن بتشفير أقوى (310 ألف دورة بدل 60 ألف). الحسابات القديمة بتفضل تدخل زي ما هي. حسابات السحابة لسه على التشفير القديم لأني ما قدرتش أتأكد من تغييره على السيرفر من غير ما أخاطر بحسابات شغالة.",
        "✖️ حذف الحساب بقى محتاج: تنزيل نسخة احتياطية الأول، وكتابة اسم المستخدم بالظبط، وكلمة السر، وتأكيد. بيمسح حسابك ونسختك السحابية بس، ومش بيلمس أي حاجة برا التطبيق.",
        "مش اتعمل: انتهاء الجلسة بعد خمول. الجلسة بتنتهي لوحدها لما تقفل الصفحة، وعملتها كده عشان ما تضيعش بيانات غير محفوظة.",
    ]),
    ("113", "سرعة على ملفك الكبير + أسابيع التغطية", [
        "⚡ كل ضغطة في الصفحات كانت بتبني ملف بياناتي.xlsx من جديد (حوالي ١١ ثانية على ملف ١٠ آلاف صنف). دلوقتي الملف بيتبني بس لما تدوس تحميل: الضغطة بقت حوالي ٢ ثانية (قياس على ملفك الحقيقي محليًا).",
        "📅️ «أسابيع التغطية» قابلة للتعديل في الطلب المقترح (الافتراضي أسبوعين، تقدير لصيدلية مصرية). بتأثر بس على الأصناف اللي كميتها من المبيعات، والحد الأدنى بتاعك دايمًا هو الأساس.",
        "قرار مني: الافتراضي أسبوعين وده تقدير مش حقيقة، غيّره براحتك.",
    ]),
    ("112", "استيراد المبيعات وتغطية البيانات", [
        "📈 استيراد مبيعات الشهر من أي ملف إكسيل/CSV (صنف + كمية مباعة + شهر اختياري). الربط بالمخزون بالاسم والتركيز (والشركة لو موجودة) بس. اللي مش متأكد منه بيتعرض ومبيتربطش، وفيه زر تراجع.",
        "الطلب المقترح بيستخدم المبيعات لما مفيش حد أدنى: ضعف مبيعات أسبوع ناقص الرصيد، ومكتوب في عمود «أساس الكمية» إنه تقدير من مبياعتك.",
        "📋 «تغطية البيانات» في صفحة بياناتي: جدول بيقولك إيه اللي ملفك بيسنده وإيه الناقص، بأرقام بس.",
    ]),
    ("111", "دليل سريع وملخص صباح صريح", [
        "دليل سريع لليوم كله في «ما الجديد».",
        "الملخص الأسبوعي لو ملقاش بيانات كفاية (مبيعات، حد أدنى، سجل أسعار، تشغيلات) بيقول كده بدل ما يكتب «كله تمام ✅».",
    ]),
    ("110", "نص الدخول وقايمة «لسه ما اتعملش»", [
        "شاشة الدخول بتقول بوضوح: بياناتك محلية افتراضيًا والحفظ السحابي اختياري.",
        "في «ما الجديد» قايمة صريحة بالحاجات اللي لسه ما اتعملتش.",
    ]),
    ("109", "مفيش كمية متخترعة", [
        "لو ملفك مفيهوش حد أدنى ولا مبيعات: خانة الكمية المقترحة بتبقى فاضية (مش تخمين)، والصنف اللي رصيده صفر بيفضل قدامك للمراجعة وتكتب له الكمية بنفسك.",
        "الكمية بتتحسب بس للصنف اللي له حد أدنى في ملفك. المسودات وتسجيل الطلب بيتجاهلوا الأصناف اللي من غير كمية.",
    ]),
    ("108", "إصلاح: أرقام رسالة الاسترجاع", [
        "رسالة «على الشاشة دلوقتي» بقت بتتحدّث لوحدها بعد التوحيد بدل ما تفضل على الرقم القديم.",
    ]),
    ("107", "توحيد أسرع وأأمن", [
        "ضغطتين على «طبّق التوحيد» مبقوش يكتبوا فوق النسخة الاحتياطية: «تراجع» دايمًا يرجّع للنسخة الأصلية.",
        "النسخة الاحتياطية بتتبني مرة واحدة وتتخزن، فالضغطات جوه قسم المكرر أسرع على الملف الكبير.",
    ]),
    ("106", "إصلاح: رسالة التوحيد وزر التراجع", [
        "بعد التوحيد، الرسالة وزر «تراجع» بيفضلوا ظاهرين فوق (قبل كده كانوا بيختفوا مع قسم المكرر). وشلنا تكرار جملة «الجدول أوسع من الشاشة».",
    ]),
    ("105", "الديمو فيها كود مكرر تجريبي", [
        "في وضع التجربة بقى فيه صنف تجريبي بكودين عشان تجرّب التوحيد بنفسك من غير بياناتك.",
    ]),
    ("104", "نسخة احتياطية إلزامية قبل التوحيد", [
        "«طبّق التوحيد» مقفول لحد ما تنزّل نسخة احتياطية من بياناتك (زر تنزيل جنبه) وتأكد المعاينة.",
        "لحظة التطبيق: الحفظ التلقائي في حسابك بيتقفل، فنسختك المحفوظة في الحساب بتفضل زي ما هي (هي الاحتياطي التاني). الموحدة مبتتحفظش إلا لما تدوس «احفظ نسخة دلوقتي» بنفسك.",
        "زر «تراجع» بيرجّع قبل التوحيد، وبيعرض لك إن الحفظ التلقائي اتقفل.",
    ]),
    ("103", "توحيد الأكواد المكررة (بمعاينة وتراجع)", [
        "🔌 في «مراجعة المكرر»: معاينة بالأرقام للأصناف اللي ليها كودين بنفس الشركة، وزر «طبّق التوحيد» بيجمع الرصيد في صف واحد ويحتفظ بالأكواد القديمة كمرجع، وزر «تراجع» يرجّع اللي كان قبل.",
        "الشركات المختلفة والأصناف اللي رصيدها صفر في الاتنين بتفضل منفصلة. التوحيد على نسخة جوه التطبيق: ملف الإكسل الأصلي مبيتلمسش.",
        "عمود الصلاحية والحد الأدنى في الطلب الموحد مبقاش بيظهر None.",
    ]),
    ("102", "شاشة الطلب الموحد: الناقص ← أرخص عرض على نفس العبوة ← مسودة لكل مورد", [
        "في تبويب «الطلب المقترح»: جدول واحد لكل صنف ناقص مع أرخص عرض على نفس العبوة بالظبط (البونص محسوب في الصافي).",
        "كل سطر عليه مصدر الكمية ومصدر العرض ووقته. مفيش كمية متخترعة، ومفيش دمج تلقائي.",
        "العروض قريبة الانتهاء بتتستبعد، وأقل من الحد الأدنى للمورد بيتنبه عليه، والاسم القريب بس مش نفس العبوة مبيتختارش.",
        "أمان: اختلاف الحرف المنفرد (فيتامين ج / ب) بقى بيمنع الربط. مفيش إرسال لأي مورد: المسودة ليك تراجعها وتبعتها بنفسك.",
    ]),
    ("101", "مراجعة الأسماء المكررة", [
        "🔌 في «الطلب المقترح»: كشف الأسماء المتكررة في المخزون مع تصنيف (صفر + رصيد، كودين، شركات مختلفة) وملف Excel للمراجعة. مفيش دمج ولا مسح تلقائي.",
        "🔁 عمود «كود تاني» في الطلب المقترح بينبّهك لو الصنف رصيده صفر بس عنده رصيد بكود تاني، عشان متطلبوش بالغلط.",
    ]),
    ("100", "ثبات تحميل التطبيق", [
        "لقينا في سجل التطبيق خطأ نادر وقت التحديث (ImportError عند إعادة تحميل الكود). دلوقتي لو حصل، التطبيق بيعيد التحميل لوحده بدل ما يقع.",
    ]),
    ("99", "مطابقة أأمن وتحذير الطلب المقترح", [
        "اختبار على ملف مخزون حقيقي كشف إن المطابقة التقريبية كانت بتربط أصناف بتركيز مختلف (1 جم مع 500 مجم). دلوقتي أي ربط تقريبي لازم يتفق في التركيز وأول كلمة في الاسم، والشك = من غير ربط.",
        "لو ملفك مفيهوش مبيعات ولا حد أدنى، الطلب المقترح بيقولك صراحة إنه تخمين، وبينبّهك على الأسماء المتكررة.",
    ]),
    ("98", "مورد الاستلام من الطلب", [
        "الطلب المقترح مبيحفظش مورد، فعمود المورد كان بيطلع فاضي. دلوقتي تكتب المورد مرة وبيتعبّى لكل الأصناف (اختياري، ومفيش مورد بيتخمّن).",
    ]),
    ("97", "الاستلام من طلب مسجل", [
        "🔗 في «استلام سريع» اختار طلب من «طلباتي» وحمّل أصنافه وكمياته في الجدول، اكتب المستلم فعلًا، والطلب بيتعلّم «استلمت» لما كل أصنافه يتسجل لها استلام (لو جزئي بيفضل مفتوح). الفرق بين المطلوب والمستلم بيظهر تنبيه زي الأول.",
    ]),
    ("96", "اختبارات ثابتة وترتيب «ما الجديد»", [
        "⚗ مجموعة اختبارات بتتشغل قبل كل نشر (١٠ اختبارات حاليًا) بتمنع رجوع أي خطأ اتصلح قبل كده.",
        "«ما الجديد» كان بيعرض النسخة 90 الأول بدل الأحدث — اترتب من الأحدث للأقدم.",
    ]),
    ("95", "أسرع في إعادة التشغيل", [
        "⚡ مطابقة الأسماء بقت بتفتكر النتيجة: لما تعدّل في الشاشة وتعيد الحساب، الأسماء اللي اتطابقت قبل كده مش بتتحسب تاني (في اختبار ٣٠٠٠ صنف مجهول: من 1.6 ثانية لـ 0.02 ثانية في المرة التانية). النتيجة نفسها بالظبط (٨٠٢ اختبار، صفر اختلاف).",
    ]),
    ("94", "ابدأ من هنا", [
        "🎯 على الرئيسية كارت «ابدأ من هنا» بيرتّب أهم حاجة تعملها النهاردة من أرقامك (تشغيلات قربت تنتهي، نواقص، أسعار اتغيرت، راكد) وزرار يفتحها على طول.",
        "❄ عدّاد «راكد / بطيء» في لوحة المتابعة.",
    ]),
    ("93", "الطلب المقترح يعرف الراكد", [
        "❄ في «الطلب المقترح» عمود «ركود» بيعلّم الصنف اللي تحت حده الأدنى وهو راكد أو بطيء في مبيعاتك، وتنبيه يقولك تراجعه قبل ما تطلب.",
    ]),
    ("92", "شفافية ربط الأعمدة", [
        "ℹ️ شاشة ربط الأعمدة بتوضح إن التعرف التلقائي مبني على أسماء شائعة في برامج الصيدليات (زي أورجا) ومش متحقق على تصدير فعلي — راجع الربط بنفسك.",
        "شارة النسخة والفوتر بقوا بيعرضوا رقم النسخة الصحيح.",
    ]),
    ("91", "تنبيه الركود", [
        "❄ في «المخزون والطلبات» تبويب جديد «الراكد»: الأصناف اللي ليها رصيد ومبيعاتها صفر، والبطيئة اللي رصيدها يكفي 6 شهور أو أكتر. اللي مبيعاتها مش مسجلة مش بتتحسب.",
        "شارة النسخة فوق اتظبطت (كانت واقفة على 89).",
    ]),
    ("89", "أيقونات موحدة", [
        "🎨 أيقونة كل قسم بقت نفسها في الرئيسية والتبويبات: 📦 للمخزون، ↩️ للمرتجعات. 📥 بقت للاستلام بس.",
    ]),
    ("88", "استيراد أذكى من برامج الصيدلية", [
        "📥 التعرف على أعمدة تقارير برامج الصيدليات بقى أوسع: «البيان»، «اسم الدواء»، «التشغيله» وغيرهم، بالعربي والإنجليزي.",
        "🔐️ عمود «إجمالي المبيعات» مبقاش يتحسب غلط كمبيعات شهرية — بيتسيب لك تختاره بنفسك في معاينة الربط.",
    ]),
    ("87", "كروت أزرار واقتراحات بتفتح صفحتها", [
        "🔘 كروت الرئيسية (بياناتي، المخزون، سجل الأسعار) تحتها زرار يفتح صفحتها.",
        "💡 اقتراحات «تفكر قبلك» تحتها زرار يفتح الصفحة المناسبة.",
    ]),
    ("84", "جداول أنضف وكروت الموبايل صفين", [
        "♻ الجداول مبقتش بتعرض كلمة None في الخانات الفاضية، بتعرض شرطة.",
        "📱 كروت لوحة المتابعة على الموبايل بقت صفين بدل كارت في كل شاشة.",
    ]),
    ("83", "توقيت القاهرة وحماية الحفظ التلقائي", [
        "🕒 أوقات الحفظ والاسترجاع بقت بتوقيت القاهرة (كانت بتظهر بتوقيت السيرفر).",
        "🔐️ الحفظ التلقائي مش هيكتب فوق نسختك المحفوظة لو الشاشة فاضية — بيقولك استرجع الأول.",
    ]),
    ("82", "رسالة الاسترجاع بتفضل", [
        "بعد «استرجع آخر نسخة من حسابي» بتظهر رسالة ثابتة فوق: الساعة كام اتسترجعت وعلى الشاشة كام صنف في المخزون والمرجع والسجل — مبتختفيش مع إعادة تحميل الصفحة.",
    ]),
    ("81", "عزل بياناتك على السيرفر", [
        "🔒 التطبيق بقى بيكلم قاعدة البيانات بمفتاح محدود: مفيش وصول مباشر لأي جدول، وكل حساب بيقرا نسخته هو بس بتوكن مؤقت (12 ساعة).",
        "🔐️ بعد 8 محاولات دخول غلط الحساب بيتقفل 15 دقيقة، وحفظ نسخة فاضية مبقاش يمسح نسختك المحفوظة.",
    ]),
    ("80", "تحذير الوضع العام اتحدّث", [
        "⚙ الوضع العام (Groq): مفعّل عندهم عدم الاحتفاظ بالبيانات. لسه متلزقش بيانات خاصة هناك.",
        "✖️ حذف الحساب بنفسك من قسم ☁️ (نسخة 79) شغال ومتجرب.",
    ]),
    ("76", "شريط السحابة بيقول حالتها الحقيقية", [
        "شريط الحالة فوق كان بيقول «الحفظ السحابي شغال» حتى وهو مقفول — دلوقتي بيوضح: متصل + مقفول، أو شغال فعلًا. الحفظ السحابي اختياري وبيشتغل بس لما تفتحه بنفسك من صفحة بياناتي.",
    ]),
    ("75", "قارئ عروض أذكى + المقارنة تشوف مخزون بياناتي", [
        "رفع عرض مورد كنص من غير كلمة «جنيه» بيتقري دلوقتي: «صنف - سعر 55 - خصم 14%» أو «صنف - 55 - 14%» — قبل كده كانت بتطلع 0 عرض.",
        "صفحة العروض والمقارنة بتستخدم مخزون بياناتي المتحمّل على طول — مش لازم تعدي على صفحة المخزون الأول.",
        "شريط النسخة جوه التطبيق كان بيعرض عنوان نسخة قديمة — اتظبط.",
    ]),
    ("74", "استوديو التقارير + مقارنة تجريبية", [
        "📣 استوديو التقارير (في «أدوات إضافية»): مسودة «أعلى الخصومات» جاهزة من بياناتك إنت بس — تراجعها وتنشرها بنفسك، والتطبيق مش بينشر أي حاجة.",
        "⚗ وضع التجربة: زرار «قارن عروض تجريبية» بيورّي شاشة المقارنة شغالة من غير ما ترفع ملفات.",
        "💬 اسأل التطبيق: السؤال عن صنف باسمه الكامل بيرجعه هو بس (كان بيجيب الأصناف الشبيهة كمان).",
        "👥 مساعد التفاوض: بيوضح قراءته للسعر والخصم (قبل ولا بعد الخصم) عشان أي غلط فهم يتلقط فورًا.",
        "🔎 البحث الموحد: خانة الباركود مكتوب عليها «اكتب ودوس Enter»."]),
    ("73", "الديمو بيشتغل من بيانات الجلسة", [
        "📅 قريب الانتهاء بيقرأ تشغيليات «بياناتي» على طول — مش محتاج ملف منفصل.",
        "📦 تبويب المخزون بيقرأ مخزون «بياناتي» من الجلسة.",
        "⚗ بيانات الديمو كلها أسماء وهمية صريحة، وصائد الهامش بيشتغل في الديمو بأسعار جمهور وتكاليف تجريبية."]),
    ("72", "الحفظ السحابي أثبت", [
        "☁️ فحص اتصال السحابة مرة واحدة في الجلسة، وقايمة الحسابات بتتحدّث من السحابة كل ما الصفحة تتفتح."]),
    ("71", "بوابة دخول كاملة", [
        "🔐 دخول حقيقي: اسم مستخدم وكلمة سر لكل واحد — خلاص مفيش كلمة سر واحدة للكل.",
        "🆕 إنشاء حساب جديد من نفس الشاشة في ثواني، من غير ما حد يعملهولك.",
        "❓ نسيت بياناتك؟ دوّر على اسم المستخدم باسمك المسجّل، أو سجّل طلب إعادة تعيين كلمة سر بيوصل للأدمن فورًا.",
        "🔐️ صفحة الحسابات بقت مقفولة بكلمة سر الأدمن، وفي زرار 🚪 خروج في كل صفحة.",
        "☁️ تسجيل الدخول بيفعّل حساب الحفظ السحابي الاختياري بتاعك تلقائيًا.",
    ]),
    ("70", "جرّبها ببيانات وهمية", [
        "⚗ وضع تجربة كامل: زرار واحد بيملا كل الشاشات ببيانات تجريبية معلَّمة (دواء تجريبي / شركة تجريبية / مورد تجريبي) — تشوف الأداة شغالة من غير ما ترفع أي حاجة.",
        "🚩 لافتة «وضع التجربة» ظاهرة في كل صفحة طول ما البيانات الوهمية شغالة، وزرار مسح بيرجعك لملفك الحقيقي في ثانية.",
        "🔒 الحفظ السحابي وتنبيهات الحفظ مقفولة أثناء التجربة — مستحيل بيانات وهمية تترفع أو تتلخبط مع بياناتك.",
        "🔧 تصحيح تنبيه صفحة بياناتي: كان بيقول «سجل العروض» وهو بيفحص «سجل الأسعار» — بقى كل تنبيه باسم شيته الصح.",
    ]),
    ("69", "شغلك محفوظ ومش بيضيع", [
        "💾 تنبيه حفظ في كل صفحة: أي تعديل بيظهر معاه زرار «حمّل النسخة المحدّثة دلوقتي» فورًا، ولو قفلت الصفحة والمتصفح سمح بيحذّرك قبل الخروج.",
        "📜 سجل العروض و🔢 فروقات الجرد بقوا بيتسجّلوا جوه ملفك نفسه — بيرجعوا معاه في أي جلسة جديدة.",
        "☁️ اختياري تمامًا: احفظ نسخة من شغلك في حسابك الخاص على السيرفر ترجعها من أي جهاز — مقفول إلا لو فتحته بنفسك، وتمسحه في أي وقت بزرار واحد.",
        "⚙ توضيح أدق في الوضع العام: سؤالك بيخرج لـ Groq (كان ممكن يتخزّن عندهم لحد 30 يوم، ودلوقتي مفعّل عدم الاحتفاظ) — متلزقش بيانات خاصة هناك.",
    ]),
    ("68", "وضع الجرد وتاريخ العروض", [
        "🔢 وضع الجرد: عدّ الرفوف صنف صنف وشوف الفرق بين المسجل والفعلي في لمحة.",
        "📜 لما ترفع عرض مورد اشتغلت معاه قبل كده في الجلسة، التطبيق يفكرك بتاريخ آخر عرض منه.",
        "🆕 صفحة «ما الجديد» دي: ملخص كل نسخة بيضيف إيه.",
    ]),
    ("67", "واجهة متسقة وأوضح - تكملة", [
        "تلميح «اسحب الجدول» بقى موحّد تحت كل جدول وجدول إدخال، من غير تكرار.",
    ]),
    ("66", "واجهة متسقة وأوضح", [
        "أيقونات واضحة لأزرار الرئيسية، وتوحيد أوصاف الصفحات والألوان.",
    ]),
    ("65", "مقارنة أسرع وأدق", [
        "تحسين سرعة ودقة مطابقة الأصناف في المقارنة.",
        "💬 الوضع العام في «اسأل التطبيق»: اسأل أي حاجة بره بياناتك (نموذج مجاني، بيرد عام).",
    ]),
    ("64 وقبلها", "الأساس", [
        "الحسابات والاشتراكات، رادار الأسعار، البحث الموحد، الإدخال بالباركود، مطابقة الفاتورة، الاستلام السريع، والنسخ الاحتياطي.",
    ]),
]

def _friendly_err(e, what="العملية دي"):
    """v163: plain-language error with a retry hint; the technical detail stays in a collapsed box."""
    st.error(f"{what} ماتمتش. جرّب تاني بعد ما تتأكد من الملف أو الأرقام اللي دخلتها. لو اتكررت، حمّل بياناتي المحدّثة الأول وابعت لي الخطوات.")
    try:
        with st.expander("تفاصيل فنية (للدعم)"):
            st.code(str(e)[:400])
    except Exception:
        pass


def _go(p):
    st.session_state["_page"] = p

# ---------- v140: شريط التنقل الثابت (5 أقسام) ----------
_SECTIONS = [
    ("today", "🏠", "اليوم", ["home", "ask"]),
    ("buy", "📝", "المشتريات", ["offers", "invoice", "receive"]),
    ("inv", "📦", "المخزون والجودة", ["stock"]),
    ("sup", "👥", "الموردون والأسعار", ["tools", "search"]),
    ("sell", "💸", "البيع والتوزيع", ["sales", "dist"]),
    ("mine", "⚙️", "بياناتي والإعدادات", ["data", "download", "whatsnew", "accounts"]),
]
_SUB_NAMES = {"home": "الصفحة الرئيسية", "ask": "اسأل التطبيق", "offers": "العروض والمقارنة", "invoice": "مطابقة الفاتورة",
              "receive": "استلام سريع", "stock": "المخزون والطلبات", "tools": "سجل الأسعار وذاكرة المورد والتفاوض",
              "search": "البحث الموحد", "data": "بياناتي", "download": "تحميل بياناتك", "whatsnew": "ما الجديد",
              "sales": "💸 البيع", "dist": "🚚 التوزيع",
              "accounts": "الحسابات والاشتراكات"}
def _section_of(p):
    for _k, _i, _n, _ps in _SECTIONS:
        if p in _ps: return (_k, _i, _n, _ps)
    return _SECTIONS[0]
def _render_shell(p):
    _sk, _si, _sn, _sps = _section_of(p)
    with st.container(key="topnav"):
        _cols = st.columns(len(_SECTIONS))
        for _c, (_k, _i, _n, _ps) in zip(_cols, _SECTIONS):
            with _c:
                st.button(f"{_i} {_n}", key=f"sec_{_k}", use_container_width=True,
                          type="primary" if _k == _sk else "secondary", on_click=_go, args=(_ps[0],), help="يفتح الصفحة دي")
    _vis = [x for x in _sps if x != "accounts" or st.session_state.get("admin_ok")]
    if len(_vis) > 1:
        with st.container(key="subnav"):
            _cs = st.columns(len(_vis))
            for _c, _x in zip(_cs, _vis):
                with _c:
                    st.button(_SUB_NAMES.get(_x, _x), key=f"sub_{_x}", use_container_width=True,
                              type="primary" if _x == p else "secondary", on_click=_go, args=(_x,), help="ينفّذ: ")
    _bc = f"إنت هنا: {_si} {_sn} › {_SUB_NAMES.get(p, '')}"
    _b1, _b2 = st.columns([5, 1])
    with _b1:
        st.markdown(f"<div class='crumb'>{_bc}</div>", unsafe_allow_html=True)
    with _b2:
        st.button("🔎 بحث", key="nav_search_top", use_container_width=True, on_click=_go, args=("search",), help="يبحث باللي كتبته")
    _tipcap(_sn)
    if _SUB_NAMES.get(p) and _tip_for(_SUB_NAMES.get(p)) and _SUB_NAMES.get(p) != _sn: _tipcap(_SUB_NAMES.get(p))
_render_shell(_page)

# ---- v185: التحميل التلقائي لنسختك المحفوظة بعد الدخول (من غير أي خطوة يدوية) ----
def _payload_bytes(_row, _logs=None):
    """بايتات بياناتي.xlsx من اللي محفوظ في الحساب: حزمة v187 أو نسخة قديمة base64.
    _logs: السجلات التلاتة من جدولهم، بتدخل في الملف اللي بيتحمّل (v192)."""
    import base64 as _b64p
    _d = (_row or {}).get("data") or ""
    if str(_d).startswith(PACK_MAGIC):
        _fr = unpack_frames(_b64p.b64decode(str(_d)[len(PACK_MAGIC):]))
        if _logs:
            _fr.update(_logs)
        return build_my_data(**_fr)
    return _b64p.b64decode(_d)

def _logs_fetch(_u, _k):
    """يقرا السجلات التلاتة من جدولهم. بيرجّع (إطارات, سبب أو None)."""
    _fr, _e = logs_load(_u, _k, st.session_state.get("cloud_token"))
    if _e:
        st.session_state["logs_loaded"] = False
        return {}, _e
    st.session_state["logs_loaded"] = True
    _fps = {}
    for _p in LOGS_PARTS:
        _fps[_p] = logs_fingerprint(logs_to_chunks(_fr.get(_p)))
    st.session_state["logs_saved_fp"] = _fps
    return _fr, None

def _logs_save_changed(_u, _k):
    """يحفظ الأجزاء اللي اتغيرت بس. بيرجّع (تم؟, رسالة قصيرة).
    لو الجلسة مش متأكدة إنها قارية السجلات من السيرفر، ميكتبش عليها خالص (فشل مغلق)."""
    if not st.session_state.get("logs_loaded"):
        return False, "الجلسة مش متأكدة من نسخة السجلات اللي على السيرفر، فما رفعناش."
    _fps = dict(st.session_state.get("logs_saved_fp") or {})
    _frames = _logs_frames()
    _done = []
    for _p in LOGS_PARTS:
        _ch = logs_to_chunks(_frames.get(_p))
        _fp = logs_fingerprint(_ch)
        if _fps.get(_p) == _fp:
            continue
        _ok, _e = logs_save(_u, _k, st.session_state.get("cloud_token"), _p, _ch)
        if not _ok:
            return False, _e
        _fps[_p] = _fp
        st.session_state["logs_saved_fp"] = _fps
        _done.append("%s %d" % (MYDATA_SHEETS.get(_p, _p), sum(len(c["data"]) for c in _ch)))
    return True, ("اتحفظ: " + "، ".join(_done)) if _done else ""

def _cloud_autoload():
    """ينزّل آخر نسخة محفوظة في حساب المستخدم ويحمّلها في الذاكرة. يرجّع (ok, reason)."""
    import base64 as _b64c, io as _ioc
    _u_, _k_ = sb_config(st.secrets.get)
    _tok_ = st.session_state.get("cloud_token")
    if not (_u_ and _k_ and _tok_):
        return False, "no_cloud"
    _row_, _e_ = user_data_load(_u_, _k_, _tok_)
    if _e_:
        return False, "net"
    _lg_, _lgerr_ = _logs_fetch(_u_, _k_)
    if _lgerr_:
        st.session_state["logs_load_note"] = ("السجلات التلاتة (سجل الأسعار وسجل العروض والتشغيلات) ماتحمّلتش دلوقتي: "
                                              + str(_lgerr_))
    if not _row_ or not _row_.get("data"):
        return False, "empty"
    try:
        # v199: لو الحزمة PAK1، منبنيش إكسل ونقراه تاني. البناء + القراءة كانوا 48 ثانية و495 ميجا،
        # وده كان بيخلي جسم الصفحة ما يوصلش على السيرفر المجاني. الأجزاء بتتفك في 0.3 ثانية.
        _d0_ = str((_row_ or {}).get("data") or "")
        if _d0_.startswith(PACK_MAGIC):
            _fr0_ = unpack_frames(__import__("base64").b64decode(_d0_[len(PACK_MAGIC):]))
            if _lg_:
                _fr0_.update(_lg_)
            _md0_ = {_k: _v for _k, _v in _fr0_.items() if _k in MYDATA_SHEETS}
            st.session_state["mydata_raw"] = None
            _merge_md(_md0_)
            st.session_state["mydata_saved_fp"] = _mydata_fp()
            st.session_state["cloud_row"] = _row_
            st.session_state["cloud_conflict"] = False

            def _na0(_k):
                try:
                    return len(st.session_state.get("mydata_" + _k))
                except Exception:
                    return 0
            st.session_state["restore_banner"] = (
                f"اتحمّلت نسختك المحفوظة تلقائيًا بعد الدخول (آخر حفظ في حسابك: {_cairo_str(_row_.get('updated_at'))}) ✅ "
                f"على الشاشة دلوقتي: {_na0('stock'):,} صنف في المخزون، {_na0('reference'):,} صنف في المرجع، "
                f"{_na0('history'):,} صف في السجل. مفيش أي خطوة محتاجة منك.")
            return True, "ok"
        _raw_ = _payload_bytes(_row_, _lg_)
        _valid_, _verr_ = validate_mydata_workbook(_raw_)
        if not _valid_:
            return False, "invalid"
        _md_ = load_my_data(_ioc.BytesIO(_raw_), only=tuple(k for k in MYDATA_SHEETS if k not in _LAZY_KEYS) + ("offer_log", "counts", "custret", "qrel"))
        try:
            _names_ = set(pd.ExcelFile(_ioc.BytesIO(_raw_)).sheet_names)
        except Exception:
            _names_ = set()
        for _dk_ in _LAZY_KEYS:
            if MYDATA_SHEETS[_dk_] in _names_:
                _md_[_dk_] = _LazySheet(_dk_)
        st.session_state["mydata_raw"] = _raw_
        _merge_md(_md_)
        st.session_state["mydata_saved_fp"] = _mydata_fp()
        st.session_state["cloud_row"] = _row_
        st.session_state["cloud_conflict"] = False
        def _na(_k):
            try: return len(st.session_state.get("mydata_" + _k))
            except Exception: return 0
        st.session_state["restore_banner"] = (
            f"اتحمّلت نسختك المحفوظة تلقائيًا بعد الدخول (آخر حفظ في حسابك: {_cairo_str(_row_.get('updated_at'))}) ✅ — "
            f"على الشاشة دلوقتي: {_na('stock'):,} صنف في المخزون، {_na('reference'):,} صنف في المرجع، "
            f"{_na('history'):,} صف في السجل. مفيش أي خطوة محتاجة منك.")
        return True, "ok"
    except Exception:
        return False, "read"

if st.session_state.get("cloud_token") and not st.session_state.get("demo_mode") and not st.session_state.get("cloud_autoload_done"):
    if not st.session_state.get("mydata_loaded"):
        _al_ok, _al_why = _cloud_autoload()
        st.session_state["cloud_autoload_done"] = _al_why
        if _al_why in ("invalid", "read", "net"):
            st.session_state["cloud_autoload_note"] = "read" if _al_why == "net" else _al_why
    else:
        st.session_state["cloud_autoload_done"] = "has_data"

if st.session_state.get("cloud_autoload_note") == "invalid":
    st.error("النسخة المحفوظة في حسابك مش سليمة، فمش حمّلناها عشان منضيّعش اللي على الشاشة. تقدر تجربها بنفسك من «بياناتي والإعدادات › بياناتي» — وفي نفس الصفحة زرار نسخة احتياطية.")
elif st.session_state.get("cloud_autoload_note") == "read":
    st.warning("مقدرناش ننزّل نسختك المحفوظة دلوقتي (مشكلة اتصال). نسختك على السيرفر زي ما هي — حدّث الصفحة، أو استرجعها من «بياناتي والإعدادات › بياناتي».")

if st.session_state.get("logs_load_note"):
    st.warning(st.session_state.pop("logs_load_note"))

if st.session_state.get("restore_banner"):
    _rb = st.session_state["restore_banner"]
    if "على الشاشة دلوقتي:" in _rb:
        def _nn(_k):
            try: return len(st.session_state.get("mydata_" + _k))
            except Exception: return 0
        _rb = (_rb.split("على الشاشة دلوقتي:")[0] +
               f"على الشاشة دلوقتي: {_nn('stock'):,} صنف في المخزون، {_nn('reference'):,} صنف في المرجع، "
               f"{_nn('history'):,} صف في السجل. (الأرقام بتتحدّث لوحدها بعد أي توحيد أو تعديل.)")
    st.success(_rb)
    _cb1, _cb2 = st.columns(2)
    with _cb1:
        if st.button("تمام، اخفي الرسالة", key="restore_banner_x_g", help="يخفي الرسالة دي"):
            st.session_state.pop("restore_banner", None)
            st.rerun()
    with _cb2:
        if st.button("ابدأ من غير النسخة المحفوظة (من غير ما تتمسح من حسابك)", key="restore_banner_skip", help="يفضي الشاشة من غير ما يلمس نسختك على السيرفر"):
            for _k3 in list(st.session_state.keys()):
                if _k3.startswith("mydata_") or _k3 in ("manual_map", "md_salt"):
                    st.session_state.pop(_k3, None)
            st.session_state["cloud_autoload_done"] = "skip"
            st.session_state.pop("restore_banner", None)
            st.rerun()

if _page == "home":
    st.markdown("""<div class='hero'>@@VB@@
<h1>مساعد الصيدلي</h1>
<p>مشتريات صيدليتك في مكان واحد: المخزون، العروض، المقارنة، والأسعار - من ملفك أنت.</p>
</div>""".replace("@@VB@@", _vb()), unsafe_allow_html=True)
    _hh1, _hh2 = st.columns([3, 1])
    with _hh1:
        if st.session_state.get("cloud_user"):
            st.caption("👤 @" + st.session_state["cloud_user"] + ((" · " + st.session_state["user_name"]) if st.session_state.get("user_name") else ""))
        elif st.session_state.get("admin_ok"):
            st.caption("🔐️ داخل كأدمن")
        _sbh = _cloud_health()
        if _sbh is True:
            if (st.session_state.get("mydata_settings") or {}).get("cloud_save") == "on":
                st.caption("☁️ السحابة متصلة ✅ — الحفظ السحابي شغال في حسابك.")
            else:
                st.caption("☁️ حسابك متصل — الحفظ السحابي مقفول (تفتحه من صفحة بياناتي لو حبيت).")
        elif _sbh is False:
            st.caption("☁️ السحابة مش راددة دلوقتي ⛔ — التطبيق شغال محلي، والحفظ السحابي هيستنى لحد ما ترجع.")
    with _hh2:
        st.button("🚪 خروج", key="nav_logout_home", use_container_width=True, on_click=_do_logout, help="يسجّل خروجك من حسابك")
    if st.session_state.get("admin_ok"):
        _rr = _open_reset_requests()
        if _rr:
            st.warning("طلبات إعادة تعيين كلمة سر مفتوحة: " + "، ".join("@" + _u for _u in _rr) + " — جهزله كلمة سر جديدة من صفحة «الحسابات والاشتراكات».")
    if not st.session_state.get("mydata_loaded") and not st.session_state.get("demo_mode"):
        st.info("ابدأ من هنا: ارفع ملف بياناتك، أو جرّب بيانات تجريبية واضحة (وهمية ومعلَّمة) تشوف الأدوات شغالة.")
        _lc1, _lc2 = st.columns(2)
        _lc1.button("📁 ارفع بياناتي", key="lead_upload", type="primary", use_container_width=True, on_click=_go, args=("data",))
        _lc2.button("⚗ جرّب ببيانات تجريبية", key="lead_demo", use_container_width=True, on_click=_load_demo)
    if st.session_state.get("mydata_loaded") or st.session_state.get("demo_mode"):
        _ms = st.session_state.get("mydata_stock")
        _c1, _c2, _c3 = st.columns(3)
        _c1.metric("ملف بياناتي", "تجريبي ⚗" if st.session_state.get("demo_mode") else ("مرفوع ✅" if st.session_state.get("mydata_loaded") else "لسه"))
        _c2.metric("أصناف المخزون", f"{len(_ms):,}" if _ms is not None and len(_ms) else "—")
        _c3.metric("سجل الأسعار", "فيه ✅" if _md_lazy("history") is not None and len(_md_lazy("history")) else "—")
        _c1.button("📁 افتح بياناتي", key="kpi_data", use_container_width=True, on_click=_go, args=("data",))
        _c2.button("📦 افتح المخزون", key="kpi_stock", use_container_width=True, on_click=_go, args=("stock",))
        _c3.button("📜 افتح سجل الأسعار", key="kpi_hist", use_container_width=True, on_click=_go, args=("tools",))
        st.caption("استخدم الأقسام الخمسة فوق للتنقل — كل حاجة مربوطة بملف بياناتي.")
    _BIZ = {k: (v["guide"], [(lbl, pg) for lbl, pg in v["links"]]) for k, v in BIZ_PROFILES.items()}
    _set0 = st.session_state.get("mydata_settings") or {}
    _cur = canon_biz(_set0.get("biz_type"))
    _opts = list(_BIZ.keys())
    _pick = st.selectbox("🏪 نوع نشاطك", _opts, index=_opts.index(_cur), key="biz_type_sel")
    if _pick != _set0.get("biz_type"):
        _set1 = dict(_set0); _set1["biz_type"] = _pick
        st.session_state["mydata_settings"] = _set1
    st.info("دليل البداية: " + _BIZ[_pick][0])
    _bcs = st.columns(len(_BIZ[_pick][1]))
    for _bc_, (_bl, _bp) in zip(_bcs, _BIZ[_pick][1]):
        _bc_.button(_bl, key="biz_go_" + _bp, use_container_width=True, on_click=_go, args=(_bp,))
    st.caption("دليل بداية فقط: نفس الأدوات متاحة للكل، ومفيش شاشات منفصلة لكل نشاط لسه.")
    morning_dashboard()
    if st.session_state.get("mydata_loaded"):
        with st.expander("📅️ ملخص الأسبوع (نص جاهز تنسخه)"):
            try:
                _ws = weekly_summary(
                    stock=st.session_state.get("mydata_stock"),
                    history=_md_lazy("history"),
                    batches=st.session_state.get("mydata_batches"),
                    orders=st.session_state.get("mydata_orders"),
                    controlled=st.session_state.get("mydata_controlled"),
                    recv=st.session_state.get("mydata_recv"),
                    reasons=st.session_state.get("mydata_reasons"))
                st.code(_ws, language=None)
                st.download_button("⬇️ حمّل الملخص (نص)", data=_ws.encode("utf-8-sig"),
                                   file_name="weekly_summary.txt", mime="text/plain",
                                   key="ws_dl", use_container_width=True, help="يحمّل ملخص النتائج كملف نصي")
            except Exception:
                st.warning("مقدرناش نجهز الملخص من الملف ده — راجع شيتات بياناتي.")
            st.caption("كل الأرقام من ملفك إنت: وصف للي موجود، مش توقع ولا توصية شراء. النص ليك إنت — انسخه وابعته لنفسك أو لأي حد بإيدك.")
    think_ahead(page="home")
    st.stop()

_hc1, _hc2, _hc3 = st.columns([1, 3, 1])
with _hc2:
    st.markdown(f"**{_PAGE_NAMES.get(_page, '')}**")
    if st.session_state.get("cloud_user"):
        st.caption("👤 @" + st.session_state["cloud_user"] + ((" · " + st.session_state["user_name"]) if st.session_state.get("user_name") else ""))
    elif st.session_state.get("admin_ok"):
        st.caption("🔐️ داخل كأدمن")
with _hc3:
    st.button("🚪 خروج", key="nav_logout", use_container_width=True, on_click=_do_logout, help="يسجّل خروجك من حسابك")

if _page == "data":
    page_chip("📁", "بياناتي", "ملفك الواحد فيه كل حاجة", "#0d7377", "#14919b")
    st.subheader("١) ملف بياناتي (كل حاجة في ملف واحد)")
    st.caption("ارفع بياناتي.xlsx أول ما تفتح: بيرجّع الروابط وسجل الأسعار وخصومات الأصناف وإعداداتك ومدة توريد كل مورد، ولو فيها قائمة أسعار الجمهور بيظهر سعر الجمهور جنب الأصناف ويتعلّم أساسي كل صنف من عروضك وفواتيرك (تقديري). في آخر الشغل حمّل النسخة المحدّثة من تحت وخزّنها عندك للمرة الجاية. مفيش ملف أول مرة؟ سيبه فاضي والتطبيق هيجهزهولك.")
    myf = st.file_uploader("بياناتي.xlsx", type=["xlsx","xls"], key=f"up_mydata_{st.session_state.get('up_n',0)}")
    if myf is not None and myf.size > 30 * 1024 * 1024:
        st.error("الملف أكبر من 30 ميجا. اضغطه أو قسّمه (الحد ده بيحمي التطبيق من الانهيار).")
        myf = None
    if myf is not None and st.session_state.get("mydata_loaded") != (myf.name, content_digest(myf.getvalue().hex())):
        _valid, _validation_error = validate_mydata_workbook(myf.getvalue())
        if not _valid:
            st.error(_validation_error)
            st.stop()
        _raw_up = myf.getvalue()
        md = load_my_data(io.BytesIO(_raw_up), only=tuple(k for k in MYDATA_SHEETS if k not in _LAZY_KEYS) + ("offer_log", "counts", "custret", "qrel"))
        try:
            _xl_names = set(pd.ExcelFile(io.BytesIO(_raw_up)).sheet_names)
        except Exception:
            _xl_names = set()
        for _dk in _LAZY_KEYS:
            if MYDATA_SHEETS[_dk] in _xl_names:
                md[_dk] = _LazySheet(_dk)
        st.session_state["mydata_raw"] = _raw_up
        _merge_md(md)
        st.session_state["mydata_loaded"] = (myf.name, content_digest(myf.getvalue().hex()))
        st.session_state["import_issues"] = [("high", t_) for t_ in format_drift(md)] + inspect_import(md)
        st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "رفع بياناتي", "%d صف مخزون، %d مشكلة متوقعة" % (len(md.get("stock")) if md.get("stock") is not None else 0, len(st.session_state["import_issues"])))
        st.session_state.pop("demo_mode", None)
        st.session_state["mydata_saved_fp"] = _mydata_fp()
        got = []
        if md["links"]: got.append(f"{len(md['links'])} ربط")
        if md["history"] is not None: got.append(f"{len(md['history'])} عرض في سجل الأسعار")
        if md["suppliers"] is not None: got.append(f"{len(md['suppliers'])} مورد")
        if md.get("discounts") is not None: got.append(f"خصومات {len(md['discounts'])} صنف")
        if md.get("public") is not None: got.append(f"أسعار الجمهور الرسمية ({len(md['public'])} صنف)")
        if md.get("item_disc") is not None: got.append(f"أساسي متعلم لـ {len(md['item_disc'])} صنف")
        if md.get("reference") is not None: got.append(f"مرجع فارما أوفرسيز ({len(md['reference']):,} صنف)")
        if md.get("stock") is not None: got.append(f"المخزون ({len(md['stock']):,} صنف)")
        if md.get("batches") is not None: got.append(f"التشغيلات ({len(md['batches']):,} باتش)")
        if md.get("returns") is not None: got.append(f"مرتجعات ونواقص ({len(md['returns']):,} سطر)")
        if md.get("cofix") is not None: got.append(f"تصحيحات شركات ({len(md['cofix'])})")
        if md.get("controlled") is not None: got.append(f"سجل مواد مخدرة ({len(md['controlled'])} حركة)")
        if md["settings"]: got.append("الإعدادات")
        st.success("اتحمّلت بياناتك" + (": " + "، ".join(got) if got else " (الملف فاضي أو مش مفهوم، هيبدأ من الصفر)."))
    with st.expander("📚 أرشيف عروض الموردين (بيتحفظ مع بياناتك)", expanded=False):
        _arch_d = st.session_state.get("mydata_offers_arch")
        try:
            _arch_n = len(_arch_d)
        except Exception:
            _arch_n = 0
        if not _arch_n:
            st.caption("لسه مفيش عروض محفوظة. ارفع عروض الموردين من «العروض والمقارنة» وهيتمنوا هنا لوحدهم، "
                       "وبيرجعوا مع بياناتك أول ما تدخل.")
        else:
            _ads = sorted(set(_arch_d["التاريخ"].astype(str)))
            st.caption("%d عرض من %d مورد (من %s لـ %s). محفوظة جوه بياناتي.xlsx — بترجع لوحدها بعد أي دخول." % (
                _arch_n, _arch_d["المورد"].nunique(), _ads[0], _ads[-1]))
            st.download_button("⬇️ نزّل عروض-الموردين.xlsx", _arch_xlsx_bytes, "عروض-الموردين.xlsx",
                               key="arch_dl", help="نسخة كاملة من أرشيف عروضك عندك على الجهاز")
            if st.button("🧹 امسح أرشيف العروض من الملف", key="arch_clear", help="يمسح العروض المحفوظة من بياناتك — مش بيلمس أي حاجة تانية"):
                st.session_state["arch_clear_confirm"] = True
            if st.session_state.get("arch_clear_confirm"):
                st.warning("المسح هيمسح %d عرض من ملفك (المخزون والمرجع وسجل الأسعار مش هيتلمسوا)." % _arch_n)
                if st.button("نعم، امسح الأرشيف", key="arch_clear_yes"):
                    st.session_state["mydata_offers_arch"] = None
                    st.session_state.pop("arch_clear_confirm", None)
                    st.success("اتمسح أرشيف العروض من الملف. الحفظ الجاي هيرفعه من غير عروض.")
                    st.rerun()
    if st.session_state.get("demo_mode"):
        st.warning("⚗ وضع التجربة شغال — البيانات اللي على الشاشة وهمية ومعلَّمة، مش بياناتك.")
        st.button("✖️ امسح البيانات التجريبية وارجع من غيرها", key="demo_clear", use_container_width=True, on_click=_clear_demo, help="يمسح البيانات الوهمية ويرجعك لحالتك الأولى")
    elif not st.session_state.get("mydata_loaded"):
        st.button("⚗ جرّب ببيانات تجريبية واضحة (مش بياناتك)", key="demo_load_data", use_container_width=True, on_click=_load_demo, help="يحمّل بيانات وهمية للتجربة بس — بياناتك الحقيقية مش بتتأثر")
    think_ahead(page="data")
    if st.session_state.get("mydata_loaded") or st.session_state.get("mydata_stock") is not None:
        with st.expander("📋 تغطية البيانات: إيه اللي ملفك بيسنده وإيه اللي ناقص", expanded=False):
            _cov = data_coverage({k: st.session_state.get("mydata_" + k) for k in ("stock", "history", "batches", "suppliers", "public", "reference")})
            st.caption(_TBL_HINT)
            st.dataframe(_cov, hide_index=True, use_container_width=True)
            st.caption("أرقام بس من ملفك، مفيش تخمين. القسم اللي عليه ⚠️ معناه إن التطبيق مش هيقدر يقولك حاجة عنه لحد ما تملاه.")
        with st.expander("📈 استيراد مبيعات الشهر (إكسيل أو CSV: صنف + كمية مباعة + شهر اختياري)", expanded=False):
            st.caption("أي ترتيب أو أسماء أعمدة. التطبيق بيربط الصنف بالمخزون لو الاسم والتركيز (والشركة لو موجودة) متطابقين بس. اللي مش متأكد منه بيتعرض لك ومبيربطش. لو فيه أكتر من شهر بياخد المتوسط.")
            _sf = st.file_uploader("ملف المبيعات", type=["xlsx", "xls", "csv"], key=f"up_sales_{st.session_state.get('up_n', 0)}")
            if _sf is not None:
                try:
                    if _sf.name.lower().endswith(".csv"):
                        _raw = pd.read_csv(_sf)
                    else:
                        try:
                            _raw = read_excel_smart(_sf, ["item", "qty"])[0]
                        except Exception:
                            _sf.seek(0)
                            _raw = pd.read_excel(_sf)
                except Exception:
                    _raw = None
                _sales, _sinfo = parse_sales_table(_raw)
                if _sales is None:
                    st.error(_sinfo.get("error", "الملف مش مفهوم"))
                else:
                    _stk = st.session_state.get("mydata_stock")
                    if _stk is None or len(_stk) == 0:
                        st.warning("ارفع بياناتي.xlsx الأول عشان المبيعات تتربط بالمخزون.")
                    else:
                        _new, _rp = apply_sales_to_stock(_stk, _sales)
                        st.info(f"{len(_sales):,} سطر مبيعات · أعمدة: {_sinfo['item_col']} / {_sinfo['qty_col']}" + (f" / {_sinfo['month_col']}" if _sinfo.get("month_col") else "") + f" · {_rp['months']} شهر · اتربط {_rp['matched']:,} صنف · غير مربوط {len(_rp['unmatched']):,} · مش واضح (أكتر من صنف) {len(_rp['ambiguous']):,}")
                        if _rp["unmatched"]:
                            st.caption("غير مربوط (اسم أو تركيز مختلف): " + "، ".join(_rp["unmatched"][:15]) + (" ..." if len(_rp["unmatched"]) > 15 else ""))
                        if _rp["ambiguous"]:
                            st.caption("مش واضح (نفس الاسم عند أكتر من شركة أو كود، اكتب الشركة في ملف المبيعات): " + "، ".join(_rp["ambiguous"][:15]))
                        if _rp["matched"] and st.button("✅ سجّل المبيعات في المخزون", key="sales_apply", use_container_width=True, help="يسجّل مبيعات الشهر على المخزون — بيأثر على الأرصدة"):
                            if st.session_state.get("mydata_stock_presales") is None:
                                st.session_state["mydata_stock_presales"] = _stk.copy()
                            st.session_state["mydata_stock"] = _new
                            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                            st.session_state.pop("suggested_order_df", None)
                            st.success(f"اتسجلت مبيعات {_rp['matched']:,} صنف. الطلب المقترح هيستخدمها لما مفيش حد أدنى (كمية = ضعف مبيعات أسبوع ناقص الرصيد، مكتوبة كتقدير). نزّل بياناتي.xlsx المحدّث عشان تحتفظ بيها.")
            if st.session_state.get("mydata_stock_presales") is not None:
                if st.button("↩️ تراجع عن المبيعات", key="sales_undo", use_container_width=True, help="يرجّع المخزون زي ما كان قبل تسجيل المبيعات"):
                    st.session_state["mydata_stock"] = st.session_state.pop("mydata_stock_presales")
                    st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                    st.session_state.pop("suggested_order_df", None)
                    st.rerun()
    with st.expander("📥 استيراد تقارير اورجا (أصناف / أرصدة / مبيعات / مردودات)", expanded=False):
        st.caption("ارفع تقارير اورجا زي ما طلعت (xlsx أو xls حتى القديمة جدًا): التطبيق بيعرف نوع كل تقرير من أعمدته وبيصلح الترميز المعكوس لوحده. اللي التطبيق مش متأكد منه مبيتحطش.")
        _ofs = st.file_uploader("تقارير اورجا (ممكن أكتر من ملف)", type=["xlsx", "xls"], accept_multiple_files=True, key=f"up_orga_{st.session_state.get('up_n', 0)}")
        if _ofs:
            _kinds_lbl = {"items": "الأصناف (أسعار الجمهور)", "stock": "الأرصدة (المخزون)", "sales_month": "مبيعات مجمعة", "sales_detail": "مبيعات تفصيلية", "returns": "المردودات"}
            _reports = []
            for _of in _ofs:
                _kind, _df, _note = orga_read_report(_of.name, _of.getvalue())
                if _kind is None or _df is None:
                    st.warning(f"{_of.name}: {_note}")
                else:
                    _reports.append((_kind, _df, _of.name))
                    st.caption(f"{_of.name}: اتعرف على «{_kinds_lbl[_kind]}» ({len(_df):,} سطر)")
            if _reports and st.button("✅ حمّل تقارير اورجا في بياناتي", key="orga_apply", use_container_width=True, help="يدمج تقارير اورجا المرفوعة في ملف بياناتك"):
                _new_public = _new_stock = _new_returns = None
                _sales_all, _nts = [], []
                for _kind, _df, _nm in _reports:
                    if _kind == "items":
                        _new_public = orga_build_public(_df)
                    elif _kind == "stock":
                        _new_stock = orga_build_stock(_df)
                    elif _kind in ("sales_month", "sales_detail"):
                        _sbm = orga_sales_by_month(_kind, _df)
                        if not _sbm.empty:
                            _sales_all.append(_sbm)
                    elif _kind == "returns":
                        _new_returns = orga_build_returns(_df)
                _sales = pd.concat(_sales_all, ignore_index=True) if _sales_all else pd.DataFrame()
                _month, _smatched, _sorphan = "", 0, 0
                if not _sales.empty:
                    _undated = _sales[_sales["الشهر"] == ""]
                    _dated = _sales[_sales["الشهر"] != ""]
                    if not _undated.empty:
                        # تقرير المبيعات المجمع بيمثل الشهر الحالي بتصميمه، بياخد أولوية عن التفصيلي
                        _sales = _undated
                        if not _dated.empty:
                            _nts.append("تقرير المبيعات المجمع اتسجل على المخزون كشهر حالي. المبيعات التفصيلية اللي معاه هتتخزن في تاريخ المبيعات في إصدار قريب ومش بتتحسب مرتين.")
                    else:
                        _months = sorted(_dated["الشهر"].unique())
                        _month = _months[-1] if _months else ""
                        _sales = _dated[_dated["الشهر"] == _month]
                        if len(_months) > 1:
                            _nts.append(f"لقينا {len(_months)} شهر في الملفات ({'، '.join(_months)}). اتسجل آخر شهر ({_month}) على المخزون، وتخزين باقي الشهور في تاريخ المبيعات جاي في إصدار قريب.")
                _stock_base = _new_stock if _new_stock is not None else st.session_state.get("mydata_stock")
                if not _sales.empty:
                    if _stock_base is None or len(_stock_base) == 0:
                        _nts.append("المبيعات ماتسجلتش: مفيش مخزون يتربط بيه. ارفع تقرير الأرصدة مع المبيعات.")
                    else:
                        _stock_base, _smatched, _sorphan = orga_apply_sales_to_stock(_stock_base, _sales, _month)
                        if _new_stock is None:
                            _new_stock = _stock_base
                _got = []
                if _new_public is not None and not _new_public.empty:
                    st.session_state["mydata_public"] = fix_public(_new_public)
                    _got.append(f"أسعار الجمهور الرسمية ({len(st.session_state['mydata_public']):,} صنف)")
                if _new_stock is not None and not _new_stock.empty:
                    st.session_state["mydata_stock"] = fix_stock_sheet(_new_stock)
                    _got.append(f"المخزون ({len(st.session_state['mydata_stock']):,} صنف)")
                if _new_returns is not None and not _new_returns.empty:
                    st.session_state["mydata_returns"] = fix_returns_sheet(_new_returns)
                    _got.append(f"مرتجعات ونواقص ({len(st.session_state['mydata_returns']):,} سطر)")
                if _smatched:
                    _mlbl = f"مبيعات شهر {_month}" if _month else "مبيعات الشهر الحالي"
                    _got.append(f"{_mlbl} على المخزون ({_smatched:,} صنف متطابق" + (f"، {_sorphan:,} مش في المخزون)" if _sorphan else ")"))
                if _got:
                    st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                    for _k2 in ("pub_index", "ref_index", "ref_barcodes", "ref_search", "mydata_dl_fp", "mydata_dl_bytes", "suggested_order_df"):
                        st.session_state.pop(_k2, None)
                    st.session_state.pop("demo_mode", None)
                    st.session_state["mydata_loaded"] = ("orga", st.session_state.get("md_salt", 0))
                    st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "استيراد اورجا", "، ".join(_got)[:200])
                    st.success("اتحمّلت تقارير اورجا: " + "، ".join(_got) + ". نزّل بياناتي.xlsx المحدّث من تحت عشان تحتفظ بيه.")
                else:
                    st.warning("مفيش حاجة اتحملت — الملفات اللي اترفعت مفيهاش بيانات تنفع.")
                for _n in _nts:
                    st.caption("⚠️ " + _n)

    with st.expander("☁️ الحفظ في حسابك على السيرفر (اختياري — مقفول إلا لو فتحته بنفسك)"):
        st.caption("لما تفعّله: نسخة من ملفك (أسعارك وخصوماتك ومخزونك وسجلاتك) بتتخزّن في حسابك الخاص على سيرفر Supabase عشان ترجعهالك كاملة من أي جهاز حتى لو الملف ضاع من موبايلك. محدش يقدر يوصلها غير حسابك — اتأكدنا إن باقي الحسابات مقفولة على بياناتك تمامًا. مش لازم: سيبه مقفول وملفك يفضل على جهازك بس زي ما كان. تقدر تمسح نسختك من السيرفر في أي وقت من هنا.")
        _sb_url, _sb_key = sb_config(st.secrets.get)
        if st.session_state.get("demo_mode"):
            st.info("الحفظ السحابي مقفول أثناء وضع التجربة — مفيش بيانات تجريبية بتترفع على أي سيرفر.")
        elif not _sb_url:
            st.info("الحفظ في الحساب مش متاح دلوقتي — جرّب بعدين.")
        elif not st.session_state.get("cloud_user"):
            _clu = st.text_input("اسم المستخدم", key="cloud_lu")
            _clp = st.text_input("كلمة السر", type="password", key="cloud_lp")
            if st.button("سجّل دخول لحسابك", key="cloud_login", use_container_width=True, help="يدخّلك على حسابك المحفوظ"):
                _res, _err = rpc_login(_sb_url, _sb_key, _clu, _clp)
                if _res is None:
                    st.error(_err)
                else:
                    st.session_state["cloud_user"] = (_clu or "").strip().lower()
                    st.session_state["cloud_token"] = _res["token"]
                    _row0, _ = user_data_load(_sb_url, _sb_key, _res["token"])
                    st.session_state["cloud_row"] = _row0
                    st.rerun()
        else:
            _cu = st.session_state["cloud_user"]
            st.caption(f"مسجل دخول بحساب: **{_cu}**")
            _row = st.session_state.get("cloud_row")
            if _row:
                st.caption("آخر نسخة محفوظة في حسابك (بتوقيت القاهرة): " + _cairo_str(_row.get("updated_at")))
            else:
                st.caption("مفيش نسخة محفوظة في حسابك لسه.")
            _st0 = st.session_state.get("mydata_settings") or {}
            _auto = st.toggle("💾 حفظ تلقائي في حسابي كل شوية", value=(_st0.get("cloud_save") == "on"), key="cloud_auto_t")
            if (_st0.get("cloud_save") == "on") != _auto:
                _st1 = dict(_st0); _st1["cloud_save"] = "on" if _auto else "off"
                st.session_state["mydata_settings"] = _st1
            _c1, _c2 = st.columns(2)
            with _c1:
                if st.button("💾 احفظ نسخة دلوقتي", key="cloud_save_now", use_container_width=True, help="يحفظ نسخة من بياناتك في حسابك على السيرفر"):
                    import base64 as _b64, datetime as _dt2
                    def _rw_(_k):
                        try: return len(st.session_state.get("mydata_" + _k))
                        except Exception: return 0
                    if (_rw_("stock") + _rw_("reference") + _rw_("history")) == 0 and st.session_state.get("cloud_row"):
                        st.error("الشاشة فاضية وفيه نسخة محفوظة في حسابك — دوس «استرجع آخر نسخة» الأول، عشان منكتبش فوقها بنسخة فاضية.")
                    else:
                        st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "محاولة حفظ سحابي", "بدأ الإرسال، النتيجة تظهر في الجلسة بعد الرد")
                        _kts = (st.session_state.get("cloud_row") or {}).get("updated_at")
                        _pl, _plnote, _plerr = _cloud_payload()
                        if _plnote:
                            st.warning(_plnote)
                        if _plerr:
                            _ok, _err, _nts, _cf = False, _plerr, None, False
                        else:
                            _ok, _err, _nts, _cf = cloud_save_checked(_sb_url, _sb_key, st.session_state.get("cloud_token"), _pl, _kts, override=bool(st.session_state.get("cloud_override")))
                        st.session_state["cloud_conflict"] = bool(_cf)
                        st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "حفظ سحابي" if _ok else "حفظ اتمنع", "ناجح" if _ok else str(_err)[:100])
                        if _ok:
                            st.session_state["cloud_saved_fp"] = _mydata_fp()
                            st.session_state["cloud_row"] = {"updated_at": _nts}
                            st.session_state["cloud_override"] = False
                            st.session_state["cloud_last_save"] = __import__("time").time()
                            _lok, _lmsg = _logs_save_changed(_sb_url, _sb_key)
                            if _lok:
                                st.success("اتحفظت نسخة في حسابك ✅" + ((" — " + _lmsg) if _lmsg else ""))
                            else:
                                st.warning("نسختك الأساسية اتحفظت، لكن السجلات التلاتة ماترفعتش: " + str(_lmsg))
                        else:
                            st.error(_err)
            if st.session_state.get("cloud_conflict"):
                st.checkbox("فاهم إن الحفظ ده هيكتب فوق النسخة الأحدث من التاب أو الجهاز التاني (نزّلت نسخة احتياطية الأول)", key="cloud_override")
            with _c2:
                if st.button("✖️ امسح نسختي من السيرفر", key="cloud_del", use_container_width=True, help="يمسح النسخة المحفوظة من حسابك على السيرفر — مفيش استرجاع ليها بعدها"):
                    st.session_state["cloud_del_confirm"] = True
            if st.session_state.get("cloud_del_confirm"):
                st.warning("متأكد؟ المسح نهائي — نسختك المحفوظة على السيرفر هتتمسح ومش هتقدر ترجعها تاني.")
                if st.button("نعم، امسحها نهائيًا", key="cloud_del_yes", use_container_width=True, help="تأكيد أخير: المسح نهائي ومش ممكن التراجع عنه"):
                    _ok, _err = user_data_delete(_sb_url, _sb_key, st.session_state.get("cloud_token"))
                    st.session_state.pop("cloud_del_confirm", None)
                    if _ok:
                        st.session_state["cloud_row"] = None
                        st.success("اتمسحت نسختك من السيرفر ✅")
                    else:
                        st.error(_err)
            if _row and st.button("⬇️ استرجع آخر نسخة من حسابي بدل اللي على الشاشة", key="cloud_restore", use_container_width=True, help="يجيب آخر نسخة محفوظة في حسابك ويحطها مكان اللي على الشاشة"):
                import base64 as _b64r, io as _ior
                _row2, _e2 = user_data_load(_sb_url, _sb_key, st.session_state.get("cloud_token"))
                if _e2:
                    st.error(_e2)
                elif not _row2 or not _row2.get("data"):
                    st.warning("مفيش نسخة محفوظة في حسابك.")
                else:
                    try:
                        _lg2_, _lgerr2_ = _logs_fetch(_sb_url, _sb_key)
                        if _lgerr2_:
                            st.warning("السجلات التلاتة ماتحمّلتش: " + str(_lgerr2_))
                        _restore_raw = _payload_bytes(_row2, _lg2_)
                        _valid, _validation_error = validate_mydata_workbook(_restore_raw)
                        if not _valid:
                            st.error(_validation_error)
                            st.stop()
                        _md2 = load_my_data(_ior.BytesIO(_restore_raw), only=tuple(k for k in MYDATA_SHEETS if k not in _LAZY_KEYS) + ("offer_log", "counts", "custret", "qrel"))
                        try:
                            _xl2_names = set(pd.ExcelFile(_ior.BytesIO(_restore_raw)).sheet_names)
                        except Exception:
                            _xl2_names = set()
                        for _dk2 in _LAZY_KEYS:
                            if MYDATA_SHEETS[_dk2] in _xl2_names:
                                _md2[_dk2] = _LazySheet(_dk2)
                        st.session_state["mydata_raw"] = _restore_raw
                        _merge_md(_md2)
                        st.session_state["mydata_saved_fp"] = _mydata_fp()
                        st.session_state["cloud_row"] = _row2
                        st.session_state["cloud_conflict"] = False
                        def _n_(_k):
                            try: return len(st.session_state.get("mydata_" + _k))
                            except Exception: return 0
                        import datetime as _dtb
                        st.session_state["restore_banner"] = (
                            f"اتسترجعت نسختك من حسابك الساعة {_cairo_hm()} ✅ — "
                            f"على الشاشة دلوقتي: {_n_('stock'):,} صنف في المخزون، {_n_('reference'):,} صنف في المرجع، "
                            f"{_n_('history'):,} صف في السجل. (مفيش حاجة تتعمل تاني: الملف متحمّل.)")
                        st.rerun()
                    except Exception:
                        st.error("مقدرناش نقرأ النسخة المحفوظة — الملف مش سليم.")
            st.markdown("---")
            st.markdown("**✖️ حذف حسابي نهائيًا**")
            st.caption("بيمسح حسابك ونسختك المحفوظة من السيرفر. مش بيمسح ملف بياناتي.xlsx اللي عندك على جهازك. مفيش رجوع.")
            st.download_button("⬇️ الأول: نزّل نسخة احتياطية من بياناتك (بياناتي.xlsx)", _mydata_dl_bytes, "بياناتي.xlsx", key="del_acc_backup", help="خطوة أمان: حمّل نسخة من بياناتك قبل أي خطوة خطيرة")
            _dbk = st.checkbox("نزلت النسخة الاحتياطية وحفظتها", key="del_acc_bk")
            _dun = st.text_input(f"اكتب اسم المستخدم ({_cu}) بالظبط للتأكيد", key="del_acc_un")
            _dpw = st.text_input("اكتب كلمة السر عشان تأكد", type="password", key="del_acc_pw")
            _dok = st.checkbox("فاهم إن الحذف نهائي ومفيش استرجاع", key="del_acc_ok")
            if st.button("احذف حسابي نهائيًا", key="del_acc_go", use_container_width=True, disabled=not (_dok and _dpw and _dbk and (_dun or "").strip().lower() == (_cu or "").strip().lower() and bool(_cu)), help="يمسح حسابك ونسختك المحفوظة نهائيًا — مفيش رجوع"):
                _dd, _de = account_delete_remote(_sb_url, _sb_key, st.session_state.get("cloud_token"), _dpw, _cu)
                if _dd:
                    _do_logout()
                    st.session_state["acc_deleted_msg"] = True
                    st.rerun()
                else:
                    st.error(_de)
    _iss = st.session_state.get("import_issues")
    if _iss is not None:
        _hi = sum(1 for s_, _ in _iss if s_ == "high")
        with st.expander(f"🔍 مشاكل متوقعة بعد الاستيراد ({len(_iss)}، منها {_hi} مهمة)" if _iss else "🔍 فحص الاستيراد: مفيش مشاكل متوقعة", expanded=bool(_hi)):
            for _s, _t in _iss:
                (st.error if _s == "high" else st.warning if _s == "medium" else st.info)(_t)
            st.caption("الفحص بيعلّم بس ومبيعدلش حاجة في بياناتك.")
    if st.session_state.get("admin_ok"):
        with st.expander("✚ صحة النظام وسجل المخاطر (للأدمن)"):
            _sh = system_health()
            st.write(f"Python {_sh['python']} · pandas {_sh['pandas']} · openpyxl {_sh['openpyxl']} · ذاكرة (ذروة العملية) {_sh['peak_memory_mb']} ميجا")
            if (_sh["peak_memory_mb"] or 0) > 700:
                st.error("الذاكرة قربت من الحد الأدنى للخطة المجانية (حوالي 690 ميجا).")
            _c1, _c2, _c3 = st.columns(3)
            if _c1.button("🔌 فحص Supabase (نداء قراءة واحد)", key="adm_probe"):
                _pu, _pk = sb_config(st.secrets.get)
                _po, _pm, _pw = probe_supabase(_pu, _pk)
                (st.success if _po else st.warning)(f"Supabase: {_pw}" + (f" · {_pm} ms" if _pm is not None else ""))
            if _c2.button("🚨 تمارين الفشل", key="adm_fail"):
                for _n, _ok, _note in failure_drills():
                    (st.success if _ok else st.error)(f"{'✅' if _ok else '❌'} {_n}: {_note}")
            if _c3.button("♻️ تمرين استرجاع على بياناتك", key="adm_restore"):
                _okr, _lr = restore_drill(_mydata_dl_bytes())
                (st.success if _okr else st.error)("\n".join(_lr))
            _au = fix_audit(st.session_state.get("mydata_audit"))
            for _w in audit_review(_au):
                st.warning(_w)
            if len(_au):
                with st.expander(f"📄 سجل التدقيق ({len(_au)})"):
                    st.caption(_TBL_HINT)
                    st.dataframe(_au.tail(50), use_container_width=True)
            st.caption("ميزانية الأخطاء والاتجاهات (زمن الاستجابة، صلاحية التوكن، sha) بيحسبها الحارس الخارجي كل ساعتين، مش جوه التطبيق.")
            st.caption(_TBL_HINT)
            st.dataframe(pd.DataFrame(RISK_REGISTER, columns=["رقم", "الخطر", "الاحتمال", "الأثر", "الكاشف المبكر", "الوقاية/البديل الآمن", "التغطية"]), use_container_width=True)
    _dsub = st.pills("أقسام بياناتك", ["🚚 مدة التوريد", "🏷️ خصومات الأصناف", "🎓 الأساسي المتعلم", "💲 أسعار الجمهور", "📊 تحليلات الموردين"], default="🚚 مدة التوريد", key="data_sub", label_visibility="collapsed")
    _tipcap(_dsub)
    _ms = st.session_state.get("mydata_settings", {})
    def _setnum(key, dv):
        try: return float(_ms.get(key, dv))
        except (TypeError, ValueError): return float(dv)
    if "days_in" not in st.session_state: st.session_state["days_in"] = int(min(120, max(15, _setnum("cover_days", 45))))
    if "months_in" not in st.session_state: st.session_state["months_in"] = int(min(36, max(0, _setnum("min_months", 6))))
    if "lead_in" not in st.session_state: st.session_state["lead_in"] = int(min(60, max(1, _setnum("lead_days", 7))))
    if "safety_in" not in st.session_state: st.session_state["safety_in"] = int(min(30, max(0, _setnum("safety_days", 7))))
    if "buyer_in" not in st.session_state: st.session_state["buyer_in"] = str(_ms.get("buyer", ""))
    if "obuyer_in" not in st.session_state: st.session_state["obuyer_in"] = str(_ms.get("buyer", ""))
    if _dsub == "📊 تحليلات الموردين":
        st.subheader("تحليلات الموردين (من سجل عروضك)")
        _hst = _md_lazy("history")
        _ss = supplier_stats(_hst)
        if _ss.empty:
            st.caption("مفيش عروض مسجلة في سجل الأسعار لسه. كل ما تضيف عروض موردين، التحليلات دي بتتملى لوحدها.")
        else:
            _m1, _m2, _m3 = st.columns(3)
            _m1.metric("موردين", len(_ss))
            _m2.metric("إجمالي العروض", int(_ss["عدد العروض"].sum()))
            _m3.metric("أوسع تغطية أصناف", str(_ss.iloc[0]["المورد"]))
            st.caption("الأرقام دي وصف لعروضك المسجلة بس، مش تقييم لمورد ولا توصية تتعامل مع حد.")
            st.caption(_TBL_HINT)
            st.dataframe(_ss, use_container_width=True)
    if _dsub == "🚚 مدة التوريد":
        _sdf = st.session_state.get("mydata_suppliers")
        if _sdf is None: _sdf = pd.DataFrame(columns=SUPPLIER_COLS)
        _ed = st.data_editor(_sdf, num_rows="dynamic", key=f"sup_edit_{st.session_state.get('mydata_loaded')}", use_container_width=True)
        st.session_state["mydata_suppliers"] = _ed

    if _dsub == "🏷️ خصومات الأصناف":
        st.caption("سجّل الأساسي % والهامش/الدعم بالجنيه لكل صنف من نشرات موردينك مرة واحدة، والحاسبة تملأ منها لوحدها. الأرقام دي من بياناتك أنت، مش مصدر رسمي عام. اكتب التركيز في اسم الصنف لو للصنف أكتر من تركيز (تلفاست 120 مش تلفاست 180).")
        _ddf = st.session_state.get("mydata_discounts")
        if _ddf is None: _ddf = pd.DataFrame(columns=DISCOUNT_COLS)
        _ded = st.data_editor(_ddf, num_rows="dynamic", key=f"disc_edit_{st.session_state.get('mydata_loaded')}", use_container_width=True)
        st.session_state["mydata_discounts"] = _ded

    if _dsub == "🎓 الأساسي المتعلم":
        st.caption("التطبيق بيتعلّم أساسي كل صنف لوحده من أسعاره في ملفاتك مقابل سعر الجمهور الرسمي، وبيقدّر بيه سعر الصيدلي للصنف ده بس. الأصناف اللي ماشفتش أسعارها مالهاش تقدير — على الأكثر «تخمين تقريبي» من متوسط شركتها ومتعلّم عليه إنه تخمين. الأرقام تقديرات من بياناتك أنت مش أسعار رسمية؛ عدّلها بإيدك لو عندك نشرة أدق.")
        _idf0 = st.session_state.get("mydata_item_disc")
        if _idf0 is None: _idf0 = pd.DataFrame(columns=ITEM_DISC_COLS)
        _ied = st.data_editor(_idf0, num_rows="dynamic", key=f"idisc_edit_{st.session_state.get('mydata_loaded')}", use_container_width=True)
        st.session_state["mydata_item_disc"] = fix_item_learned(_ied) if len(_ied) else _ied
        st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1

    _pub0 = st.session_state.get("mydata_public")
    if _dsub == "💲 أسعار الجمهور" and (_pub0 is None or not len(_pub0)):
        st.caption("لسه مفيش قائمة أسعار جمهور في ملفك — لما تضيفها هتظهر هنا.")
    if _pub0 is not None and len(_pub0) and _dsub == "💲 أسعار الجمهور":
        if True:
            st.caption("ابحث باسم الصنف عربي أو إنجليزي. «سعر الصيدلي التقديري» بيتحسب من أساسي الشركة المتعلم أعلاه — تقدير مش سعر رسمي.")
            _q = st.text_input("اسم الصنف", key="pub_search")
            if _q.strip():
                _qq = norm(_q).lower()
                _m = _pub0[_pub0["الصنف"].str.lower().str.contains(_qq, na=False) | _pub0["الاسم الإنجليزي"].str.lower().str.contains(_qq, na=False)]
                _m = _m.head(50).copy()
                _idf3 = st.session_state.get("mydata_item_disc")
                _m["سعر الصيدلي التقديري (متعلم)"] = _m.apply(lambda r: est_pharmacy_price(r["سعر الجمهور"], item_base(r["الصنف"], _idf3)), axis=1)
                def _g3(r):
                    if item_base(r["الصنف"], _idf3) is not None: return None
                    return est_pharmacy_price(r["سعر الجمهور"], company_median_base(r["الشركة"], _idf3))
                _m["تخمين تقريبي (متوسط الشركة)"] = _m.apply(_g3, axis=1)
                _m["الشركة"] = _m["الشركة"].map(company_ar)
                _show = [c for c in ["الصنف", "الشركة", "سعر الجمهور", "سعر الصيدلي التقديري (متعلم)", "تخمين تقريبي (متوسط الشركة)", "السعر السابق", "المادة الفعالة", "الفئة"] if c in _m.columns]
                st.caption(_TBL_HINT)
                st.dataframe(_m[_show], use_container_width=True)

if _page == "stock":
    page_chip("📦", "المخزون والطلبات", "التنبيه والطلب المقترح وصائد الهامش والمرتجعات", "#b45309", "#f59e0b")
    think_ahead(page="stock")
    _sub = st.pills("أدوات المخزون", ["📦 المخزون والتنبيه", "📝 الطلب المقترح", "📋 طلباتي", "⚠️ إعلانات رسمية", "💉 المواد المخدرة", "💸 صائد الهامش", "↩️ المرتجعات", "🔢 وضع الجرد", "❄ الراكد", "🅰️ تحليل أ/ب/ج", "🔗 سلسلة الطلب", "📊 مؤشرات الجودة", "❄️ التخزين والتبريد"], default="📦 المخزون والتنبيه", key="stock_sub", label_visibility="collapsed")
    _tipcap(_sub)

    if _sub == "❄️ التخزين والتبريد":
        st.subheader("❄️ أماكن التخزين وسلسلة التبريد")
        st.caption("عرّف أماكن التخزين عندك (أرفف ومناطق) وعلّم أيها «ثلاجة»، وسجّل قراءات الحرارة بإيدك. الموقع في شيت المخزون بيربط الصنف أو التشغيلة بالمكان. سلسلة التبريد 2-8 درجة حسب إرشادات WHO GDP. كل حاجة بتتحفظ في ملف بياناتي المحدّث.")
        _stg0 = st.session_state.get("mydata_storage")
        with st.form("storage_add_form", clear_on_submit=True):
            _pnm = st.text_input("اسم المكان", key="storage_name_in", placeholder="مثال: رف 3 أو ثلاجة اللقاحات")
            _pc1, _pc2 = st.columns(2)
            _ptp = _pc1.selectbox("النوع", STORAGE_TYPES, key="storage_type_in")
            _pfr = _pc2.checkbox("ثلاجة (سلسلة تبريد 2-8 درجة)", key="storage_fridge_in")
            _pnt = st.text_input("ملاحظات (اختياري)", key="storage_note_in")
            _psub = st.form_submit_button("➕ ضيف المكان", use_container_width=True, type="primary")
        if _psub:
            _news, _serr = add_storage_place(_stg0, _pnm, _ptp, _pfr, _pnt)
            if _serr:
                st.warning(_serr)
            else:
                st.session_state["mydata_storage"] = _news
                st.success("اتحفظ المكان — بينزل مع ملف بياناتي المحدّث.")
                st.rerun()
        _stg = fix_storage(st.session_state.get("mydata_storage"))
        if not _stg.empty:
            st.table(_stg)
            with st.form("storage_del_form"):
                _sdel = st.number_input("رقم المكان اللي عايز تمسحه (السطر الأول رقم 1)", min_value=0, value=0, step=1, key="storage_del_in")
                _sdok = st.form_submit_button("✖️ امسح المكان", use_container_width=True)
            if _sdok and _sdel and int(_sdel) >= 1:
                _bef2 = len(_stg)
                _news = remove_storage_place(_stg, int(_sdel) - 1)
                if len(_news) < _bef2:
                    st.session_state["mydata_storage"] = _news
                    st.success("اتمسح المكان.")
                    st.rerun()
                else:
                    st.warning("الرقم ده مش موجود في الجدول.")
            st.markdown("**❄️ سجّل قراءة حرارة (يدوي):**")
            with st.form("temp_add_form", clear_on_submit=True):
                _tc1, _tc2 = st.columns(2)
                _tpl = _tc1.selectbox("المكان", _stg["المكان"].tolist(), key="temp_place_in")
                _ttv = _tc2.number_input("درجة الحرارة المقروءة (°م)", min_value=-30.0, max_value=60.0, value=5.0, step=0.5, key="temp_val_in")
                _tnt = st.text_input("ملاحظة (اختياري)", key="temp_note_in")
                st.caption("المصدر: يدوي (إنت اللي بتدخل القراءة) · التاريخ والوقت بيتسجلوا تلقائي وقت الحفظ.")
                _tsub = st.form_submit_button("➕ سجّل القراءة", use_container_width=True, type="primary")
            if _tsub:
                _newt, _terr = add_temp_reading(st.session_state.get("mydata_templog"), _tpl, _ttv, _tnt)
                if _terr:
                    st.warning(_terr)
                else:
                    st.session_state["mydata_templog"] = _newt
                    st.success("اتسجلت القراءة.")
                    st.rerun()
        else:
            st.info("مفيش أماكن تخزين متعرفة لسه — ضيف أول مكان من الفورم اللي فوق.")
        _tl = fix_templog(st.session_state.get("mydata_templog"))
        if not _tl.empty:
            st.markdown("**آخر قراءات الحرارة:**")
            st.table(_tl.iloc[::-1].head(15))
            _bad = temp_range_bad(_tl, _stg)
            if not _bad.empty:
                st.error("⚠️ قراءات خارج نطاق سلسلة التبريد (2-8 درجة) في أماكن معلّمة ثلاجة:")
                st.table(_bad)
        st.markdown("**❄️ تقرير الأصناف المبردة:**")
        _infr, _susp = cold_stock_report(st.session_state.get("mydata_stock"), _stg)
        if _infr.empty and _susp.empty:
            st.info("مفيش أصناف مرتبطة بأماكن ثلاجة في المخزون لسه." if st.session_state.get("mydata_stock") is not None else "ارفع بياناتي الأول (المخزون) عشان يظهر التقرير.")
        else:
            if not _infr.empty:
                st.caption("أصناف في أماكن معلّمة ثلاجة:")
                st.table(_infr)
            if not _susp.empty:
                st.warning("⚠️ أصناف يبدو إنها مبردة (زي الانسولين واللقاحات) بس موقعها مش مكان ثلاجة — راجع مكانها:")
                st.table(_susp)

    if _sub == "🅰️ تحليل أ/ب/ج":
        st.subheader("🅰️ تحليل أ/ب/ج وسرعة الدوران")
        st.caption("بيرتب أصنافك حسب مبيعاتها هي (من ملفك بس): فئة A هي الأصناف اللي بتعمل أول 80% من المبيعات، B لحد 95%، والباقي C. أيام التغطية = الرصيد ÷ مبيعات الشهر × 30، وهي تقدير من مبيعات الشهر مش توقع. الأصناف اللي مبيعاتها مش مسجلة بتتساب برا ومش بتتخمن.")
        _ab = abc_analysis(st.session_state.get("mydata_stock"))
        if _ab.empty:
            st.info("ارفع بياناتي الأول (المخزون + مبيعات الشهر) عشان يظهر التحليل." if st.session_state.get("mydata_stock") is None else "مفيش أصناف ليها مبيعات شهر مسجلة، فمفيش تحليل (مش بنخمّن).")
        else:
            _k1, _k2, _k3 = st.columns(3)
            for _kc, _kl in zip((_k1, _k2, _k3), ("A", "B", "C")):
                _kc.metric("فئة " + _kl, int((_ab["الفئة"] == _kl).sum()))
            st.caption(_TBL_HINT)
            st.dataframe(_ab, use_container_width=True, hide_index=True)
            st.caption("الأساس: " + str(_ab["الأساس"].iloc[0]) + (" · أصناف اتساب برا لأن مبيعاتها مش مسجلة: " + str(_ab.attrs.get("skipped", 0)) if _ab.attrs.get("skipped", 0) else "") + ". قرار الشراء والمخزون قرارك: A محتاجة متابعة ورصيد دايم، C فرصة تقليل مخزون.")

    if _sub == "❄ الراكد":
        st.subheader("❄ تنبيه الركود")
        st.caption("الأصناف اللي ليها رصيد ومبيعاتها صفر، أو رصيدها يكفي 6 شهور أو أكتر. الأصناف اللي مبيعات الشهر بتاعتها مش مسجلة مش بتتحسب (مش بنخمّن). التنبيه معلومة للمتابعة، والقرار قرارك: وقف الطلب أو مرتجع أو عرض تصفية.")
        _sg = stagnation_alert(st.session_state.get("mydata_stock"))
        if _sg.empty:
            st.success("مفيش أصناف راكدة في اللي مسجل له مبيعات 👌" if st.session_state.get("mydata_stock") is not None else "ارفع بياناتي الأول (المخزون + مبيعات الشهر).")
        else:
            _k1, _k2 = st.columns(2)
            _k1.metric("❄ راكد", int((_sg["الحالة"].str.startswith("❄")).sum()))
            _k2.metric("🐢 بطيء", int((_sg["الحالة"].str.startswith("🐢")).sum()))
            st.caption(_TBL_HINT)
            st.dataframe(_sg, use_container_width=True, hide_index=True)
            st.caption("اقتراح: الأصناف دي ماتطلبهاش تاني، وراجعها في «↩️ المرتجعات» لو قربت تنتهي.")

    if _sub == "🔢 وضع الجرد":
        st.subheader("🔢 وضع الجرد")
        _cs = st.session_state.get("mydata_stock")
        if _cs is None or len(_cs) == 0:
            st.info("ارفع ملف بياناتي الأول من صفحة «📁 بياناتي» عشان تبدأ الجرد.")
        else:
            st.caption("عدّ الرفوف واكتب العدّ الفعلي جنب كل صنف، وبعدين دوس «احسب الفروقات». اللي تسيب عدّه فاضي مش بيتحسب.")
            _cnt_base = _cs[["الصنف", "الكمية"]].copy()
            _cnt_base["العدّ الفعلي"] = pd.Series([None] * len(_cnt_base), dtype="Float64")
            _ed_cnt = st.data_editor(_cnt_base, num_rows="fixed", use_container_width=True, key="count_editor",
                column_config={"الصنف": st.column_config.TextColumn("الصنف", disabled=True),
                               "الكمية": st.column_config.NumberColumn("الكمية المسجلة", disabled=True),
                               "العدّ الفعلي": st.column_config.NumberColumn("العدّ الفعلي", min_value=0)})
            if st.button("🔢 احسب الفروقات", key="count_diff", use_container_width=True, help="يقارن الجرد الفعلي بالمخزون المسجل ويطلّع الفروقات"):
                _act = _pn(_ed_cnt["العدّ الفعلي"], errors="coerce")
                _recq = _pn(_ed_cnt["الكمية"], errors="coerce").fillna(0)
                _dfr = pd.DataFrame({"الصنف": _ed_cnt["الصنف"], "المسجل": _recq, "الفعلي": _act})
                _dfr = _dfr[_dfr["الفعلي"].notna()]
                _dfr["الفرق"] = _dfr["الفعلي"] - _dfr["المسجل"]
                _dfr = _dfr[_dfr["الفرق"] != 0]
                if _dfr.empty:
                    st.success("مفيش فروقات — الرف مطابق للمسجل في اللي عدّيته ✅")
                else:
                    import datetime as _dtc
                    _dfr = _dfr.copy()
                    _dfr.insert(0, "التاريخ", _dtc.date.today().strftime("%Y-%m-%d"))
                    _cd = st.session_state.get("mydata_counts")
                    _cd = _cd if _cd is not None else pd.DataFrame(columns=["التاريخ", "الصنف", "المسجل", "الفعلي", "الفرق"])
                    st.session_state["mydata_counts"] = pd.concat([_cd, _dfr[["التاريخ", "الصنف", "المسجل", "الفعلي", "الفرق"]]], ignore_index=True)
                    st.warning(f"{len(_dfr)} صنف فيهم فرق بين المسجل والفعلي (اتسجلوا في «فروقات الجرد» في ملفك):")
                    st.caption(_TBL_HINT)
                    st.dataframe(_dfr, use_container_width=True, hide_index=True)
                    st.caption("راجع الفروق الكبيرة الأول. التعديل النهائي على الرصيد اعمله من شاشة المخزون وبعدها حمّل بياناتي.xlsx.")
            _cdv = st.session_state.get("mydata_counts")
            if _cdv is not None and len(_cdv):
                with st.expander(f"📋 فروقات الجرد المسجلة ({len(_cdv)} سطر)"):
                    st.caption(_TBL_HINT)
                    st.dataframe(_cdv.iloc[::-1], use_container_width=True, hide_index=True)

    if _sub == "📦 المخزون والتنبيه":
        st.subheader("٢) المخزون وتنبيه إعادة الطلب")
        _bc_stock = st.session_state.get("mydata_stock")
        if _bc_stock is not None and not _bc_stock.empty:
            with st.expander("⚡ إدخال سريع بالباركود (واردة)"):
                st.caption("امسح الباركود بقارئ USB أو اكتبه ودوس Enter. لو الصنف متسجل بباركوده في ملفك، التطبيق بيجيبه وتضيف الكمية الواردة على رصيده. التعديل بيتحفظ لما تحمّل بياناتي.xlsx. الكمية بس — التكلفة والتشغيلة سجلها من شاشة المخزون لو محتاجها.")
                _bc_code = st.text_input("الباركود", key=f"bc_in_{st.session_state.get('bc_salt', 0)}", placeholder="مثال: 6221234567890")
                if _bc_code and _bc_code.strip():
                    _hits = barcode_find(_bc_stock, _bc_code)
                    if len(_hits) == 1:
                        _h = _hits.iloc[0]
                        st.success(f"**{_h['الصنف']}** — {_h['الشركة'] or 'بدون شركة'} — الرصيد الحالي: {_h['الكمية']:g}")
                        _bc_qty = st.number_input("الكمية الواردة", 1, 100000, 1, key="bc_qty")
                        if st.button("➕ سجّل الوارد على الرصيد", key="bc_add", use_container_width=True, help="يضيف الكميات الواردة على رصيد المخزون"):
                            _ns, _nm = barcode_add(_bc_stock, _bc_code, _bc_qty)
                            if _nm == 1:
                                st.session_state["mydata_stock"] = _ns
                                st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                                st.session_state.pop("suggested_order_df", None)
                                st.session_state["bc_salt"] = st.session_state.get("bc_salt", 0) + 1
                                st.success(f"اتسجلت: {_h['الصنف']} بقى رصيده {float(_pn(pd.Series([_h['الكمية']]), errors='coerce').fillna(0).iloc[0]) + _bc_qty:g}. حمّل بياناتي.xlsx علشان تحفظها.")
                                st.rerun()
                    elif len(_hits) > 1:
                        st.warning("الباركود ده متسجل لأكتر من صنف — راجعهم بنفسك وعدّل من شاشة المخزون، التطبيق مش هيخمن:")
                        st.caption(_TBL_HINT)
                        st.dataframe(_hits[["الصنف", "الشركة", "الكمية"]], use_container_width=True)
                    else:
                        _di = barcode_dict_info(st.session_state.get("mydata_public"), _bc_code)
                        if _di:
                            st.info(f"الباركود مش في شيت المخزون، لكنه في قاموس أسعار الجمهور بتاعك: **{_di['الصنف']}** — {_di['الشركة'] or 'بدون شركة'}" + (f" — سعر الجمهور {_di['سعر الجمهور']}" if pd.notna(_di.get('سعر الجمهور')) else "") + ". سجّله في شيت المخزون بباركوده الأول وبعدها الإدخال السريع هيلقطه.")
                        else:
                            st.warning("الباركود ده مش متسجل لا في المخزون ولا في قاموسك. سجّله الأول في شيت المخزون (عمود باركود) وبعدها امسحه تاني.")
        days = st.number_input("أيام التغطية", 15, 120, key="days_in")
        months = st.number_input("أقل مدة صلاحية متبقية مقبولة (شهر)", 0, 36, key="months_in")
        stockf = st.file_uploader("المخزون (أعمدة: صنف ومخزون ومبيعات شهرية، بأي اسم أو ترتيب)", type=["xlsx","xls"], key=f"up_stockf_{st.session_state.get('up_n',0)}")


        stock_df = None
        if stockf:
            try:
                raw_df, pre_map, sheet, nsheets = read_excel_smart(stockf, ["item", "stock", "monthly_sales"])
                if nsheets > 1: st.caption(f"الملف فيه {nsheets} sheets، اشتغلت على: {sheet}")
                stock_df = map_excel_ui(raw_df, ["item", "stock", "monthly_sales"], "map_stock", pre_map)
                if stock_df is not None:
                    st.session_state["_stock_df_cache"] = stock_df
            except Exception as e:
                _friendly_err(e)
        if stock_df is None and st.session_state.get("mydata_stock") is not None:
            try:
                _msd = st.session_state["mydata_stock"]
                stock_df = _msd.rename(columns={"الصنف": "item", "الكمية": "stock", "مبيعات الشهر": "monthly_sales"})[["item", "stock", "monthly_sales"]].copy()
                st.caption("شغال على المخزون المتحمّل من «بياناتي» — ارفع ملف مخزون لو عايز تجرب ملف مختلف.")
                with st.expander("المخزون الحالي (من بياناتي)"):
                    st.caption(_TBL_HINT)
                    st.dataframe(_msd, use_container_width=True)
            except Exception:
                stock_df = None
        if stock_df is not None:
            try:
                st.subheader("تنبيه إعادة الطلب")
                c1, c2 = st.columns(2)
                lead = c1.number_input("مدة توريد المورد (يوم)", 1, 60, key="lead_in")
                safety = c2.number_input("هامش أمان (يوم)", 0, 30, key="safety_in")
                ra = reorder_alert(stock_df, lead, safety, days)
                if "الصنف" in ra.columns and st.session_state.get("mydata_batches") is not None:
                    ra["الصلاحية"] = ra["الصنف"].map(lambda x: expiry_badge(x).strip())
                _ptf = price_trend_flags(_md_lazy("history"))
                if _ptf and "الصنف" in ra.columns:
                    ra["💡 تنبيه السعر"] = ra["الصنف"].map(lambda x: _ptf.get(_canon_fast(x), ""))
                    _nup = int((ra["💡 تنبيه السعر"] == "⬆ زاد").sum())
                    if _nup:
                        st.warning(f"💡 تفكر قبلك: {_nup} صنف في التنبيه سعرهم زاد في آخر عروضك — متأخرش طلبهم.")
                        ra = pd.concat([ra[ra["💡 تنبيه السعر"] == "⬆ زاد"], ra[ra["💡 تنبيه السعر"] != "⬆ زاد"]])
                st.caption(_TBL_HINT)
                st.dataframe(ra, use_container_width=True)
                n = int(ra["الحالة"].str.startswith("عاجل").sum())
                if n: st.error(f"{n} صنف لازم يتطلب النهارده")
                with st.expander("رسالة طلب سعر جاهزة"):
                    sup = st.text_input("اسم المورد (اختياري)")
                    buyer = st.text_input("اسمك / شركتك (اختياري)", key="buyer_in")
                    rb = st.text_input("الرد قبل (اختياري، مثلا: الخميس)")
                    msg = build_request_message(ra, sup, buyer, rb, True, months)
                    if msg:
                        st.text_area("انسخ الرسالة وابعتها للموردين", msg, height=260)
                        import urllib.parse
                        st.link_button("افتح واتساب بالرسالة", "https://wa.me/?text=" + urllib.parse.quote(msg))
                    else:
                        st.info("مفيش أصناف محتاجة طلب دلوقتي.")
            except Exception as e:
                _friendly_err(e)
    if _sub == "📝 الطلب المقترح":

        st.subheader("الطلب المقترح (من ملف بياناتي)")
        _stock_so = st.session_state.get("mydata_stock")
        if _stock_so is None:
            st.caption("ارفع بياناتي.xlsx من الخطوة ١ والطلب المقترح هيظهر هنا.")
        else:
            _cw = st.number_input("📅️ أسابيع التغطية (تقدير، للأصناف اللي كميتها من المبيعات)", min_value=0.5, max_value=26.0,
                                  value=float(st.session_state.get("cover_weeks", 2.0)), step=0.5, key="cover_weeks")
            _dmin = 5  # v109: no default minimum; items without a real minimum get an EMPTY qty
            try:
                so = suggested_order(_stock_so, _dmin, _cw)
                if not so.empty:
                    _ms99 = _pn(_stock_so["مبيعات الشهر"], errors="coerce") if "مبيعات الشهر" in _stock_so.columns else pd.Series(dtype=float)
                    _mn99 = _pn(_stock_so["الحد الأدنى"], errors="coerce") if "الحد الأدنى" in _stock_so.columns else pd.Series(dtype=float)
                    if not (_ms99 > 0).any() and not (_mn99 > 0).any():
                        _z99 = int((_pn(so["الكمية الحالية"], errors="coerce").fillna(0) <= 0).sum())
                        st.warning(f"⚠️ مفيش مبيعات ولا حد أدنى في ملفك، فمفيش كمية مقترحة: {len(so):,} صنف رصيدهم صفر قدامك للمراجعة بس، وخانة الكمية فاضية. مش كلهم محتاجين طلب (ممكن أصناف واقفة). اكتب الكمية بنفسك للأصناف اللي عايزها، أو اكتب الحد الأدنى في «بياناتي» أو ارفع مبيعات الشهر.")
                    if st.session_state.get("mg103_msg"):
                        st.success(st.session_state["mg103_msg"])
                    if st.session_state.get("mydata_stock_premerge") is not None:
                        if st.button("↩️ تراجع عن التوحيد", key="mg103_undo", use_container_width=True, help="يلغي آخر توحيد أصناف ويرجع الأسماء زي ما كانت"):
                            st.session_state["mydata_stock"] = st.session_state.pop("mydata_stock_premerge")
                            st.session_state.pop("mg103_msg", None)
                            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                            st.session_state.pop("suggested_order_df", None)
                            st.rerun()
                        st.caption("الحفظ التلقائي مقفول لحد ما ترجع تفتحه بنفسك من «بياناتي». النسخة الموحدة مبتتحفظش في حسابك إلا لما تدوس «احفظ نسخة دلوقتي».")
                    _dup101 = stock_duplicates(_stock_so)
                    if not _dup101.empty:
                        _ng = int(_dup101["المجموعة"].nunique())
                        _nflag = int((so["🔁 كود تاني"] != "").sum()) if "🔁 كود تاني" in so.columns else 0
                        with st.expander(f"🔌 مراجعة المكرر: {_ng:,} اسم متكرر في المخزون" + (f" ({_nflag:,} منهم في الطلب المقترح وعندهم رصيد بكود تاني)" if _nflag else ""), expanded=bool(_nflag)):
                            st.caption("ده كشف ومراجعة بس: التطبيق مبيدمجش ومبيمسحش حاجة من ملفك. كل اسم متكرر ليه كودين مختلفين في برنامجك، فالقرار قرارك. الشركات المختلفة بتفضل منفصلة دايمًا.")
                            _cnt101 = _dup101.groupby("الحالة")["المجموعة"].nunique()
                            _cc101 = st.columns(min(4, max(1, len(_cnt101))))
                            for _ix, (_k101, _v101) in enumerate(_cnt101.items()):
                                _cc101[_ix % len(_cc101)].metric(_k101, f"{int(_v101):,}")
                            _flt101 = st.selectbox("اعرض", ["الكل"] + list(_cnt101.index), key="dup101_flt")
                            _show101 = _dup101 if _flt101 == "الكل" else _dup101[_dup101["الحالة"] == _flt101]
                            st.caption(_TBL_HINT)
                            st.dataframe(_show101, use_container_width=True, hide_index=True, height=320)
                            st.caption("الجدول أوسع من الشاشة: اسحبه يمين وشمال عشان تشوف باقي الأعمدة.")
                            _buf101 = io.BytesIO()
                            with pd.ExcelWriter(_buf101, engine="openpyxl") as _w101:
                                _dup101.to_excel(_w101, index=False, sheet_name="مراجعة المكرر")
                            st.download_button("⬇️ نزّل مراجعة المكرر (Excel)", _buf101.getvalue(), "مراجعة-المكرر.xlsx", key="dup101_dl", use_container_width=True, help="يحمّل ملف إكسيل بالأصناف المكررة للمراجعة")
                            st.markdown("**🔗 توحيد الأكواد المكررة (الآمن بس)**")
                            _mp103 = merge_stock_duplicates(_stock_so)
                            if _mp103.empty:
                                st.caption("مفيش أصناف تتوحد بأمان (نفس الاسم ونفس الشركة).")
                            else:
                                st.caption(f"{len(_mp103):,} صنف ليه أكتر من كود بنفس الشركة. التوحيد بيجمع الرصيد في صف واحد ويحتفظ بالأكواد القديمة في عمود «أكواد قديمة (مرجع)». مجموع الرصيد قبل وبعد هو نفسه. الشركات المختلفة وأصناف الصفر في الاتنين مبتتلمسش.")
                                st.caption(_TBL_HINT)
                                st.dataframe(_mp103.head(200), use_container_width=True, hide_index=True, height=260)
                                try:
                                    _k107 = (len(_stock_so), st.session_state.get("md_salt", 0))
                                    _c107 = st.session_state.get("mg107_bk")
                                    if _c107 and _c107[0] == _k107:
                                        _bk104 = _c107[1]
                                    else:
                                        _bk104 = _mydata_dl_bytes()
                                        st.session_state["mg107_bk"] = (_k107, _bk104)
                                except Exception:
                                    _bk104 = None
                                if _bk104:
                                    if st.download_button("⬇️ ١) نزّل نسخة احتياطية من بياناتك قبل التوحيد", _bk104, "بياناتي-قبل-التوحيد.xlsx", key="mg104_dl", use_container_width=True, help="خطوة أمان قبل التوحيد: حمّل نسخة من بياناتك"):
                                        st.session_state["mg104_dl_done"] = True
                                    if st.session_state.get("mg104_dl_done"):
                                        st.caption("✅ النسخة الاحتياطية اتنزّلت.")
                                else:
                                    st.warning("مقدرتش أجهّز نسخة احتياطية: التوحيد مقفول.")
                                _ok103 = st.checkbox("٢) راجعت المعاينة وعايز أطبّق التوحيد على نسختي جوه التطبيق (الإكسل الأصلي مبيتلمسش)", key="mg103_ok")
                                def _do_merge103():
                                    _cur = st.session_state.get("mydata_stock")
                                    _new, _lg = merge_stock_duplicates(_cur, apply=True)
                                    if len(_lg) == 0:
                                        st.session_state["mg103_msg"] = st.session_state.get("mg103_msg") or "مفيش حاجة تتوحد دلوقتي."
                                        return
                                    if st.session_state.get("mydata_stock_premerge") is None:
                                        st.session_state["mydata_stock_premerge"] = _cur.copy()
                                    st.session_state["mydata_stock"] = _new
                                    st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                                    st.session_state.pop("suggested_order_df", None)
                                    _s = dict(st.session_state.get("mydata_settings") or {})
                                    st.session_state["mg104_autosave_was"] = _s.get("cloud_save") == "on"
                                    _s["cloud_save"] = "off"
                                    st.session_state["mydata_settings"] = _s
                                    st.session_state["cloud_auto_t"] = False
                                    st.session_state["mg103_msg"] = f"اتوحّد {len(_lg):,} صنف: الصفوف {len(_cur):,} ← {len(_new):,}. الحفظ التلقائي اتقفل: نسختك في حسابك لسه زي ما كانت. فيه زرار تراجع تحت."
                                st.button("🔗 ٣) طبّق التوحيد", key="mg103_apply", use_container_width=True,
                                          disabled=not (_ok103 and st.session_state.get("mg104_dl_done") and bool(_bk104)), on_click=_do_merge103, help="ينفّذ توحيد أسماء الأصناف المكررة على ملفك")
                                if not st.session_state.get("mg104_dl_done"):
                                    st.caption("الزر مقفول لحد ما تنزّل النسخة الاحتياطية وتعلّم على التأكيد.")
                if not so.empty:
                    _offs102 = []
                    for _p102 in (st.session_state.get("offers_packed") or []):
                        _sup102 = (st.session_state.get("sup_" + str(_p102.get("key")), "") or _p102.get("guess") or "").strip() or str(_p102.get("guess") or "مورد")
                        for _r102 in _p102.get("rows", []):
                            _r102 = dict(_r102); _r102["supplier"] = _sup102; _r102.setdefault("source", "ملف: " + str(_p102.get("key")))
                            _offs102.append(_r102)
                    with st.expander("📄 الطلب الموحد: الناقص ← أرخص عرض ← مسودة لكل مورد", expanded=bool(_offs102)):
                        if not _offs102:
                            st.info("ارفع عروض الموردين من «قارن العروض» الأول، وبعدين ارجع هنا تلاقي كل صنف ناقص جنبه أرخص عرض على نفس العبوة.")
                        else:
                            import datetime as _dt102
                            _L102 = unified_order_lines(so, _offs102, today=_dt102.date.today(), offers_seen_at=_dt102.datetime.now().strftime("%Y/%m/%d %H:%M"))
                            _hit102 = _L102[_L102["الحالة"] == "فيه عرض"].copy()
                            st.caption(f"{len(_L102):,} صنف ناقص · {len(_hit102):,} ليهم عرض على نفس العبوة · {int((_L102['الحالة'] == 'مفيش عرض على نفس العبوة').sum()):,} من غير عرض · {int(_L102['الحالة'].str.startswith('عرض تقريبي').sum()):,} اسم قريب بس (راجعه بإيدك).")
                            st.caption("الكمية لو متسجل لها حد أدنى في ملفك تقدير منه، ولو فاضية يبقى مفيش أساس: اكتبها بنفسك. علّم على «اعتمد» للأصناف اللي عايزها في المسودة.")
                            _hit102["الشهور للصلاحية"] = _hit102["الشهور للصلاحية"].map(lambda v: "" if v is None or v != v else f"{v:g}")
                            _hit102["حد أدنى للمورد"] = _hit102["حد أدنى للمورد"].map(lambda v: "" if v is None or v != v else f"{v:g}")
                            _hit102.insert(0, "اعتمد", False)
                            _ed102 = st.data_editor(_hit102, hide_index=True, use_container_width=True, height=360, key="uo102_editor",
                                                    disabled=[c for c in _hit102.columns if c not in ("اعتمد", "الكمية")])
                            _dr102 = unified_order_drafts(_ed102)
                            if not _dr102:
                                st.caption("علّم على صنف أو أكتر عشان تطلع مسودة لكل مورد.")
                            for _d102 in _dr102:
                                st.text_area(f"مسودة «{_d102['supplier']}» · {_d102['items']} صنف · {_d102['total']:,.2f} جنيه", _d102["message"], height=220, key="uo102_" + str(_d102["supplier"]))
                            if _dr102:
                                st.caption("دي مسودات بس: التطبيق مبيبعتش لأي مورد. انسخها وابعتها بنفسك بعد ما تراجع.")
                if not so.empty and "الصنف" in so.columns and st.session_state.get("mydata_batches") is not None:
                    so["الصلاحية"] = so["الصنف"].map(lambda x: expiry_badge(x).strip())
                _ptf2 = price_trend_flags(_md_lazy("history"))
                if not so.empty and _ptf2 and "الصنف" in so.columns:
                    so["💡 تنبيه السعر"] = so["الصنف"].map(lambda x: _ptf2.get(_canon_fast(x), ""))
                    _nup2 = int((so["💡 تنبيه السعر"] == "⬆ زاد").sum())
                    if _nup2:
                        st.warning(f"💡 تفكر قبلك: {_nup2} صنف في الطلب سعرهم زاد في آخر عروضك — الأولوية ليهم.")
                        so = pd.concat([so[so["💡 تنبيه السعر"] == "⬆ زاد"], so[so["💡 تنبيه السعر"] != "⬆ زاد"]])
                if not so.empty:
                    _dl46 = {}
                    try:
                        _ms46 = st.session_state.get("mydata_stock")
                        if _ms46 is not None and not _ms46.empty and "الصنف" in _ms46.columns:
                            _qc46 = "الكمية" if "الكمية" in _ms46.columns else ("المخزون / الكمية" if "المخزون / الكمية" in _ms46.columns else None)
                            _mc46 = "مبيعات الشهر" if "مبيعات الشهر" in _ms46.columns else None
                            if _qc46 and _mc46:
                                _q46 = _pn(_ms46[_qc46], errors="coerce")
                                _m46 = _pn(_ms46[_mc46], errors="coerce")
                                for _nm46, _qq46, _mm46 in zip(_ms46["الصنف"], _q46, _m46):
                                    if pd.notna(_qq46) and pd.notna(_mm46) and _mm46 > 0:
                                        _dl46[_canon_fast(_nm46)] = _qq46 / _mm46 * 30
                    except Exception:
                        _dl46 = {}
                    try:
                        so = smart_priority(so, days_left=_dl46, trend=_ptf2 or {},
                                            exp_days=expiry_days_map(st.session_state.get("mydata_batches")))
                        st.caption("🎯 الأولوية بتحسب من أرقامك بس: أيام المخزون المتبقية + اتجاه السعر في عروضك + الصلاحية + الكوته. التفسير مكتوب في عمود «ليه الأولوية».")
                    except Exception:
                        pass
                try:
                    _sgo = stagnation_alert(_stock_so)
                    if not so.empty and not _sgo.empty and "الصنف" in so.columns:
                        _sgm = {_canon_fast(a): b for a, b in zip(_sgo["الصنف"], _sgo["الحالة"])}
                        so["❄ ركود"] = so["الصنف"].map(lambda x: _sgm.get(_canon_fast(x), ""))
                        _nsg = int((so["❄ ركود"] != "").sum())
                        if _nsg:
                            st.info(f"❄ {_nsg} صنف في الطلب ده مسجّل راكد أو بطيء في مبيعاتك — راجعهم قبل ما تطلب، يمكن الحد الأدنى محتاج تعديل.")
                except Exception:
                    pass
                if so.empty:
                    st.session_state.pop("suggested_order_df", None)
                    st.success("مفيش صنف تحت حده الأدنى دلوقتي.")
                else:
                    st.session_state["suggested_order_df"] = so
                    _tot = so["قيمة مقترحة"].sum(min_count=1)
                    st.warning(f"{len(so):,} صنف نازل تحت حده الأدنى أو مساوي له" + (f" - قيمة الطلب المقترح حوالي {_tot:,.0f} جنيه" if pd.notna(_tot) else ""))
                    st.caption("الكمية المقترحة بتتحسب بس للصنف اللي له حد أدنى في ملفك (ضعف الحد الأدنى ناقص الموجود). الصنف من غير حد أدنى ولا مبيعات بيظهر للمراجعة وخانة الكمية فاضية. دي قاعدة مبدئية لحد ما المبيعات الشهرية تتسجل، وبعدها بتتحسب من سرعة البيع. تكلفة الوحدة من متوسط تكلفة الشراء الحقيقية. الجدول بيسحب يمين وشمال.")
                    st.caption(_TBL_HINT)
                    st.dataframe(so, use_container_width=True)
                    st.download_button("⬇️ صدّر الطلب المقترح (Excel مقسّم لكل مورد)", suggested_order_xlsx(so),
                                       "الطلب المقترح.xlsx", key="so_export", use_container_width=True, help="يحمّل الطلب المقترح كملف إكسيل، كل مورد في شيت لوحده")
                    st.caption("الملف فيه ورقة ملخص وورقة لكل مورد بأصنافه وكمياته وقيمتها — نسخة تراجعها وتبعتها بنفسك، التطبيق مبيبعتش حاجة.")
                    with st.expander("مسودة طلب جاهزة للواتساب (راجعها وابعتها بنفسك)"):
                        _lines = []
                        for _comp, _g in so.groupby("الشركة", dropna=False):
                            _lines.append(f"-- {_comp or 'بدون شركة'} --")
                            for _, _r in _g.iterrows():
                                if pd.isna(_r['الكمية المقترحة']):
                                    continue
                                _lines.append(f"{_r['الصنف']} × {int(_r['الكمية المقترحة'])}")
                        _so_msg = "طلب مقترح:\n" + "\n".join(_lines)
                        st.text_area("انسخها وابعتها", _so_msg, height=260, key="so_msg")
                        import urllib.parse as _up
                        st.link_button("افتح واتساب بالمسودة", "https://wa.me/?text=" + _up.quote(_so_msg))
                    if st.button("📌 سجّل الطلب ده في «طلباتي» (قيد الانتظار)", key="so_record", use_container_width=True, help="يحفظ الطلب في سجل طلباتك بحالة قيد الانتظار"):
                        _lines2 = [f"{_r['الصنف']} × {int(_r['الكمية المقترحة'])}" for _, _r in so.iterrows() if pd.notna(_r['الكمية المقترحة'])]
                        st.session_state["mydata_orders"] = add_order(
                            st.session_state.get("mydata_orders"), _lines2,
                            total=float(_tot) if pd.notna(_tot) else None)
                        st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                        st.success("اتسجل في «📋 طلباتي» بحالة قيد الانتظار. التطبيق مبيبعتش حاجة — إنت اللي بتبعت وبتعلّم عليه.")
                        st.rerun()
            except Exception as e:
                _friendly_err(e)
    if _sub == "📋 طلباتي":
        st.subheader("طلباتي (سجل محلي في ملفك)")
        st.caption("سجل مسودات طلباتك وحالتها. التطبيق مبيبعتش أي طلب — الحالة بتتعلّم بيدك، والسجل بيتحفظ في بياناتي.xlsx لما تحمّله.")
        _odf = fix_orders(st.session_state.get("mydata_orders"))
        if _odf.empty:
            st.caption("مفيش طلبات مسجلة لسه. من «📝 الطلب المقترح» دوس «سجّل الطلب ده في طلباتي».")
        else:
            _late = orders_pending_receipt(_odf, days=3)
            if not _late.empty:
                st.warning(f"💡 تفكر قبلك: {len(_late)} طلب متعلّم «اتبعت» من 3 أيام أو أكتر وماتعلّمش استلام — تابع المورد.")
            st.download_button("⬇️ صدّر سجل الطلبات كله (Excel)", orders_to_xlsx(_odf), "طلباتي.xlsx",
                               key="ord_export_all", use_container_width=True, help="يحمّل سجل كل طلباتك كملف إكسيل")
            st.caption("الملف ده نسخة للمراجعة أو المشاركة اللي إنت تعملها بنفسك — التطبيق مبيبعتش حاجة.")
            for _i, _or in _odf.iloc[::-1].iterrows():
                _stt = _or["الحالة"]
                _ic = {"قيد الانتظار": "🕓", "اتبعت": "📤", "استلمت": "📥", "اتلغى": "🚫"}.get(_stt, "🕓")
                _tot_o = _or["القيمة المقترحة"]
                _lbl = f"{_ic} {_or['رقم الطلب']} — {_or['التاريخ']} — {int(_or['عدد الأصناف']) if pd.notna(_or['عدد الأصناف']) else '—'} صنف" + (f" — حوالي {_tot_o:,.0f} جنيه" if pd.notna(_tot_o) else "") + f" — {_stt}"
                with st.expander(_lbl):
                    st.caption(_or["الأصناف"])
                    st.text_area("نسخة نصية للطلب (انسخها وابعتها بنفسك)", order_text(_or), height=140, key=f"ord_txt_{_i}")
                    _c1, _c2, _c3 = st.columns(3)
                    if _stt == "قيد الانتظار":
                        if _c1.button("📤 اتبعت", key=f"ord_sent_{_i}", use_container_width=True):
                            st.session_state["mydata_orders"] = set_order_status(_odf, _or["رقم الطلب"], "اتبعت")
                            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                            st.rerun()
                    if _stt in ("قيد الانتظار", "اتبعت"):
                        if _c2.button("📥 استلمت", key=f"ord_recv_{_i}", use_container_width=True):
                            st.session_state["mydata_orders"] = set_order_status(_odf, _or["رقم الطلب"], "استلمت")
                            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                            st.rerun()
                        if _c3.button("🚫 إلغاء", key=f"ord_cxl_{_i}", use_container_width=True):
                            st.session_state["mydata_orders"] = set_order_status(_odf, _or["رقم الطلب"], "اتلغى")
                            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                            st.rerun()
    if _sub == "🔗 سلسلة الطلب":
        st.subheader("سلسلة الطلب: طلب ← استلام (جزئي) ← باتش وصلاحية ← فاتورة")
        st.caption("كل الصفوف بنفس رقم الطلب. الحالة بتتحسب من اللي إنت سجلته بس: مفيش تخمين. الصنف اللي مالوش طلب بيتعلّم.")
        _ch = fix_chain(st.session_state.get("mydata_chain"))
        with st.form("chain_add_form", clear_on_submit=False):
            _c1, _c2, _c3 = st.columns(3)
            _ck = _c1.selectbox("النوع", CHAIN_KINDS, key="ch_k")
            _cp = _c2.text_input("رقم الطلب", key="ch_po")
            _ci = _c3.text_input("الصنف", key="ch_it")
            _c4, _c5, _c6, _c7 = st.columns(4)
            _cq = _c4.number_input("الكمية", min_value=0.0, step=1.0, key="ch_q")
            _cb = _c5.text_input("الباتش (للاستلام)", key="ch_b")
            _cx = _c6.text_input("الصلاحية YYYY-MM-DD (للاستلام)", key="ch_x")
            _cpk = _c7.text_input("العبوة (مثال: علبة 20)", key="ch_pk")
            _cd = st.text_input("التاريخ YYYY-MM-DD (لو سبته فاضي هيتسجل تاريخ النهاردة)", key="ch_d")
            _c8, _c9 = st.columns(2)
            _cpr = _c8.number_input("سعر الوحدة (اختياري: للطلب والفاتورة عشان يتقارنوا)", min_value=0.0, step=0.01, key="ch_pr")
            _csup = _c9.text_input("المورد (اختياري)", key="ch_sup")
            _go = st.form_submit_button("💾 سجّل (مرة واحدة)")
        if _go:
            if not _cp.strip() or not _ci.strip() or _cq <= 0:
                st.error("رقم الطلب والصنف والكمية (أكبر من صفر) لازم.")
            else:
                import datetime as _dtc
                _row = {"نوع": _ck, "رقم الطلب": _cp, "الصنف": _ci, "الكمية": _cq, "العبوة": _cpk, "الباتش": _cb,
                        "الصلاحية": _cx, "التاريخ": _cd.strip() or _dtc.date.today().isoformat(),
                        "سعر الوحدة": (_cpr if _cpr > 0 else ""), "المورد": _csup.strip()}
                _new, _ad, _sk = chain_add(st.session_state.get("mydata_chain"), [_row])
                if _ad:
                    st.session_state["mydata_chain"] = _new
                    st.success("اتسجل.")
                    st.rerun()
                else:
                    st.info("الصف ده متسجل قبل كده بالظبط، ما اتكررش.")
        if st.button("📦 ضيف الاستلامات اللي فيها باتش وصلاحية لشيت التشغيلات", key="lots_from_rcv", help="يسجّل التشغيلات (باتش وتاريخ صلاحية) من الاستلامات"):
            _nb, _na, _nn = lots_from_receipts(st.session_state.get("mydata_chain"), st.session_state.get("mydata_batches"))
            if _na:
                st.session_state["mydata_batches"] = _nb
                st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                st.success(f"اتضافت {_na} تشغيلة. " + " · ".join(_nn))
            else:
                st.info("مفيش تشغيلة جديدة تتضاف. " + " · ".join(_nn))
        _cm = chain_match(st.session_state.get("mydata_chain"))
        if _cm.empty:
            st.info("لسه ما سجلتش حاجة. سجّل الطلب الأول وبعدين الاستلام والفاتورة بنفس رقم الطلب.")
        else:
            _bad = int((~_cm["الحالة"].str.startswith("✅")).sum())
            st.caption(f"{len(_cm):,} سطر. {_bad:,} فيهم ملاحظة.")
            st.caption(_TBL_HINT)
            st.dataframe(_cm, use_container_width=True)
    if _sub == "📊 مؤشرات الجودة":
        st.subheader("مؤشرات الجودة (من بياناتك بس، من غير تخمين)")
        st.caption("أي مؤشر محتاج بيانات ناقصة بيتكتب فيه «بيانات ناقصة» بدل ما يتخمن.")
        _mb, _mbn = mgmt_brief(st.session_state.get("mydata_stock"), st.session_state.get("mydata_batches"), st.session_state.get("mydata_chain"), st.session_state.get("mydata_holds"), st.session_state.get("mydata_audit"), st.session_state.get("mydata_salesh"))
        st.markdown("**📍 ملخص الإدارة: الاستثناءات بس**")
        if _mbn: st.warning(f"{_mbn} استثناء محتاج قرار.")
        else: st.success("مفيش استثناء من اللي اتقاس.")
        st.caption(_TBL_HINT)
        st.dataframe(_mb, use_container_width=True, hide_index=True)
        st.caption("«بيانات ناقصة» معناها المصدر مش موجود فمتحسبش سليم.")
        try:
            _snap = offline_snapshot_html(st.session_state.get("mydata_stock"), st.session_state.get("mydata_batches"), st.session_state.get("mydata_chain"), st.session_state.get("mydata_holds"), st.session_state.get("mydata_audit"), st.session_state.get("mydata_salesh"))
            st.download_button("📄 نزّل لقطة offline (HTML بتتفتح من غير نت)", _snap.encode("utf-8"), file_name="لقطة_المشتريات.html", mime="text/html", key="snap_dl", help="يحمّل نسخة من الصفحة بتتفتح من غير إنترنت")
            st.caption("ملف واحد بيحتوي بياناتك: احفظه عندك بس. لقطة ثابتة مش بتتحدّث.")
        except Exception:
            st.caption("اللقطة مش متاحة دلوقتي.")
        _stq = st.session_state.get("mydata_stock")
        _thr = st.number_input("حد أيام التغطية (تقدير)", min_value=1, max_value=120, value=14, step=1, key="q_thr")
        _lead = st.number_input("مدة التوريد بالأيام", min_value=1, max_value=60, value=int(st.session_state.get("lead_in", 7)), step=1, key="q_lead")
        _saf = st.number_input("مخزون الأمان بالأيام (تقدير)", min_value=0, max_value=30, value=int(st.session_state.get("safety_in", 7)), step=1, key="q_saf")
        _dc, _dn = days_of_cover(_stq, _thr)
        st.markdown("**⏳ أيام التغطية (قرب النفاد)**")
        if _stq is None: st.info("بيانات ناقصة: مفيش شيت مخزون.")
        elif _dc.empty and _dn:
            st.info(f"بيانات ناقصة: {_dn:,} صنف من غير مبيعات الشهر. استورد المبيعات من بياناتي.")
        else:
            st.caption(f"{len(_dc):,} صنف تغطيتهم {_thr} يوم أو أقل. {_dn:,} صنف من غير مبيعات (مش متقيمين).")
            st.caption(_TBL_HINT)
            st.dataframe(_dc.head(200), use_container_width=True)
        _rp, _rn = reorder_point_plan(_stq, st.session_state.get("mydata_chain"), _lead, _saf)
        st.markdown("**🔁 نقطة الطلب (بعد خصم الطلبات المفتوحة)**")
        if _stq is None or (_rp.empty and _rn): st.info("بيانات ناقصة: محتاج مخزون ومبيعات الشهر.")
        else:
            st.caption(f"{len(_rp):,} صنف موقفه (رصيد + طلبات مفتوحة) تحت نقطة الطلب. {_rn:,} صنف من غير مبيعات.")
            st.caption(_TBL_HINT)
            st.dataframe(_rp.head(200), use_container_width=True)
        _ca = count_accuracy(st.session_state.get("mydata_counts"))
        st.markdown("**🔢 دقة الجرد**")
        if _ca["accuracy_pct"] is None: st.info("بيانات ناقصة: مفيش جلسات جرد متسجلة.")
        else: st.metric("دقة السجل", f"{_ca['accuracy_pct']}%", f"{_ca['exact']:,} من {_ca['lines']:,} سطر مطابق، فرق إجمالي {_ca['abs_gap_units']:g} وحدة", help="نسبة سطور سجل الأسعار اللي اتطابقت مع فواتير فعلية")
        st.markdown("**📦 سحب بالأقدم صلاحية (FEFO)**")
        _fi = st.text_input("الصنف", key="q_fi")
        _fq = st.number_input("الكمية المطلوبة", min_value=0.0, step=1.0, key="q_fq")
        if _fi.strip() and _fq > 0:
            _fp_, _fs, _fn = fefo_plan(st.session_state.get("mydata_batches"), _fi, _fq, holds=st.session_state.get("mydata_holds"))
            for _n in _fn: st.warning(_n)
            if not _fp_.empty: st.dataframe(_fp_, use_container_width=True)
            if _fs > 0: st.error(f"ناقص {_fs:g} وحدة مش متغطية من تشغيلات سليمة.")
        st.markdown("**📈 توقع إعادة الطلب (تقدير بحجز شهر للاختبار)**")
        st.caption("الصق مبيعات شهرية متتالية (5 شهور على الأقل لكل صنف): الصنف، الشهر YYYY-MM، الكمية. الأداة تختار الطريقة بالشهر قبل الأخير وتختبرها على الأخير بشكل مستقل. شهر اختبار واحد مش دليل ثقة عالية. ده تقدير مش ضمان.")
        _sh0 = st.session_state.get("mydata_salesh")
        if _sh0 is None: _sh0 = pd.DataFrame(columns=SALESH_COLS)
        _she = st.data_editor(_sh0, num_rows="dynamic", key=f"sh_edit_{st.session_state.get('mydata_loaded')}", use_container_width=True)
        st.session_state["mydata_salesh"] = fix_sales_hist(_she)
        _fc, _fshort = reorder_forecast(st.session_state.get("mydata_salesh"), st.session_state.get("mydata_stock"))
        if _fc.empty: st.info("بيانات ناقصة: محتاج 5 شهور متتالية على الأقل لصنف واحد." + (f" ({_fshort} صنف ناقص شهور أو فيه فجوة)" if _fshort else ""))
        else:
            st.caption(f"{len(_fc):,} صنف متوقع. {_fshort:,} صنف بيانات ناقصة أو فيه فجوة شهور.")
            st.caption(_TBL_HINT)
            st.dataframe(_fc, use_container_width=True)
        st.markdown("**🚧 حجز وسحب التشغيلات**")
        st.caption("الحجز مؤقت وبتفكه إنت. السحب (لو في إعلان رسمي سحب التشغيلة) مبيتفكش من هنا. الاتنين بيستبعدوا التشغيلة من FEFO. بياناتك إنت بس، مفيش ربط تلقائي بإعلانات.")
        with st.form("hold_form", clear_on_submit=True):
            _h1, _h2, _h3 = st.columns(3)
            _hi = _h1.text_input("الصنف", key="hd_i")
            _hb = _h2.text_input("الباتش", key="hd_b")
            _hs = _h3.selectbox("الحالة", HOLD_STATES, key="hd_s")
            _hr = st.text_input("السبب (اختياري)", key="hd_r")
            _hgo = st.form_submit_button("🚧 سجّل")
        if _hgo:
            _hn, _hm = holds_set(st.session_state.get("mydata_holds"), _hi, _hb, _hs, _hr)
            st.session_state["mydata_holds"] = _hn
            st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "حجز تشغيلة" if _hs == "حجز" else "سحب تشغيلة", "%s" % _hm)
            (st.success if _hm.startswith("اتسجلت") else st.error)(_hm)
        _rr = recall_report(st.session_state.get("mydata_batches"), st.session_state.get("mydata_holds"), st.session_state.get("mydata_chain"))
        if _rr.empty: st.info("مفيش تشغيلات محجوزة أو مسحوبة دلوقتي.")
        else:
            st.caption(_TBL_HINT)
            st.dataframe(_rr, use_container_width=True)
            _rl = st.text_input("فك حجز: اكتب الصنف ثم الباتش بنفس الكتابة", key="hd_rel_i", placeholder="الصنف")
            _rb = st.text_input("الباتش", key="hd_rel_b")
            if st.button("🔓 فك الحجز", key="hd_rel_go", help="يفك حجز التشغيلة ويرجعها للصرف"):
                _hn2, _hm2 = holds_release(st.session_state.get("mydata_holds"), _rl, _rb)
                st.session_state["mydata_holds"] = _hn2
                st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "فك حجز", _hm2)
                (st.success if _hm2.startswith("اتفك") else st.error)(_hm2)
        _so_ = supplier_fill_otif(st.session_state.get("mydata_chain"))
        st.markdown("**🚚 أداء الموردين (من سلسلة الطلب عندك)**")
        if _so_.empty: st.info("بيانات ناقصة: سجّل طلبات بالمورد والتاريخ واستلامها في «سلسلة الطلب».")
        else: st.dataframe(_so_, use_container_width=True)
    if _sub == "⚠️ إعلانات رسمية":
        st.subheader("إعلانات السحب والإيقاف الرسمية (تسجّلها إنت)")
        st.caption("سجّل هنا أي إعلان رسمي من هيئة الدواء المصرية بتشوفه بنفسك: سحب تشغيلة أو مستحضر أو إيقاف تداول أو تحذير. المصادر الرسمية: موقع هيئة الدواء edaegypt.gov.eg (قسم المنشورات) وخدمة الاستعلام eservices.edaegypt.gov.eg. التطبيق مبيقدمش تغذية آلية — اللي بتسجله إنت هو اللي بيتعرض، ومكتوب جنبه إنه من تسجيلك.")
        _andf = st.session_state.get("mydata_announcements")
        if _andf is None: _andf = pd.DataFrame(columns=ANN_COLS)
        _ane = st.data_editor(_andf, num_rows="dynamic", key=f"ann_edit_{st.session_state.get('mydata_loaded')}", use_container_width=True)
        st.session_state["mydata_announcements"] = _ane
        st.session_state["md_salt"] = st.session_state.get("md_salt", 0)
        _anm = match_announcements_to_stock(_ane, st.session_state.get("mydata_stock"))
        if not _anm.empty:
            st.warning(f"⚠️ {len(_anm)} تطابق بين إعلان مسجل وأصناف في مخزونك — راجع المنشور الأصلي على موقع هيئة الدواء بنفسك قبل أي قرار. التطبيق بيطابق أسماء بس، وممكن يغلط في الأسماء المتشابهة.")
            st.caption(_TBL_HINT)
            st.dataframe(_anm, use_container_width=True)
        elif len(_ane):
            st.caption("مفيش تطابق بين الإعلانات المسجلة وأصناف المخزون الحالي (مطابقة أسماء فقط).")
    if _sub == "💉 المواد المخدرة":
        st.subheader("سجل المواد المخدرة (متابعة داخلية)")
        st.caption("سجّل حركة الأصناف الخاضعة للرقابة: واردة ومنصرفة لكل تشغيلة مع التاريخ. التطبيق بيحسب الرصيد المتحرك ويقارنه بمخزونك. السجل ده للمتابعة الداخلية بس — مش بديل عن السجلات الرسمية المطلوبة قانونًا، ومفيش فيه أي استشارة قانونية. راجع المتطلبات الرسمية بنفسك.")
        _csdf = st.session_state.get("mydata_controlled")
        if _csdf is None: _csdf = pd.DataFrame(columns=CS_COLS)
        _cse = st.data_editor(_csdf, num_rows="dynamic", key=f"cs_edit_{st.session_state.get('mydata_loaded')}", use_container_width=True,
            column_config={"واردة": st.column_config.NumberColumn("واردة", min_value=0),
                           "منصرفة": st.column_config.NumberColumn("منصرفة", min_value=0)})
        st.session_state["mydata_controlled"] = fix_controlled(_cse)
        if len(st.session_state["mydata_controlled"]):
            _csb = controlled_balances(st.session_state["mydata_controlled"])
            st.caption("الرصيد المتحرك لكل تشغيلة (واردة ناقص منصرفة بالترتيب الزمني). الجدول بيسحب يمين وشمال.")
            st.caption(_TBL_HINT)
            st.dataframe(_csb, use_container_width=True)
            if st.session_state.get("mydata_stock") is not None:
                _csm = controlled_vs_stock(st.session_state["mydata_controlled"], st.session_state["mydata_stock"])
                _bad = _csm[_csm["الفرق"].fillna(0) != 0]
                if not _bad.empty:
                    st.warning(f"⚠️ {len(_bad)} صنف رصيد سجلهم مختلف عن المخزون — راجعهم بنفسك. الفرق = رصيد السجل ناقص رصيد المخزون. التطبيق بيقارن بس، مبيعدّلش أي رقم لوحده.")
                    st.caption(_TBL_HINT)
                    st.dataframe(_bad, use_container_width=True)
                else:
                    st.success("رصيد السجل مطابق للمخزون في كل الأصناف المسجلة.")
        else:
            st.caption("لسه مفيش حركات مسجلة. اكتب أول حركة في الجدول فوق — بتتحفظ مع بياناتي.xlsx المحدّث.")
    if _sub == "💸 صائد الهامش":

        st.subheader("صائد الهامش (بالتكلفة الحقيقية)")
        if st.session_state.get("mydata_stock") is None:
            st.caption("ارفع بياناتي.xlsx من الخطوة ١ وصائد الهامش هيظهر هنا.")
        elif st.session_state.get("mydata_public") is None or not len(st.session_state.get("mydata_public")):
            st.caption("محتاج قائمة أسعار الجمهور في بياناتي.xlsx علشان يحسب الهامش.")
        else:
            if "pub_index" not in st.session_state:
                st.session_state["pub_index"] = public_price_index(st.session_state["mydata_public"])
            _thin = st.number_input("اعتبر الهامش ضعيف لو أقل من %", 1, 60, 20, key="mh_thin")
            _mh = margin_hunter(st.session_state["mydata_stock"], st.session_state["pub_index"], _thin, cofix=st.session_state.get("mydata_cofix"))
            if _mh.empty:
                st.caption("مفيش أصناف ليها سعر جمهور وتكلفة معروفين في الملف.")
            else:
                _loss = int((_mh["هامشك (جنيه)"] < 0).sum())
                _thinn = int(((_mh["هامشك (جنيه)"] >= 0) & (_mh["هامشك %"] < _thin)).sum())
                if _loss: st.error(f"{_loss} صنف بتبيعه بخسارة (تكلفتك الحقيقية فوق سعر الجمهور)")
                if _thinn: st.warning(f"{_thinn} صنف هامشهم ضعيف (أقل من {_thin}%)")
                if not _loss and not _thinn: st.success("كل الأصناف اللي ليها بيانات هامشها كويس.")
                st.caption("الحساب: هامشك = سعر الجمهور الرسمي ناقص تكلفتك الحقيقية (متوسط ما دفعته من إجمالي التكلفة على إجمالي الكمية). «أساسيك الفعلي» هو الخصم اللي تكلفتك بتعنيه جنب سعر الجمهور - لو أقل من أساسي السوق للصنف، في مجال تفاوض. الأصناف اللي ملهاش سعر جمهور أو تكلفة بتتساب، مش بنخمنها. الأسوأ الأول. الجدول بيسحب يمين وشمال.")
                _mh = table_actions(_mh, "mh_main", "صائد الهامش")
                st.caption(_TBL_HINT)
                st.dataframe(_mh, use_container_width=True)
    if _sub == "↩️ المرتجعات":

        st.subheader("المرتجعات والنواقص")
        st.caption("سجّل أي مرتجع لمورد أو صنف ناقص. بيتحفظ في بياناتي.xlsx مع التحميل.")
        _bt = st.session_state.get("mydata_batches")
        if _bt is not None and not _bt.empty:
            _bbd = pd.to_datetime(_bt["تاريخ انتهاء الصلاحية"], errors="coerce")
            _cut = pd.Timestamp.now() + pd.DateOffset(months=int(st.session_state.get("months_in", 6)))
            _soon = _bt[_bbd.notna() & (_bbd <= _cut)]
            if not _soon.empty:
                st.info(f"{len(_soon)} تشغيلة قربت تخلص خلال {int(st.session_state.get('months_in', 6))} شهر")
                st.caption(_TBL_HINT)
                st.dataframe(_soon, use_container_width=True)
                if st.button("ضيفهم كمرتجعات مسودة", key="ret_add_soon", help="يضيف الأصناف المختارة كمرتجعات مسودة قبل الحفظ النهائي"):
                    _new = pd.DataFrame({"التاريخ": pd.Timestamp.now().strftime("%Y-%m-%d"),
                                         "الصنف": _soon["الصنف"], "المورد": "", "الكمية": _soon["الكمية"],
                                         "النوع": "مرتجع", "السبب": "قرب الانتهاء", "الحالة": "مسودة"})
                    _base = st.session_state.get("mydata_returns")
                    st.session_state["mydata_returns"] = fix_returns_sheet(pd.concat([_base, _new], ignore_index=True))
                    st.rerun()
        with st.expander("➕ سجّل مرتجع أو ناقص بحقول عادية (أسهل على الموبايل)", expanded=False):
            with st.form("ret_add_form", clear_on_submit=True):
                _ra_it = st.text_input("الصنف", key="ret_add_item")
                _ra_sp = st.text_input("المورد (اختياري)", key="ret_add_sup")
                _ra_q = st.number_input("الكمية", min_value=0.0, value=0.0, step=1.0, key="ret_add_qty")
                _ra_ty = st.selectbox("النوع", ["مرتجع", "ناقص"], key="ret_add_type")
                _ra_rs = st.text_input("السبب (اختياري)", key="ret_add_reason")
                _ra_go = st.form_submit_button("ضيف للمرتجعات")
            if _ra_go:
                if not (_ra_it or "").strip():
                    st.error("اكتب اسم الصنف.")
                elif float(_ra_q) <= 0:
                    st.error("اكتب كمية أكبر من صفر.")
                else:
                    _ra_new = pd.DataFrame([{"التاريخ": pd.Timestamp.now().strftime("%Y-%m-%d"), "الصنف": _ra_it.strip(),
                                             "المورد": (_ra_sp or "").strip(), "الكمية": float(_ra_q), "النوع": _ra_ty,
                                             "السبب": (_ra_rs or "").strip(), "الحالة": "مسودة"}])
                    _ra_base = st.session_state.get("mydata_returns")
                    st.session_state["mydata_returns"] = fix_returns_sheet(
                        pd.concat([_ra_base, _ra_new], ignore_index=True) if _ra_base is not None and len(_ra_base) else _ra_new)
                    st.success("اتضاف كمسودة. غيّر حالته من تحت لو اتبعت أو اتسوّى.")
                    st.rerun()
            _ra_cur = st.session_state.get("mydata_returns")
            if _ra_cur is not None and len(_ra_cur):
                with st.form("ret_status_form"):
                    _ra_pick = st.selectbox("غيّر حالة سطر", list(range(len(_ra_cur))),
                        format_func=lambda i: f"{i + 1}. {_ra_cur.iloc[i]['الصنف']} ({_ra_cur.iloc[i]['النوع']}، {_ra_cur.iloc[i]['الحالة']})", key="ret_pick_row")
                    _ra_st = st.selectbox("الحالة الجديدة", ["مسودة", "اتبعت", "اتسوّى"], key="ret_pick_status")
                    _ra_go2 = st.form_submit_button("حدّث الحالة")
                if _ra_go2:
                    _ra_up = _ra_cur.copy()
                    _ra_up.loc[_ra_up.index[int(_ra_pick)], "الحالة"] = _ra_st
                    st.session_state["mydata_returns"] = fix_returns_sheet(_ra_up)
                    st.rerun()
        _ret = st.session_state.get("mydata_returns")
        _ret = _ret if _ret is not None else pd.DataFrame(columns=RETURNS_SHEET_COLS)
        _ed = st.data_editor(_ret, num_rows="dynamic", use_container_width=True, key="ret_editor",
            column_config={"النوع": st.column_config.SelectboxColumn("النوع", options=["مرتجع", "ناقص"]),
                           "الحالة": st.column_config.SelectboxColumn("الحالة", options=["مسودة", "اتبعت", "اتسوّى"])})
        if st.button("احفظ المرتجعات والنواقص", key="ret_save", help="يحفظ المرتجعات والنواقص في ملف بياناتك"):
            st.session_state["mydata_returns"] = fix_returns_sheet(_ed)
            st.success("اتحفظت - هتنزل مع بياناتي.xlsx المحدّث.")
if _page == "offers":
    page_chip("💰", "العروض والمقارنة", "ارفع عروض الموردين وقارنها بمخزونك أو ببعضها", "#047857", "#10b981")
    think_ahead(page="offers")
    _ensure_suggested_order()
    days = st.session_state.get("days_in", 30)
    months = st.session_state.get("months_in", 6)
    stock_df = st.session_state.get("_stock_df_cache")
    if stock_df is None and st.session_state.get("mydata_stock") is not None:
        try:
            _msd = st.session_state["mydata_stock"]
            stock_df = _msd.rename(columns={"الصنف": "item", "الكمية": "stock", "مبيعات الشهر": "monthly_sales"})[["item", "stock", "monthly_sales"]].copy()
            st.session_state["_stock_df_cache"] = stock_df
        except Exception:
            stock_df = None
    st.subheader("٣) عروض الموردين والمقارنة")
    st.caption("ارفع العروض في الخانات وبعدين دوس «قارن العروض» — الزرار هو اللي بيشغّل المقارنة.")
    with st.form("offers_form"):
        _ft = ["xlsx", "xls", "pdf", "txt"]
        _f1 = st.file_uploader("عرض المورد الأول (إكسيل / PDF / نص واتس)", type=_ft, key=f"up_offer1_{st.session_state.get('up_n',0)}")
        _f2 = st.file_uploader("عرض المورد التاني (اختياري)", type=_ft, key=f"up_offer2_{st.session_state.get('up_n',0)}")
        _f3 = st.file_uploader("عرض المورد التالت (اختياري)", type=_ft, key=f"up_offer3_{st.session_state.get('up_n',0)}")
        _go = st.form_submit_button("🔍 قارن العروض")
    if _go:
        _files = [x for x in (_f1, _f2, _f3) if x is not None]
        if _files:
            _packed = []
            for f in _files:
                base = f.name.rsplit(".", 1)[0]
                guess = guess_supplier_name(f, base) if f.name.lower().endswith(("xlsx","xls")) else base
                try:
                    if f.name.lower().endswith(("xlsx","xls")): _rows = parse_excel(f, guess)
                    elif f.name.endswith("pdf"): _rows = parse_pdf(f, guess)
                    else: _rows = parse_whatsapp(f.read().decode("utf-8", "ignore"), guess)
                except Exception as _e:
                    _rows = []
                    st.error(f"ملف {f.name} ما اتقرياش. تأكد إنه إكسيل سليم (xlsx) وجرّب ترفعه تاني.")
                _packed.append({"key": f.name, "guess": guess, "rows": _rows, "at": __import__("time").time()})
            _keep_p = [x for x in (st.session_state.get("offers_packed") or []) if str(x.get("key", "")).startswith("لصق:")]
            _packed = _packed + _keep_p
            st.session_state["offers_packed"] = _packed
            import datetime as _dt
            _today = _dt.date.today().strftime("%Y/%m/%d")
            _ol = st.session_state.get("mydata_offer_log")
            _ol = _ol if _ol is not None else pd.DataFrame(columns=["التاريخ", "المورد", "عدد الأصناف"])
            _notes = []
            _new_rows = []
            for _p in _packed:
                _g = (_p.get("guess") or "").strip()
                if not _g:
                    continue
                _prev = _ol[_ol["المورد"] == _g]
                if len(_prev):
                    _last = _prev.iloc[-1]
                    _npv = _last["عدد الأصناف"]
                    _notes.append(f"آخر عرض من «{_g}» كان يوم {_last['التاريخ']} ({int(_npv) if pd.notna(_npv) else '—'} صنف).")
                _new_rows.append({"التاريخ": _today, "المورد": _g, "عدد الأصناف": len(_p["rows"])})
            if _new_rows:
                st.session_state["mydata_offer_log"] = pd.concat([_ol, pd.DataFrame(_new_rows)], ignore_index=True)
            st.session_state["offer_history_notes"] = _notes
            # v186: العروض المرفوعة بتتحفظ في أرشيف المستخدم جوه بياناتي.xlsx (من غير تكرار)
            _oa_old = st.session_state.get("mydata_offers_arch")
            _oa_added_all = 0
            for _p in _packed:
                if str(_p.get("key", "")).startswith("لصق:"):
                    continue
                _oa_old, _ad = merge_offers_arch(_oa_old, _p.get("rows") or [], source=str(_p.get("key") or "رفع"))
                _oa_added_all += _ad
            if _oa_old is not None and len(_oa_old):
                st.session_state["mydata_offers_arch"] = _oa_old
                st.session_state["offers_arch_note"] = (
                    "📚 اتحفظوا في أرشيفك: %d عرض جديد. الأرشيف دلوقتي %d عرض من %d مورد — "
                    "بينزل مع بياناتي.xlsx وبيرجع لوحده أول ما تدخل." % (
                        _oa_added_all, len(_oa_old), _oa_old["المورد"].nunique()))
        elif not _files:
            st.warning("ارفع عرض واحد على الأقل الأول، وبعدين دوس «قارن العروض».")
    if st.session_state.get("offers_arch_note"):
        st.success(st.session_state.pop("offers_arch_note"))
    _arch_now = st.session_state.get("mydata_offers_arch")
    try:
        _arch_n = len(_arch_now)
    except Exception:
        _arch_n = 0
    if _arch_n:
        _adates = sorted(set(_arch_now["التاريخ"].astype(str)))
        st.caption("📚 أرشيفك المحفوظ: %d عرض من %d مورد (آخر تواريخ: %s). بيتحمّل لوحده مع بياناتك بعد أي دخول." % (
            len(_arch_now), _arch_now["المورد"].nunique(), "، ".join(_adates[-3:])))
    else:
        st.caption("📚 أرشيف عروضك لسه فاضي. لو عندك ملف عروض-الموردين.xlsx على جهازك، استورده من هنا وهيتحفظ مع بياناتك من أول حفظ.")
    _ai = st.file_uploader("استيراد ملف عروض-الموردين.xlsx (نسخة عندك على الجهاز)", type=["xlsx"], key="arch_import",
                           help="يضيف العروض اللي في الملف لأرشيفك من غير تكرار — بعدها بتتحفظ مع بياناتك")
    if _ai is not None and st.session_state.get("arch_import_name") != _ai.name:
        try:
            _dfi = pd.read_excel(io.BytesIO(_ai.getvalue()))
            _merged, _added = merge_offers_arch(_arch_now, _dfi, source="استيراد ملف")
            st.session_state["mydata_offers_arch"] = _merged
            st.session_state["arch_import_name"] = _ai.name
            st.session_state["offers_arch_note"] = "📚 اتضاف %d عرض من الملف. الأرشيف بقى %d عرض من %d مورد." % (
                _added, len(_merged), _merged["المورد"].nunique())
            st.rerun()
        except Exception:
            st.error("الملف ما اتقرياش كأرشيف عروض. لازم يكون فيه أعمدة: التاريخ، المورد، الصنف، السعر.")
    if _arch_n and st.button("📚 حمّل عروض الأرشيف في المقارنة", key="arch_use", use_container_width=True,
                 help="يحط عروضك المحفوظة في خانة المقارنة بدل ما ترفعها من الأول"):
        _pk2 = []
        for (_sup2, _dt2), _grp in _arch_now.groupby(["المورد", "التاريخ"]):
            _rows2 = [dict(item=r["الصنف"], price=r["السعر"], discount=r["الخصم %"], min_qty=r["الحد الأدنى"])
                      for _, r in _grp.iterrows()]
            if _rows2:
                _pk2.append({"key": "أرشيف: %s — %s" % (_sup2, _dt2), "guess": str(_sup2), "rows": _rows2,
                             "at": None, "source": "أرشيف محفوظ"})
        _pk2 = _pk2[-20:]
        _keep_p2 = [x for x in (st.session_state.get("offers_packed") or []) if str(x.get("key", "")).startswith("لصق:")]
        st.session_state["offers_packed"] = _pk2 + _keep_p2
        st.success("اتحمّل %d عرض من أرشيفك في المقارنة." % len(_pk2))
        st.rerun()
    if st.session_state.get("demo_mode") and not st.session_state.get("offers_packed"):
        if st.button("⚗ قارن عروض تجريبية (أسماء وهمية)", key="demo_offers_btn", use_container_width=True, help="يجرب المقارنة بعروض وهمية للتعلم — مش عروض حقيقية"):
            _dp = make_demo_offers()
            if _dp:
                st.session_state["offers_packed"] = _dp
                st.rerun()
    with st.expander("📋 الصق عرض مورد من إكسيل (من غير ملف)"):
        st.caption("انسخ الجدول من إكسيل بالعناوين (صنف وسعر وخصم لو موجود) والصقه هنا، واكتب اسم المورد.")
        _pn = st.text_input("اسم المورد", key="paste_offer_sup")
        _pt = st.text_area("الصق هنا", height=140, key="paste_offer_txt")
        if st.button("➕ ضيف العرض الملصوق", key="paste_offer_go", use_container_width=True, help="يضيف العرض اللي لصقته للمقارنة"):
            _pnm = (_pn or "").strip()
            _prow = parse_pasted_offer(_pt, _pnm or "مورد ملصوق")
            if not _pnm:
                st.error("اكتب اسم المورد الأول.")
            elif not _prow:
                st.error("ما قدرتش أقرا عرض من اللي اتلصق. لازم سطر عناوين وبعده أصناف، وفيه عمودين على الأقل: صنف وسعر.")
            else:
                _cur_p = [x for x in (st.session_state.get("offers_packed") or []) if x.get("key") != "لصق: " + _pnm]
                _cur_p.append({"key": "لصق: " + _pnm, "guess": _pnm, "rows": _prow, "at": __import__("time").time()})
                st.session_state["offers_packed"] = _cur_p
                st.success(f"اتضاف عرض «{_pnm}»: {len(_prow)} صنف.")
    _hrs = st.number_input("⏱️ عروض آخر كام ساعة؟ (صفر = كل العروض)", min_value=0, value=0, step=1, key="offers_hours")
    _packed = st.session_state.get("offers_packed")
    if _packed and _hrs:
        _cut = __import__("time").time() - _hrs * 3600
        _kept = [x for x in _packed if x.get("at") is None or x["at"] >= _cut]
        if len(_kept) < len(_packed):
            st.caption(f"اتستبعد {len(_packed) - len(_kept)} عرض أقدم من {int(_hrs)} ساعة.")
        _packed = _kept
    if _packed:
        for _nt in st.session_state.get("offer_history_notes", []):
            st.caption("📜 " + _nt)
    if _packed and stock_df is None:
        offers_x = []
        for p in _packed:
            sup = st.text_input(f"اسم المورد (ملف: {p['key']})", value=p["guess"], key=f"sup_{p['key']}")
            sup = sup.strip() or p["guess"]
            for _r in p["rows"]:
                _r = dict(_r); _r["supplier"] = sup
                offers_x.append(_r)
        st.write(f"تم قراءة {len(offers_x)} عرض")
        st.info("من غير ملف مخزون: دي مقارنة العروض ببعضها بس (أرخص مورد لكل صنف). ارفع المخزون من «بياناتي» عشان المقارنة الكاملة والطلب المقترح.")
        _cc = cross_compare(offers_x)
        if _cc.empty:
            st.warning("مفيش صنف موجود في عرضين أو أكتر بالاسم والتركيز نفسهم — جرّب ترفع عروض أكتر أو راجع أسماء الأصناف.")
        else:
            st.subheader("أرخص مورد لكل صنف (بين العروض المرفوعة)")
            st.caption(_TBL_HINT)
            st.dataframe(_cc, use_container_width=True, hide_index=True)
            st.caption("«الفرق %» بين أرخص وأغلى عرض لنفس الصنف — راجع الفروق الكبيرة: ممكن تكون اختلاف عبوة مش سعر.")
    if _packed and stock_df is not None:
        offers = []
        for p in _packed:
            sup = st.text_input(f"اسم المورد (ملف: {p['key']})", value=p["guess"], key=f"sup_{p['key']}")
            sup = sup.strip() or p["guess"]
            for _r in p["rows"]:
                _r = dict(_r); _r["supplier"] = sup
                offers.append(_r)
        st.write(f"تم قراءة {len(offers)} عرض")
        st.caption("لو غيّرت أي ملف فوق، دوس «قارن العروض» تاني عشان يتقري من الأول.")
        if not offers:
            st.error("ما قدرتش أقرا أي عروض من الملفات. اتأكد إن فيها أعمدة صنف وسعر.")
            st.stop()
        linkf = st.file_uploader("ملف الربط من المرة اللي فاتت (روابط.xlsx، سيبه فاضي أول مرة)", type=["xlsx","xls"], key=f"up_linkf_{st.session_state.get('up_n',0)}")
        if linkf is not None and st.session_state.get("links_loaded") != (linkf.name, linkf.size):
            try:
                loaded = df_to_links(pd.read_excel(linkf))
                st.session_state["manual_map"] = {**loaded, **st.session_state.get("manual_map", {})}
                st.session_state["links_loaded"] = (linkf.name, linkf.size)
                if loaded: st.success(f"اتحمّل {len(loaded)} ربط من الملف.")
            except Exception as e:
                st.error("ملف الربط مش مفهوم: " + str(e))
        try:
            allo, cmp_, un = compare(offers, stock_df, days, months, manual=st.session_state.get("manual_map"))
        except Exception as e:
            _friendly_err(e); st.stop()
        if len(un):
            st.warning("أصناف مش متطابقة مع المخزون — غالبًا الاسم مكتوب بشكل مختلف (عربي/إنجليزي). اربطها بنفسك من تحت أو سيبها.")
            st.caption(_TBL_HINT)
            st.dataframe(pd.DataFrame(un))
            fx = fix_stock(stock_df)
            stock_names = [str(x).strip() for x in fx["item"]]
            with st.expander("ربط أصناف العرض بالمخزون", expanded=True):
                st.caption("اختار لكل صنف في العرض اسمه في ملف المخزون، وبعدين دوس «طبّق الربط». حمّل ملف الربط تحت عشان يشتغل لوحده المرة الجاية.")
                new_map = {}
                for _, r in pd.DataFrame(un).iterrows():
                    opts = ["من غير ربط"] + stock_names
                    sug = suggest_match(r["item"], stock_names)
                    idx = stock_names.index(sug) + 1 if sug in stock_names else 0
                    ch = st.selectbox(f"«{r['item']}» (عرض {r['supplier']})", opts, index=idx, key=f"lnk_{r['item']}_{r['supplier']}")
                    if ch != "من غير ربط": new_map[r["item"]] = ch
                if st.button("طبّق الربط", help="يعتمد ربط أسماء الأصناف بين العروض وملفك"):
                    st.session_state["manual_map"] = {**st.session_state.get("manual_map", {}), **new_map}
                    st.rerun()
        if cmp_.empty:
            st.error("مفيش صنف من العروض اتطابق مع ملف المخزون. اتأكد إن أسماء الأصناف متشابهة، أو اربطها يدوي من القايمة اللي فوق.")
            st.stop()
        if st.session_state.get("mydata_public") is not None and st.session_state.get("pub_index"):
            _lines = [{"item": str(r["item"]), "price": r["price"]} for _, r in allo.iterrows() if r.get("price")]
            _smp = implied_base_samples(_lines, st.session_state["pub_index"])
            _lk = hash((len(_lines), tuple(sorted(_smp))))
            if _smp and st.session_state.get("learned_from") != _lk:
                st.session_state["mydata_item_disc"] = merge_item_bases(st.session_state.get("mydata_item_disc"), _smp)
                st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                st.session_state["learned_from"] = _lk
                st.success(f"اتعلّم أساسي تقديري لـ {len(_smp)} صنف من {sum(len(v['bases']) for v in _smp.values())} سطر عرض (لكل صنف لوحده، تقديري من ملفاتك، بيتحفظ في بياناتي.xlsx لما تحمّله).")
        _hst = _md_lazy("history")
        _hstats = history_price_stats(_hst, list(cmp_["الصنف"])) if _hst is not None and len(_hst) else {}
        if _hstats:
            cmp_["آخر صافي في السجل"] = cmp_["الصنف"].map(lambda x: _hstats.get(x, {}).get("last"))
            cmp_["أقل صافي في السجل"] = cmp_["الصنف"].map(lambda x: _hstats.get(x, {}).get("min"))
            def _verdict(r):
                stt = _hstats.get(r["الصنف"])
                if not stt or not stt.get("min"): return ""
                if r["السعر بعد الخصم"] <= stt["min"]: return "زي أقل سعر شفته أو أحسن"
                return f"أعلى من أقل سعر شفته بـ {round((r['السعر بعد الخصم'] / stt['min'] - 1) * 100, 1)}%"
            cmp_["حكم السجل"] = cmp_.apply(_verdict, axis=1)
        else:
            st.caption("لو رفعت بياناتي.xlsx فيها سجل أسعار (أو ضفت عروض للسجل من تحت)، هيظهر جنب كل صنف آخر وأقل سعر شفته وحكم السجل على العرض الحالي.")
        _pub = st.session_state.get("mydata_public")
        if _pub is not None and len(_pub):
            if "pub_index" not in st.session_state:
                st.session_state["pub_index"] = public_price_index(_pub)
            _pidx = st.session_state["pub_index"]
            cmp_["سعر الجمهور"] = cmp_["الصنف"].map(lambda x: find_public_price(x, _pidx))
            _idf = st.session_state.get("mydata_item_disc")
            def _est(x):
                hit = find_public_row(x, _pidx)
                if not hit: return None
                return est_pharmacy_price(hit[0], item_base(hit[2] or x, _idf))
            cmp_["سعر الصيدلي التقديري (متعلم)"] = cmp_["الصنف"].map(_est)
            def _est_g(x):
                hit = find_public_row(x, _pidx)
                if not hit: return None
                if item_base(hit[2] or x, _idf) is not None: return None
                return est_pharmacy_price(hit[0], company_median_base(hit[1], _idf))
            cmp_["تخمين تقريبي (متوسط الشركة)"] = cmp_["الصنف"].map(_est_g)
            def _pm(r):
                p = r["سعر الجمهور"]
                if not p: return ""
                return round((1 - r["السعر بعد الخصم"] / p) * 100, 1)
            cmp_["هامشك عن سعر الجمهور %"] = cmp_.apply(_pm, axis=1)
            _cols = list(cmp_.columns)
            for _c in ("سعر الجمهور", "سعر الصيدلي التقديري (متعلم)", "تخمين تقريبي (متوسط الشركة)", "هامشك عن سعر الجمهور %"):
                _cols.remove(_c)
            _at = _cols.index("السعر بعد الخصم") + 1 if "السعر بعد الخصم" in _cols else len(_cols)
            cmp_ = cmp_[_cols[:_at] + ["سعر الجمهور", "سعر الصيدلي التقديري (متعلم)", "تخمين تقريبي (متوسط الشركة)", "هامشك عن سعر الجمهور %"] + _cols[_at:]]
            if _idf is not None and len(_idf):
                st.caption("«سعر الصيدلي التقديري (متعلم)» = سعر الجمهور ناقص أساسي الصنف نفسه المتعلم من فواتيرك وعروضك. «تخمين تقريبي» للأصناف اللي مش متعلمة، من متوسط أساسي شركتها — تخمين أولي بعيد عن الدقة، مش سعر رسمي.")
        _ref = _md_lazy("reference")
        if _ref is not None and len(_ref) and "الصنف" in cmp_.columns:
            if "ref_index" not in st.session_state:
                st.session_state["ref_index"] = reference_index(_ref)
            _ridx = st.session_state["ref_index"]
            def _rf(x, col):
                h = find_reference(x, _ridx)
                return h[col] if h else ""
            cmp_["فارما أوفرسيز جمهور"] = cmp_["الصنف"].map(lambda x: _rf(x, "سعر الجمهور"))
            cmp_["فارما أوفرسيز صيدلي"] = cmp_["الصنف"].map(lambda x: _rf(x, "سعر الصيدلي"))
            cmp_["فارما أوفرسيز أساسي %"] = cmp_["الصنف"].map(lambda x: _rf(x, "الأساسي %"))
            st.caption("أعمدة «فارما أوفرسيز» مرجع من حسابك على الموقع: سعر الجمهور وسعر الصيدلي والأساسي (تقديري غالبًا - درجة الثقة في صفحة المرجع في ملفك).")
        if "الصنف" in cmp_.columns and st.session_state.get("mydata_batches") is not None:
            cmp_["تنبيه الصلاحية"] = cmp_["الصنف"].map(lambda x: expiry_badge(x).strip())
        _ptf3 = price_trend_flags(_md_lazy("history"))
        if _ptf3 and "الصنف" in cmp_.columns:
            cmp_["💡 اتجاه السعر (آخر تغيّر)"] = cmp_["الصنف"].map(lambda x: _ptf3.get(_canon_fast(x), ""))
        _ocn46 = offer_cycle_notes(_md_lazy("history"))
        if _ocn46 and "الصنف" in cmp_.columns:
            cmp_["💡 نمط السعر (من سجلك)"] = cmp_["الصنف"].map(lambda x: _ocn46.get(_canon_fast(x), ""))
        st.subheader("المقارنة")
        if "البونص" in cmp_.columns and cmp_["البونص"].astype(str).str.strip().replace("", None).notna().any():
            st.caption("«السعر بعد الخصم» شامل البونص لما يكون مكتوب في العرض: «10+2» بيوزع التكلفة على الوحدات المستلمة، و«5%» بيتخصم زيادة.")
        _rstats = supplier_skip_stats(st.session_state.get("mydata_reasons"))
        if _rstats and "أرخص مورد" in cmp_.columns:
            cmp_["💡 أسبابك مع الأرخص"] = cmp_["أرخص مورد"].map(lambda s: cheapest_reason_note(s, _rstats))
            _sort_r = st.checkbox("قدّم الأصناف اللي أرخص مورد فيها عليه ملاحظات منك", key="sort_reasons")
            if _sort_r:
                cmp_ = cmp_.assign(_rw=cmp_["أرخص مورد"].map(lambda s: norm(s) in _rstats)).sort_values("_rw", ascending=False).drop(columns="_rw")
            st.caption("عمود «💡 أسبابك مع الأرخص» بيفكّرك بملاحظاتك السابقة عن المورد ده من ذاكرة أسبابك — تذكير بقراراتك، مش حكم على حد.")
        cmp_ = table_actions(cmp_, "cmp_main", "المقارنة")
        st.caption(_TBL_HINT)
        st.dataframe(cmp_, use_container_width=True)
        allo_ar = offers_display(allo)
        if _pub is not None and len(_pub) and "الصنف" in allo_ar.columns:
            allo_ar["سعر الجمهور"] = allo_ar["الصنف"].map(lambda x: find_public_price(x, st.session_state["pub_index"]))
            _idf2 = st.session_state.get("mydata_item_disc")
            def _est2(x):
                hit = find_public_row(x, st.session_state["pub_index"])
                if not hit: return None
                return est_pharmacy_price(hit[0], item_base(hit[2] or x, _idf2))
            allo_ar["سعر الصيدلي التقديري (متعلم)"] = allo_ar["الصنف"].map(_est2)
        _cc2 = cross_compare([dict(r, supplier=r.get("supplier","")) for _, r in allo.iterrows()] if hasattr(allo, "iterrows") else [])
        if not _cc2.empty:
            st.subheader("أرخص مورد لكل صنف (بين العروض المرفوعة)")
            st.caption(_TBL_HINT)
            st.dataframe(_cc2, use_container_width=True, hide_index=True)
            st.caption("«الفرق %» بين أرخص وأغلى عرض لنفس الصنف — الفروق الكبيرة ممكن تكون اختلاف عبوة مش سعر، راجعها.")
        st.subheader("كل العروض"); st.dataframe(allo_ar, use_container_width=True)
        st.subheader("فرص الأسبوع (العرض أحسن من أساسيك المسجل)")
        _opp = weekly_opportunities(allo, st.session_state.get("mydata_item_disc"), st.session_state.get("pub_index"))
        if len(_opp):
            st.success(f"{len(_opp)} فرصة: العرض بيدي أساسي أعلى من المسجل عندك للصنف نفسه.")
            st.caption(_TBL_HINT)
            st.dataframe(_opp, use_container_width=True)
            st.caption("فرصة = أساسي العرض المحسوب من سعر الجمهور أعلى من أساسيك المسجل للصنف بنقطة أو أكتر. حساب لكل صنف لوحده من ملفاتك. الجدول بيسحب يمين وشمال.")
        else:
            st.caption("مفيش صنف في العروض دي أعلى من أساسيك المسجل (أو الأصناف لسه متعلمتش أساسيها).")
        with st.expander("⚖️ قارن عرض بعرض"):
            _sups = sorted({str(s).strip() for s in allo["supplier"] if str(s).strip()})
            if len(_sups) < 2:
                st.caption("ارفع عروض موردين اتنين على الأقل عشان تقدر تقارن عرض بعرض.")
            else:
                _c1, _c2 = st.columns(2)
                _sa = _c1.selectbox("العرض الأول", _sups, key="ovo_a")
                _sb = _c2.selectbox("العرض التاني", [s for s in _sups if s != _sa] or _sups, key="ovo_b")
                if _sa != _sb:
                    _ra = [o for o in offers if str(o.get("supplier", "")).strip() == _sa]
                    _rb = [o for o in offers if str(o.get("supplier", "")).strip() == _sb]
                    _vr = offer_vs_offer(_ra, _rb, _sa, _sb)
                    if _vr["أصناف مشتركة"]:
                        _m1, _m2, _m3, _m4 = st.columns(4)
                        _m1.metric("أصناف مشتركة", _vr["أصناف مشتركة"])
                        _m2.metric(f"أرخص في {_sa}", _vr["أرخص_الأول"])
                        _m3.metric(f"أرخص في {_sb}", _vr["أرخص_التاني"])
                        _m4.metric("نفس السعر", _vr["متساوي"])
                        if _vr["متوسط_فرق_%"] is not None:
                            st.caption(f"متوسط فرق السعر في الأصناف المختلفة: {_vr['متوسط_فرق_%']}٪")
                        st.caption(_TBL_HINT)
                        st.dataframe(_vr["جدول"], use_container_width=True)
                        st.caption("الصافي = سعر الوحدة بعد الخصم والبونص (لو مكتوب). المقارنة بسعر الوحدة من غير كميات. الجدول بيسحب يمين وشمال.")
                    else:
                        st.info("مفيش أصناف مشتركة بين العرضين دول بالمطابقة التلقائية.")
                    if _vr["بس_في_الأول"] or _vr["بس_في_التاني"]:
                        st.markdown(f"**بس في {_sa} ({len(_vr['بس_في_الأول'])}):** " + ("، ".join(_vr["بس_في_الأول"][:10]) + ("…" if len(_vr["بس_في_الأول"]) > 10 else "") if _vr["بس_في_الأول"] else "—"))
                        st.markdown(f"**بس في {_sb} ({len(_vr['بس_في_التاني'])}):** " + ("، ".join(_vr["بس_في_التاني"][:10]) + ("…" if len(_vr["بس_في_التاني"]) > 10 else "") if _vr["بس_في_التاني"] else "—"))
                    st.caption("وصف لأرقام العرضين زي ما هما، مش توصية شراء — القرار ليك.")
        with st.expander("مسودة واتساب لكل مورد (طلبك + فرصه - راجعها وابعتها بنفسك)"):
            _so_df = st.session_state.get("suggested_order_df")
            def _sup_key(s):
                return " ".join(t for t in norm(str(s or "")).split() if t not in ("عرض", "عروض", "ملف"))
            def _sup_match(a, b):
                a, b = _sup_key(a), _sup_key(b)
                return bool(a and b) and (a in b or b in a)
            for _sup in sorted({str(s).strip() for s in allo["supplier"] if str(s).strip()}):
                _oi = None
                if _so_df is not None and len(_so_df) and "الشركة" in _so_df.columns:
                    _oi = _so_df[_so_df["الشركة"].map(lambda x: _sup_match(x, _sup))]
                    if not len(_oi): _oi = None
                _pi = _opp[_opp["المورد"] == _sup] if len(_opp) else None
                if _oi is None and (_pi is None or not len(_pi)):
                    continue
                _msg = supplier_weekly_draft(_sup, _oi, _pi)
                st.markdown(f"**{_sup}**")
                st.text_area("انسخها", _msg, height=180, key=f"supdraft_{_sup}")
                import urllib.parse as _up2
                st.link_button(f"افتح واتساب بمسودة {_sup}", "https://wa.me/?text=" + _up2.quote(_msg), key=f"supwa_{_sup}")
            if _so_df is None and not len(_opp):
                st.caption("ارفع عروض الأسبوع وحسب الطلب المقترح من الخطوة اللي فوق علشان تظهر المسودات هنا.")
        b = io.BytesIO()
        with pd.ExcelWriter(b, engine="openpyxl") as w:
            cmp_.to_excel(w, sheet_name="comparison", index=False)
            allo_ar.to_excel(w, sheet_name="offers", index=False)
        st.download_button("حمّل النتيجة إكسيل", b.getvalue(), "comparison.xlsx", help="يحمّل نتيجة المقارنة كملف إكسيل")
        mm = st.session_state.get("manual_map") or {}
        if mm:
            lb = io.BytesIO()
            with pd.ExcelWriter(lb, engine="openpyxl") as w:
                links_to_df(mm).to_excel(w, sheet_name="links", index=False)
            st.download_button(f"حمّل ملف الربط ({len(mm)} صنف) وارفعه المرة الجاية", lb.getvalue(), "روابط.xlsx", help="يحمّل ملف ربط الأصناف — ارفعه المرة الجاية يوفر عليك إعادة الربط")
        if st.button("ضيف عروض النهارده لسجل الأسعار", key="btn_offers_to_hist", help="يسجّل أسعار عروض النهارده في سجل الأسعار للمتابعة"):
            try:
                import datetime as _dt
                _rows = [dict(r, date=_dt.date.today()) for r in offers]
                _hist = _md_lazy("history")
                _before = len(_hist) if _hist is not None else 0
                _merged = update_price_history(_hist, _rows)
                st.session_state["mydata_history"] = _merged
                st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                _added = len(_merged) - _before
                st.success(f"سجل الأسعار فيه دلوقتي {len(_merged)} عرض" + (f" (اتضاف {_added} جديد)." if _added else " (كلها موجودة قبل كده).") + " هيتخزن في بياناتي.xlsx لما تحمّله من تحت.")
            except Exception as e:
                _friendly_err(e)
        orders = build_order_messages(cmp_)
        if orders:
            with st.expander("رسائل الطلب النهائية لكل مورد (مسودة، راجعها وابعتها بنفسك)", expanded=True):
                obuyer = st.text_input("اسمك / اسم الصيدلية (بيظهر في التوقيع، اختياري)", key="obuyer_in")
                _sup_leads = {}
                _sdf2 = st.session_state.get("mydata_suppliers")
                if _sdf2 is not None and not _sdf2.empty:
                    for _, _r in _sdf2.iterrows():
                        if pd.notna(_r[SUPPLIER_COLS[0]]):
                            _sup_leads[str(_r[SUPPLIER_COLS[0]]).strip()] = _r[SUPPLIER_COLS[1]]
                for od in build_order_messages(cmp_, obuyer.strip()):
                    if od["supplier"] in _sup_leads:
                        st.caption(f"مدة التوريد المسجلة لـ {od['supplier']}: {_sup_leads[od['supplier']]} يوم")
                    st.markdown(f"**طلب لـ {od['supplier']}** — {od['items']} صنف، إجمالي {od['total']:,.2f} جنيه")
                    st.text_area("المسودة", od["message"], height=200, key=f"ord_{od['supplier']}")
                    import urllib.parse
                    st.link_button(f"افتح واتساب بطلب {od['supplier']}", "https://wa.me/?text=" + urllib.parse.quote(od["message"]))
        with st.expander("🔌 توزيع الطلبية على الموردين (مسودة، مفيش إرسال)"):
            st.caption("اكتب الحد الأدنى للطلبية وأيام الآجل لكل مورد (لو معروفين). التوزيع بيبدأ من أرخص مورد لكل صنف، ومورد تحت حده الأدنى بيتنقل لأرخص بديل لو كل أصنافه ليها بديل.")
            _sp_sups = sorted({str(o["supplier"]) for o in offers})
            _sp_min, _sp_days = {}, {}
            for _sp in _sp_sups:
                _spa, _spb = st.columns(2)
                _sp_min[_sp] = _spa.number_input(f"الحد الأدنى لـ {_sp} (جنيه)", min_value=0.0, value=0.0, step=100.0, key=f"spmin_{_sp}")
                _sp_days[_sp] = _spb.number_input(f"أيام الآجل عند {_sp}", min_value=0, value=0, step=1, key=f"spday_{_sp}")
            _sp_rate = st.number_input("نسبة تمويل شهرية % (اختياري، لو صفر الآجل بيتعرض بس ومش بيدخل في السعر)", min_value=0.0, value=0.0, step=0.5, key="sp_rate")
            _sl, _ss, _sn = split_order(allo, cmp_, _sp_min, _sp_days, _sp_rate)
            if len(_sl):
                st.caption(_TBL_HINT)
                st.dataframe(_ss, use_container_width=True, hide_index=True)
                st.caption(_TBL_HINT)
                st.dataframe(_sl, use_container_width=True, hide_index=True)
                for _n in _sn:
                    st.caption("• " + _n)
                _sbuyer = st.text_input("اسمك / اسم الصيدلية (اختياري)", key="split_buyer")
                for _od in split_order_messages(_sl, _sbuyer.strip()):
                    st.markdown(f"**مسودة طلب لـ {_od['supplier']}** — {_od['items']} صنف، إجمالي {_od['total']:,.2f} جنيه")
                    st.text_area("المسودة", _od["message"], height=180, key=f"splitmsg_{_od['supplier']}")
                st.caption("مسودة بس: راجعها وابعتها بنفسك. الأداة ما بتبعتش ولا بتكلم أي مورد.")
            else:
                for _n in _sn:
                    st.caption(_n)
        _sup_opts = sorted(cmp_["أرخص مورد"].unique())
        with st.expander("اعتمد العروض المتفق عليها (لمطابقة الفاتورة تلقائي)"):
            st.caption("بعد ما تتفق مع المورد: اختاره هنا ودوس «اعتمد». مطابقة الفاتورة تحت هتستخدم الأسعار المتفق عليها دي على طول، من غير ما ترفع ملف العرض تاني.")
            _picked = st.multiselect("الموردون المتفق معاهم", _sup_opts, key="agreed_picked")
            if st.button("اعتمد الاختيار", key="btn_agree", help="يعتمد الاختيار الحالي ويكمل عليه"):
                if not _picked:
                    st.error("اختار مورد واحد على الأقل الأول.")
                else:
                    _ag = build_agreed_offers(allo, cmp_, _picked)
                    st.session_state["agreed_offers"] = _ag
                    st.session_state["agreed_suppliers"] = list(_picked)
                    st.success(f"اتعتمد {len(_ag)} صنف من {len(_picked)} مورد. انزل لمطابقة الفاتورة تحت — هتلاقيها جاهزة.")
        _picked2 = st.session_state.get("agreed_suppliers") or []
        if _picked2:
            _skip_rows = cmp_[~cmp_["أرخص مورد"].isin(_picked2)] if "أرخص مورد" in cmp_.columns else cmp_[0:0]
            if len(_skip_rows):
                with st.expander("💡 ليه خطّيت أرخص عرض؟ (ذاكرة أسبابك)", expanded=True):
                    st.caption("اخترت مورد مش الأرخص في الأصناف دي — سجّل السبب بضغطة واحدة. المقارنة الجاية هتفكّرك بملاحظاتك عن كل مورد: قراراتك بتتعلم، مش بس الأسعار.")
                    _REASONS = ["👥 تعامل سابق", "📦 موقف ونواقص متكررة", "↩️ مرتجعات", "📄 ذمة وتحصيل", "🐢 توريد بطيء", "💰 فرق السعر تافه", "✏️ سبب تاني"]
                    _logged = st.session_state.setdefault("_reason_logged", set())
                    _new = []
                    for _, _sr in _skip_rows.iterrows():
                        _it, _ch = _sr["الصنف"], _sr["أرخص مورد"]
                        _sel = st.pills(f"«{_it}» — الأرخص {_ch} بصافي {_sr['السعر بعد الخصم']:,.2f} — ليه خطّيته؟", _REASONS, key=f"rsn_{_it}_{_ch}")
                        if _sel and (_it, _ch, _sel) not in _logged:
                            _logged.add((_it, _ch, _sel))
                            _new.append({"التاريخ": dt.date.today().isoformat(), "الصنف": _it, "المورد المتخطى": _ch,
                                         "صافي الأرخص": float(_sr["السعر بعد الخصم"]), "المختار": "، ".join(_picked2), "السبب": _sel})
                    if _new:
                        _old_rz = st.session_state.get("mydata_reasons")
                        st.session_state["mydata_reasons"] = pd.concat([_old_rz, pd.DataFrame(_new)], ignore_index=True) if _old_rz is not None and len(_old_rz) else pd.DataFrame(_new)
                        st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                        st.success(f"اتسجّل {len(_new)} سبب في ذاكرة أسبابك — هيفكّروك في المقارنات الجاية. بيتحفظوا في بياناتي.xlsx لما تحمّله.")
        _ag = st.session_state.get("agreed_offers") or []
        if _ag:
            st.caption(f"المعتمد دلوقتي للجلسة: {len(_ag)} صنف من {', '.join(st.session_state.get('agreed_suppliers', []))}.")


if _page == "invoice":
    page_chip("📄", "مطابقة الفاتورة", "طابق الفاتورة بعرض السعر", "#86198f", "#e879f9")
    think_ahead(page="invoice")
    st.subheader("٤) مطابقة الفاتورة بعرض السعر")
    st.caption("ارفع عرض السعر المتفق عليه والفاتورة، والتطبيق يطلّع أي سطر اتسعّر أعلى من المتفق عليه أو مش في العرض أصلًا. بيتحقق كمان من التركيز وحجم العبوة: أي اختلاف بيتحط في «محتاج مراجعة» بدل ما يتحاسب غلط.")
    _ag0 = st.session_state.get("agreed_offers") or []
    if _ag0:
        st.info(f"فيه عروض معتمدة من المقارنة فوق ({len(_ag0)} صنف من {', '.join(st.session_state.get('agreed_suppliers', []))}). لو ما رفعتش عرض يدوي، هستخدمها على طول. ولو رفعت ملف عرض، هو اللي هيتستخدم.")
    ioff = st.file_uploader("عرض السعر المتفق عليه (إكسيل، اختياري لو معتمد من فوق)", accept_multiple_files=True, type=["xlsx","xls"], key=f"up_inv_off_{st.session_state.get('up_n',0)}")
    invf = st.file_uploader("الفاتورة (صورة من الموبايل، أو إكسيل: صنف وسعر، والكمية اختياري)", type=["xlsx", "xls", "png", "jpg", "jpeg"], key=f"up_inv_f_{st.session_state.get('up_n',0)}")
    cv1, cv2 = st.columns(2)
    offer_vat = cv1.checkbox("أسعار العرض شاملة ض.ق.م 14% (هتتفك قبل المقارنة)", key="offer_vat")
    inv_vat = cv2.checkbox("أسعار الفاتورة شاملة ض.ق.م 14% (هتتفك قبل المقارنة)", key="inv_vat")
    if not offer_vat and not inv_vat:
        st.caption("من غير تحديد، المقارنة بتفترض إن العرض والفاتورة على نفس الأساس الضريبي.")
    if (ioff or _ag0) and invf:
        try:
            ioffers = []
            if ioff:
                for f in ioff:
                    ioffers += parse_excel(f, f.name.rsplit(".", 1)[0])
            else:
                ioffers = [dict(x) for x in _ag0]
                st.caption(f"بيقارن بالعروض المعتمدة في الجلسة ({len(ioffers)} صنف).")
            if invf.name.lower().endswith((".png", ".jpg", ".jpeg")):
                _okey = (invf.name, invf.size)
                if st.session_state.get("_ocr_key") != _okey:
                    with st.spinner("بقرا صورة الفاتورة..."):
                        st.session_state["_ocr_res"] = ocr_invoice_image(invf.getvalue())
                        st.session_state["_ocr_key"] = _okey
                inv, _ocr_raw = st.session_state["_ocr_res"]
                with st.expander("النص اللي اتقرا من الصورة"):
                    st.text(_ocr_raw.strip() or "(مفيش نص اتقرا)")
                if inv:
                    st.caption("راجع السطور المقروءة وعدّل أي غلطة قبل المقارنة - قراءة الصور ممكن تغلط، ومفيش حاجة بتتحاسب غلط من غير ما تشوفها.")
                    _invdf = st.data_editor(pd.DataFrame(inv), num_rows="dynamic", key="inv_img_edit",
                        column_config={"item": st.column_config.TextColumn("الصنف"),
                                       "price": st.column_config.NumberColumn("السعر"),
                                       "qty": st.column_config.NumberColumn("الكمية")})
                    inv = [dict(item=str(r["item"]), price=num(r["price"]), qty=num(r.get("qty")))
                           for _, r in _invdf.iterrows() if str(r.get("item", "")).strip() and num(r.get("price"))]
            else:
                inv = parse_invoice(invf)
            if not inv:
                st.error("ما قدرتش أقرا الفاتورة. لازم أعمدة صنف وسعر (أو صورة أوضح).")
            else:
                chk = check_invoice(ioffers, inv, invoice_vat=inv_vat, offer_vat=offer_vat)
                if st.session_state.get("mydata_public") is not None and st.session_state.get("pub_index"):
                    _vd = 1.14 if inv_vat else 1
                    _ilines = [{"item": l["item"], "price": l["price"] / _vd} for l in inv if l.get("price")]
                    _ismp = implied_base_samples(_ilines, st.session_state["pub_index"])
                    if _ismp:
                        st.session_state["mydata_item_disc"] = merge_item_bases(st.session_state.get("mydata_item_disc"), _ismp)
                        st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                        st.success(f"اتعلّم أساسي تقديري لـ {len(_ismp)} صنف من سطور الفاتورة (لكل صنف لوحده، تقديري، بيتحفظ في بياناتي.xlsx).")
                over = chk[chk["الحالة"].str.startswith("أعلى")]
                miss = chk[chk["الحالة"] == "صنف مش في العرض"]
                rev = chk[chk["الحالة"].str.startswith(("تحقق", "غامض"))]
                # v190 (بند 53): خمسة مؤشرات + قرار لكل سطر + تصدير الفرق
                _stt = chk["الحالة"].astype(str)
                _eqr = chk[_stt.str.startswith("مطابق")]
                # v190.1: السطر اللي في الفاتورة ومش في العرض بقت له قيمة صريحة (سعر × كمية) وقرار
                _miss_v = miss.copy()
                if len(_miss_v):
                    _mv = []
                    for _, _r in _miss_v.iterrows():
                        _p = float(_r.get("سعر الفاتورة") or 0)
                        _q = _r.get("الكمية")
                        _q = float(_q) if pd.notna(_q) and float(_q or 0) > 0 else 1.0
                        _mv.append(round(_p * _q, 2))
                    _miss_v["قيمة الفرق"] = _mv
                _extra_over = float(over["قيمة الفرق"].sum()) if len(over) else 0.0
                _extra_miss = float(_miss_v["قيمة الفرق"].sum()) if len(_miss_v) else 0.0
                extra = _extra_over + _extra_miss
                _sups = [str(x) for x in chk["المورد"].dropna().unique().tolist() if str(x).strip() and str(x).strip().lower() != "nan"]
                _head = []
                if _sups: _head.append("المورد: " + "، ".join(_sups))
                _head.append(f"سطور الفاتورة: {len(chk)}")
                st.caption(" • ".join(_head))
                k1, k2, k3, k4, k5 = st.columns(5)
                k1.metric("أصناف الفاتورة", len(chk), help="عدد السطور اللي اتقرت من الفاتورة، بعد أي تعديل عملته على قراءة الصورة.")
                k2.metric("مطابق تمامًا", len(_eqr), help="سطور سعرها زي العرض بالظبط (فرق أقل من 0.5%).")
                k3.metric("فرق سعر", len(over), help="سطور الفاتورة فيها أغلى من العرض. الفرق محسوب بالكمية، يعني السعر × عدد العلب.")
                k4.metric("مش في العرض", len(miss), help="أصناف في الفاتورة مالهاش سطر في عرض السعر. ليها قرار برضه، وقيمتها داخلة في الإجمالي.")
                k5.metric("فرق الفاتورة (جنيه)", f"{extra:,.2f}", help=f"مجموع فروق السطور اللي فوق العرض ({_extra_over:,.2f}) زائد قيمة السطور اللي مش في العرض ({_extra_miss:,.2f}). مش مجموع الفاتورة، ومش بيشمل السطور اللي محتاجة مراجعة.")
                if len(over): st.error(f"{len(over)} سطر اتسعّر أعلى من المتفق عليه.")
                if len(rev): st.warning(f"{len(rev)} سطر محتاج مراجعة يدوية (تحقق/غامض): مش محسوب في فرق التسعير ولا في المسودة.")
                if not len(over) and not len(rev):
                    if len(miss): st.warning("في أصناف في الفاتورة مش موجودة في العرض.")
                    else: st.success("كل الفاتورة مطابقة للعرض (أو أقل).")
                st.caption(_TBL_HINT)
                _disp = chk.copy()
                for _col in ("سعر العرض بعد الخصم", "صافي الفاتورة قبل الضريبة", "الفرق %", "قيمة الفرق", "الكمية"):
                    if _col in _disp.columns:
                        _disp[_col] = _disp[_col].apply(lambda v: "—" if pd.isna(v) else v)
                _disp["الفرق %"] = _disp.apply(lambda r: "مش في العرض" if str(r["الحالة"]).strip() == "صنف مش في العرض" else r["الفرق %"], axis=1)
                st.dataframe(_disp, use_container_width=True)
                st.session_state["_last_invoice_chk"] = chk
                if len(over) or len(_miss_v):
                    st.markdown("**قرارك في كل سطر محتاج قرار**")
                    st.caption("«اعتمد سعر الفاتورة» معناها إنك قبلت السعر ده وسجّلته. «رجّع للمورد» بتدخله في مسودة الرسالة تحت. «سيبها» مش بتعمل حاجة. السطر اللي مش في العرض سعره كامل داخل في الإجمالي لحد ما تقرر. مفيش سعر بيتغيّر من غير قرار مكتوب، والقرار بيتكتب في سجل التدقيق باسمك.")
                    _dsrc = pd.concat([
                        over[["الصنف في الفاتورة", "الكمية", "سعر الفاتورة", "سعر العرض بعد الخصم", "قيمة الفرق"]],
                        _miss_v[["الصنف في الفاتورة", "الكمية", "سعر الفاتورة", "سعر العرض بعد الخصم", "قيمة الفرق"]],
                    ], ignore_index=True)
                    _dsrc["سعر العرض بعد الخصم"] = _dsrc["سعر العرض بعد الخصم"].apply(lambda v: "—" if pd.isna(v) else v)
                    _dsrc.insert(0, "القرار", "سيبها زي ما هي")
                    _dshow = st.data_editor(_dsrc, hide_index=True, use_container_width=True, key="inv_decide",
                        column_config={"القرار": st.column_config.SelectboxColumn("القرار", options=["سيبها زي ما هي", "اعتمد سعر الفاتورة", "رجّع للمورد"], required=True, help="اختار لكل سطر: تقبل الفرق، ترجّعه للمورد، أو تسيبه من غير قرار."),
                                       "قيمة الفرق": st.column_config.NumberColumn("قيمة الفرق", format="%.2f", help="الفرق × الكمية لهذا السطر.")})
                    if st.button("سجّل القرارات", key="inv_decide_apply", use_container_width=True, help="بيكتب قراراتك في سجل التدقيق. مش بيغيّر أسعار ولا كميات."):
                        _acc = int((_dshow["القرار"] == "اعتمد سعر الفاتورة").sum())
                        _ret = int((_dshow["القرار"] == "رجّع للمورد").sum())
                        _accv = float(_dshow.loc[_dshow["القرار"] == "اعتمد سعر الفاتورة", "قيمة الفرق"].fillna(0).sum())
                        _ismiss = _dshow["سعر العرض بعد الخصم"].isna()
                        _accm = int(((_dshow["القرار"] == "اعتمد سعر الفاتورة") & _ismiss).sum())
                        _retm = int(((_dshow["القرار"] == "رجّع للمورد") & _ismiss).sum())
                        st.session_state["inv_decisions"] = _dshow.to_dict("records")
                        st.session_state["mydata_audit"] = audit_add(st.session_state.get("mydata_audit"), "قرار مطابقة فاتورة", f"اعتمد {_acc} سطر بفرق {_accv:,.2f} جنيه (منها {_accm} سطر مش في العرض)، ورجّع {_ret} سطر (منها {_retm} مش في العرض)")
                        st.success(f"اتسجل في سجل التدقيق: اعتمدت {_acc} سطر بقيمة فرق {_accv:,.2f} جنيه، منها {_accm} سطر مش في العرض. ورجّعت {_ret} سطر، منها {_retm} مش في العرض.")
                _xb = __import__("io").BytesIO()
                with pd.ExcelWriter(_xb, engine="openpyxl") as _xw3:
                    chk.to_excel(_xw3, index=False, sheet_name="مطابقة الفاتورة")
                st.download_button("نزّل جدول المطابقة (إكسيل)", _xb.getvalue(), "مطابقة-الفاتورة.xlsx", key="inv_xlsx",
                    help="كل سطور الفاتورة مع سعر العرض والفرق والحالة، تبعتها للمورد أو تحتفظ بها.")
                st.caption("بعد ما تقرر: صفحة «استلام سريع» هي اللي بتسجّل الكمية والتشغيلة والصلاحية على المخزون، والحركة بتتكتب في سجل التدقيق باسمك ووقتها.")
                sup_mode = over["المورد"].mode().iloc[0] if len(over) and over["المورد"].ne("").any() else ""
                d = draft_invoice_dispute(chk, supplier=sup_mode)
                if d:
                    with st.expander("مسودة رسالة للمورد بالفروق (راجعها وابعتها بنفسك)", expanded=True):
                        st.text_area("المسودة", d, height=220, key="inv_draft")
                        import urllib.parse
                        st.link_button("افتح واتساب بالمسودة", "https://wa.me/?text=" + urllib.parse.quote(d))
        except Exception as e:
            _friendly_err(e)
    with st.expander("🇪🇬 جاهزية الفاتورة الإلكترونية وتتبع الدواء (تجهيز محلي بس - مفيش إرسال لأي جهة)"):
        st.caption("دي خطوة تجهيز على جهازك بس، مش بنبعت حاجة لمصلحة الضرائب ولا هيئة الدواء. الفاتورة الإلكترونية (ETA) محتاجة تسجيلك الرسمي والرقم الضريبي للمورد، وتتبع الدواء (EPTTS) محتاج باركود GS1 ورقم التشغيلة لكل صنف. الجدول تحت بيجهز بيانات آخر فاتورة اتفحصت، والخانات الناقصة بتفضل فاضية تكملها لما تسجّل رسميًا بنفسك.")
        _chk0 = st.session_state.get("_last_invoice_chk")
        if _chk0 is None or not len(_chk0):
            st.info("افحص فاتورة من فوق الأول، وبعدين صدّر جدول الجاهزية من هنا.")
        else:
            import io as _io2
            _exp = pd.DataFrame({
                "الصنف في الفاتورة": _chk0["الصنف في الفاتورة"],
                "الكمية": _chk0["الكمية"],
                "سعر الفاتورة": _chk0["سعر الفاتورة"],
                "المورد": _chk0["المورد"],
                "باركود GS1 (مطلوب للتتبع)": "",
                "رقم التشغيلة (مطلوب للتتبع)": "",
                "الرقم الضريبي للمورد (مطلوب للفاتورة الإلكترونية)": "",
            })
            _b2 = _io2.BytesIO()
            with pd.ExcelWriter(_b2, engine="openpyxl") as _xw2:
                _exp.to_excel(_xw2, index=False, sheet_name="جاهزية")
            st.download_button("⬇️ صدّر جدول الجاهزية (Excel)", _b2.getvalue(),
                               file_name="جاهزية-فاتورة-الكترونية-وتتبع.xlsx",
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               key="eta_export", use_container_width=True, help="يحمّل جدول جاهزية الأصناف كملف إكسيل")
            st.caption("التصدير مسودة تجهيز محلية فقط. التسجيل الرسمي والإرسال قرارك أنت وبأرقام تسجيلك، ومش بيتم من التطبيق.")



def parse_order_items(text):
    """'صنف × 5، صنف تاني × 3' -> [(item, qty)]. Fail-closed: a piece without a clear positive number is skipped."""
    out = []
    for part in str(text or "").split("، "):
        if " × " not in part:
            continue
        nm, q = part.rsplit(" × ", 1)
        try:
            qf = float(q.strip().replace(",", ""))
        except Exception:
            continue
        if nm.strip() and qf > 0:
            out.append((nm.strip(), qf))
    return out


if _page == "receive":
    page_chip("📥", "استلام سريع", "سجّل اللي وصل وحدّث المخزون في ثواني", "#0e7490", "#22d3ee")
    think_ahead(page="receive")
    st.subheader("📥 استلام سريع")
    st.caption("سجّل الكميات اللي وصلت فعلًا: التطبيق يضيفها لرصيد المخزون، يحفظها في «سجل الاستلام» في بياناتك، ويدّي باركود داخلي (PH-000001…) لأي صنف مالوش باركود. لو المستلم مختلف عن المتفق عليه هتلاقي تنبيه فرق كمية فورًا.")
    _ag_r = st.session_state.get("agreed_offers") or []
    if _ag_r:
        st.info(f"فيه طلبية معتمدة من المقارنة ({len(_ag_r)} صنف من {', '.join(st.session_state.get('agreed_suppliers', []))}) — اتعبّت في الجدول. اكتب اللي استلمته فعلًا ودوس «سجّل الاستلام».")
    else:
        st.info("مفيش طلبية معتمدة في الجلسة. اختار خطوتك: افتح طلباتك الأول، أو اعتمد طلبية من المقارنة، أو اكتب اللي وصل بإيدك في الجدول تحت (علامة + بتضيف سطر).")
        _rc1, _rc2 = st.columns(2)
        def _go_orders():
            st.session_state["stock_sub"] = "📋 طلباتي"
            _go("stock")
        _rc1.button("📋 لاقي طلبي / افتح مسودة", key="recv_open_orders", use_container_width=True, on_click=_go_orders)
        _rc2.button("💰 قارن واعتمد طلبية", key="recv_open_offers", use_container_width=True, on_click=_go, args=("offers",))
        st.caption("المسار: العروض والمقارنة ← طلباتي ← استلام سريع ← مطابقة الفاتورة. لو الاستلام مختلف عن الطلب هيظهر تنبيه فرق كمية، وبعده تطابق الفاتورة.")
    if st.session_state.get("_recv_seed_ag") != len(_ag_r):
        _seed = [{"الصنف": x["item"], "المورد": x.get("supplier", ""), "كمية الطلب": float(x.get("min_qty") or 0),
                  "الكمية المستلمة": 0.0, "البونص المستلم": 0.0} for x in _ag_r]
        st.session_state["recv_seed"] = pd.DataFrame(_seed, columns=["الصنف", "المورد", "كمية الطلب", "الكمية المستلمة", "البونص المستلم"])
        st.session_state["_recv_seed_ag"] = len(_ag_r)
    _od_r = fix_orders(st.session_state.get("mydata_orders"))
    _od_open = _od_r[_od_r["الحالة"].isin(["قيد الانتظار", "اتبعت"])] if not _od_r.empty else _od_r
    if not _od_open.empty:
        with st.container(border=True):
            st.markdown("**🔗 استلم من طلب مسجل**")
            _od_pick = st.selectbox("اختار الطلب", ["—"] + list(_od_open["رقم الطلب"]), key="recv_order_pick",
                format_func=lambda x: x if x == "—" else f"{x} — {_od_open[_od_open['رقم الطلب'] == x].iloc[0]['التاريخ']} — {int(_od_open[_od_open['رقم الطلب'] == x].iloc[0]['عدد الأصناف'] or 0)} صنف")
            _od_sup = st.text_input("المورد (اختياري — الطلب المقترح مبيحفظش مورد، اكتبه مرة وهيتعبّى لكل الأصناف)", key="recv_order_sup").strip() if _od_pick != "—" else ""
            if _od_pick != "—" and st.button("📋 حمّل أصناف الطلب في الجدول", key="recv_order_load", use_container_width=True, help="يحط أصناف الطلب في الجدول للمراجعة"):
                _its = parse_order_items(_od_open[_od_open["رقم الطلب"] == _od_pick].iloc[0]["الأصناف"])
                if not _its:
                    st.warning("مقدرتش أقرا الأصناف والكميات من الطلب ده. اكتبهم في الجدول بإيدك.")
                else:
                    st.session_state["recv_seed"] = pd.DataFrame([{"الصنف": a, "المورد": _od_sup, "كمية الطلب": q, "الكمية المستلمة": 0.0, "البونص المستلم": 0.0} for a, q in _its],
                                                                columns=["الصنف", "المورد", "كمية الطلب", "الكمية المستلمة", "البونص المستلم"])
                    st.session_state["_recv_seed_ag"] = len(_ag_r)
                    st.session_state["_recv_order"] = _od_pick
                    st.session_state["_recv_n"] = st.session_state.get("_recv_n", 0) + 1
                    st.rerun()
            if st.session_state.get("_recv_order"):
                st.caption(f"الجدول متعبّي من «{st.session_state['_recv_order']}». اكتب الكمية المستلمة فعلًا وبعدين سجّل. الطلب بيتعلّم «استلمت» لما كل صنف فيه يتسجل له استلام.")
    with st.expander("➕ ضيف صنف مستلم بحقول عادية (أسهل على الموبايل)", expanded=False):
        with st.form("recv_add_form", clear_on_submit=True):
            _qa_it = st.text_input("اسم الصنف", key="recv_add_item")
            _qa_sp = st.text_input("المورد (اختياري)", key="recv_add_sup")
            _qa_q = st.number_input("الكمية المستلمة", min_value=0.0, value=0.0, step=1.0, key="recv_add_qty")
            _qa_b = st.number_input("البونص المستلم", min_value=0.0, value=0.0, step=1.0, key="recv_add_bonus")
            _qa_go = st.form_submit_button("ضيف للجدول")
        if _qa_go:
            if not (_qa_it or "").strip():
                st.error("اكتب اسم الصنف.")
            else:
                _cur_seed = st.session_state["recv_seed"]
                _row_new = pd.DataFrame([{"الصنف": _qa_it.strip(), "المورد": (_qa_sp or "").strip(), "كمية الطلب": 0.0,
                                          "الكمية المستلمة": float(_qa_q), "البونص المستلم": float(_qa_b)}])
                st.session_state["recv_seed"] = pd.concat([_cur_seed, _row_new], ignore_index=True) if len(_cur_seed) else _row_new
                st.session_state["_recv_n"] = st.session_state.get("_recv_n", 0) + 1
                st.rerun()
    _ed_r = st.data_editor(st.session_state["recv_seed"], num_rows="dynamic", use_container_width=True,
        key=f"recv_editor_{st.session_state.get('_recv_n', 0)}",
        column_config={"الصنف": st.column_config.TextColumn("الصنف", required=True, default=""),
                       "المورد": st.column_config.TextColumn("المورد", default=""),
                       "كمية الطلب": st.column_config.NumberColumn("كمية الطلب", min_value=0, default=0),
                       "الكمية المستلمة": st.column_config.NumberColumn("الكمية المستلمة", min_value=0, default=0),
                       "البونص المستلم": st.column_config.NumberColumn("البونص المستلم", min_value=0, default=0)})
    if st.button("📥 سجّل الاستلام", type="primary", use_container_width=True, key="recv_go", help="يسجّل استلام البضاعة ويضيفها للمخزون"):
        _rows_in = []
        for _, _rr in _ed_r.iterrows():
            _it = str(_rr.get("الصنف") or "").strip()
            if not _it: continue
            _rq = float(_pn(_rr.get("الكمية المستلمة"), errors="coerce") or 0)
            _bq = float(_pn(_rr.get("البونص المستلم"), errors="coerce") or 0)
            if _rq <= 0 and _bq <= 0: continue
            _oq = float(_pn(_rr.get("كمية الطلب"), errors="coerce") or 0)
            _rows_in.append({"الصنف": _it, "المورد": str(_rr.get("المورد") or "").strip(),
                             "كمية الطلب": _oq, "الكمية المستلمة": _rq, "البونص المستلم": _bq})
        if not _rows_in:
            st.warning("اكتب الكمية المستلمة لصنف واحد على الأقل الأول.")
        else:
            _today = dt.date.today().isoformat()
            _ib = st.session_state.get("mydata_ibarc")
            _ib_list = [] if _ib is None else list(_ib["الباركود الداخلي"])
            _ib_items = set() if _ib is None else {norm(x) for x in _ib["الصنف"]}
            _stk = st.session_state.get("mydata_stock")
            _stk_barc = {}
            if _stk is not None and "باركود" in _stk.columns:
                for _, _sr in _stk.iterrows():
                    _bc = str(_sr.get("باركود") or "").strip()
                    if _bc: _stk_barc[norm(_sr["الصنف"])] = _bc
            _new_log, _devs, _new_barc = [], [], []
            for _r in _rows_in:
                _dev = None
                if _r["كمية الطلب"] > 0 and abs(_r["الكمية المستلمة"] - _r["كمية الطلب"]) > 1e-9:
                    _dev = _r["الكمية المستلمة"] - _r["كمية الطلب"]
                    _devs.append((_r["الصنف"], _r["كمية الطلب"], _r["الكمية المستلمة"]))
                _note = ""
                _ni = norm(_r["الصنف"])
                if _ni not in _stk_barc and _ni not in _ib_items:
                    _nb = next_ibarc(_ib_list)
                    _ib_list.append(_nb); _ib_items.add(_ni)
                    _new_barc.append((_r["الصنف"], _nb))
                    _note = f"باركود داخلي جديد: {_nb}"
                _new_log.append({"التاريخ": _today, "الصنف": _r["الصنف"], "المورد": _r["المورد"],
                                 "كمية الطلب": _r["كمية الطلب"], "الكمية المستلمة": _r["الكمية المستلمة"],
                                 "البونص المستلم": _r["البونص المستلم"], "فرق الكمية": _dev, "ملاحظة": _note})
            _old_log = st.session_state.get("mydata_recv")
            st.session_state["mydata_recv"] = pd.concat([_old_log, pd.DataFrame(_new_log)], ignore_index=True) if _old_log is not None and len(_old_log) else pd.DataFrame(_new_log)
            if _new_barc:
                _ib_new = pd.DataFrame([{"الصنف": a, "الباركود الداخلي": b} for a, b in _new_barc])
                st.session_state["mydata_ibarc"] = pd.concat([_ib, _ib_new], ignore_index=True) if _ib is not None and len(_ib) else _ib_new
            _m_cnt, _unm = 0, []
            if _stk is not None:
                _stk2, _m, _unm = apply_receiving_to_stock(_stk, _rows_in)
                st.session_state["mydata_stock"] = _stk2
                st.session_state.pop("_stock_df_cache", None)
                _m_cnt = len(_m)
            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
            st.session_state["_recv_n"] = st.session_state.get("_recv_n", 0) + 1
            st.session_state["_recv_seed_ag"] = -1
            _ordn = st.session_state.get("_recv_order")
            _ord_note = ""
            if _ordn:
                try:
                    _o_rows = fix_orders(st.session_state.get("mydata_orders"))
                    _o_it = parse_order_items(_o_rows[_o_rows["رقم الطلب"] == _ordn].iloc[0]["الأصناف"])
                    _got = {norm(r["الصنف"]) for r in _rows_in if r["الكمية المستلمة"] > 0}
                    if _o_it and all(norm(a) in _got for a, _q in _o_it):
                        st.session_state["mydata_orders"] = set_order_status(st.session_state.get("mydata_orders"), _ordn, "استلمت")
                        _ord_note = f" والطلب {_ordn} اتعلّم «استلمت»"
                        st.session_state.pop("_recv_order", None)
                    else:
                        _ord_note = f" (استلام جزئي من {_ordn}: الطلب لسه مفتوح)"
                except Exception:
                    _ord_note = ""
            _msg = f"اتسجّل استلام {len(_new_log)} صنف"
            if _m_cnt: _msg += f"، و{_m_cnt} صنف اتضافت لرصيد المخزون"
            if _new_barc: _msg += f"، و{len(_new_barc)} باركود داخلي جديد"
            st.success(_msg + _ord_note + ". السجل والباركودات هيتحفظوا في بياناتي.xlsx لما تحمّله.")
            for _it, _oq, _rq in _devs:
                st.warning(f"⚠️ فرق كمية في **{_it}**: المتفق عليه {_oq:g} والمستلم {_rq:g} — راجع المورد أو سجّلها نواقص.")
            for _it in _unm:
                st.info(f"«{_it}» مش موجود في صفحة المخزون — اتسجّل في سجل الاستلام بس من غير تعديل رصيد.")
    _rzs = st.session_state.get("mydata_reasons")
    if _rzs is not None and len(_rzs):
        st.markdown("---")
        st.subheader("💡 ذاكرة أسبابك")
        _stt = supplier_skip_stats(_rzs)
        for _k, _d in sorted(_stt.items(), key=lambda kv: -kv[1]["count"])[:3]:
            st.caption(f"• **{_d['name']}**: خطّيته {_d['count']} مرات" + (f" — أكتر سبب: {_d['top']}" if _d.get("top") else ""))
        _vc = _rzs["السبب"].value_counts()
        st.caption("أكتر أسبابك عمومًا: " + "، ".join(f"{_r} ({_n})" for _r, _n in _vc.head(3).items()))
    _lg0 = fix_recv(st.session_state.get("mydata_recv"))
    st.markdown("---")
    st.subheader("🔍 فحص الاستلام")
    st.caption("افحص اللي وصل قبل ما يتحسب متاح: الصنف المبرد لازم قراءة حرارة (سلسلة التبريد 2-8 درجة حسب إرشادات التخزين الجيد WHO GDP)، وأي تلف ظاهر بيروح حجر. الحجر مش رفض: بيشيل الكمية من الرصيد المتاح لحد ما تقرر، والقبول بيرجعها.")
    _pending = [i for i in range(len(_lg0)) if _lg0.at[i, "حالة الفحص"] not in INSPECTION_STATUSES[1:3]]  # لسه محتاج قرار: لم يُفحص أو حجر أو مرفوض
    if not _pending:
        st.caption("كل الاستلامات المسجلة متفحصة. أي استلام جديد بيظهر هنا حالته «لم يُفحص».")
    else:
        _pending = _pending[::-1]
        _plbl = {i: f"{_lg0.at[i, 'الصنف']} — {_lg0.at[i, 'التاريخ']} — مستلم {_lg0.at[i, 'الكمية المستلمة'] + (_lg0.at[i, 'البونص المستلم'] if _lg0.at[i, 'البونص المستلم'] == _lg0.at[i, 'البونص المستلم'] else 0):g} — {_lg0.at[i, 'حالة الفحص']}" for i in _pending}
        _pi = st.selectbox("اختار سطر الاستلام للفحص", _pending, format_func=lambda i: _plbl[i], key="insp_pick")
        _pitem = _lg0.at[_pi, "الصنف"]
        _cold_guess = cold_chain_required(_pitem)
        if _cold_guess is True:
            st.caption("الصنف ده غالبًا مبرد (تقدير من الاسم) — اختارنا «أيوه مبرد» تحت، عدّلها لو مش صح.")
        _cold_opts = ["مش متأكد", "أيوه مبرد", "مش مبرد"]
        _cold_def = 1 if _cold_guess is True else (2 if _cold_guess is False else 0)
        _cold_pick = st.radio("الصنف مبرد (سلسلة تبريد 2-8)؟", _cold_opts, index=_cold_def, key="insp_cold", horizontal=True)
        _cold_req = {"أيوه مبرد": True, "مش مبرد": False}.get(_cold_pick)
        _temp_on = st.checkbox("سجّلت قراءة حرارة", key="insp_temp_on")
        _temp_c = None
        if _temp_on:
            _temp_c = st.number_input("درجة الحرارة عند الاستلام (°م)", min_value=-30.0, max_value=50.0, value=5.0, step=0.5, key="insp_temp")
        _dmg = st.checkbox("فيه تلف أو كسر ظاهر", key="insp_dmg")
        _inotes = st.text_input("ملاحظات الفحص (اختياري)", key="insp_notes")
        _dec, _why = inspect_decision(temp_c=_temp_c, cold_required=_cold_req, damaged=_dmg, notes=_inotes)
        if _dec == "حجر":
            st.warning(f"قرار الفحص المقترح: حجر — {_why}")
        elif _dec == "مقبول بملاحظات":
            st.info(f"قرار الفحص المقترح: مقبول بملاحظات — {_why}")
        else:
            st.success(f"قرار الفحص المقترح: مقبول — {_why}")
        _rej = st.checkbox("أرفض الاستلام ده نهائيًا (رجعة للمورد)", key="insp_reject")
        _old_pick = str(_lg0.at[_pi, "حالة الفحص"]).strip()
        _final = "مرفوض" if _rej else _dec
        _need_qrel = _old_pick in ("حجر", "مرفوض") and _final in ("مقبول", "مقبول بملاحظات")
        _qrel_by = _qrel_why = ""
        if _need_qrel:
            st.warning("السطر ده محجوز أو مرفوض. رجوعه للمخزون المتاح مش بيحصل بقراءة حرارة جديدة ولا تلقائي — لازم قرار جودة موثّق (WHO TRS 1025 Annex 7): مين قرر وليه، والقرار بينزل في شيت إفراجات الجودة في ملف بياناتي.")
            _qrel_by = st.text_input("اسم المسؤول عن قرار الجودة", key="insp_qrel_by")
            _qrel_why = st.text_input("تعليل القرار (مثلا بيانات الثبات أو نتيجة الفحص)", key="insp_qrel_why")
        if st.button("💾 احفظ نتيجة الفحص", use_container_width=True, key="insp_save", help="يحفظ نتيجة فحص الجودة في السجل"):
            if _need_qrel:
                _new_recv, _new_qrel, _old_st, _qerrs = release_recv_quarantine(
                    st.session_state.get("mydata_recv"), st.session_state.get("mydata_qrel"),
                    _pi, _final, _qrel_by, _qrel_why, temp_c=_temp_c, notes=_inotes)
                if _qerrs:
                    st.warning("، ".join(_qerrs))
                    st.stop()
                st.session_state["mydata_qrel"] = _new_qrel
            else:
                _new_recv, _old_st = set_recv_inspection(st.session_state.get("mydata_recv"), _pi, _final, temp_c=_temp_c, notes=_inotes)
            st.session_state["mydata_recv"] = _new_recv
            _qt = (_lg0.at[_pi, "الكمية المستلمة"] if _lg0.at[_pi, "الكمية المستلمة"] == _lg0.at[_pi, "الكمية المستلمة"] else 0) + \
                  (_lg0.at[_pi, "البونص المستلم"] if _lg0.at[_pi, "البونص المستلم"] == _lg0.at[_pi, "البونص المستلم"] else 0)
            if st.session_state.get("mydata_stock") is not None:
                _stk3, _delta, _tnote = apply_inspection_transition(st.session_state.get("mydata_stock"), _pitem, _qt, _old_st, _final)
                st.session_state["mydata_stock"] = _stk3
                st.session_state.pop("_stock_df_cache", None)
                if _tnote:
                    st.caption(_tnote)
            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
            if _final == "مرفوض":
                st.warning(f"اتسجّل مرفوض: {_pitem}. رتّب رجعة للمورد من ذاكرة المورد.")
            elif _final == "حجر":
                st.warning(f"اتحجر: {_pitem}. الكمية مش متاحة في الرصيد لحد ما تفحصه تاني وتقبله.")
            else:
                st.success(f"اتقبل: {_pitem} ({_final}).")
            st.rerun()
    _lg = st.session_state.get("mydata_recv")
    if _lg is not None and len(_lg):
        st.markdown("---")
        st.subheader("📄 آخر الاستلامات")
        st.caption(_TBL_HINT)
        st.dataframe(_lg[::-1].head(15), use_container_width=True)


def price_moves_data(hist, top_n=5):
    """Top risers/fallers from the user's own offers log. Needs >=2 offers per item; fail-closed."""
    if hist is None or not len(hist):
        return [], []
    ps = price_history_summary(hist)
    ps = ps[(ps["عدد العروض"] > 1) & ps["التغير عن السابق %"].notna() & (ps["التغير عن السابق %"] != 0)]
    rows = []
    for _, r in ps.iterrows():
        try:
            rows.append((str(r["الصنف"]).strip(), float(r["التغير عن السابق %"]), float(r["آخر صافي"]), str(r.get("آخر تاريخ", ""))[:10]))
        except Exception:
            continue
    rows = [x for x in rows if x[0]]
    _best = {}
    for x in rows:
        if x[0] not in _best or abs(x[1]) > abs(_best[x[0]][1]):
            _best[x[0]] = x
    rows = list(_best.values())
    up = sorted([x for x in rows if x[1] > 0], key=lambda x: -x[1])[:top_n]
    dn = sorted([x for x in rows if x[1] < 0], key=lambda x: x[1])[:top_n]
    return up, dn


def draft_price_moves(up, dn):
    """Channel-ready draft text from the user's own data. Draft only; he reviews and posts."""
    if not up and not dn:
        return ""
    L = ["📈 تحركات الأسعار", "من متابعتنا للعروض اللي وصلتنا مؤخرًا:", ""]
    if up:
        L.append("🔺 ارتفعت:")
        for n, p, net, d in up:
            L.append(f"• {n}: +{p:.1f}%")
        L.append("")
    if dn:
        L.append("🔻 انخفضت:")
        for n, p, net, d in dn:
            L.append(f"• {n}: {p:.1f}%")
        L.append("")
    L.append("⚠️ دي تغيّرات في العروض اللي وصلتنا، مش تسعيرة رسمية ومش توصية شراء. راجع عند مورّدك قبل ما تقرر.")
    return "\n".join(L)


if _page == "tools":
    page_chip("🔧", "أدوات إضافية", "التفاوض والصلاحيات وذاكرة المورد", "#0369a1", "#38bdf8")
    st.subheader("أدوات إضافية")
    think_ahead(page="tools")
    _tsub = st.pills("الأدوات", ["📡 رادار الأسعار", "💹 تغيرات الأسعار", "🔢 حاسبة التكلفة", "👥 مساعد التفاوض", "📅 قريب الانتهاء", "💬 ذاكرة واتس", "📜 سجل الأسعار", "🏢 تصحيح الشركات", "📣 استوديو التقارير"], default="📡 رادار الأسعار", key="tools_sub", label_visibility="collapsed")
    _tipcap(_tsub)
    if _tsub == "📡 رادار الأسعار":
        st.subheader("📡 رادار الأسعار")
        st.caption("مؤشرات عامة مؤرخة بمصادرها + إشارات من سجلك أنت. دي معلومات للمتابعة، مش توقّع لسعر منتج معين ومش توصية شراء.")
        st.markdown("**📰️ مؤشرات عامة**")
        for _mi in MACRO_INDICATORS:
            with st.container(border=True):
                st.markdown(f"**{_mi['title']}**")
                st.caption(f"📅 {_mi['date']}")
                st.markdown(_mi["body"])
                st.caption("المصادر: " + " · ".join(_mi["sources"]))
        st.markdown("**💡 من سجلك**")
        _ld = int((st.session_state.get("mydata_settings") or {}).get("lead_days") or 7)
        _an = anticipation_notes(st.session_state.get("mydata_stock"), _md_lazy("history"), st.session_state.get("mydata_batches"), lead_days=_ld)
        if _an:
            for _ic, _tx in _an:
                st.markdown(f"- {_ic} {_tx}")
        else:
            st.info("مفيش إشارات لسه — ارفع «بياناتي.xlsx» فيه المخزون والسجل والتشغيلات وشوف الإشارات هنا.")
        st.markdown("**✅ تغييرات أسعار معتمدة مسجلة**")
        st.caption("الزيادات أو التخفيضات الرسمية اللي اتأكدت — كل تغيير لازم يتسجل بمصدره وتاريخ سريانه، والتطبيق ميعرضش حاجة من غير مصدر.")
        _ap = fix_approved(st.session_state.get("mydata_approved"))
        if not _ap.empty:
            st.caption(_TBL_HINT)
            st.dataframe(_ap, use_container_width=True, hide_index=True)
        with st.expander("➕ سجّل تغيير معتمد", expanded=_ap.empty):
            with st.form("approved_add", clear_on_submit=True):
                _c1, _c2 = st.columns(2)
                _an_item = _c1.text_input("الصنف *", placeholder="اسم المستحضر زي ما هو معتمد")
                _an_pack = _c2.text_input("العبوة", placeholder="مثال: شريط 14 قرص")
                _c3, _c4 = st.columns(2)
                _an_old = _c3.number_input("السعر القديم", min_value=0.0, step=0.25, format="%.2f")
                _an_new = _c4.number_input("السعر الجديد *", min_value=0.0, step=0.25, format="%.2f")
                _c5, _c6 = st.columns(2)
                _an_date = _c5.date_input("تاريخ السريان *", value=None)
                _an_src = _c6.text_input("المصدر *", placeholder="منشور الشركة / إخطار التسعيرة / ...")
                if st.form_submit_button("احفظ التغيير المعتمد"):
                    _miss = []
                    if not str(_an_item).strip(): _miss.append("الصنف")
                    if not _an_new or float(_an_new) <= 0: _miss.append("السعر الجديد")
                    if _an_date is None: _miss.append("تاريخ السريان")
                    if not str(_an_src).strip(): _miss.append("المصدر")
                    if _miss:
                        st.error("ناقص: " + "، ".join(_miss) + " — التغيير المعتمد لازم يتسجل كامل بمصدره وتاريخه.")
                    else:
                        _row = {"الصنف": str(_an_item).strip(), "العبوة": str(_an_pack).strip(),
                                "السعر القديم": float(_an_old) if _an_old else None, "السعر الجديد": float(_an_new),
                                "تاريخ السريان": str(_an_date), "المصدر": str(_an_src).strip()}
                        st.session_state["mydata_approved"] = pd.concat([_ap, pd.DataFrame([_row])], ignore_index=True)
                        st.success("اتسجل ✅ — حمّل «بياناتي.xlsx» من صفحة التحميل علشان يتحفظ عندك على الجهاز.")
                        st.rerun()
    if _tsub == "💹 تغيرات الأسعار":
        _ph = _md_lazy("history")
        if _ph is None or not len(_ph):
            st.info("لسه مفيش سجل أسعار. حدّث السجل من قسم ٣ (عروض الموردين) أو ارفع بياناتي.xlsx فيها سجل.")
        else:
            _ps = price_history_summary(_ph)
            _chg = _ps[_ps["عدد العروض"] > 1].copy()
            _chg = _chg[_chg["التغير عن السابق %"].notna() & (_chg["التغير عن السابق %"] != 0)]
            if not len(_chg):
                st.info("مفيش تغيّرات لسه: كل صنف اتسجّل بسعر واحد بس. لما يوصل عرض جديد بسعر مختلف هيظهر هنا.")
            else:
                _chg["_abs"] = _chg["التغير عن السابق %"].abs()
                _chg = _chg.sort_values("_abs", ascending=False).drop(columns="_abs").reset_index(drop=True)
                st.caption(f"{len(_chg)} صنف اتغيّر سعرهم عند الموردين، مرتّبين من أكبر تغيّر. الأسهم: ↑ زاد، ↓ قل.")
                _chg2 = table_actions(_chg[["المورد", "الصنف", "آخر صافي", "التغير عن السابق %", "الاتجاه", "آخر تاريخ", "عدد العروض"]], "chg_main", "تغيرات الأسعار")
                st.caption(_TBL_HINT)
                st.dataframe(_chg2, use_container_width=True)
    if _tsub == "🔢 حاسبة التكلفة":
        st.caption("بتحسب صافي تكلفة الوحدة الحقيقي من هيكل تسعير شركات الإنتاج والتوزيع: السعر ← الأساسي ← الخصم النقدي ← + الضريبة (بالجنيه أو نسبة من السعر بعد الخصم) ← − هامش الربح ← وفي الآخر البونص «10+2» بيوزّع التكلفة على الكمية المستلمة كلها. كل خطوة ظاهرة قدامك تراجعها بنفسك.")
        bc1, bc2, bc3 = st.columns(3)
        bp = bc1.number_input("سعر الوحدة", 0.0, 1000000.0, 0.0, key="nc_price")
        bbg = bc2.number_input("البونص: الكمية المدفوعة (مثلا 10)", 0, 10000, 0, key="nc_bg")
        bbf = bc3.number_input("البونص: المجاني (مثلا 2)", 0, 10000, 0, key="nc_bf")
        bn1, bn2 = st.columns(2)
        bn1.text_input("الصنف (للملء التلقائي من خصومات الأصناف)", key="nc_name")
        bretail = bn2.number_input("سعر الجمهور الرسمي (اختياري)", 0.0, 1000000.0, 0.0, key="nc_retail")
        def _fill_nc():
            _d = find_item_discount(st.session_state.get("nc_name"), st.session_state.get("mydata_discounts"))
            if _d:
                if pd.notna(_d.get("أساسي %")): st.session_state["nc_base"] = float(_d["أساسي %"])
                if pd.notna(_d.get("هامش جنيه")): st.session_state["nc_margin"] = float(_d["هامش جنيه"])
                st.session_state["_nc_note"] = f"اتملأ من خصومات الأصناف: {_d['الصنف']}" + (f" ({_d['الشركة']})." if _d.get("الشركة") else ".")
            else:
                st.session_state["_nc_note"] = "الصنف ده مش مسجل في خصومات الأصناف، أو له أكتر من تركيز فاكتب التركيز في الاسم."
        st.button("املأ الأساسي والهامش من خصومات الأصناف", key="btn_nc_fill", on_click=_fill_nc, help="يحسب الأساسي والهامش تلقائي من خصومات الأصناف المسجلة")
        if st.session_state.get("_nc_note"):
            st.caption(st.session_state.pop("_nc_note"))
        bc4, bc5 = st.columns(2)
        bb = bc4.number_input("الأساسي %", 0.0, 99.0, 0.0, key="nc_base")
        bcash = bc5.number_input("الخصم النقدي %", 0.0, 99.0, 0.0, key="nc_cash")
        bc6, bc7, bc8 = st.columns(3)
        bte = bc6.number_input("ضريبة بالجنيه", 0.0, 100000.0, 0.0, key="nc_taxe")
        btp = bc7.number_input("ضريبة %", 0.0, 99.0, 0.0, key="nc_taxp")
        bm = bc8.number_input("هامش ربح بالجنيه (بيقلل التكلفة)", 0.0, 100000.0, 0.0, key="nc_margin")
        if st.button("احسب صافي الوحدة", key="btn_nc", help="يحسب صافي سعر الوحدة بعد الخصومات") and bp > 0:
            _r = net_unit_cost(bp, bbg, bbf, bb, bcash, bte, btp, bm)
            st.table(pd.DataFrame(list(_r.items()), columns=["الخطوة", "القيمة"]))
            st.success(f"صافي تكلفة الوحدة: {_r['صافي الوحدة']:,.2f} جنيه — الخصم الفعلي الكلي: {_r['الخصم الفعلي الكلي %']}%")
            _w = discount_ceiling_warning(bb, bcash, pack_price=bp)
            if _w: st.warning(_w)
            if bretail > 0:
                _imp = implied_discount(bretail, _r["صافي الوحدة"])
                if _imp is not None:
                    st.caption(f"الخصم الضمني من سعر الجمهور: {_imp}% — تقدير محسوب من أرقامك أنت، مش رقم رسمي مؤكد، وبيشمل أثر الضريبة والهامش والبونص.")
        st.caption("لحساب كذا صنف مع بعض: املأ الجدول (دوس على آخر صف فاضي عشان تضيف):")
        _tpl = pd.DataFrame([{"الصنف": "", "السعر": 0.0, "بونص مدفوع": 0, "بونص مجاني": 0,
            "أساسي %": 0.0, "نقدي %": 0.0, "ضريبة جنيه": 0.0, "ضريبة %": 0.0, "هامش جنيه": 0.0,
            "سعر الجمهور": 0.0}])
        _edv = st.session_state.get("nc_editor_v", 0)
        _ned = st.data_editor(st.session_state.get("nc_bulk", _tpl), num_rows="dynamic", key=f"nc_editor_{_edv}", use_container_width=True)
        st.session_state["nc_bulk"] = _ned
        if st.button("املأ الأساسي والهامش من خصومات الأصناف", key="btn_nc_bulk_fill", help="يحسب الأساسي والهامش تلقائي من خصومات الأصناف المسجلة"):
            _filled = _ned.copy()
            _n = 0
            for _i, _x in _filled.iterrows():
                _d = find_item_discount(_x.get("الصنف"), st.session_state.get("mydata_discounts"))
                if _d is None: continue
                if pd.notna(_d.get("أساسي %")) and not _x.get("أساسي %"):
                    _filled.at[_i, "أساسي %"] = float(_d["أساسي %"]); _n += 1
                if pd.notna(_d.get("هامش جنيه")) and not _x.get("هامش جنيه"):
                    _filled.at[_i, "هامش جنيه"] = float(_d["هامش جنيه"]); _n += 1
            st.session_state["nc_bulk"] = _filled
            st.session_state["nc_editor_v"] = _edv + 1
            st.session_state["_nc_bulk_note"] = f"اتملأت {_n} خانة من خصومات الأصناف." if _n else "مفيش أصناف في الجدول مسجلة في خصومات الأصناف."
            st.rerun()
        if st.session_state.get("_nc_bulk_note"):
            st.caption(st.session_state.pop("_nc_bulk_note"))
        if st.button("احسب الجدول كله", key="btn_nc_bulk", help="يحسب صافي كل الأصناف في الجدول مرة واحدة"):
            _rows = []
            for _, _x in _ned.iterrows():
                if not str(_x["الصنف"]).strip() or not _x["السعر"]:
                    continue
                _r = net_unit_cost(_x["السعر"], _x["بونص مدفوع"], _x["بونص مجاني"], _x["أساسي %"],
                    _x["نقدي %"], _x["ضريبة جنيه"], _x["ضريبة %"], _x["هامش جنيه"])
                _row = {"الصنف": str(_x["الصنف"]).strip(), "السعر": _x["السعر"],
                    "صافي الوحدة": _r["صافي الوحدة"], "الخصم الفعلي الكلي %": _r["الخصم الفعلي الكلي %"]}
                _imp = implied_discount(_x.get("سعر الجمهور"), _r["صافي الوحدة"])
                if _imp is not None: _row["خصم ضمني تقديري %"] = _imp
                if discount_ceiling_warning(_x["أساسي %"], _x["نقدي %"], pack_price=_x["السعر"]):
                    _row["تنبيه"] = "أعلى من الحد النظامي"
                _rows.append(_row)
            if _rows:
                _out = pd.DataFrame(_rows)
                st.caption(_TBL_HINT)
                st.dataframe(_out, use_container_width=True)
                _nb = io.BytesIO()
                with pd.ExcelWriter(_nb, engine="openpyxl") as w:
                    _out.to_excel(w, index=False)
                st.download_button("حمّل النتيجة إكسيل", _nb.getvalue(), "صافي_التكلفة.xlsx", key="dl_nc", help="يحمّل نتيجة المقارنة كملف إكسيل")
            else:
                st.info("املأ صف واحد على الأقل بصنف وسعر.")
    if _tsub == "👥 مساعد التفاوض":
        rep = st.text_area("الصق رد المورد", placeholder="مستهلَك تجريبي أ - 110 جنيه خصم 3% أقل كمية 100", key="rep")
        c1, c2, c3 = st.columns(3)
        comp = c1.number_input("أقل سعر عرض تاني بعد الخصم (0 = مفيش)", 0.0, 1000000.0, 0.0)
        dl = c2.number_input("أيام المخزون المتبقية (0 = مش معروف)", 0.0, 365.0, 0.0)
        ld = c3.number_input("مدة التوريد (يوم)", 1, 60, 7, key="ld2")
        sty = st.selectbox("الأسلوب", ["تلقائي", "ودي", "حازم", "التزام", "سريع"], format_func=lambda x: {"تلقائي":"تلقائي (حسب الموقف)","ودي":"ودي (علاقة)","حازم":"حازم ومباشر","التزام":"التزام بالكمية/تكرار","سريع":"قرار سريع"}[x])
        c4, c5 = st.columns(2)
        cp = c4.number_input("السعر المتفق عليه لإعادة التأكيد (اختياري، 0 = مفيش)", 0.0, 1000000.0, 0.0)
        cd = c5.number_input("الخصم المتفق عليه % (اختياري، 0 = مفيش)", 0.0, 99.0, 0.0)
        if st.button("جهّز المسودة", help="يجهز مسودة الرسالة — تراجعها إنت قبل الإرسال") and rep.strip():
            d, why = draft_counter(rep, comp or None, dl or None, ld, style=sty, confirm_price=cp or None, confirm_discount=cd or None)
            if d:
                st.text_area("المسودة (راجعها وابعتها بنفسك)", d, height=200)
            st.caption(" | ".join(why))


    st.divider()
    if _tsub == "📣 استوديو التقارير":
        st.subheader("📣 استوديو التقارير")
        st.caption("مسودات جاهزة من بياناتك إنت بس — تراجعها وتعدلها وتنشرها بنفسك. التطبيق مش بينشر ولا بيبعت أي حاجة.")
        _topn = st.slider("عدد الأصناف في التقرير", 3, 10, 5, key="studio_topn")
        if st.button("✅ جهّز مسودة أعلى الخصومات", key="studio_go", use_container_width=True, help="يجهز مسودة بأعلى الخصومات — تراجعها قبل الإرسال"):
            _rows, _cov = market_pulse_data(item_disc=st.session_state.get("mydata_item_disc"),
                                            discounts=st.session_state.get("mydata_discounts"),
                                            public=st.session_state.get("mydata_public"), top_n=_topn)
            if not _rows:
                st.session_state.pop("studio_draft", None)
                st.info("مفيش بيانات خصومات في ملفك لسه — الأساسي بيتعلّم من العروض والفواتير اللي بترفعها، أو من شيت خصومات الأصناف.")
            else:
                st.session_state["studio_draft"] = draft_market_pulse(_rows, _cov, top_n=_topn)
        if st.button("📈 جهّز مسودة تحركات الأسعار", key="studio_pm_go", use_container_width=True, help="يجهز مسودة بتحركات الأسعار — تراجعها قبل الإرسال"):
            _up, _dn = price_moves_data(_md_lazy("history"), top_n=_topn)
            _t = draft_price_moves(_up, _dn)
            if not _t:
                st.session_state.pop("studio_draft", None)
                st.info("مفيش تحركات أسعار لسه: محتاج صنف اتسجّل له عرضين بسعرين مختلفين على الأقل في سجل العروض.")
            else:
                st.session_state["studio_draft"] = _t
        if st.session_state.get("studio_draft"):
            st.text_area("المسودة — عدّلها براحتك قبل ما تنسخها وتنشرها بنفسك:", value=st.session_state["studio_draft"], height=280, key="studio_draft_view")

    if _tsub == "📅 قريب الانتهاء":
        expf = st.file_uploader("ملف الصلاحيات (أعمدة: صنف، كمية، تكلفة، صلاحية)", type=["xlsx","xls"], key=f"up_expf_{st.session_state.get('up_n',0)}")
        use_sample = st.checkbox("جرّب ببيانات تجريبية (من غير ملف)", key="use_sample")
        em = st.number_input("أظهر اللي صلاحيته تنتهي خلال (شهر)", 1, 24, 3, key="em")
        _bt_sess = st.session_state.get("mydata_batches")
        _has_sess_exp = _bt_sess is not None and len(_bt_sess) > 0
        if expf or use_sample or _has_sess_exp:
            try:
                df = None
                if expf:
                    raw_df, pre_map, sheet, nsheets = read_excel_smart(expf, ["item", "stock", "cost", "expiry"])
                    if nsheets > 1: st.caption(f"الملف فيه {nsheets} sheets، اشتغلت على: {sheet}")
                    df = map_excel_ui(raw_df, ["item", "stock", "cost", "expiry"], "map_exp", pre_map)
                elif not use_sample and _has_sess_exp:
                    _cost = {}
                    _ms2 = st.session_state.get("mydata_stock")
                    if _ms2 is not None and "إجمالي التكلفة" in _ms2.columns:
                        for _, _r in _ms2.iterrows():
                            _tc, _tq = num(_r.get("إجمالي التكلفة")), num(_r.get("إجمالي الكمية"))
                            if _tc and _tq: _cost[str(_r["الصنف"]).strip()] = _tc / _tq
                    df = pd.DataFrame({"item": _bt_sess["الصنف"], "stock": _bt_sess["الكمية"],
                                       "expiry": _bt_sess["تاريخ انتهاء الصلاحية"]})
                    df["cost"] = df["item"].map(lambda x: _cost.get(str(x).strip(), 0))
                    st.caption("شغال على تشغيليات «بياناتي» — تكلفة الوحدة محسوبة من إجمالي التكلفة ÷ الكمية في شيت المخزون (اللي ملهاش تكلفة بتظهر بصفر). ارفع ملف صلاحيات أو جرّب البيانات التجريبية لو عايز وضع مختلف.")
                else:
                    df = sample_expiry_stock()
                if df is None:
                    st.stop()
                er = expiry_risk(df, em)
                if er.empty:
                    st.success("مفيش أصناف قريبة الانتهاء خلال المدة دي.")
                else:
                    risk = er[er["القيمة المعرضة للخسارة"] > 0]
                    total = float(risk["القيمة المعرضة للخسارة"].sum())
                    c1, c2, c3 = st.columns(3)
                    c1.metric("إجمالي القيمة المعرضة للخسارة", f"{total:,.0f} جنيه")
                    c2.metric("عدد الأصناف المتأثرة", len(risk))
                    soon = risk["الأشهر المتبقية"].min()
                    c3.metric("أقرب انتهاء", ("في صنف منتهي" if soon < 0 else f"{soon:.1f} شهر") if soon == soon and soon is not None else "-")
                    expired = int((er["الحالة"] == "منتهي").sum())
                    if expired: st.error(f"{expired} صنف منتهي فعلًا: اعزله فورًا من المخزون.")
                    st.caption(_TBL_HINT)
                    st.dataframe(er, use_container_width=True)
                    st.caption("القيمة = الكمية × تكلفة الوحدة. بيانات تجريبية لحد ما تتأكد من شغل الملفات الحقيقية.")
            except Exception as e:
                _friendly_err(e)


    st.divider()
    if _tsub == "💬 ذاكرة واتس":
        st.caption("الصق الشات والتطبيق يطلّع لكل صنف: آخر سعر وخصم، وأفضل سعر شفناه قبل كده. مفيش حاجة بتتخزن.")
        supn = st.text_input("اسم المورد", key="sup_mem")
        st.caption("بيفهم تصدير واتساب من أندرويد وآيفون، والأرقام العربية، والرسائل اللي على أكتر من سطر.")
        chat = st.text_area("الصق شات واتس مع المورد", key="chat_mem", height=160,
            placeholder="12/8/2026, 10:15 ص - مورد تجريبي: مستهلَك تجريبي أ - 110 جنيه خصم 3%")
        use_chat_sample = st.checkbox("جرّب بشات تجريبي (من غير لصق)", key="use_chat_sample")
        if st.button("لخّص الشات", key="btn_mem", help="يلخصلك المحادثة في نقاط"):
            text = chat.strip() or (SAMPLE_CHAT if use_chat_sample else "")
            if not text:
                st.info("الصق الشات الأول، أو فعّل الشات التجريبي.")
            else:
                rows = parse_whatsapp_dated(text, supn.strip() or "المورد")
                if not rows:
                    st.error("ما قدرتش أقرا أي أسعار من الشات. لازم كل سطر فيه سعر يكون معاه كلمة جنيه.")
                else:
                    mem = supplier_memory(rows)
                    st.write(f"اتقرأ {len(rows)} عرض سعر من الشات.")
                    st.caption(_TBL_HINT)
                    st.dataframe(mem, use_container_width=True)
                    st.caption("لو آخر عرض أعلى من أفضل سعر شفناه، ده معناه إن عندك نقطة تفاوض قوية.")
                    mb = io.BytesIO()
                    with pd.ExcelWriter(mb, engine="openpyxl") as w:
                        mem.to_excel(w, sheet_name="memory", index=False)
                    st.download_button("حمّل الذاكرة إكسيل", mb.getvalue(), "supplier_memory.xlsx", help="يحمّل ذاكرة المحادثة كملف إكسيل")


    st.divider()
    if _tsub == "📜 سجل الأسعار":
        st.caption("السجل ملف بيتحفظ عندك إنت، مش في التطبيق: حمّله وخزّنه، وارفعه كل مرة ترجع تضيف شات جديد.")
        histf = st.file_uploader("ملف السجل من المرة اللي فاتت (price_history.xlsx، سيبه فاضي أول مرة)", type=["xlsx","xls"], key=f"up_histf_{st.session_state.get('up_n',0)}")
        suph = st.text_input("اسم المورد", key="sup_hist")
        st.caption("بيفهم تصدير واتساب من أندرويد وآيفون، والأرقام العربية، والرسائل اللي على أكتر من سطر.")
        chath = st.text_area("الصق شات واتس جديد للمورد", key="chat_hist", height=140,
            placeholder="26/11/2026, 10:00 ص - مورد تجريبي: مستهلَك تجريبي أ - 113 جنيه خصم 6%")
        use_hist_sample = st.checkbox("جرّب بشات تجريبي (من غير لصق)", key="use_hist_sample")
        if st.button("حدّث السجل", key="btn_hist", help="يضيف أسعار النهارده لسجل الأسعار"):
            text = chath.strip() or (SAMPLE_CHAT if use_hist_sample else "")
            if not text and not histf:
                st.info("الصق شات جديد، أو فعّل الشات التجريبي، أو ارفع ملف السجل.")
            else:
                try:
                    hist = pd.read_excel(histf) if histf else _md_lazy("history")
                    rows = parse_whatsapp_dated(text, suph.strip() or "المورد") if text else []
                    if text and not rows:
                        st.error("ما قدرتش أقرا أي أسعار من الشات. لازم كل سطر فيه سعر يكون معاه كلمة جنيه.")
                    else:
                        before = len(hist) if hist is not None else 0
                        merged = update_price_history(hist, rows)
                        st.session_state["mydata_history"] = merged
                        st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                        added = len(merged) - before
                        st.success(f"السجل فيه دلوقتي {len(merged)} عرض" + (f" (اتضاف {added} جديد)." if added else " (مفيش عروض جديدة، كلها موجودة قبل كده)."))
                        st.markdown("**ملخص لكل صنف**")
                        st.caption(_TBL_HINT)
                        st.dataframe(price_history_summary(merged), use_container_width=True)
                        st.markdown("**كل العروض**")
                        st.caption(_TBL_HINT)
                        st.dataframe(merged, use_container_width=True)
                        hb = io.BytesIO()
                        with pd.ExcelWriter(hb, engine="openpyxl") as w:
                            merged.to_excel(w, index=False)
                        st.download_button("حمّل السجل المحدّث (خزّنه وارفعه المرة الجاية)", hb.getvalue(), "price_history.xlsx", help="يحمّل سجل الأسعار المحدّث — ارفعه المرة الجاية")
                except Exception as e:
                    _friendly_err(e)



if _page == "tools" and st.session_state.get("tools_sub") == "🏢 تصحيح الشركات":
    st.subheader("تصحيحات الشركات (قرارك بيتحفظ في ملفك)")
    st.caption("لما شركة صنف في شيتك تختلف عن القاموس العام، التطبيق مش بيخمن: بيسألك هنا مرة واحدة، وقرارك بيتحفظ في بياناتي.xlsx وبيحترم في كل الشاشات بعد كده.")
    if st.session_state.get("mydata_stock") is not None and st.session_state.get("mydata_public") is not None and len(st.session_state.get("mydata_public")):
        if "pub_index" not in st.session_state:
            st.session_state["pub_index"] = public_price_index(st.session_state["mydata_public"])
        _mhc = margin_hunter(st.session_state["mydata_stock"], st.session_state["pub_index"], 1.0, cofix=st.session_state.get("mydata_cofix"))
        _confs = _mhc[_mhc["ملاحظة الشركة"].astype(str).str.startswith("⚠")] if not _mhc.empty else _mhc
        if len(_confs):
            st.write(f"**{len(_confs)} صنف محتاجين قرارك:**")
            for _ci, _r in _confs.head(30).iterrows():
                with st.container(border=True):
                    st.markdown(f"**{_r['الصنف']}**")
                    st.caption(f"في شيتك: {_r['الشركة'] or '—'}  |  في القاموس: {_r['الشركة (القاموس)'] or '—'}")
                    _opts = [o for o in [f"شيتك: {_r['الشركة']}" if str(_r['الشركة']).strip() else None,
                                       f"القاموس: {_r['الشركة (القاموس)']}" if str(_r['الشركة (القاموس)']).strip() else None] if o]
                    _ch = st.pills("اعتمد", _opts, key=f"cofix_ch_{_ci}", label_visibility="collapsed")
                    if st.button("احفظ التصحيح", key=f"cofix_sv_{_ci}", use_container_width=True, help="يحفظ تصحيح اسم الشركة أو الصنف"):
                        if _ch:
                            _co = _r["الشركة"] if _ch.startswith("شيتك") else _r["الشركة (القاموس)"]
                            st.session_state["mydata_cofix"] = cofix_upsert(st.session_state.get("mydata_cofix"), _r["الصنف"], _co)
                            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
                            st.success(f"اتحفظ: {_r['الصنف']} ← {_co}. حمّل بياناتي.xlsx من صفحة التحميل عشان يفضل محفوظ عندك.")
                            st.rerun()
                        else:
                            st.warning("اختار الأول: شركة شيتك ولا شركة القاموس.")
        else:
            st.success("مفيش تعارضات شركات محتاجة قرار دلوقتي. ✅")
    else:
        st.info("محتاج المخزون وقائمة أسعار الجمهور في بياناتي.xlsx علشان نطلّع التعارضات.")
    _cf0 = fix_cofix(st.session_state.get("mydata_cofix"))
    if len(_cf0):
        st.write("**تصحيحاتك المحفوظة:**")
        _cfe = st.data_editor(_cf0, num_rows="dynamic", key="cofix_editor", use_container_width=True)
        if st.button("احفظ تعديلات الجدول", key="cofix_tbl_save", help="يحفظ التعديلات اللي عملتها في الجدول"):
            st.session_state["mydata_cofix"] = fix_cofix(_cfe)
            st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
            st.success("اتحفظت التعديلات. حمّل بياناتي.xlsx من صفحة التحميل.")

if _page == "whatsnew":
    page_chip("🆕", "ما الجديد", "إيه اللي اتغير في كل نسخة", "#334155", "#64748b")
    st.subheader("إيه الجديد في مساعد الصيدلي")
    st.caption("كل نسخة بتوصل على نفس اللينك — مفيش حاجة بتتنزل ولا بتتحدث عندك، التحديث بيظهر لوحده.")
    with st.expander("📘 دليل سريع: يوم الصيدلي في التطبيق", expanded=False):
        for _g0 in ["١) الصبح: افتح «بياناتي» وارفع بياناتي.xlsx (أو افتح اللي اتحفظ في حسابك لو فتحت الحفظ السحابي). الملخص الأسبوعي بيقولك لو في بيانات ناقصة.",
                    "٢) المخزون والطلبات: «الطلب المقترح» بيعرض الأصناف اللي رصيدها صفر أو تحت الحد الأدنى اللي كتبته. لو مفيش حد أدنى ولا مبيعات، الكمية بتبقى فاضية وإنت اللي بتكتبها.",
                    "٣) العروض والمقارنة: ارفع عروض الموردين، وكل صنف ناقص بيتقارن على نفس العبوة بس. الأصناف القريبة في الاسم بتتعلّم «راجعه بإيدك» ومش بتتختار.",
                    "٤) اعتمد الأصناف اللي عايزها: بتطلع مسودة لكل مورد. التطبيق مبيبعتش حاجة، إنت اللي بتنسخ وتبعت.",
                    "٥) لما البضاعة توصل: «استلام سريع» بيسجّل الكمية على الصنف، ومطابقة الفاتورة بتراجع السعر على العرض المتفق عليه.",
                    "٦) المكرر: في قسم المكرر تدوس «طبّق التوحيد» بعد ما تنزّل نسخة احتياطية (إجباري)، وفي زر «تراجع» بعدها.",
                    "٧) آخر اليوم: نزّل بياناتي.xlsx المحدّث من «تحميل بياناتك» واحتفظ بنسخة."]:
            st.markdown("- " + _g0)
    with st.expander("📖 الدليل الشامل: كل قسم في التطبيق بيعمل إيه", expanded=False):
        for _g1 in [
            "🏠 اليوم - الرئيسية: لوحة المتابعة بتلم أهم أرقام يومك من ملفك (نواقص، صلاحيات قريبة)، و«قرار الصبح» بيقترح إجراء واحد بدليلين، وملخص الأسبوع بيقولك لو في بيانات ناقصة.",
            "🏠 اليوم - اسأل التطبيق: اسأل بالعربي عن أسعارك ومخزونك والإجابة من ملفك إنت بس وباسم الشيت اللي جابت منه. فيه وضع عام (نموذج مجاني من Groq) للأسئلة العامة بس، بعلامة واضحة، ومفيش حاجة من بياناتك بتتبعت معاه.",
            "📝 المشتريات - العروض والمقارنة: ارفع عروض الموردين (إكسيل أو نص واتساب)، وكل صنف بيتقارن على نفس العبوة بس. الأصناف المشكوك فيها بتتعلّم «راجعه بإيدك». لما تعتمد بتطلع مسودة لكل مورد تنسخها وتبعتها إنت، التطبيق مبيبعتش حاجة.",
            "📝 المشتريات - مطابقة الفاتورة: ارفع صورة الفاتورة أو ملفها مع العرض، والتطبيق يقارن السعر المتفق عليه بالفعلي ويظهر الفروق قبل ما تعتمد.",
            "📝 المشتريات - استلام سريع: لما البضاعة توصل، سجّل الكمية المستلمة على كل صنف من طلب مسجل.",
            "📦 المخزون والجودة: المخزون والتنبيه، الطلب المقترح (بالحد الأدنى والمبيعات لو موجودة، وإلا بتكتب الكمية إنت)، طلباتي، التشغيلات والصلاحية مع الحجز والسحب، المرتجعات، وضع الجرد، سجل المواد المخدرة، الإعلانات الرسمية، وصائد الهامش.",
            "👥 الموردون والأسعار - البحث الموحد: قاموس عام فيه أكتر من 43 ألف صنف (مصدره eg-drugs برخصة CC BY 4.0): بيانات الصنف، المثائل بنفس المادة الفعالة مرتبة بالأرخص رسمي، ونصايح عامة بمصدر لـ10 مواد شائعة. عرض المثائل معلومة سعرية مش توصية بتغيير علاج.",
            "👥 الموردون والأسعار - الأدوات: سجل الأسعار وذاكرة واتس لعروضك القديمة، رادار الأسعار بمؤشرات عامة بمصادرها، تغيرات الأسعار، حاسبة التكلفة، مساعد التفاوض، قريب الانتهاء، وتصحيح أسماء الشركات.",
            "⚙️ بياناتي والإعدادات: رفع ملف بياناتي.xlsx، أسعار الجمهور وخصومات الأصناف والأساسي المتعلم ومدة التوريد، الحفظ السحابي الاختياري (مش بيشتغل غير لو فتحته إنت)، تحميل بياناتك، النسخ الاحتياطي والاسترجاع من حسابك، وإعدادات الحساب وحذفه.",
            "الثوابت في كل الأقسام: بياناتك على جهازك افتراضيًا، التطبيق مبيبعتش لأي مورد، مفيش سحب أسعار تلقائي، وأي رقم تقديري مكتوب عليه إنه تقدير.",
        ]:
            st.markdown("- " + _g1)
    with st.expander("🚧 لسه ما اتعملش (بنقولها بصراحة)", expanded=True):
        for _t0 in ["استيراد المبيعات اتعمل بشكل عام (صنف + كمية + شهر)، بس مش متجرّب على ملف المبيعات الحقيقي بتاعك لسه.",
                    "التوافق مع تصدير أورجا أو أروى: مش متجرّب على ملف حقيقي. اللي في التطبيق مبني على مواد عامة بس.",
                    "حالات «عمره ما اتشال» و«نقص في السوق»: مش بتتعرض لأن مفيش بيانات تثبتها لسه.",
                    "تنبيه الأسعار: التطبيق مبيسحبش أسعار لوحده. السجل بتكتبه إنت أو بيتقرا من عروضك.",
                    "الحفظ التلقائي اليومي على Drive بيتعمل بره التطبيق، مش من جواه."]:
            st.markdown("- " + _t0)
    for _v, _t, _items in sorted(_CHANGELOG, key=lambda _x: -int(''.join(ch for ch in str(_x[0]).split()[0] if ch.isdigit()) or 0)):
        with st.expander(f"✨ نسخة {_v} - {_t}", expanded=(_v == "76")):
            for _it in _items:
                st.markdown("- " + _it)

if _page == "search":
    page_chip("🔎", "البحث الموحد", "أي صنف: سعره وبدائله وبياناته", "#be185d", "#f472b6")
    st.subheader("البحث الموحد والمثائل والبدائل")
    st.caption("ابحث بالاسم (عربي أو إنجليزي) أو الباركود: بيانات الصنف من قاموس عام (eg-drugs - CC BY 4.0)، وسعر الجمهور الرسمي من ملفك، ومرجع فارما أوفرسيز من حسابك، والمثائل بنفس المادة الفعالة. معلومات عامة مش نصيحة طبية ولا جرعات، واختيار أي بديل قرار مهني للصيدلي/الطبيب.")

    @st.cache_data
    def _load_full_dict():
        import os as _os
        try:
            import glob as _glob
            _d = _os.path.dirname(_os.path.abspath(__file__))
            _c = sorted(_glob.glob(_os.path.join(_d, "*dict_full*.csv")), key=_os.path.getsize, reverse=True)
            return pd.read_csv(_c[0], dtype=str).fillna("") if _c else None
        except Exception: return None
    _dfd = _load_full_dict()
    if _dfd is not None and "aidx" not in st.session_state:
        st.session_state["aidx"] = active_ingredient_index(_dfd)
        st.session_state["dict_cache"] = dict_search_cache(_dfd)
    def _show_unified_item(_i):
        """Render one dictionary item's full unified-search card (prices, reference, equivalents)."""
        _row = _dfd.iloc[_i]
        if str(_row['arabic']).strip():
            st.markdown(f"### {_row['arabic']}")
            st.caption(str(_row['name']))
        else:
            st.markdown(f"### {_row['name']}")
        _uco = user_company_override(str(_row['arabic']) or str(_row['name']))
        if _uco:
            st.caption(f"الشركة: {_uco['company']} (✅ {_uco['note']}) | المادة الفعالة: {_row['active'] or '—'} | الباركود: {_row['barcode'] or '—'}")
        else:
            st.caption(f"الشركة (من القاموس العام): {company_ar(_row['company']) or '—'} | المادة الفعالة: {_row['active'] or '—'} | الباركود: {_row['barcode'] or '—'}")
        if str(_row['uses']).strip():
            st.caption("الاستخدام (معلومة عامة من مصدر عام - مش نصيحة طبية): " + str(_row['uses']))
        _pub = st.session_state.get("mydata_public")
        if _pub is not None and len(_pub):
            if "pub_index" not in st.session_state:
                st.session_state["pub_index"] = public_price_index(_pub)
            _pp = find_public_row(_row['name'], st.session_state["pub_index"])
            if _pp and _pp[0]:
                st.write(f"سعر الجمهور الرسمي: **{_pp[0]} ج** ({_pp[1]})")
        _ref = _md_lazy("reference")
        if _ref is not None and len(_ref):
            if "ref_search" not in st.session_state:
                st.session_state["ref_search"] = reference_search_cache(_ref)
                st.session_state["ref_index"] = reference_index(_ref)
            _h = find_reference_fast(_row['name'], st.session_state["ref_search"])
            if _h:
                st.write("مرجع فارما أوفرسيز (من حسابك):")
                st.caption(_TBL_HINT)
                st.dataframe(pd.DataFrame([{k: _h[k] for k in ("الصنف","الفئة","الشركة/المورد","سعر الجمهور","سعر الصيدلي","الخصم الضمني %","الأساسي %","ثقة الأساسي","الهامش جنيه (بعد الأساسي)","الضريبة (تقديري)")}]), use_container_width=True, hide_index=True)
                st.caption("الأساسي والهامش والضريبة تقديرية إلا لو مكتوب «مؤكد من الموقع» في عمود الثقة أو كتبت قيمة في عمودي التأكيد في ملفك.")
            else:
                st.caption("الصنف ده مش متسعّر في مرجع فارما أوفرسيز.")
        think_ahead(context_item=str(_row['name']))
        _idf = st.session_state.get("mydata_item_disc")
        if _idf is not None and len(_idf):
            _b = item_base(_row['name'], _idf)
            if _b is not None:
                st.caption(f"أساسي متعلم من فواتيرك وعروضك: {_b}% (تقديري).")
        _tp = tips_for(_row.get('active'))
        if _tp:
            with st.expander("💡 نصائح عامة بمصدر"):
                for _t in _tp["tips"]:
                    st.write("- " + _t)
                st.caption(_tp["note"] + " المصدر: " + _tp["src"])
        _eq = [e for e in equivalents_for(_i, _dfd, st.session_state["aidx"]) if not e.pop("same_item")]
        if _eq:
            st.write(f"**مثائل وبدائل بنفس المادة الفعالة: {str(_row['active']).strip()}**")
            _rows = []
            for e in _eq:
                r = {"الصنف": e["name"], "عربي": e["arabic"], "الشركة": company_ar(e["company"])}
                if _pub is not None and len(_pub):
                    _v = find_public_price(e["name"], st.session_state["pub_index"])
                    r["سعر الجمهور"] = str(_v) if _v else ""
                if _ref is not None and len(_ref):
                    _h2 = find_reference(e["name"], st.session_state["ref_index"])
                    r["فارما أوفرسيز صيدلي"] = str(_h2["سعر الصيدلي"]) if _h2 and _h2["سعر الصيدلي"] is not None else ""
                _rows.append(r)
            _eqd = pd.DataFrame(_rows)
            if "سعر الجمهور" in _eqd.columns:
                _eqd["_s"] = _pn(_eqd["سعر الجمهور"], errors="coerce")
                _eqd = _eqd.sort_values("_s", na_position="last").drop(columns="_s")
            st.caption(_TBL_HINT)
            st.dataframe(_eqd, use_container_width=True, hide_index=True)
            st.caption("الأرخص بالسعر الرسمي في أول الجدول. عرض المثائل معلومة سعرية فقط، مش توصية بتغيير العلاج.")

    if _dfd is not None:
        if "dict_opts" not in st.session_state:
            _ar = _dfd['arabic'].astype(str)
            _nm = _dfd['name'].astype(str)
            _lbl = (_ar + ' | ' + _nm).where(_ar.str.strip() != '', _nm).tolist()
            _ord = sorted(range(len(_lbl)), key=lambda i: (0 if _lbl[i][:1] >= '\u0600' else 1, _lbl[i]))
            st.session_state["dict_opts"] = _lbl
            st.session_state["dict_ord"] = _ord
        _lbls = st.session_state["dict_opts"]
        _pick = st.selectbox("اختار الصنف من القاموس - اكتب أي جزء من الاسم (عربي أو إنجليزي) والنتايج بتظهر تحت الخانة على طول",
                             st.session_state["dict_ord"], format_func=lambda i: _lbls[i],
                             index=None, placeholder="اكتب واختار...", key="unified_pick")
        st.caption("مش لاقي الصنف في القايمة؟ ابحث بالباركود أو الاسم من تحت (ولو كتبت هنا، امسحها لو رجعت تختار من القايمة).")
        _q = st.text_input("باركود أو اسم — اكتب ودوس Enter", key="unified_q", placeholder="مثال: 6221000003295")
        st.caption("حرفين أو تلاتة من الاسم كفاية: هتظهرلك اقتراحات تدوس على الصنف اللي تقصده.")
        _load_i = st.session_state.get("unified_load")
        if "unified_load" in st.session_state:
            del st.session_state["unified_load"]
        if _load_i is not None:
            _show_unified_item(_load_i)
        elif _q:
            _ql = str(_q).strip()
            if len(_ql) >= 4 or _ql.isdigit():
                _i = dict_lookup_fast(_q, _dfd, st.session_state.get("dict_cache")) or dict_lookup(_q, _dfd)
            else:
                _i = None  # v142: حرفين أو تلاتة = اقتراحات للاختيار، مفيش اختيار تلقائي
            if _i is not None:
                _show_unified_item(_i)
            else:
                _sug = dict_suggest(_q, _dfd, st.session_state.get("dict_cache"))
                if _sug:
                    st.caption("دوس على الصنف اللي تقصده وهيتحمّل على طول:")
                    for _si in _sug:
                        _r0 = _dfd.iloc[_si]
                        _lb = (str(_r0["arabic"]).strip() + " | " + str(_r0["name"]).strip()).strip(" |")
                        st.button(_lb, key=f"sug_{_si}", use_container_width=True,
                                  on_click=lambda _v=_si: st.session_state.update(unified_load=_v), help="ينفّذ: ")
                else:
                    st.warning("الصنف مش في القاموس العام. جرّب اسم تاني أو باركود.")
        elif _pick is not None:
            _show_unified_item(_pick)

if _page == "ask":
    page_chip("💬", "اسأل التطبيق", "اسأل بالعربي عن أسعارك ومخزونك", "#5b247a", "#1bcedf")
    st.caption("اسأل سؤال عادي بالعربي عن حاجة في ملفك — الإجابة من بياناتك إنت بس (سجل الأسعار، المخزون، سجل الاستلام، أسباب القرارات، أساسي الأصناف)، وكل إجابة بيقول فيها اسم الشيت اللي جاب منها. مفيش إنترنت ولا تخمين: لو المعلومة مش في ملفك هيقولك مش موجودة.")
    if not st.session_state.get("mydata_loaded"):
        st.info("ارفع ملف بياناتي الأول من صفحة 📁 بياناتي عشان تسأل في بياناتك.")
    st.caption("أمثلة — دوس عليها وعدّل الاسم:")
    _ec1, _ec2 = st.columns(2)
    for _i, _ex in enumerate(ASK_EXAMPLES + ASK2_EXAMPLES):
        with (_ec1 if _i % 2 == 0 else _ec2):
            if st.button(_ex, key=f"ask_ex_{_i}", use_container_width=True, help="ينفّذ: "):
                st.session_state["ask_q"] = _ex
    with st.form("ask_form", clear_on_submit=False):
        _q = st.text_input("سؤالك", key="ask_q", placeholder="مثال: رصيد اسم الصنف عندي كام؟")
        _sent = st.form_submit_button("💬 اسأل", use_container_width=True, type="primary")
    if _sent and _q.strip():
        _intent, _qq = parse_ask(_q)
        _sm = ask_smart(_q, stock=st.session_state.get("mydata_stock"), history=_md_lazy("history"),
                        recv=st.session_state.get("mydata_recv"), batches=st.session_state.get("mydata_batches"),
                        chain=st.session_state.get("mydata_chain"),
                        lead_days=int(st.session_state.get("lead_in", 7)), safety_days=int(st.session_state.get("safety_in", 7)),
                        sales_inv=st.session_state.get("mydata_sales_inv"))
        _head, _lines, _sug = _sm if _sm is not None else ask_card(_intent, _qq,
                                       stock=st.session_state.get("mydata_stock"),
                                       history=_md_lazy("history"),
                                       reasons=st.session_state.get("mydata_reasons"),
                                       recv=st.session_state.get("mydata_recv"),
                                       item_disc=st.session_state.get("mydata_item_disc"))
        st.session_state.setdefault("ask_log", []).insert(0, (_q.strip(), _head, _lines, _sug))
    for _row in st.session_state.get("ask_log", [])[:10]:
        _q0, _h, _ln = _row[0], _row[1], _row[2]
        _sg = _row[3] if len(_row) > 3 else ""
        st.markdown(f"**س: {_q0}**")
        st.success(_h)
        for _l in _ln:
            st.markdown(_l)
        if _sg:
            st.caption(f"💡 {_sg}")
    st.markdown("---")
    with st.container(border=True):
        st.markdown("**⚙ الوضع العام — اسأل أي حاجة بره بياناتك**")
        _gk = (st.secrets.get("GROQ_API_KEY") or "").strip()
        if _gk and "pending" not in _gk:
            st.caption("وضع عام (نموذج مجاني من Groq، ومفعّل عندهم عدم الاحتفاظ بالبيانات): سؤالك بيخرج برة جهازك لـ Groq — ومع كده متلزقش أي بيانات خاصة هنا. مفيش أي حاجة من بياناتك أو أسعارك أو مخزونك بتتبعت مع السؤال، والرد هنا «عام» مش من بياناتك. ردود وضع البيانات بتفضل على جهازك.")
            _gq = st.text_input("سؤالك العام:", key="ask_general_q", placeholder="مثال: صيغلي رسالة اعتذار عن تأخير تسليم…")
            if st.button("⚙ اسأل (وضع عام)", key="ask_general_btn", use_container_width=True, help="يسأل سؤال عام من غير ما يفتح بياناتك"):
                with st.spinner("بيفكر…"):
                    _gok, _gr = ask_general(_gq, _gk)
                if _gok:
                    st.markdown("**⚙ رد عام (مش من بياناتك):**")
                    st.write(_gr)
                else:
                    st.error(_gr)
        else:
            st.caption("قريبًا: نفس الشاشة دي هتجاوب على أسئلة عامة (صياغة رسايل، شرح، أفكار) بنموذج ذكاء اصطناعي مجاني، بعلامة واضحة تفرّق بين «من بياناتك» و«وضع عام». بيشتغل بمفتاح مجاني بتحفظه إنت بنفسك في مكان آمن — هيتفعّل لوحده أول ما المفتاح يتحط. مفيش أي حاجة بتتبعت دلوقتي.")
            st.info("⏳ في انتظار مفتاح الذكاء الاصطناعي المجاني — الوضع المحلي فوق شغال زي ما هو.")

if _page == "sales":
    page_chip("💸", "البيع", "سياسات التسعير وحاسبة سعر البيع", "#b91c1c", "#f87171")
    think_ahead(page="sales")
    _set = st.session_state.get("mydata_settings") or {}
    _prof = BIZ_PROFILES.get(canon_biz(_set.get("biz_type")), BIZ_PROFILES["صيدلية"])
    st.caption("نشاطك الحالي: **" + canon_biz(_set.get("biz_type")) + "** — قنوات البيع المعتادة ليه: " + "، ".join(_prof["channels"]) + ". تقدر تغير النشاط من الصفحة الرئيسية.")
    st.subheader("⚙️ سياسة التسعير")
    st.caption("نسبة الزيادة على سعر التكلفة لكل فئة بيع. النسب اللي هتشوفها أول مرة أرقام بداية (تقدير) عدلها على طريقتك، وبتحفظ في ملف بياناتي مع باقي إعداداتك.")
    _pol = get_sales_policy(_set)
    with st.form("policy_form"):
        _pc1, _pc2 = st.columns(2)
        _pq = _pc1.number_input("قطاعي % فوق التكلفة", min_value=0.0, max_value=100.0, value=float(_pol["قطاعي"]), step=0.5, key="pol_q")
        _pg = _pc2.number_input("جملة % فوق التكلفة", min_value=0.0, max_value=100.0, value=float(_pol["جملة"]), step=0.5, key="pol_g")
        _pg2 = _pc1.number_input("جملة الجملة % فوق التكلفة", min_value=0.0, max_value=100.0, value=float(_pol["جملة الجملة"]), step=0.5, key="pol_g2")
        _pn2 = _pc2.number_input("نقدي % فوق التكلفة", min_value=0.0, max_value=100.0, value=float(_pol["نقدي"]), step=0.5, key="pol_n")
        _pr = st.selectbox("تقريب السعر لأقرب", ROUND_STEPS, index=ROUND_STEPS.index(_pol["round_to"]) if _pol["round_to"] in ROUND_STEPS else 2, key="pol_r")
        if st.form_submit_button("💾 احفظ سياسة التسعير", use_container_width=True, type="primary"):
            st.session_state["mydata_settings"] = save_sales_policy(_set, {"قطاعي": _pq, "جملة": _pg, "جملة الجملة": _pg2, "نقدي": _pn2, "round_to": _pr})
            st.success("اتحفظت في إعداداتك — هتنزل مع ملف بياناتي المحدّث.")
    st.subheader("🔢 حاسبة سعر البيع")
    st.caption("اكتب تكلفة الصنف وشوف أسعار الفئات الأربع على طول. الحسبة من نسب سياسة التسعير بتاعتك — تقدير بتتحكم فيه، مش سعر نهائي لحد.")
    _cost = st.number_input("تكلفة الصنف (ج.م)", min_value=0.0, value=0.0, step=0.25, key="sales_cost_in")
    _prices = tier_prices(_cost, get_sales_policy(st.session_state.get("mydata_settings") or {}))
    if _prices:
        _tc = st.columns(4)
        for _c, _t in zip(_tc, PRICE_TIERS):
            _c.metric(_t, f"{_prices[_t]:g}")
        st.caption("كل سعر متقرب لأعلى لخطوة التقريب اللي اخترتها.")
    elif _cost:
        st.warning("التكلفة لازم تكون أكبر من صفر.")
    st.subheader("📄 فواتير البيع")
    st.caption("سجّل فواتير بيعك بالقناة والعميل. هامش كل سطر بيتحسب من تكلفة الشراء المسجلة عندك، ومفيش رقم بيتخمّن. بتتحفظ في ملف بياناتي المحدّث.")
    _cust = get_customers(_set)
    with st.expander("👥 العملاء وحدود الائتمان", expanded=not _cust):
        if _cust:
            _cd = [{"العميل": k, "القناة": v["channel"], "حد الائتمان": v["credit_limit"],
                    "المتبقي": customer_credit_left(_set, k, st.session_state.get("mydata_sales_inv"))} for k, v in _cust.items()]
            st.caption(_TBL_HINT)
            st.dataframe(pd.DataFrame(_cd), use_container_width=True, hide_index=True)
        with st.form("cust_add"):
            _cc1, _cc2, _cc3 = st.columns(3)
            _cn = _cc1.text_input("العميل", key="cust_nm")
            _cch = _cc2.selectbox("القناة", SALE_CHANNELS, key="cust_ch")
            _cl = _cc3.number_input("حد الائتمان (ج.م)", min_value=0.0, value=0.0, step=100.0, key="cust_cl")
            if st.form_submit_button("➕ احفظ العميل", use_container_width=True):
                if _cn.strip():
                    st.session_state["mydata_settings"] = save_customer(_set, _cn, _cch, _cl)
                    st.success("اتحفظ — هينزل مع ملف بياناتي المحدّث.")
                    st.rerun()
                else:
                    st.warning("اكتب اسم العميل الأول.")
    _inv = st.session_state.get("mydata_sales_inv")
    _nno = next_invoice_no(_inv)
    with st.form("sale_inv_add"):
        st.caption("فاتورة رقم: **" + str(_nno) + "** (تلقائي)")
        _f1, _f2, _f3 = st.columns(3)
        _fcust = _f1.selectbox("العميل", [""] + sorted(_cust.keys()), key="inv_cust") if _cust else _f1.text_input("العميل", key="inv_cust_t")
        _fchan = _f2.selectbox("القناة", SALE_CHANNELS, key="inv_chan")
        _fitem = _f3.text_input("الصنف", key="inv_item")
        _f4, _f5, _f6 = st.columns(3)
        _fqty = _f4.number_input("الكمية", min_value=0.0, value=0.0, step=1.0, key="inv_qty")
        _fprice = _f5.number_input("سعر البيع", min_value=0.0, value=0.0, step=0.25, key="inv_price")
        _fdisc = _f6.number_input("الخصم %", min_value=0.0, max_value=100.0, value=0.0, step=0.5, key="inv_disc")
        _sugg = last_purchase_net(_fitem, _md_lazy("history")) if _fitem.strip() else None
        _f7, _f8 = st.columns(2)
        _fcost = _f7.number_input("تكلفة الوحدة", min_value=0.0, value=float(_sugg or 0.0), step=0.25, key="inv_cost_" + str(_sugg))
        _fnote = _f8.text_input("ملاحظة (اختياري)", key="inv_note")
        if _sugg:
            st.caption("تكلفة الوحدة اتملّت من آخر شراء مسجل للصنف ده — عدّلها لو اتغيرت.")
        if st.form_submit_button("➕ أضف سطر الفاتورة", use_container_width=True, type="primary"):
            _row = {"الكمية": _fqty, "سعر البيع": _fprice, "الخصم %": _fdisc}
            _net_unit = _fprice * (1 - _fdisc / 100.0)
            _errs = []
            if _fchan == "آجل" and _fcust:
                _left = customer_credit_left(_set, _fcust, _inv)
                _line_total = _fqty * _net_unit
                if _left <= 0:
                    _errs.append("العميل ده مالوش حد آجل (حد الائتمان صفر) — خليها نقدي أو زوّد الحد من فوق")
                elif _line_total > _left:
                    _errs.append("السطر ده بـ " + str(round(_line_total, 2)) + " ج.م والمتبقي من ائتمان العميل " + str(_left) + " ج.م بس")
            if _fchan == "بالمندوب" and _fdisc > rep_discount_cap(_set):
                st.warning("الخصم أكبر من سقف المندوب (" + str(rep_discount_cap(_set)) + "%) — السطر هيتسجل بس راجعه.")
            if _errs:
                for _e in _errs:
                    st.error(_e)
            else:
                _new, _err = add_invoice_line(_inv, _nno, __import__("datetime").date.today().isoformat(), _fcust, _fchan, _fitem, "", _fqty, _fprice, _fdisc, cost=_fcost or None, note=_fnote)
                if _err:
                    st.error(_err)
                else:
                    st.session_state["mydata_sales_inv"] = _new
                    if _fcost and _net_unit < _fcost:
                        st.warning("اتسجل، بس انتبه: البيع بعد الخصم تحت التكلفة (خسارة " + str(round(_fcost - _net_unit, 2)) + " ج.م في القطعة).")
                    else:
                        st.success("اتسجل السطر في فاتورة " + str(_nno) + " — هينزل مع ملف بياناتي المحدّث.")
                    st.rerun()
    _inv2 = fix_sales_inv(st.session_state.get("mydata_sales_inv"))
    if not _inv2.empty:
        st.markdown("**سطور الفواتير المسجلة:**")
        _show = _inv2.copy()
        _show["الإجمالي"] = _show.apply(invoice_line_total, axis=1)
        _show["الهامش"] = _show.apply(invoice_line_margin, axis=1)
        st.caption(_TBL_HINT)
        st.dataframe(_show, use_container_width=True, hide_index=True)
        _tot = _show["الإجمالي"].sum()
        _mg = _show["الهامش"].dropna().sum()
        _m1, _m2 = st.columns(2)
        _m1.metric("إجمالي المبيعات المسجلة", f"{_tot:,.2f} ج.م")
        _m2.metric("إجمالي الهامش (للسطور اللي ليها تكلفة)", f"{_mg:,.2f} ج.م")
    st.info("موجود دلوقتي في صفحة التوزيع: حاسبة الرحلة (من و إلى) وسجل الرحلات وخطوط التوزيع المتكررة وتجهيز وصرف الطلبات والمرتجعات ومؤشرات اللوجستيك وتقارير البيع.")

    eta_section(st, _set)
    cust_types_section(st, _set)
if _page == "dist":
    page_chip("🚚", "التوزيع", "وسائل النقل والأماكن والمسافات", "#1e40af", "#60a5fa")
    think_ahead(page="dist")
    _set = st.session_state.get("mydata_settings") or {}
    st.subheader("🚗 وسائل النقل")
    st.caption("سجّل عربياتك أو موتوسيكلاتك وتكلفة الكيلو لكل واحدة (بنزين وصيانة واستهلاك). الأرقام الأولى (تقدير) عدلها على حسابك الحقيقي.")
    _vh = get_vehicles(_set)
    for _i, _v in enumerate(_vh):
        _vc1, _vc2 = st.columns([4, 1])
        _vc1.markdown(f"**{_v['name']}** ({_v.get('vtype', 'عربية')}) — {_v['cost_km']:g} ج.م/كم")
        if _vc2.button("✖️", key=f"veh_del_{_i}"):
            st.session_state["mydata_settings"] = save_vehicles(_set, [x for j, x in enumerate(_vh) if j != _i]); st.rerun()
    with st.form("veh_add"):
        _va1, _va2, _va3 = st.columns(3)
        _vn = _va1.text_input("اسم وسيلة النقل", placeholder="مثال: عربية ربع نقل")
        _vt = _va2.selectbox("نوع وسيلة النقل", list(VEHICLE_COST_PROFILES), index=1, key="veh_type_in")
        _vk = _va3.number_input("تكلفة الكيلو (ج.م)", min_value=0.0, max_value=1000.0, value=5.0, step=0.5, key="veh_km_in")
        if st.form_submit_button("➕ أضف وسيلة نقل", use_container_width=True):
            if _vn.strip():
                st.session_state["mydata_settings"] = save_vehicles(_set, _vh + [{"name": _vn.strip(), "cost_km": _vk, "vtype": _vt}])
                st.rerun()
            else:
                st.warning("اكتب اسم وسيلة النقل الأول.")
    st.subheader("📍 الأماكن والمسافات")
    st.caption("المسافة بالكيلو من مكانك لكل منطقة بتوزع لها. البذور الأولى تقدير تقريبي من منطقة منيا القمح — عدلها مرة على الواقع وبتتثبت في ملفك.")
    _pl = get_places(_set)
    for _nm in sorted(_pl, key=lambda x: _pl[x]):
        _pc1, _pc2 = st.columns([4, 1])
        _pc1.markdown(f"**{_nm}** — {_pl[_nm]:g} كم")
        if _pc2.button("✖️", key=f"plc_del_{_nm}"):
            _np = dict(_pl); _np.pop(_nm, None)
            st.session_state["mydata_settings"] = save_places(_set, _np); st.rerun()
    with st.form("plc_add"):
        _pa1, _pa2 = st.columns(2)
        _pnm = _pa1.text_input("اسم المكان", placeholder="مثال: العاشر من رمضان")
        _pkm = _pa2.number_input("المسافة من مكانك (كم)", min_value=1.0, max_value=2000.0, value=50.0, step=1.0, key="plc_km_in")
        if st.form_submit_button("➕ أضف مكان", use_container_width=True):
            if _pnm.strip():
                _np = dict(_pl); _np[_pnm.strip()] = float(_pkm)
                st.session_state["mydata_settings"] = save_places(_set, _np)
                st.rerun()
            else:
                st.warning("اكتب اسم المكان الأول.")
    st.subheader("🔢 حاسبة الرحلة (من و إلى)")
    st.caption("احسب مكسب أو خسارة الرحلة قبل ما تتحرك بالتكلفة الكاملة: بنزين وصيانة وكاوتش وزيت واستهلاك عربية وسائق ومندوب وطريق وفاقد ومرتجعات وأجل تحصيل. كل رقم مش من ملفك معلّم (تقدير) وتقدر تعدله — التطبيق مش بيخمّن.")
    _cities = city_list()
    _tc1, _tc2 = st.columns(2)
    _tfrom = _tc1.selectbox("من", _cities, index=_cities.index("منيا القمح") if "منيا القمح" in _cities else 0, key="trip_from")
    _tto = _tc2.selectbox("إلى", _cities, index=min(1, len(_cities)-1), key="trip_to")
    _dkm = city_distance(_tfrom, _tto)
    _osrm_msg = st.session_state.pop("trip_osrm_msg", None)
    if _osrm_msg:
        st.caption(_osrm_msg)
    if st.button("📡️ تحقق من المسافة بالإنترنت (OSRM، اختياري)", key="trip_osrm", help="يتحقق من مسافة التوصيل بالإنترنت — خطوة اختيارية"):
        with st.spinner("بنسأل خادم الخرائط (أسماء المدن بس)..."):
            _okm, _omsg = osrm_distance_km(_tfrom, _tto)
        if _okm is not None:
            st.session_state[f"trip_km_{_tfrom}_{_tto}"] = float(_okm)
            st.session_state["trip_osrm_msg"] = f"مسافة الطريق حسب OSRM/OpenStreetMap: {_okm:g} كم (تقدير) — اتملت تحت وتقدر تعدلها. © OpenStreetMap contributors, ODbL"
        else:
            st.session_state["trip_osrm_msg"] = "تعذر التحقق: " + _omsg
        st.rerun()
    _tkm = st.number_input("المسافة كم (تقدير - عدلها على الواقع)", min_value=0.0, max_value=3000.0,
                           value=float(_dkm if _dkm is not None else 0.0), step=5.0, key=f"trip_km_{_tfrom}_{_tto}")
    _tmode = st.radio("طريقة الحساب", ["🎯 الوضع السهل (4 أسئلة بس)", "🔧 الوضع المتقدم (كل التفاصيل)"], key="trip_mode", horizontal=True)
    _easy = _tmode.startswith("🎯")
    _vhs = get_vehicles(_set)
    _la = learned_averages(st.session_state.get("mydata_trips"))
    if _la:
        _latxt = f"من {_la['عدد الرحلات']} رحلة محفوظة: "
        if _la.get("متوسط تكلفة الكيلو"):
            _latxt += f"متوسط تكلفة الكيلو {_la['متوسط تكلفة الكيلو']} ج — "
        if _la.get("متوسط الهامش %") is not None:
            _latxt += f"متوسط الهامش {_la['متوسط الهامش %']}%"
        st.caption(_latxt + " — بنقترحها في الحساب، والقرار النهائي ليك.")
    _tg1, _tg2 = st.columns(2)
    _tg_cost = _tg1.number_input("قيمة البضاعة (تكلفة الشراء، ج.م)", min_value=0.0, value=0.0, step=100.0, key="trip_goods")
    _tg_rev = _tg2.number_input("قيمة البيع المتوقعة (ج.م)", min_value=0.0, value=0.0, step=100.0, key="trip_rev")
    _vh_names = ["تقدير بالنوع / بدون عربية مسجلة"] + [v["name"] for v in _vhs]
    _tvh = st.selectbox("وسيلة النقل للرحلة", _vh_names, key="trip_veh")
    _vsel = next((v for v in _vhs if v["name"] == _tvh), None)
    _use_registered = _vsel is not None
    _vt_sel = (_vsel or {}).get("vtype") if _use_registered else None
    if not _use_registered:
        _vt_sel = st.selectbox("نوع العربية (للتقدير)", list(VEHICLE_COST_PROFILES), index=1, key="trip_vtype")
    if _use_registered:
        st.caption(f"تكلفة العربية من إعداداتك: {_vsel['cost_km']:g} ج.م/كم شاملة بنزين وصيانة واستهلاك — البنزين التفصيلي تحت بيتجاهل عشان ميتحسبش مرتين.")
    if _easy:
        st.caption("أسئلة سهلة: اكتب سعر البنزين بس، والباقي ليه قيم مقترحة (تقدير) لو سيبتها زي ما هي: مندوب 100 ج، طريق 50 ج، فاقد 1%.")
        _tkpl = 0.0
        _tlp = st.number_input("سعر لتر البنزين النهارده (ج.م)", min_value=0.0, value=0.0, step=0.25, key="trip_lp_easy")
        _trep = 100.0
        _troad = 50.0
        _tdrv = 0.0
        _tloss = 1.0
        _tcd = 0.0
        _tcpm = DEFAULT_CAPITAL_PCT_M
        _tfix = 0.0
    else:
        _tc3, _tc4 = st.columns(2)
        _trep = _tc3.number_input("تكلفة المندوب (يومية أو عمولة، ج.م)", min_value=0.0, value=0.0, step=10.0, key="trip_rep")
        _troad = _tc4.number_input("مصاريف الطريق (تحميل وتفريغ ورسوم، ج.م)", min_value=0.0, value=0.0, step=10.0, key="trip_road")
        _tc5, _tc6 = st.columns(2)
        _tdrv = _tc5.number_input("يومية السائق (ج.م)", min_value=0.0, value=0.0, step=10.0, key="trip_driver")
        _tloss = _tc6.number_input("نسبة الفاقد والمرتجعات المتوقعة (%)", min_value=0.0, max_value=50.0, value=1.0, step=0.5, key="trip_loss")
        _tveh_fixed = 0.0
        with st.expander("⛽ البنزين (سعر اللتر بتكتبه إنت - مش بنقترحه)"):
            _tf1, _tf2 = st.columns(2)
            _tkpl = _tf1.number_input("استهلاك العربية (كم/لتر)", min_value=0.0, value=0.0, step=0.5, key="trip_kpl")
            _tlp = _tf2.number_input("سعر اللتر (ج.م)", min_value=0.0, value=0.0, step=0.25, key="trip_lp")
            if not _tkpl and _vt_sel:
                st.caption(f"سيب الاستهلاك صفر وهنستخدم تقدير نوع العربية ({_vt_sel}).")
        with st.expander("🕒 الفاقد والمرتجعات وأجل التحصيل"):
            _tc7, _tc8 = st.columns(2)
            _tcd = _tc7.number_input("أجل التحصيل (أيام)", min_value=0.0, max_value=365.0, value=0.0, step=15.0, key="trip_collect_days")
            _tcpm = _tc8.number_input("تكلفة رأس المال الشهرية (%) - تقدير", min_value=0.0, max_value=20.0, value=float(DEFAULT_CAPITAL_PCT_M), step=0.5, key="trip_capital_pct")
            st.caption("الفاقد نسبة من قيمة البضاعة (تقدير 1-3%). أجل التحصيل بتتكلفته من تكلفة رأس المال الشهرية.")
        with st.expander("🏠 نصيب الرحلة من التكاليف الثابتة (مرتبات وإيجار ونفقات - تقدير)"):
            _tmf = st.number_input("إجمالي التكاليف الشهرية الثابتة (ج.م)", min_value=0.0, value=0.0, step=500.0, key="trip_mf")
            _tway = st.radio("طريقة التوزيع", ["على عدد الرحلات في الشهر", "على نسبة الرحلة من مبيعات الشهر"], key="trip_way")
            if _tway.startswith("على عدد"):
                _ttpm = st.number_input("عدد الرحلات في الشهر", min_value=0.0, value=0.0, step=1.0, key="trip_tpm")
                _tfix = fixed_share(_tmf, trips_per_month=_ttpm) or 0.0
            else:
                _tms = st.number_input("مبيعات الشهر المتوقعة (ج.م)", min_value=0.0, value=0.0, step=1000.0, key="trip_ms")
                _tfix = fixed_share(_tmf, month_sales=_tms, trip_revenue=_tg_rev) or 0.0
            if _tfix:
                st.caption(f"نصيب الرحلة: {_tfix:,.2f} ج.م (تقدير)")
    _trp = st.number_input("المكسب المطلوب من الرحلة (ج.م)", min_value=0.0, value=0.0, step=100.0, key="trip_reqprofit")
    _res = trip_full_calc(_tkm, _tg_cost, _tg_rev,
                          vehicle_cost_km=(float(_vsel["cost_km"]) if _use_registered else None),
                          vtype=_vt_sel, fuel_price=_tlp, consumption=_tkpl,
                          driver=_tdrv, rep=_trep, road=_troad, fixed=_tfix,
                          loss_pct=_tloss, collect_days=_tcd, capital_pct_m=_tcpm, required=_trp)
    _tfuel = sum(v for n, v, src in _res["البنود"] if n == "البنزين")
    _tveh = sum(v for n, v, src in _res["البنود"] if n in ("تكلفة العربية (مسجلة)", "صيانة", "كاوتش وزيت", "استهلاك قيمة العربية"))
    _tloss_val = sum(v for n, v, src in _res["البنود"] if n == "فاقد ومرتجعات")
    _tdelay_val = sum(v for n, v, src in _res["البنود"] if n == "تكلفة أجل التحصيل")
    if _tg_rev > 0 or _tg_cost > 0:
        _r1, _r2, _r3 = st.columns(3)
        _r1.metric("تكاليف الرحلة (من غير البضاعة)", f"{_res['تكاليف الرحلة']:,.2f} ج.م")
        _r2.metric("التكلفة الكلية", f"{_res['التكلفة الكلية']:,.2f} ج.م")
        _r3.metric("سعر التعادل (أقل بيع يغطي)", f"{_res['سعر التعادل']:,.2f} ج.م")
        if _res["صافي الربح"] is not None:
            _r4, _r5 = st.columns(2)
            _r4.metric("صافي الربح", f"{_res['صافي الربح']:,.2f} ج.م")
            _r5.metric("الهامش %", f"{_res['الهامش %']:g}%" if _res["الهامش %"] is not None else "-")
            if _res["صافي الربح"] < 0:
                st.error("الرحلة دي خسرانة بالأرقام دي — التكاليف أكلت أكتر من هامش البضاعة.")
            elif not _res["حقق المطلوب"]:
                st.warning("الرحلة رابحة بس لسه تحت المكسب المطلوب اللي حددته.")
            else:
                st.success("الرحلة رابحة ومحققة المكسب المطلوب.")
            st.info(profit_suggestion(_res, _trp))
        with st.expander("📄 تفصيل التكاليف ومصدر كل رقم"):
            _bt = pd.DataFrame(_res["البنود"], columns=["البند", "القيمة (ج.م)", "المصدر"])
            st.caption(_TBL_HINT)
            st.dataframe(_bt, use_container_width=True, hide_index=True)
        with st.expander("🔁 مقارنة الاتجاهين (نفس الأرقام بالعكس)"):
            st.caption(f"الاتجاه العكسي ({_tto} ← {_tfrom}) بنفس التكاليف: صافي {((_res['صافي الربح'] or 0)):,.2f} ج.م. عدل الإدخالات لو الرجوع مختلف (بضاعة أقل أو فاضي).")
        if st.button("💾 احفظ الرحلة في السجل", use_container_width=True, key="trip_save", help="يحفظ رحلة التوزيع في السجل"):
            import datetime as _dttrip
            _tno = next_trip_no(st.session_state.get("mydata_trips"))
            _rec = {"رقم الرحلة": _tno, "التاريخ": _dttrip.date.today().isoformat(), "من": _tfrom, "إلى": _tto,
                    "المسافة كم": _tkm, "قيمة البضاعة": _tg_cost, "قيمة البيع المتوقعة": _tg_rev,
                    "تكلفة المندوب": _trep, "يومية السائق": _tdrv, "تكلفة العربية": _tveh, "البنزين": _tfuel,
                    "مصاريف الطريق": _troad, "نصيب التكاليف الثابتة": _tfix,
                    "الفاقد والمرتجعات": _tloss_val, "تكلفة أجل التحصيل": _tdelay_val,
                    "إجمالي التكاليف": _res["التكلفة الكلية"], "صافي الربح": _res["صافي الربح"],
                    "الهامش %": _res["الهامش %"], "ملاحظة": ""}
            _newt, _terrs = add_trip(st.session_state.get("mydata_trips"), _rec)
            if _terrs:
                st.warning("، ".join(_terrs))
            else:
                st.session_state["mydata_trips"] = _newt
                st.success(f"اتحفظت الرحلة رقم {_tno} — هتنزل مع ملف بياناتي المحدّث.")
                st.rerun()
    _trips = fix_trips(st.session_state.get("mydata_trips"))
    if not _trips.empty:
        st.subheader("🗂️ سجل الرحلات")
        st.caption(_TBL_HINT)
        st.dataframe(_trips, use_container_width=True, hide_index=True)
        _nt = len(_trips)
        _losers = int((_trips["صافي الربح"].fillna(0) < 0).sum())
        _avg_m = _trips["الهامش %"].dropna()
        _s1, _s2, _s3 = st.columns(3)
        _s1.metric("عدد الرحلات", _nt)
        _s2.metric("رحلات خسرانة", _losers)
        _s3.metric("متوسط الهامش %", f"{_avg_m.mean():.1f}%" if len(_avg_m) else "-")
    st.subheader("👤 جدولة المندوبين والعربيات")
    st.caption("عيّن لكل رحلة محفوظة مندوب ووسيلة نقل من اللي عرّفتهم في الإعدادات، وشوف جدولة كل مندوب وكل عربية. بتتحفظ في ملف بياناتي المحدّث.")
    _trips_a = fix_trips(st.session_state.get("mydata_trips"))
    if _trips_a.empty:
        st.info("مفيش رحلات محفوظة لسه — احسب واحفظ رحلة من حاسبة الرحلة اللي فوق الأول.")
    else:
        _veh_a = [str(v.get("name", "")).strip() for v in get_vehicles(st.session_state.get("mydata_settings") or {}) if str(v.get("name", "")).strip()]
        with st.form("trip_assign_form", clear_on_submit=True):
            _tno = st.selectbox("اختار الرحلة", _trips_a["رقم الرحلة"].astype(str).tolist(), key="trip_assign_no")
            _ta1, _ta2 = st.columns(2)
            _trep = _ta1.text_input("المندوب", key="trip_assign_rep", placeholder="اسم المندوب")
            _tveh = _ta2.selectbox("وسيلة النقل", [""] + _veh_a, key="trip_assign_veh")
            _tasub = st.form_submit_button("📌 احفظ التعيين", use_container_width=True, type="primary")
        if _tasub:
            _newt, _tok, _tmsg = assign_trip(_trips_a, _tno, rep=_trep, vehicle=_tveh, vehicles=get_vehicles(st.session_state.get("mydata_settings") or {}))
            st.session_state["mydata_trips"] = _newt
            if _tok:
                st.success(_tmsg + " — هتنزل مع ملف بياناتي المحدّث.")
                st.rerun()
            else:
                st.warning(_tmsg)
        _by_rep, _by_veh = trip_schedule(_trips_a)
        if not _by_rep.empty:
            st.markdown("**جدولة كل مندوب:**")
            st.table(_by_rep)
        if not _by_veh.empty:
            st.markdown("**جدولة كل وسيلة نقل:**")
            st.table(_by_veh)

    st.subheader("📍️ خطوط التوزيع المتكررة")
    st.caption("عرّف خطوطك الثابتة: اسم الخط ويومه ومندوبه ووسيلة نقله، وضيف له العملاء محطة محطة. بتتحفظ في ملف بياناتي المحدّث.")
    _set_d = st.session_state.get("mydata_settings") or {}
    _cust_d = sorted(get_customers(_set_d).keys())
    with st.form("route_add_form", clear_on_submit=True):
        _rn = st.text_input("اسم الخط", key="route_name_in", placeholder="مثال: خط أبو كبير الخميس")
        _rc1, _rc2 = st.columns(2)
        _rd = _rc1.selectbox("اليوم", [""] + ROUTE_DAYS, key="route_day_in")
        _rrep = _rc2.text_input("المندوب", key="route_rep_in", placeholder="اختياري")
        _rc3, _rc4 = st.columns(2)
        _rveh = _rc3.text_input("وسيلة النقل", key="route_veh_in", placeholder="مثال: عربية 1")
        if _cust_d:
            _rcust = _rc4.selectbox("العميل", [""] + _cust_d, key="route_cust_in")
        else:
            _rcust = _rc4.text_input("العميل", key="route_cust_in2", placeholder="عرّف عملاءك من صفحة البيع الأول")
        _rnote = st.text_input("ملاحظات (اختياري)", key="route_note_in")
        _rsub = st.form_submit_button("➕ ضيف المحطة للخط", use_container_width=True, type="primary")
    if _rsub:
        _newr, _rerr = add_route_stop(st.session_state.get("mydata_routes"), _rn, _rd, _rrep, _rveh, _rcust, _rnote)
        if _rerr:
            st.warning(_rerr)
        else:
            st.session_state["mydata_routes"] = _newr
            st.success("اتحفظت المحطة في الخط — هتنزل مع ملف بياناتي المحدّث.")
            st.rerun()
    _rt = fix_routes(st.session_state.get("mydata_routes"))
    if not _rt.empty:
        import datetime as _dt171
        _todayd = ROUTE_DAYS[(_dt171.date.today().weekday() + 2) % 7]
        _tod = routes_for_day(_rt, _todayd)
        if not _tod.empty:
            st.success(f"📅️ خطوط النهارده ({_todayd}): " + "، ".join(f"{r['الخط']} ← {r['العميل']}" for _, r in _tod.iterrows()))
        st.table(_rt)
        with st.form("route_del_form"):
            _rdel = st.number_input("رقم المحطة اللي عايز تمسحها (السطر الأول رقم 1)", min_value=0, value=0, step=1, key="route_del_in")
            _rdok = st.form_submit_button("✖️ امسح المحطة", use_container_width=True)
        if _rdok and _rdel and int(_rdel) >= 1:
            _bef = len(_rt)
            _newr = remove_route_stop(_rt, int(_rdel) - 1)
            if len(_newr) < _bef:
                st.session_state["mydata_routes"] = _newr
                st.success("اتمسحت المحطة.")
                st.rerun()
            else:
                st.warning("الرقم ده مش موجود في الجدول.")
    else:
        st.info("مفيش خطوط متعرفة لسه — ضيف أول محطة من الفورم اللي فوق.")


    st.subheader("📦 تجهيز وصرف الطلبات")
    st.caption("من فاتورة بيع مسجلة بتعمل إذن تجهيز بسطورها، وبعدين بتحركه خطوة خطوة: قيد التجهيز ثم خرج للتسليم ثم اتسلّم. تسجيل التسليم محتاج اسم المستلم وتوقيع نصي. بيتحفظ في ملف بياناتي المحدّث.")
    _inv_d = fix_sales_inv(st.session_state.get("mydata_sales_inv"))
    if _inv_d.empty:
        st.info("مفيش فواتير بيع مسجلة لسه — سجّل فاتورة من صفحة البيع الأول وبعدين اعمل إذن التجهيز منها.")
    else:
        _invnos_d = sorted(_inv_d["رقم الفاتورة"].astype(str).str.strip().unique())
        with st.form("dispatch_add_form", clear_on_submit=True):
            _dinv = st.selectbox("رقم الفاتورة", _invnos_d, key="dispatch_inv_in")
            _dnote = st.text_input("ملاحظات (اختياري)", key="dispatch_note_in")
            _dsub = st.form_submit_button("➕ إنشاء إذن تجهيز", use_container_width=True, type="primary")
        if _dsub:
            _newd, _dno = create_dispatch(st.session_state.get("mydata_dispatch"), _inv_d, _dinv, notes=_dnote)
            if not _dno:
                st.warning("الفاتورة دي مفيهاش سطور — مفيش إذن اتعمل.")
            else:
                st.session_state["mydata_dispatch"] = _newd
                st.success(f"اتعمل إذن تجهيز رقم {_dno} للفاتورة {_dinv} — حالته قيد التجهيز.")
                st.rerun()
    _dp = fix_dispatch(st.session_state.get("mydata_dispatch"))
    if not _dp.empty:
        st.table(_dp)
        _stk_d = st.session_state.get("mydata_stock")
        for _, _dr in _dp.iterrows():
            if _dr["الحالة"] == "اتسلّم":
                continue
            with st.expander(f"إذن {_dr['رقم الإذن']} — فاتورة {_dr['رقم الفاتورة']} ({_dr['العميل']}) — {_dr['الحالة']}"):
                _pl = dispatch_pick_lines(_inv_d, _dr["رقم الفاتورة"])
                if len(_pl):
                    _pl = _pl.copy()
                    if _stk_d is not None and hasattr(_stk_d, "columns") and "الموقع" in _stk_d.columns:
                        _locm = {str(r["الصنف"]).strip(): str(r.get("الموقع") or "").strip() for _, r in _stk_d.iterrows()}
                        _pl["الموقع"] = _pl["الصنف"].apply(lambda x: _locm.get(str(x).strip(), ""))
                    st.caption("سطور التجهيز (الموقع من شيت المخزون لو متسجل):")
                    st.table(_pl)
                if _dr["الحالة"] == "قيد التجهيز":
                    with st.form(f"dsp_out_{_dr['رقم الإذن']}"):
                        _do = st.form_submit_button("🚚 سجّل خروج للتسليم", use_container_width=True, type="primary")
                    if _do:
                        _nd, _okd, _msgd = advance_dispatch(_dp, _dr["رقم الإذن"])
                        st.session_state["mydata_dispatch"] = _nd
                        if _okd:
                            st.success(_msgd)
                            st.rerun()
                        else:
                            st.warning(_msgd)
                else:
                    with st.form(f"dsp_done_{_dr['رقم الإذن']}", clear_on_submit=True):
                        _drc = st.text_input("اسم المستلم", key=f"dsp_rcv_{_dr['رقم الإذن']}")
                        _dsg = st.text_input("التوقيع النصي (المستلم يكتب اسمه بنفسه)", key=f"dsp_sig_{_dr['رقم الإذن']}")
                        _dd = st.form_submit_button("✅ سجّل التسليم", use_container_width=True, type="primary")
                    if _dd:
                        _nd, _okd, _msgd = advance_dispatch(_dp, _dr["رقم الإذن"], receiver=_drc, signature=_dsg)
                        st.session_state["mydata_dispatch"] = _nd
                        if _okd:
                            st.success(_msgd + " — وقت التسليم اتسجل تلقائي.")
                            st.rerun()
                        else:
                            st.warning(_msgd)
    else:
        st.info("مفيش أذون صرف لسه.")

    st.subheader("↩️ مرتجع عميل من إذن مسلّم")
    st.caption("العميل رجّعلك حاجة من إذن اتسلّم؟ سجّلها هنا: اختار الإذن والصنف والكمية، وقسّمها صالح يرجع للمخزون أو تالف (فاقد). الصالح بيرجع للمخزون تلقائي لو الصنف موجود في شيت المخزون، وقيمة الفاقد بتحسب من تكلفة الوحدة المسجلة. بيتحفظ في ملف بياناتي المحدّث.")
    _dp_r = fix_dispatch(st.session_state.get("mydata_dispatch"))
    _done_r = _dp_r[_dp_r["الحالة"] == "اتسلّم"] if not _dp_r.empty else _dp_r
    if _done_r.empty:
        st.info("مفيش أذون مسلّمة لسه — المرتجع بيتسجل بس من إذن وصل لحالة اتسلّم.")
    else:
        _inv_r2 = fix_sales_inv(st.session_state.get("mydata_sales_inv"))
        _cr_now = st.session_state.get("mydata_custret")
        _opts_r = [str(x) for x in _done_r["رقم الإذن"]]
        _dsp_r = st.selectbox("اختار إذن مسلّم", _opts_r, key="custret_dsp",
                              format_func=lambda x: f"إذن {x} — فاتورة {_done_r[_done_r['رقم الإذن'] == x].iloc[0]['رقم الفاتورة']} ({_done_r[_done_r['رقم الإذن'] == x].iloc[0]['العميل']})")
        _rl = returnable_lines(_inv_r2, _dp_r, _cr_now, _dsp_r)
        if _rl.empty:
            st.info("الإذن ده مفيهوش سطور قابلة للارتجاع (اترجعت كلها قبل كده).")
        else:
            st.caption("المتبقي القابل للارتجاع من الإذن ده:")
            st.table(_rl[["الصنف", "التشغيلة", "الكمية المصروفة", "المرتجع قبل كده", "المتبقي"]])
            with st.form("custret_add_form", clear_on_submit=True):
                _rit = st.selectbox("الصنف", range(len(_rl)), key="custret_item",
                                    format_func=lambda i: f"{_rl.iloc[i]['الصنف']}" + (f" (تشغيلة {_rl.iloc[i]['التشغيلة']})" if str(_rl.iloc[i]['التشغيلة']).strip() else "") + f" — متبقي {_rl.iloc[i]['المتبقي']:g}")
                _rq = st.number_input("الكمية المرتجعة", min_value=0.0, value=0.0, step=1.0, key="custret_qty")
                _rc1, _rc2 = st.columns(2)
                _rg = _rc1.number_input("صالح يرجع للمخزون", min_value=0.0, value=0.0, step=1.0, key="custret_good")
                _rb = _rc2.number_input("تالف (فاقد)", min_value=0.0, value=0.0, step=1.0, key="custret_bad")
                _rr = st.text_input("سبب المرتجع", key="custret_reason")
                _rgo = st.form_submit_button("↩️ سجّل المرتجع", use_container_width=True, type="primary")
            if _rgo:
                _ln_r = _rl.iloc[int(_rit)]
                _newr, _rno, _rerrs = create_custreturn(_cr_now, _inv_r2, _dp_r, _dsp_r,
                    [{"الصنف": _ln_r["الصنف"], "التشغيلة": _ln_r["التشغيلة"], "الكمية": float(_rq),
                      "صالح": float(_rg), "تالف": float(_rb), "السبب": _rr}])
                if _rerrs:
                    st.warning("، ".join(_rerrs))
                else:
                    st.session_state["mydata_custret"] = _newr
                    _msg_r = f"اتسجل مرتجع رقم {_rno}."
                    if float(_rg) > 0:
                        _msg_r += f" الكمية الصالحة ({float(_rg):g}) بقت «تحت فحص الجودة» — مش متاحة للبيع ولا الصرف لحد ما يتسجل قرار إفراج من قسم إفراج الجودة تحت."
                    _row_r = _newr[_newr["رقم المرتجع"] == str(_rno)].iloc[0]
                    if float(_rb) > 0:
                        _lv = _row_r["قيمة الفاقد"]
                        _msg_r += f" قيمة الفاقد: {float(_lv):,.2f} ج.م." if pd.notna(_lv) else " قيمة الفاقد مش محسوبة: تكلفة الوحدة مش مسجلة في الفاتورة."
                    st.success(_msg_r)
                    st.rerun()
    _cr_show = fix_custreturns(st.session_state.get("mydata_custret"))
    if not _cr_show.empty:
        st.markdown("**سجل مرتجعات العملاء:**")
        st.table(_cr_show)
        _bad_rows = _cr_show[_cr_show["تالف (فاقد)"].fillna(0) > 0]
        if not _bad_rows.empty:
            _lv_known = _bad_rows["قيمة الفاقد"].dropna()
            _lv_unknown = int(_bad_rows["قيمة الفاقد"].isna().sum())
            _cap = f"إجمالي قيمة الفاقد المحسوبة: {float(_lv_known.sum()):,.2f} ج.م"
            if _lv_unknown:
                _cap += f" — وفيه {_lv_unknown} سطر تالف من غير تكلفة مسجلة، قيمتهم مش محسوبة (فشل مغلق)."
            else:
                _cap += "."
            st.caption(_cap)

    st.subheader("✅ إفراج الجودة لمرتجع تحت الفحص")
    st.caption("الكمية الصالحة اللي رجعت من العملاء مش بترجع متاحة للبيع تلقائي: بتفضل «تحت فحص الجودة» لحد قرار موثّق (إفراج للمخزون أو رفض وإعدام) باسم المسؤول والتعليل، وبيتسجل في شيت إفراجات الجودة في ملف بياناتي. القرار المسجل مش بيترجع فيه.")
    _pend_q = pending_return_releases(st.session_state.get("mydata_custret"), st.session_state.get("mydata_qrel"))
    if _pend_q.empty:
        st.caption("مفيش كميات صالحة مستنية قرار جودة دلوقتي.")
    else:
        _pq1 = st.selectbox("اختار المرتجع تحت الفحص", range(len(_pend_q)), key="qrel_pick",
                            format_func=lambda i: f"مرتجع {_pend_q.iloc[i]['رقم المرتجع']} — {_pend_q.iloc[i]['الصنف']} — صالح {_pend_q.iloc[i]['الصالح تحت الفحص']:g} — {_pend_q.iloc[i]['سبب المرتجع']}")
        _prow = _pend_q.iloc[int(_pq1)]
        _pq2 = st.radio("قرار الجودة", ["إفراج للمخزون", "رفض وإعدام"], key="qrel_dec", horizontal=True)
        _pq3 = st.text_input("اسم المسؤول عن قرار الجودة", key="qrel_by")
        _pq4 = st.text_input("تعليل القرار (مثلا بيانات الثبات أو نتيجة الفحص)", key="qrel_why")
        if st.button("💾 سجّل قرار الجودة", use_container_width=True, key="qrel_save", help="يسجّل قرار الجودة (قبول أو رفض) قبل أي تأثير على المخزون"):
            # v178: التسجيل والتحقق أولا (فشل مغلق)، وبعد نجاحهما بس يتغير المخزون —
            # محاولة مرفوضة (مسؤول/تعليل ناقصين) ما كانتش المفروض ترجّع الكمية.
            _nq, _errs_q = record_quality_release(st.session_state.get("mydata_qrel"), "مرتجع عميل",
                str(_prow["رقم المرتجع"]), _prow["الصنف"], _prow["التشغيلة"], float(_prow["الصالح تحت الفحص"]),
                _pq2, _pq3, _pq4)
            if not _errs_q and _pq2 == "إفراج للمخزون":
                _stk_q = st.session_state.get("mydata_stock")
                _nsq, _addedq = apply_return_to_stock(_stk_q, _prow["الصنف"], _prow["التشغيلة"], float(_prow["الصالح تحت الفحص"]))
                if not _addedq:
                    _errs_q.append("مقدرناش نرجّع الكمية للمخزون: الصنف مش موجود في شيت المخزون أو كميته الحالية مش مسجلة. ضيفه للمخزون الأول وبعدين افرج — القرار ماتسجلش.")
                else:
                    st.session_state["mydata_stock"] = _nsq
                    st.session_state.pop("_stock_df_cache", None)
            if not _errs_q:
                st.session_state["mydata_qrel"] = _nq
                st.session_state["md_salt"] = st.session_state.get("md_salt", 0) + 1
            if _errs_q:
                st.warning("، ".join(_errs_q))
            else:
                if _pq2 == "إفراج للمخزون":
                    st.success(f"اتفرج عن {_prow['الصالح تحت الفحص']:g} من «{_prow['الصنف']}» ورجعت للمخزون المتاح، والقرار اتسجل باسم {_pq3.strip()}.")
                else:
                    st.warning(f"اتسجل رفض وإعدام {_prow['الصالح تحت الفحص']:g} من «{_prow['الصنف']}» — مبقتش متاحة للبيع، والقرار اتسجل باسم {_pq3.strip()}.")
                st.rerun()
    _qdone = fix_qrel(st.session_state.get("mydata_qrel"))
    if not _qdone.empty:
        st.markdown("**سجل قرارات الجودة:**")
        st.table(_qdone[::-1].head(10))

    st.subheader("📊 مؤشرات اللوجستيك")
    st.caption("أرقام مجمعة من أذون الصرف ومرتجعات العملاء ورحلات التوزيع المسجلة عندك بس. اللي مالوش بيانات بيظهر «مش محسوب»، مفيش تخمين.")
    _lm = logistics_metrics(st.session_state.get("mydata_sales_inv"), st.session_state.get("mydata_dispatch"),
                            st.session_state.get("mydata_custret"), st.session_state.get("mydata_trips"))
    if _lm["dsp_total"] == 0 and _lm["ret_count"] == 0 and _lm["trip_count"] == 0:
        st.info("لسه مفيش أذون ولا مرتجعات ولا رحلات مسجلة — المؤشرات بتتجمع من شغلك في صفحة التوزيع.")
    else:
        _g1, _g2, _g3, _g4 = st.columns(4)
        _g1.metric("عدد الأذون", _lm["dsp_total"], help="كل أذون الصرف المسجلة، مهما كانت حالتها")
        _g2.metric("نسبة التسليم", f"{_lm['dsp_rate']*100:.0f}%" if _lm["dsp_rate"] is not None else "مش محسوب",
                   help="الأذون اللي وصلت لحالة اتسلّم من كل الأذون")
        _g3.metric("عدد المرتجعات", _lm["ret_count"], help="سطور مرتجعات العملاء المسجلة")
        _g4.metric("نسبة الارتجاع", f"{_lm['ret_rate']*100:.1f}%" if _lm["ret_rate"] is not None else "مش محسوب",
                   help="الكمية المرتجعة من إجمالي الكمية المصروفة في فواتير الأذون المسلّمة")
        _h1, _h2, _h3, _h4 = st.columns(4)
        _h1.metric("الكمية المرتجعة", f"{_lm['ret_qty']:g}")
        _h2.metric("التالف (فاقد)", f"{_lm['ret_bad']:g}")
        _h3.metric("قيمة الفاقد", f"{_lm['ret_loss']:,.2f} ج.م" if _lm["ret_loss"] is not None else "مش محسوبة",
                   help="تالف × تكلفة الوحدة المسجلة؛ السطر اللي مالوش تكلفة مش بيتدخل")
        _h4.metric("رحلات التوزيع", _lm["trip_count"])
        _cap_g = f"حالة الأذون: قيد التجهيز {_lm['dsp_pending']} · خرج للتسليم {_lm['dsp_out']} · اتسلّم {_lm['dsp_done']}."
        if _lm["ret_loss_unknown"]:
            _cap_g += f" وفيه {_lm['ret_loss_unknown']} سطر تالف من غير تكلفة مسجلة، قيمتهم مش محسوبة (فشل مغلق)."
        if _lm["trip_km"] is not None:
            _cap_g += f" الرحلات: إجمالي {_lm['trip_km']:g} كم"
            if _lm["trip_cost"] is not None:
                _cap_g += f" بتكاليف {_lm['trip_cost']:,.2f} ج.م"
            if _lm["trip_profit"] is not None:
                _cap_g += f" وصافي ربح {_lm['trip_profit']:,.2f} ج.م"
            _cap_g += "."
        st.caption(_cap_g)

    st.subheader("📈 تقارير البيع")
    st.caption("أرقام مجمعة من فواتير البيع المسجلة عندك بس. مفيش تخمين: السطر اللي مالوش تكلفة مسجلة مش بيتدخل في الربح خالص.")
    _inv_r = fix_sales_inv(st.session_state.get("mydata_sales_inv"))
    if _inv_r.empty:
        st.info("مفيش فواتير بيع مسجلة لسه — سجّل فواتيرك من صفحة البيع وهتظهر التقارير هنا.")
    else:
        _n_r, _rev_r, _prof_r, _noc_r = sales_totals(_inv_r)
        _m1, _m2, _m3 = st.columns(3)
        _m1.metric("عدد الفواتير", _n_r)
        _m2.metric("إجمالي البيع (ج.م)", f"{_rev_r:,.2f}")
        _m3.metric("الربح (ج.م)", f"{_prof_r:,.2f}" if _prof_r is not None else "غير محسوب")
        if _noc_r:
            st.caption(f"تنبيه: {_noc_r} سطر فاتورة مالهمش تكلفة مسجلة، فالربح محسوب من غيرهم (فشل مغلق).")
        st.markdown("**حسب القناة:**")
        st.table(sales_by_channel(_inv_r))
        st.markdown("**حسب العميل (الأعلى بيعا الأول):**")
        st.table(sales_by_customer(_inv_r).head(15))
        st.markdown("**أكتر الأصناف بيعا بالكمية:**")
        st.table(sales_top_items(_inv_r, n=10))

if _page == "accounts":
    page_chip("👥", "الحسابات والاشتراكات", "مستخدمين وباقات - للأدمن", "#7c3aed", "#db2777")
    if not st.session_state.get("admin_ok"):
        st.warning("🔐️ الصفحة دي للأدمن بس — اكتب كلمة سر الأدمن علشان تكمل.")
        with st.form("admin_gate_inline"):
            _ap2 = st.text_input("كلمة سر الأدمن", type="password", key="admin_pw_inline")
            _ag2 = st.form_submit_button("دخول", use_container_width=True, type="primary")
        if _ag2:
            if _app_pw and _ap2 == _app_pw:
                _ah_ = admin_hash(_ap2)
                try:
                    _bu_, _bk_ = sb_config(st.secrets.get)
                    if _bu_:
                        admin_bootstrap(_bu_, _bk_, _ah_)
                except Exception:
                    pass
                st.session_state["admin_h"] = _ah_
                st.session_state["admin_ok"] = True
                st.rerun()
            else:
                st.error("كلمة سر الأدمن غلط.")
        st.stop()
    _sb_url, _sb_key = sb_config(st.secrets.get)
    if _sb_url:
        st.caption("☁️ متصل بقاعدة بيانات سحابية مجانية (Supabase): الحسابات محفوظة ومش بتتمسح مع إعادة التشغيل. الباسوردات بتتخزن مشفّرة (مش نص)، والوصول مقفول بمفتاح السيرفر بس (RLS).")
        # v72: القايمة بتتحدّث من السحابة كل ما الصفحة تتفتح — مفيش قايمة قديمة بتتعرض بالغلط.
        _rs, _re = accounts_remote_load(_sb_url, _sb_key, st.session_state.get("admin_h"))
        if _rs is None:
            if "acc_store" not in st.session_state or st.session_state.get("acc_src") == "cloud":
                st.session_state["acc_store"] = accounts_new_store()
                st.session_state["acc_src"] = "local"
            st.error("قاعدة البيانات السحابية مش راددة: " + _re + " القايمة المعروضة آخر نسخة اتشافت، وأي تعديل هيفضل محلي لحد ما السحابة ترجع.")
        else:
            st.session_state["acc_store"] = _rs
            st.session_state["acc_src"] = "cloud"
        if st.session_state.get("acc_src") == "cloud" and st.button("🔄 حدّث القايمة من السحابة", key="acc_refresh", help="يجيب أحدث قائمة حسابات من السيرفر"):
            _rs, _re = accounts_remote_load(_sb_url, _sb_key, st.session_state.get("admin_h"))
            if _rs is not None:
                st.session_state["acc_store"] = _rs
                st.success("اتحدّثت.")
            else:
                st.error(_re)
            st.rerun()
    else:
        st.caption("وضع محلي تجريبي: الحسابات اللي هتعملها هنا بتتحفظ في الجلسة بس وتتمسح مع إعادة تشغيل التطبيق. لما قاعدة البيانات السحابية المجانية تتربط، كل عميل هيبقى ليه حسابه وبياناته منفصلة ومحفوظة. الباسوردات بتتخزن مشفّرة (مش نص)، ومفيش أي حاجة بتتبعت بره.")
        if "acc_store" not in st.session_state:
            st.session_state["acc_store"] = accounts_new_store()
        st.session_state["acc_src"] = "local"
    _store = st.session_state["acc_store"]
    def _acc_sync(_u):
        """يرفع التعديل للسحابة لو متصلين؛ يوضح لو الحفظ السحابي فشل."""
        if st.session_state.get("acc_src") == "cloud" and _sb_url:
            _ok2, _e2 = accounts_remote_upsert(_sb_url, _sb_key, st.session_state.get("admin_h"), _u, _store)
            if not _ok2:
                st.warning("اتحفظ محليًا بس — السحابة: " + _e2)
    _tab1, _tab2, _tab3, _tab4 = st.tabs(["👥 المستخدمين", "➕ حساب جديد", "🔑 دخول / نسيت كلمة السر", "💡 مساعد الأدمن"])
    st.caption("ℹ️ تبويبات الأدمن: إدارة المستخدمين، إضافة حساب، استرجاع كلمة سر، مساعد الأدمن بالذكاء الاصطناعي.")
    with _tab1:
        _rows = list_users(_store)
        if not _rows:
            st.info("مفيش حسابات لسه — اعمل أول حساب من تبويب «حساب جديد».")
        else:
            st.caption(_TBL_HINT)
            st.dataframe(pd.DataFrame(_rows), use_container_width=True, hide_index=True)
            _rq = _store.get("reset_requests", [])
            if _rq:
                st.warning("طلبات إعادة تعيين كلمة سر مفتوحة: " + "، ".join("@" + r["username"] for r in _rq))
            _us = list(_store["users"].keys())
            _sel = st.selectbox("اختار حساب تعدّل عليه:", _us, key="acc_sel")
            _rec = _store["users"][_sel]
            _a1, _a2, _a3, _a4 = st.columns(4)
            with _a1:
                if _rec.get("enabled"):
                    if st.button("⛔ عطّل", key="acc_dis", use_container_width=True, help="يوقف الحساب مؤقتًا"):
                        set_enabled(_store, _sel, False); _acc_sync(_sel); st.rerun()
                else:
                    if st.button("✅ فعّل", key="acc_ena", use_container_width=True, help="يعيد تفعيل الحساب"):
                        set_enabled(_store, _sel, True); _acc_sync(_sel); st.rerun()
            with _a2:
                _np = st.text_input("كلمة سر جديدة", key="acc_newpw", type="password")
                if st.button("🔑 غيّر كلمة السر", key="acc_rst", use_container_width=True, help="يغيّر كلمة سر الحساب") and _np:
                    _ok, _m = reset_password(_store, _sel, _np)
                    (st.success if _ok else st.error)(_m)
                    if _ok: _acc_sync(_sel)
            with _a3:
                _dy = st.number_input("مدة الاشتراك (يوم)", min_value=0, value=30, key="acc_days",
                                      help="0 = اشتراك مفتوح من غير تاريخ انتهاء")
                if st.button("📅 حدّد المدة", key="acc_exp", use_container_width=True, help="يحدد مدة اشتراك الحساب"):
                    set_expiry(_store, _sel, int(_dy) or None); _acc_sync(_sel); st.success("اتحدّثت."); st.rerun()
            with _a4:
                _pl = st.selectbox("الباقة", list(PLANS.keys()), format_func=lambda k: PLANS[k],
                                   index=0 if _rec.get("plan") == "free" else 1, key="acc_plan")
                if st.button("💳 حدّث الباقة", key="acc_pl", use_container_width=True, help="يحدّث باقة الحساب"):
                    set_plan(_store, _sel, _pl); _acc_sync(_sel); st.success("اتحدّثت."); st.rerun()
    with _tab2:
        with st.form("acc_create"):
            _nm = st.text_input("اسم العميل")
            _un = st.text_input("اسم المستخدم (إنجليزي، من غير مسافات)")
            _pw = st.text_input("كلمة سر أولية", type="password")
            _sc = st.selectbox("القطاع", list(SECTORS.keys()), format_func=lambda k: SECTORS[k])
            _p2 = st.selectbox("الباقة", list(PLANS.keys()), format_func=lambda k: PLANS[k])
            _d2 = st.number_input("مدة الاشتراك بالأيام (0 = مفتوح)", min_value=0, value=30)
            if st.form_submit_button("➕ اعمل الحساب", use_container_width=True, type="primary"):
                _ok, _m = create_user(_store, _un, _nm, _pw, sector=_sc, plan=_p2, days=int(_d2) or None)
                (st.success if _ok else st.error)(_m)
                if _ok: _acc_sync((_un or "").strip().lower())
    with _tab4:
        _ast = _store
        _demo = False
        if len(_store.get("users", {})) < ADMIN_K:
            st.warning(ADMIN_INSUFFICIENT)
            _demo = st.toggle("⚗ اعرض ديمو تجريبي (بيانات مصنوعة، مش حساباتك)", key="admin_demo_on")
            if _demo:
                _ast = admin_demo_store()
                st.info("⚗ دي بيانات تجريبية مصنوعة لعرض شكل المساعد بس.")
        _ins = admin_insights(_ast)
        st.caption("🔒 " + _ins["privacy"])
        if not _ins["insufficient"]:
            st.markdown("### 📋 ملخص النهارده")
            st.code(admin_briefing(_ins), language=None)
            _m1, _m2, _m3 = st.columns(3)
            _m1.metric("شغال من الإجمالي", f"{_ins['active']} / {_ins['total']}")
            _m2.metric("مدفوع من الإجمالي", f"{_ins['paid']} / {_ins['total']}")
            _m3.metric("جديد 7 أيام", admin_k(_ins["new7"]))
            st.markdown("### ⚠️ تنبيهات")
            for _s, _t, _a in _ins["alerts"] or [("-", "مفيش تنبيهات دلوقتي.", "")]:
                st.markdown(f"- **{_s}**: {_t}. {_a}")
            st.markdown("### 📈 تسجيلات آخر 4 أسابيع")
            st.bar_chart(pd.DataFrame({"تسجيلات": _ins["weekly_signups"]}, index=["قبل 4 أسابيع", "قبل 3", "قبل 2", "الأسبوع ده"]))
            st.caption(_ins["forecast_label"])
        st.markdown("### 🎯 قرار الصبح")
        _db = admin_decision_brief(_ast)
        st.success("**الإجراء:** " + _db["action"])
        st.markdown("- دليل 1: " + _db["evidence"][0] + "\n- دليل 2: " + _db["evidence"][1] + "\n- المكسب: " + _db["upside"] + "\n- المخاطرة: " + _db["risk"] + "\n- الفحص الجاي: " + _db["next_check"])
        st.caption(_db["label"])
        st.markdown("### 📶 قمع التفعيل (من المتقاس بس)")
        _fn = admin_funnel(_ast)
        st.caption(_TBL_HINT)
        st.dataframe(pd.DataFrame(_fn["rows"]), use_container_width=True, hide_index=True)
        st.caption("مش متقاس: " + "، ".join(_fn["not_measured"]) + ". " + _fn["caveat"])
        st.markdown("### 💰 صندوق التسعير (افتراضي، جنيه مصري فقط)")
        _pc1, _pc2, _pc3, _pc4 = st.columns(4)
        _pp = _pc1.number_input("سعر الباقة الشهري (ج.م)", min_value=0.0, value=500.0, step=50.0, key="px_price")
        _pb = _pc2.number_input("عدد الحسابات المفترض", min_value=0, value=10, step=1, key="px_base")
        _pcv = _pc3.number_input("نسبة اللي يدفعوا % (افتراض)", min_value=0.0, max_value=100.0, value=20.0, step=5.0, key="px_conv")
        _pk = _pc4.number_input("تكلفة شهرية (ج.م)", min_value=0.0, value=0.0, step=50.0, key="px_cost")
        _px = pricing_sandbox(_pp, _pb, _pcv, _pk)
        if _px is None:
            st.warning("المدخلات مش صالحة (السعر لازم أكبر من صفر).")
        else:
            st.info(f"افتراضي: {_px['payers']} دافع × {_pp:g} ج.م = {_px['monthly_revenue']:g} ج.م شهريًا، الصافي {_px['net']:g} ج.م، نقطة التعادل {_px['break_even_payers']} دافع. {_px['note']}")
        st.markdown("### ✚ صحة الحسابات (شرائح مجمّعة، تقدير)")
        st.caption(_TBL_HINT)
        st.dataframe(pd.DataFrame(admin_health_summary(_ast)), use_container_width=True, hide_index=True)
        st.markdown("### 📅️ خطة الأسبوع")
        st.caption(_TBL_HINT)
        st.dataframe(pd.DataFrame(admin_week_plan(_ast)), use_container_width=True, hide_index=True)
        st.markdown("### 🔎 شذوذ")
        for _an in admin_anomalies(_ast):
            st.markdown("- " + _an)
        st.download_button("⬇️ نزّل الملخص والخطة (نص مجمّع)", admin_export_text(_ast).encode("utf-8"), file_name="ملخص_الأدمن.txt", mime="text/plain", key="admin_dl", help="يحمّل ملخص وخطة العمل كملف نصي")
        if not _ins["insufficient"]:
            st.markdown("### ✉️ مسودات عامة (مراجعة وإرسال منك)")
            for _k2, _v in _ins["drafts"].items():
                with st.expander(_k2):
                    st.code(_v, language=None)
        st.markdown("### 💬 اسأل المساعد (أرقام مجمّعة بس)")
        _aq = st.text_input("اكتب سؤالك (ملخص، تنبيهات، نمو، باقات، خمول، خطة، شذوذ، صحة، مسودات، أفكار)", key="admin_ai_q")
        _ai_on = st.toggle("💡 تحليل بالذكاء الاصطناعي (بيبعت أرقام مجمّعة بس)", key="admin_ai_on")
        if _aq:
            if _ai_on:
                _gk_a = (st.secrets.get("GROQ_API_KEY") or "") if hasattr(st, "secrets") else ""
                _okk, _rep, _used = admin_agent_ask(_ins, _ast, _aq, _gk_a)
                if not _okk and not _used and "ما خلّصش" not in _rep:
                    _okk, _rep = admin_ai_ask(_ins, _aq, _gk_a)
                    _used = []
                if _okk:
                    st.success(_rep)
                    if _used:
                        st.caption("🔧 الأدوات اللي المساعد نادى عليها (قراءة بس، أرقام مجمّعة): " + "، ".join(dict.fromkeys(_used)))
                else:
                    st.warning(_rep + " دي إجابة القواعد:")
                    st.info(admin_ask(_ins, _aq, _ast))
            else:
                st.info(admin_ask(_ins, _aq, _ast))
        st.caption("وضع القواعد مجاني ومحلي. وضع الذكاء الاصطناعي بيبعت لـ Groq ملخص أرقام مجمّعة بس (العدّادات أقل من 10 متخفية، مفيش أسماء ولا ملفات ولا طلبات حد، والسؤال بيتنضّف من إيميلات وأرقام) وبيشتغل على خطوات: بينادي بنفسه على أدوات قراءة مجمّعة (ملخص، تنبيهات، نمو، خمول، قمع، خطة، شذوذ، مسودات) لحد 4 خطوات وبعدين يرد بتحليل واقتراحات. اللي ذاتي: اختيار الأدوات وترتيب الخطوات والتحليل. اللي مش ذاتي: أي تنفيذ، مفيش تغيير باقات ولا إرسال ولا تعطيل، ده بإيدك.")
    with _tab3:
        st.caption("دخول شغال على نفس قاعدة الحسابات، وطلب إعادة التعيين بيظهر للأدمن في تبويب «المستخدمين» (مفيش إيميل أوتوماتيك لسه).")
        with st.form("acc_login"):
            _lu = st.text_input("اسم المستخدم", key="acc_lu")
            _lp = st.text_input("كلمة السر", key="acc_lp", type="password")
            _lb = st.form_submit_button("🔑 دخول", use_container_width=True)
        if _lb:
            _ok, _r = verify_login(_store, _lu, _lp)
            if _ok and st.session_state.get("acc_src") == "cloud": _acc_sync((_lu or "").strip().lower())
            if _ok:
                st.success(f"أهلًا {_r['name']}! القطاع: {SECTORS.get(_r.get('sector'), '')} · الباقة: {PLANS.get(_r.get('plan'), '')} · ينتهي: {_r.get('expires') or 'مفتوح'}")
            else:
                st.error(_r)
        if st.button("🆘 نسيت كلمة السر — ابعت طلب للأدمن", key="acc_forgot", use_container_width=True, help="يبعت طلب إعادة تعيين كلمة السر للأدمن") and st.session_state.get("acc_lu"):
            if request_password_reset(_store, st.session_state["acc_lu"]):
                _acc_sync(st.session_state["acc_lu"])
                st.success("الطلب وصل للأدمن — هيغيّرهولك من تبويب «المستخدمين».")
            else:
                st.success("لو الحساب موجود، الطلب وصل للأدمن.")

if _page == "download":
    page_chip("⬇️", "تحميل بياناتك", "حمّل بياناتي.xlsx المحدّث", "#475569", "#94a3b8")
    think_ahead(page="download")
    def _pub_out():
        """أسعار الجمهور sheet for download, with per-company estimated pharmacy price
    columns refreshed from the current learned bases (estimates, marked as such)."""
        _p = st.session_state.get("mydata_public")
        if _p is None or not len(_p): return _p
        _p = _p.copy()
        _idf4 = st.session_state.get("mydata_item_disc")
        _p["سعر الصيدلي التقديري (متعلم)"] = _p.apply(lambda r: est_pharmacy_price(r["سعر الجمهور"], item_base(r["الصنف"], _idf4)), axis=1)
        def _g4(r):
            if item_base(r["الصنف"], _idf4) is not None: return None
            return est_pharmacy_price(r["سعر الجمهور"], company_median_base(r["الشركة"], _idf4))
        _p["تخمين تقريبي (متوسط الشركة)"] = _p.apply(_g4, axis=1)
        return _p

    st.subheader("حمّل بياناتك المحدّثة")
    st.caption("ده الملف اللي ترفعه في أول المرة الجاية: فيه الروابط وسجل الأسعار وخصومات الأصناف والموردين وإعداداتك زي ما هي دلوقتي" + ("، ومعاهم قايمة أسعار الجمهور الرسمية." if st.session_state.get("mydata_public") is not None else "."))
    _dl = _mydata_dl_bytes()
    st.download_button("حمّل بياناتي.xlsx المحدّث (خزّنه عندك)", _dl, "بياناتي.xlsx", help="يحمّل ملف بياناتك المحدّث — خزّنه على جهازك")
    st.markdown("---")
    st.subheader("💻 بتشتغل من الكمبيوتر؟")
    st.caption("أسهل طريقة تفتح بيها التطبيق من الويندوز من غير أي تنصيب: حمّل ملف الاختصار ده على سطح المكتب، وبعدين أي وقت تدوس عليه مرتين هيفتح التطبيق في المتصفح على طول (هيسألك كلمة سر التطبيق بس). التطبيق أونلاين وبيتحدّث لوحده — مش هتحتاج تحمّل نسخة تاني أبد.")
    _url = "[InternetShortcut]\nURL=https://settings-ah7vk2ocovismrnuswjnbp.streamlit.app/\n"
    st.download_button("🖥️ حمّل اختصار سطح المكتب (دبل-كليك ويفتح التطبيق)", _url, "مساعد الصيدلي.url", help="يحمّل اختصار على سطح المكتب يفتح التطبيق بدبل-كليك")

if st.session_state.get("admin_ok") or ("v" in st.query_params):
    st.caption(f"نسخة 187 · Streamlit {st.__version__}")
