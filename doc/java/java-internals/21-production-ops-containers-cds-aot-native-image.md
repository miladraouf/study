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

# ۲۱. عملیات Production: Container، CDS، AOT و Native Image

**هدف یادگیری:** JVM را برای محیط Container و استارت سریع پیکربندی کنید و تفاوت مدل HotSpot با Native Image را بدانید.

**پیش‌نیاز:** [فصل ۲۰](20-observability-jfr-async-profiler-safepoints.md) و حافظه در [فصل ۱](01-prerequisites-process-thread-and-virtual-memory.md) و [۴](04-runtime-data-areas-heap-stack-metaspace.md)

**خروجی پایان فصل:** رابطهٔ `-Xmx` با Memory Limit را تنظیم کنید، نقش CDS را بگویید، و بگویید Native Image چه چیزی را عوض می‌کند.

---

## ۲۱.۱ JVM داخل Container

محدودیت‌های cgroup روی CPU و Memory اعمال می‌شود. نکات عملی:

- `-Xmx` را معمولاً حدود ۵۰–۷۵٪ سقف Container بگذارید تا برای Metaspace، Stack، Code Cache، Direct و Overhead جا بماند (درصد دقیق به Workload بستگی دارد).
- اگر `-Xmx` ≈ کل Limit باشد، OOM Killer بدون `OutOfMemoryError` شایع است.
- نسخه‌های جدید OpenJDK به‌طور پیش‌فرض به Container Awareness بهتر احترام می‌گذارند؛ `availableProcessors` و Heap درصدمحور را در نسخهٔ خودتان Verify کنید.

مثال فکری:

```text
Limit = 1Gi
-Xmx ≈ 512m–768m  (بسته به Direct/Threadها)
```

## ۲۱.۲ CPU و Thread Pool

اگر JVM تعداد هسته را غلط ببیند:

- ForkJoinPool / GC Parallelism بیش‌ازحد
- Context Switch زیاد

در Kubernetes، `limits.cpu` و درخواست‌ها را با رفتار JVM هم‌تراز کنید؛ گاهی صریح بودن بهتر از حدس است.

## ۲۱.۳ CDS و AppCDS

**Class Data Sharing:** آرشیو کلاس‌های ازپیش‌پردازش‌شده برای:

- استارت سریع‌تر
- صرفه‌جویی جزئی در حافظه بین فرایندها (در سناریوهای مناسب)

AppCDS اجازه می‌دهد کلاس‌های اپ هم در آرشیو باشند. مسیر دقیق تولید آرشیو در مستندات نسخهٔ JDK است؛ ایدهٔ زیرساختی مهم‌تر از حفظ فلگ است.

## ۲۱.۴ AOT در اکوسیستم OpenJDK

پروژه‌هایی برای کامپایل Ahead-of-Time محدود در اکوسیستم OpenJDK مطرح بوده‌اند؛ وضعیت و ابزار دقیق را برای نسخهٔ هدف بخوانید. ذهنیت: کاهش Warm-up در ازای انعطاف کمتر نسبت به JIT خالص.

## ۲۱.۵ GraalVM Native Image

مدل متفاوت:

- تحلیل Closed-World در Build Time
- خروجی باینری Native بدون JIT کلاسیک HotSpot (عملاً)
- استارت بسیار سریع و Footprint کمتر برای بسیاری از Microserviceها
- هزینه: Reflection/Dynamic Proxy/JNI نیاز به Config؛ Debug و Peak Optimization متفاوت؛ Build طولانی‌تر

Native Image «جاوای سریع‌تر روی همان JVM» نیست؛ **تغییر مدل اجرا** است. برای CLI و تابع‌های کوتاه‌عمر عالی؛ برای همهٔ مونولیت‌ها الزامی نیست.

## ۲۱.۶ تصویر چندلایه و JDK در Docker

- از Image رسمی Temurin/Corretto کوچک استفاده کنید (JRE-only اگر ابزار تشخیص جدا دارید).
- User غیر Root، خوانا بودن `/tmp` برای Dump، و نصب آگاهانهٔ Debug tools در Image جدا یا sidecar.
- هرگز Secret را در Layer یا Heap Dump عمومی نگذارید.

## ۲۱.۷ چک‌لیست Deploy

- [ ] Limit حافظه > `-Xmx` + سرانهٔ Native
- [ ] GC و لاگ GC در محیط جدید Validate شده
- [ ] مسیر HeapDumpOnOOM قابل‌نوشتن است
- [ ] نسخهٔ JDK بین CI و Production یکسان (یا سازگار) است
- [ ] سیاست JFR/Profiler در Incident مشخص است

---

**قبلی:** [۲۰. Observability](20-observability-jfr-async-profiler-safepoints.md)  
**بعدی:** [۲۲. آزمایشگاه عملی](22-hands-on-labs-and-expert-projects.md)
