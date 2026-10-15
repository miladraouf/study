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

# ۲۲. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مفاهیم فصل‌های قبل را با آزمایش‌های قابل‌تکرار روی ماشین خودتان تثبیت کنید.

**پیش‌نیاز:** فصل‌های ۱ تا ۲۱ — حداقل ابزارهای [۶](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md) و [۲۰](20-observability-jfr-async-profiler-safepoints.md)

**خروجی پایان فصل:** حداقل چهار آزمایش را انجام داده و برای هر کدام یک پاراگراف «مشاهده + نتیجه» نوشته باشید.

---

## ۲۲.۱ آزمایش A — OOM عمدی Heap

هدف: دیدن `OutOfMemoryError: Java heap space` و Heap Dump.

1. برنامه‌ای بنویسید که `List<byte[]>` را با آرایه‌های ۱MB پر کند.
2. با `-Xmx64m -XX:+HeapDumpOnOutOfMemoryError` اجرا کنید.
3. Dump را در MAT باز کنید و Dominator را ببینید.

سؤال: Retained Heap لیست چقدر است؟ Root چیست؟

## ۲۲.۲ آزمایش B — Thread Dump و Deadlock

1. دو Thread با دو قفل در ترتیب معکوس بنویسید تا Deadlock شود.
2. `jcmd <pid> Thread.print` بگیرید.
3. بخش deadlock و Ownerها را علامت بزنید.

سؤال: اگر یکی از قفل‌ها `ReentrantLock` باشد، State چه می‌شود؟

## ۲۲.۳ آزمایش C — خواندن Bytecode

1. یک کلاس با Lambda، یک متد synchronized، و یک try-with-resources بنویسید.
2. `javap -c -p -v` بگیرید.
3. `invokedynamic`، `monitorenter`، و Exception Table را پیدا کنید.

## ۲۲.۴ آزمایش D — نبض GC

1. برنامهٔ تخصیص‌زای کوتاه‌عمر (Objectهای موقت زیاد) بنویسید.
2. با G1 اجرا کنید: `-Xlog:gc* -Xmx256m`
3. همان را با Parallel یا ZGC (اگر در JDK شما هست) مقایسه کنید.
4. تعداد Pause و Throughput حسی را یادداشت کنید — علمی نیست ولی شهود می‌سازد.

## ۲۲.۵ آزمایش E — JFR سی ثانیه‌ای

1. یک مسیر عمداً CPU-bound و یک مسیر Lock-contention بسازید.
2. Recording بگیرید.
3. در JMC ببینید Method Sampling کدام را نشان می‌دهد.

## ۲۲.۶ آزمایش F — ClassLoader / Metaspace (سطح بالاتر)

1. در حلقه، ClassLoader سفارشی بسازید که همین کلاس را بارها Load کند و Instance نگه دارد.
2. با `-XX:MaxMetaspaceSize=64m` اجرا کنید.
3. رشد Metaspace یا OOM را مشاهده کنید؛ سپس بدون نگه داشتن Loader مقایسه کنید.

هشدار: فقط در محیط محلی؛ حلقه را محدود کنید.

## ۲۲.۷ پروژهٔ Expert ۱ — Runbook یک سرویس فرضی

برای یک API فرضی Spring/Vert.x/ساده، یک Runbook یک‌صفحه‌ای بنویسید:

- علائم Latency بالا
- ترتیب فرمان‌های `jcmd`
- معیار Escalate (مثلاً Full GC مداوم)
- محل ذخیرهٔ Dump و محرمانگی

## ۲۲.۸ پروژهٔ Expert ۲ — مقایسهٔ Container Memory

همان JAR را در Docker با:

- `--memory=512m` و `-Xmx512m`
- `--memory=512m` و `-Xmx300m`

اجرا کنید و ببینید کدام با OOM Killer می‌میرد و کدام با `OutOfMemoryError` (بسته به تخصیص Native ممکن است هر دو رفتار نشان دهند — نتیجه را مستند کنید).

## ۲۲.۹ پروژهٔ Expert ۳ — Flame Graph Allocation

با async-profiler یا معادل، Allocation profile یک اپ واقعی کوچک بگیرید و سه سایت برتر تخصیص را به کد Source وصل کنید. برای یکی از آن‌ها پیشنهاد کاهش دهید (Reuse، ساختار داده، جلوگیری از Boxing).

## ۲۲.۱۰ معیار اتمام مسیر Expert

وقتی می‌توانید بدون حدس بگویید:

«مشکل از Heap است یا Native؟ از GC است یا Lock؟ از کد ما است یا Warm-up/JIT؟»

و برای هر کدام مدرک ابزاری بیاورید — به هدف این مجموعه رسیده‌اید.

---

**قبلی:** [۲۱. عملیات Production](21-production-ops-containers-cds-aot-native-image.md)  
**بعدی:** [۲۳. مرجع، واژه‌نامه و چک‌لیست‌ها](23-reference-glossary-and-checklists.md)
