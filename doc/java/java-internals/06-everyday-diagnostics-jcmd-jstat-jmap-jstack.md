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

# ۶. ابزارهای تشخیص روزمره: jcmd، jps، jstat، jmap، jstack

**هدف یادگیری:** روی یک JVM زنده، بدون حدس، Thread، حافظه و GC را مشاهده کنید.

**پیش‌نیاز:** [فصل ۵](05-object-layout-references-and-identity.md) — و یک فرایند `java` در حال اجرا

**خروجی پایان فصل:** با PID درست، Thread Dump بگیرید، خلاصهٔ Heap/GC را بخوانید، و بدانید کدام ابزار برای کدام سؤال است.

---

## ۶.۱ اصل طلایی: اول سؤال، بعد ابزار

| سؤال | ابزار مناسب |
|------|-------------|
| کدام فرایند جاوا است؟ | `jps -lvm` یا `jcmd` |
| Threadها چه می‌کنند؟ Deadlock؟ | `jstack` یا `jcmd Thread.print` |
| Heap چقدر پر است؟ | `jstat -gc` / `jcmd GC.heap_info` |
| Histogram کلاس‌ها؟ | `jcmd GC.class_histogram` |
| Heap Dump برای تحلیل آفلاین؟ | `jcmd GC.heap_dump` |
| چه پرچم‌هایی فعال است؟ | `jcmd VM.flags` / `VM.system_properties` |

ابزارهای قدیمی‌تر (`jmap`، `jstack`) هنوز کار می‌کنند؛ مسیر مدرن‌تر اغلب **`jcmd`** است.

## ۶.۲ پیدا کردن PID

```bash
jps -lvm
```

یا در لینوکس:

```bash
ps aux | grep java
```

در Docker گاهی باید از داخل Container یا با مسیر درست socket تشخیصی به JVM برسید. اگر کاربر OS فرق کند، Attach شکست می‌خورد.

## ۶.۳ jcmd — سوئیچ همه‌کاره

```bash
jcmd
jcmd <pid> help
jcmd <pid> VM.version
jcmd <pid> VM.flags
jcmd <pid> Thread.print
jcmd <pid> GC.heap_info
jcmd <pid> GC.class_histogram
jcmd <pid> GC.heap_dump /tmp/heap.hprof
```

مزیت: یک ورودی پایدار؛ زیر فرمان‌ها با نسخهٔ JDK گسترش یافته‌اند (از جمله JFR).

## ۶.۴ jstat — نبض GC

```bash
jstat -gc <pid> 1000
```

ستون‌های رایج (نام دقیق به نسخه/Collector بستگی دارد): فضای Eden/Survivor/Old، تعداد Young/Full GC، زمان تجمعی. اگر هر ثانیه Full GC می‌بینید، قبل از «افزایش کور `-Xmx`» علت Retention را پیدا کنید.

## ۶.۵ Thread Dump سریع

```bash
jcmd <pid> Thread.print
# یا
jstack <pid>
```

چگونه بخوانید → [فصل ۱۰](10-threads-from-jvm-view-states-dumps-deadlocks.md). فعلاً: دنبال `BLOCKED`، `WAITING`، و بخش Deadlock بگردید.

## ۶.۶ Heap Dump — سنگین ولی طلایی

```bash
jcmd <pid> GC.heap_dump /var/tmp/app.hprof
```

هشدارها:

- گرفتن Dump می‌تواند Pause ایجاد کند.
- فایل بزرگ است؛ روی دیسک جا بگذارید.
- تحلیل با Eclipse MAT یا VisualVM — [فصل ۱۳](13-memory-leaks-heap-dumps-and-common-patterns.md).

جایگزین زنده‌تر برای بسیاری از سؤالات: **JFR** ([فصل ۲۰](20-observability-jfr-async-profiler-safepoints.md)).

## ۶.۷ مجوز و امنیت

- در Production، دسترسی تشخیصی = دسترسی حساس (ممکن است Heap شامل Secret باشد).
- Java Agent و ابزار Attach را در سیاست امنیتی ببینید.
- داخل Kubernetes: اپ sidecar یا `kubectl exec` با همان User.

## ۶.۸ چک‌لیست Incident پنج‌دقیقه‌ای

1. `jps` / PID را تأیید کن.
2. `Thread.print` — آیا همه در I/O یا Lock گیرند؟
3. `GC.heap_info` / `jstat` — آیا Heap پر و GC دیوانه است؟
4. اگر مشکوک به نشت: یک Heap Dump برنامه‌ریزی‌شده (نه روی پیک کور).
5. نسخه و فلگ‌ها را با `VM.flags` ثبت کن.

---

**قبلی:** [۵. چیدمان Object](05-object-layout-references-and-identity.md)  
**بعدی:** [۷. یافتن کلاس](07-finding-classes-classpath-modules-and-load-errors.md)
