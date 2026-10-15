<style>
 * {
 direction: rtl;
 text-align: right;
 }

 h1, h2, h3, h4, h5, h6,
 p, li, ul, ol, blockquote,
 table, thead, tbody, tr, th, td,
 hr, strong, em, a, span, div {
 direction: rtl;
 text-align: right;
 }

 code, pre, kbd, samp {
 direction: ltr;
 text-align: left;
 unicode-bidi: isolate;
 }

 blockquote {
 border-right: 4px solid #ccc;
 border-left: none;
 padding-right: 1em;
 padding-left: 0;
 }
</style>

# ۱۷. JIT Compilation: Tiered، C1/C2، Inlining و Deopt

**هدف یادگیری:** بفهمید چرا برنامه بعد از چند دقیقه سریع‌تر می‌شود و چرا گاهی ناگهان به تفسیر برمی‌گردد.

**پیش‌نیاز:** [فصل ۱۶](16-locks-internals-monitors-synchronized-aqs.md)، Interpreter در [فصل ۳](03-from-source-to-execution-javac-classfile-interpreter.md)

**خروجی پایان فصل:** Tiered Compilation را شرح دهید، نقش Profile را بگویید، و Deoptimization را به یک سناریوی واقعی وصل کنید.

---

## ۱۷.۱ چرا JIT؟

Bytecode قابل‌حمل است ولی نه لزوماً سریع‌ترین شکل برای CPU. JIT:

1. متدهای داغ را پیدا می‌کند (Invocation / Loop counter)
2. با Profile (شاخه‌ها، تایپ Receiver) کد ماشین تخصصی می‌سازد
3. در Code Cache نگه می‌دارد

نتیجه: Peak Performance بالا، با هزینهٔ Warm-up و مصرف CPU کامپایل.

## ۱۷.۲ Tiered Compilation

مدل رایج HotSpot:

| سطح | تقریباً چه؟ | هدف |
|-----|-------------|------|
| ۰ | Interpreter | استارت سریع + جمع Profile |
| ۱–۳ | C1 (Client Compiler) با درجات Profile | سریع کامپایل، خوبِ کافی |
| ۴ | C2 (Server Compiler) | بهینه‌سازی سنگین برای متدهای خیلی داغ |

C1 زودتر کد می‌دهد؛ C2 دیرتر ولی قوی‌تر. این تعادل استارت و Throughput را بهتر از «فقط C2» می‌کند.

## ۱۷.۳ Inlining

قرار دادن کالبد در محل Caller برای حذف هزینهٔ Call و باز کردن بهینه‌سازی بین‌روشی.

چه چیز Inline می‌شود؟ متدهای کوچک و داغ؛ چه چیز نه؟ خیلی بزرگ، polymorphic بیش‌ازحد، یا Native.

`compile -XX:+PrintCompilation` و ابزارهای پیشرفته‌تر (HSDIS، JITWatch) برای دیدن تصمیم‌ها — در تمرین، نه Production شلوغ.

## ۱۷.۴ Speculation و Deoptimization

JIT فرض می‌کند مثلاً Receiver همیشه نوع `ArrayList` است و کد تخصصی می‌سازد. اگر بعداً `LinkedList` بیاید:

- **Deoptimization (Deopt):** برگشت امن به حالت کلی‌تر / Interpreter
- Uncommon Trap برای مسیرهای نادر

علائم: نوسان Latency بعد از تغییر الگوی ترافیک، یا بعد از Load کلاس جدید.

## ۱۷.۵ Code Cache پر شد

اگر Cache پر شود، Compile ممکن است متوقف شود → Performance سقف می‌خورد. متریک و اندازه را در سرویس‌های بزرگ پایش کنید (`-XX:ReservedCodeCacheSize`).

## ۱۷.۶ Warm-up در بنچمارک

اشتباه کلاسیک: بنچمارک بدون Warm-up یا با `-Xint` (فقط Interpreter). برای اندازه‌گیری جدی:

- JMH
- یا حداقل دورهٔ گرم‌کردن + ثبات GC

## ۱۷.۷ پرچم‌های آموزشی (نه کپی کور)

```bash
-XX:+PrintCompilation
-XX:+UnlockDiagnosticVMOptions -XX:+PrintInlining
-Xint          # فقط تفسیر — برای مقایسه
-Xcomp         # تلاش برای کامپایل زود — غیرواقعی برای prod
```

## ۱۷.۸ ارتباط با فصل بعد

Escape Analysis، Scalar Replacement و Intrinsicها همان «جادو»های داخل C2 هستند که تخصیص و فراخوانی را حذف می‌کنند.

---

**قبلی:** [۱۶. قفل‌ها از داخل](16-locks-internals-monitors-synchronized-aqs.md)  
**بعدی:** [۱۸. بهینه‌سازی‌های پنهان](18-hidden-optimizations-escape-analysis-intrinsics.md)
