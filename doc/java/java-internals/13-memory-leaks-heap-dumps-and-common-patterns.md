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

# ۱۳. نشت حافظه، Heap Dump و الگوهای رایج

**هدف یادگیری:** نشت را از Working Set بزرگ جدا کنید و با Heap Dump مسیر ارجاع را تا Root پیدا کنید.

**پیش‌نیاز:** [فصل ۱۲](12-classloaders-deep-dive-and-jpms.md)، GC در [فصل ۹](09-gc-for-practitioners-generations-pauses-metrics.md)

**خروجی پایان فصل:** یک `.hprof` بگیرید، Dominator / Shortest Path to GC Root را در ابزار تحلیل دنبال کنید، و الگوهای کلاسیک نشت را بشناسید.

---

## ۱۳.۱ نشت در جاوا یعنی چه؟

GC حافظهٔ غیرقابل‌دسترس را آزاد می‌کند. «نشت» یعنی Objectهایی که **منطقاً دیگر لازم نیستند** هنوز از Roots قابل‌دسترسی‌اند:

- Cache بدون سقف و بدون Eviction
- Listener / Observer حذف‌نشده
- Thread محلی (`ThreadLocal`) پاک‌نشده در Thread Pool
- ClassLoader نگه داشته شده با کلاس‌های زیاد
- صف/لیست سراسری که فقط Append می‌شود

علائم: رشد Old Gen بعد از GCهای متوالی، Full GC مکرر، در نهایت OOM.

## ۱۳.۲ گرفتن Heap Dump

```bash
jcmd <pid> GC.heap_dump /tmp/app-$(date +%s).hprof
```

یا در OOM:

```bash
-XX:+HeapDumpOnOutOfMemoryError
-XX:HeapDumpPath=/var/log/app
```

نکته: Dump در لحظهٔ فشار ممکن است بزرگ و کند باشد؛ روی محیط Staging با Reproduce کنترل‌شده تمرین کنید.

## ۱۳.۳ ابزار تحلیل

- **Eclipse Memory Analyzer (MAT):** Histogram، Dominator Tree، Leak Suspects
- **VisualVM:** برای موارد ساده‌تر
- **jhat** قدیمی‌تر و سنگین

سؤال‌های کلیدی در MAT:

1. کدام کلاس بیشترین Retained Heap را دارد؟
2. Shortest path از آن Objectها به GC Root چیست؟
3. آیا یک `static` Map یا Session Store در مسیر است؟

**Shallow Heap:** خود Object.  
**Retained Heap:** مقداری که با حذف آن Object آزاد می‌شود (زیر‌درخت Dominator).

## ۱۳.۴ الگوهای کلاسیک

### ThreadLocal در Thread Pool

مقدار در Thread کارگر می‌ماند بین Requestها. پاک‌سازی در `finally` یا استفاده از چارچوب‌هایی که Scope دارند.

### Cache نامحدود

`Map` static بدون Size/TTL. جایگزین: Caffeine/Guava با Maximum Size، یا SoftReference با آگاهی از محدودیت‌ها.

### Listener ثبت‌شده

UI، Event Bus، Rx Subscription بدون Dispose.

### ClassLoader Leak

در hot-redeploy: Thread با ContextClassLoader قدیمی، یا Thread محلی JVM که کلاس اپ را ارجاع می‌دهد → Metaspace OOM.

### منابع Native / Direct Buffer

Heap Dump ممکن است مشکل را نشان ندهد؛ RSS بالا با Heap خلوت = به Direct/JNI فکر کنید ([فصل ۱۹](19-native-boundary-jni-ffm-and-direct-memory.md)).

## ۱۳.۵ رشد مشروع در برابر نشت

- Warm-up JIT و Cache اولیه
- افزایش بار واقعی کاربران
- ساختار دادهٔ بزرگ برای Domain (مثلاً Index)

آزمون: بعد از GC اجباری در محیط تست (با احتیاط) و قطع بار، آیا Baseline برمی‌گردد؟

## ۱۳.۶ چک‌لیست عملی

1. متریک Heap بعد از Major GC را روندگیری کن.
2. Histogram زنده (`GC.class_histogram`) برای سرنخ اولیه.
3. Dump در دو نقطهٔ زمانی مقایسه کن (growing set).
4. Path to Root را تا کد خودتان دنبال کن.
5. فقط بعد از فهم Retention، Cache یا `-Xmx` را تغییر بده.

---

**قبلی:** [۱۲. ClassLoader و JPMS](12-classloaders-deep-dive-and-jpms.md)  
**بعدی:** [۱۴. الگوریتم‌های GC](14-gc-algorithms-serial-to-g1-zgc-shenandoah.md)
