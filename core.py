# v192: الكود الحقيقي بقى في core_v192.py، والملف ده بيعيد تصدير كل الأسماء زي ما هي
# عشان app.py يفضل زي ما هو وميلمسش ولا اسم.
import core_v192 as _impl
for _k in dir(_impl):
    if not _k.startswith("__"):
        globals()[_k] = getattr(_impl, _k)
try:
    del _k
except NameError:
    pass
