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

# ۲۸. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مفاهیم فصل‌های قبل را با کار دست‌به‌کیبورد تثبیت کنید. هر Lab یک معیار قبول دارد.

**پیش‌نیاز:** تا فصل ۲۷ به‌صورت مفهومی؛ برای هر Lab همان فصل‌های اشاره‌شده کافی است.

**خروجی پایان فصل:** حداقل چهار Lab و یک مینی‌پروژه را کامل کرده‌اید.

---

## Lab A — `start` در برابر `run` و نام (فصل ۳–۴)

برنامه‌ای با دو `Runnable` که نام Thread را چاپ می‌کنند. یک‌بار `run`، یک‌بار `start`. خروجی را در فایل کوتاه تفسیر کنید. یکی را Daemon کنید و ببینید آیا پیام بعد از پایان `main` می‌آید.

**قبول:** تفسیر نوشته شده باشد نه فقط کد.

## Lab B — Race روی شمارنده (فصل ۵ و ۷ و ۱۷)

`int++` با ۸ Thread × ۱۰۰۰۰۰. سه نسخه: خام، `synchronized`، `AtomicInteger`. نتایج را جدول کنید.

**قبول:** نسخهٔ خام حداقل یک‌بار عدد غلط بدهد (تکرار کنید) یا توضیح دهید چرا روی آن ماشین سخت بود.

## Lab C — Interrupt تمیز (فصل ۶)

Worker در `BlockingQueue.take` حلقه می‌زند. از `main` بعد از ۲ ثانیه `interrupt`. باید با Restore خارج شود و صف را نشت ندهد (عنصر نیمه‌کاره).

**قبول:** بلعیدن خالی Exception نداشته باشید؛ تست با `join(timeout)`.

## Lab D — بافر محدود (فصل ۸ و ۱۵)

یک‌بار `wait`/`notifyAll` دست‌نویس؛ یک‌بار `ArrayBlockingQueue`. Producer سریع‌تر از Consumer. ظرفیت ۴.

**قبول:** هر دو نسخه با Poison Pill یا Interrupt تمام شوند؛ ظرفیت هرگز نشکند (Assert).

## Lab E — Deadlock و Dump (فصل ۱۱ و ۲۰)

`transfer` دو قفلهٔ ناامن. دو Thread برعکس. برنامه را عمداً قفل کنید؛ `jcmd Thread.print` بگیرید؛ چرخه را در Markdown نقل کنید. سپس با ترتیب `id` رفع کنید و Dump تمیز نشان دهید.

**قبول:** قبل/بعد Dump.

## Lab F — ThreadPoolExecutor کران‌دار (فصل ۱۲–۱۳)

Pool با core=2، max=4، صف=2، `CallerRuns` یا `Abort`. ۱۰۰ Task با sleep کوتاه. Reject یا Caller-Runs را لاگ کنید. `get(timeout)` روی Future.

**قبول:** توضیح دهید چرا max ممکن است دیده نشود اگر صف را unbounded بگذارید (یک اجرا با `LinkedBlockingQueue` نامحدود برای مقایسه).

## Lab G — CompletableFuture موازی (فصل ۱۸)

دو API جعلی با `sleep`. `thenCombine` با Pool I/O. یک شاخه Exception؛ `exceptionally`. زمان دیوار را با اجرای ترتیبی مقایسه کنید.

**قبول:** زمان موازی نزدیک max دو شاخه باشد نه جمع؛ خطا بازیابی شود.

## Lab H — نشت MDC (فصل ۲۲)

Executor ثابت ۲ تایی. Task اول `MDC.put("user", "a")` بدون clear. Task دوم چاپ MDC. سپس با Decorator درست تکرار.

**قبول:** قبل نشت، بعد خالی/صحیح.

## Lab I — Virtual Thread در برابر Platform (فصل ۲۳)

۱۰۰۰ Task هر کدام `sleep(200)` (شبیه‌سازی I/O). زمان با `newFixedThreadPool(50)` در برابر `newVirtualThreadPerTaskExecutor`. اختیاری: همان با حلقهٔ CPU شلوغ — VT نباید معجزه کند.

**قبول:** عدد و تفسیر I/O در برابر CPU.

## Lab J — Stress Invariant (فصل ۲۷)

`Account` با `withdraw`/`deposit` و `transfer` ترتیبی قفل. Stress ۱۶ Thread. مجموع همهٔ حساب‌ها ثابت بماند.

**قبول:** Assert روی sum؛ Timeout تست.

---

## مینی‌پروژهٔ Expert ۱ — Pipeline پردازش فایل

سه مرحله: خواندن مسیرها، تبدیل CPU-bound، نوشتن خروجی. صف‌های کران‌دار، Pool جدا برای CPU و I/O (یا VT برای I/O + FJP برای CPU). Shutdown هوک. متریک ساده: عمق صف، زمان.

**قبول:** README با دلیل اندازهٔ Pool و آنچه عمداً خارج است (مثلاً توزیع‌شده نیست).

## مینی‌پروژهٔ Expert ۲ — کش Concurrent

`computeIfAbsent` واقعی به «لودر» کند. Stampede را نشان دهید (چند Thread یک کلید). سپس با `synchronized` per-key یا ساختار مناسب Stampede را کم کنید. تست Stress.

**قبول:** قبل/بعد تعداد فراخوانی لودر.

## مینی‌پروژهٔ Expert ۳ (اختیاری) — Structured scope

اگر JDK شما `StructuredTaskScope` دارد: دو فراخوانی موازی با Cancel وقتی یکی fail می‌شود. اگر Preview است، با پرچم اجرا کنید و نسخه را در گزارش بنویسید.

---

## ترتیب پیشنهادی

A → B → C → D → E → F در یک آخر هفته. G، H، I بعد. پروژهٔ ۱ وقتی Pool و صف نشسته. J را به حساب پروژهٔ ۲ وصل کنید.

اگر Lab شکست خورد، به فصل ارجاع‌شده برگردید نه به «یک synchronized اضافه».

---

**قبلی:** [۲۷. تست](27-testing-jcstress-and-diagnosing-production.md) · **بعدی:** [۲۹. واژه‌نامه و چک‌لیست](29-reference-glossary-and-checklists.md)
