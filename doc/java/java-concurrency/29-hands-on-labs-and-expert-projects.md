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

# ۲۹. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مفاهیم فصل‌های قبل را با کد و Dump روی ماشین خودتان تثبیت کنید.

**پیش‌نیاز:** تا [فصل ۲۸](28-design-choosing-tools-and-isolating-state.md) را خوانده باشید؛ برای موارد Loom، JDK ۲۱.

**خروجی پایان فصل:** حداقل آزمایش‌های ۱ تا ۵ را اجرا کرده‌اید و برای یکی از پروژه‌های Expert طرح قفل/بی‌قفل نوشته‌اید.

---

## ۱. محیط

```bash
java -version
```

یک پوشهٔ `labs` با کلاس‌های جدا. نام Thread بگذارید.

## ۲. آزمایش ۱ — Lost Update

دو Thread، هر کدام ۱۰۰۰۰۰ بار `n++` روی `int` معمولی. انتظار ۲۰۰۰۰۰؛ مشاهده معمولاً کمتر.

بعد همان با `synchronized` و بعد با `AtomicInteger`. زمان را مقایسه کنید (نه به‌عنوان بنچمارک علمی — فقط حس Contention).

## ۳. آزمایش ۲ — Visibility پرچم

```java
static boolean run = true; // بعد volatile کنید
```

یک Thread حلقه روی `run`، دیگری بعد از `sleep` آن را `false` کند. بدون volatile روی بعضی JVM/بهینه‌سازی ممکن است حلقه تمام نشود. با `-Xint` و با JIT هر دو را امتحان کنید.

## ۴. آزمایش ۳ — wait/notify بافر

`BoundedBuffer` فصل ۷ را با ظرفیت ۲ و ۳ Producer / ۲ Consumer اجرا کنید. عمداً `if` به‌جای `while` بگذارید و Stress کنید تا باگ ظاهر شود (ممکن است دیر ظاهر شود).

## ۵. آزمایش ۴ — Deadlock عمدی

دو قفل، دو Thread، ترتیب برعکس، `sleep` کوتاه بعد از گرفتن اولی. Dump بگیرید:

```bash
jcmd <pid> Thread.print
```

بعد با ترتیب id فیکس کنید و تأیید کنید چرخه رفته.

## ۶. آزمایش ۵ — Pool و Rejection

`ThreadPoolExecutor` با core=1، max=2، `ArrayBlockingQueue(2)`، `AbortPolicy`. ۸ Task با `sleep` بفرستید. ببینید کدام‌ها Reject می‌شوند. صف را `LinkedBlockingQueue` نامحدود کنید و ببینید max هرگز ۲ نمی‌شود.

## ۷. آزمایش ۶ — Interrupt

Task در `queue.take()`؛ از `main` بعد از ۲ ثانیه `cancel(true)`. بدون restore پرچم و با restore. رفتار Shutdown Pool را ببینید.

## ۸. آزمایش ۷ — JFR Monitor (اختیاری)

برنامهٔ با `synchronized` داغ؛ JFR ۳۰ ثانیه؛ رویداد `JavaMonitorEnter` را ببینید.

## ۹. پروژهٔ Expert A — انتقال پول

چند `Account`، `transfer` همزمان از چند Thread، Invariant: جمع کل ثابت. ترتیب قفل + تست استرس. نسخهٔ دوم: هر حساب یک Actor (تک‌Thread + صف). مقایسهٔ پیچیدگی.

## ۱۰. پروژهٔ Expert B — کش

`computeIfAbsent` روی CHM با Loader کند (sleep). نشان دهید دو Thread برای **یک** کلید Loader را دو بار صدا نمی‌زنند (در CHM برای همان key). برای دو کلید وابسته Invariant جدا طراحی کنید.

## ۱۱. پروژهٔ Expert C — Loom در برابر Pool

هزار Task که هر کدام `sleep` شبیه‌سازی I/O ۲۰۰ms دارند. یک‌بار Fixed Pool 50، یک‌بار VirtualThreadPerTask. زمان تقویمی و تعداد Thread OS را مقایسه کنید (`jcmd Thread.print` یا JFR). یک نسخه با `synchronized` دور sleep برای دیدن Pinning (رویداد `VirtualThreadPinned`).

## ۱۲. پروژهٔ Expert D — AQS خوانی

سورس `ReentrantLock.Sync` در JDK خودتان را باز کنید. `tryAcquire` و `state` را با فصل ۲۲ تطبیق دهید. یک صفحه یادداشت: «اگر tryRelease غلط باشد چه می‌شود؟»

## ۱۳. جمع‌بندی آزمایشگاه

اگر فقط بخوانید، Visibility و Deadlock «حفظ» می‌مانند. Dump و شمارندهٔ خراب باید یک‌بار با چشم خودتان دیده شوند.

---

**قبلی:** [۲۸. طراحی](28-design-choosing-tools-and-isolating-state.md) · **بعدی:** [۳۰. واژه‌نامه و چک‌لیست](30-reference-glossary-and-checklists.md)
