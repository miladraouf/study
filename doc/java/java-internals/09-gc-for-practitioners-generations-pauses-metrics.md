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

# ۹. GC برای برنامه‌نویس روزمره: نسل‌ها، Pause و متریک‌ها

**هدف یادگیری:** بدون ورود به Tuning عمیق، رفتار Generational GC را بفهمید و متریک درست را بخوانید.

**پیش‌نیاز:** [فصل ۸](08-stack-traces-exceptions-and-frames.md) و نواحی حافظه در [فصل ۴](04-runtime-data-areas-heap-stack-metaspace.md)

**خروجی پایان فصل:** Young/Old را توضیح دهید، Pause را از Throughput جدا کنید، و بگویید چه زمانی سراغ تغییر Collector بروید.

---

## ۹.۱ GC چه مسئله‌ای را حل می‌کند؟

برنامه‌نویس `free` نمی‌کند. GC Objectهایی را که از Roots قابل‌دسترسی نیستند جمع می‌کند.

**GC Roots** نمونه‌ها: متغیرهای محلی Threadهای زنده، static fieldها، JNI References، و برخی ساختارهای VM.

اگر Object هنوز از یک Cache static یا Session ارجاع داشته باشد، «نشتی منطقی» است — GC مقصر نیست.

## ۹.۲ فرض Generational

بیشتر Objectها زود می‌میرند (Weak Generational Hypothesis):

1. تخصیص در **Young** (Eden)
2. بازمانده‌ها به Survivor و در نهایت **Old / Tenured**
3. جمع Young ارزان‌تر و پرتکرار؛ جمع Old گران‌تر

Collectorهای مدرن (G1، ZGC، …) این ایده را با الگوریتم‌های متفاوت پیاده می‌کنند. جزئیات هر الگوریتم: [فصل ۱۴](14-gc-algorithms-serial-to-g1-zgc-shenandoah.md).

## ۹.۳ Allocation و TLAB

برای کاهش Contention، هر Thread اغلب از **TLAB** (Thread Local Allocation Buffer) تخصیص می‌دهد — سریع مثل bump-the-pointer. وقتی TLAB پر شد، یکی جدید می‌گیرد یا به مسیر مشترک می‌رود.

پس نرخ تخصیص بالا = فشار Young GC، حتی اگر «نشتی» نباشد.

## ۹.۴ Pause در برابر Throughput

| هدف | معنی | مثال نیاز |
|-----|------|-----------|
| Throughput | درصد زمان صرف کار مفید | Batch شبانه |
| Low Latency | Pauseهای کوتاه و قابل پیش‌بینی | API تعاملی |
| Footprint | حافظهٔ کمتر | sidecar کوچک |

هیچ Collectorای هر سه را همزمان بهینهٔ مطلق نمی‌کند. G1 تعادل رایج است؛ ZGC/Shenandoah برای Pause بسیار کوتاه با هزینهٔ Throughput/CPU.

## ۹.۵ متریک‌هایی که باید ببینید

- **Allocation rate**
- **GC frequency** و **Pause time** (p99 بهتر از میانگین تنها)
- **Heap occupancy after GC** — اگر بعد از Full/Major هنوز پر است، زنده زیاد دارید
- **Promotion rate** به Old

فعال‌سازی لاگ مدرن (جاوا ۹+):

```bash
java -Xlog:gc*:file=gc.log:time,uptime,level,tags ...
```

خواندن با `jstat` یا JFR مکمل است.

## ۹.۶ OutOfMemoryError: Java heap space

معنی دقیق: بعد از تلاش GC، جا برای تخصیص نیست.

قدم‌ها:

1. آیا Leak است یا Heap واقعاً کوچک است برای Working Set؟
2. Histogram / Heap Dump ([فصل ۱۳](13-memory-leaks-heap-dumps-and-common-patterns.md))
3. بعداً Tuning اندازه یا Collector — نه برعکس

## ۹.۷ چه کارهایی زود انجام ندهید؟

- خاموش کردن صریح GC یا `System.gc()` اجباری در مسیر داغ
- کپی کردن فلگ‌های Tuning از یک پست بلاگ بدون اندازه‌گیری
- افزایش کور `-Xmx` داخل Container بدون سقف cgroup

## ۹.۸ پل به فصل بعد

GC Pause با Safepoint و توقف Threadها گره خورده است. قبل از عمیق شدن در الگوریتم‌ها، Threadها را از دید JVM ببینید.

---

**قبلی:** [۸. Stack Trace](08-stack-traces-exceptions-and-frames.md)  
**بعدی:** [۱۰. Thread از دید JVM](10-threads-from-jvm-view-states-dumps-deadlocks.md)
