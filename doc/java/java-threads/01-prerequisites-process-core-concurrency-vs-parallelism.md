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

# ۱. پیش‌نیازها: Process، Core، Concurrency و Parallelism

**هدف یادگیری:** واحدهای اجرا را از دید سیستم‌عامل و سخت‌افزار بشناسید تا بعداً `Thread` جاوا را با چیزی واقعی وصل کنید، نه با یک کلمهٔ جادویی.

**پیش‌نیاز:** آشنایی با اجرای یک برنامه روی کامپیوتر. جزئیات شبکه و OS در [computers-networks](../../network/computers-networks/00-README.md) و [java-internals — فصل ۱](../java-internals/01-prerequisites-process-thread-and-virtual-memory.md).

**خروجی پایان فصل:** تفاوت Process با Thread، Concurrency با Parallelism، و نقش Core / Context Switch را با یک مثال روزمره توضیح می‌دهید.

---

## ۱.۱ Process چیست؟

Process (فرایند) یک برنامهٔ در حال اجرا است که سیستم‌عامل برایش **فضای آدرس** جدا، فایل‌های باز، و حداقل یک Thread می‌سازد. دو Process معمولاً حافظهٔ یکدیگر را مستقیم نمی‌بینند؛ ارتباط‌شان با Pipe، Socket، فایل یا Shared Memory صریح است.

وقتی در ترمینال `java Main` می‌زنید، OS یک Process می‌سازد و JVM داخل همان Process بالا می‌آید.

## ۱.۲ Thread چیست؟

Thread (رشتهٔ اجرایی) واحد زمان‌بندی داخل یک Process است: یک Sequential Control Flow (جریان کنترل ترتیبی) با Stack مخصوص خودش.

داخل یک Process جاوا:

| متعلق به Thread | مشترک بین Threadهای همان Process |
|-----------------|----------------------------------|
| Program Counter، Stack محلی، متغیرهای محلی متد | Heap، کلاس‌های بارگذاری‌شده، فایل‌ها و Socketهای Process |

به همین دلیل Thread ارزان‌تر از Process ارتباط برقرار می‌کند (یک Object روی Heap) و به همین دلیل خطرناک‌تر است (Race روی همان Object).

> مدل ذهنی کوتاه: Process = خانه با دیوار؛ Thread = چند نفر داخل همان خانه که از یک یخچال (Heap) استفاده می‌کنند.

## ۱.۳ Core، SMT و زمان‌بندی

CPU فیزیکی چند Core (هسته) دارد. هر Core در هر لحظه معمولاً یک جریان دستور را جلو می‌برد؛ با SMT / Hyper-Threading ممکن است دو Hardware Thread روی یک Core multiplex شوند — نه دو برابر قدرت واقعی.

اگر تعداد Threadهای آمادهٔ کار از تعداد Hardware Thread بیشتر باشد، OS **Context Switch** می‌کند: وضعیت یک Thread را ذخیره و دیگری را بار می‌کند. Switch رایگان نیست: Cache خالی می‌شود، Pipeline به هم می‌ریزد.

```text
۸ Core منطقی
  → حداکثر حدود ۸ کار CPU-bound به‌صورت هم‌زمان «واقعاً موازی»
  → هزاران Thread منتظر I/O می‌توانند مفید باشند (زمان را با انتظار پر می‌کنند)
```

## ۱.۴ Concurrency در برابر Parallelism

این دو را قاطی نکنید؛ کل طراحی Pool از همین تمایز می‌آید.

| مفهوم | معنی | مثال |
|--------|------|------|
| **Concurrency** (هم‌روندی) | چند کار در حال پیشرفت‌اند؛ ممکن است روی یک Core نوبتی اجرا شوند | یک Thread درخواست HTTP می‌فرستد، دیگری لاگ می‌نویسد |
| **Parallelism** (موازی‌سازی) | چند کار **هم‌زمان** روی چند Core اجرا می‌شوند | جمع یک آرایهٔ بزرگ با ۸ Thread روی ۸ Core |

Concurrency دربارهٔ **ساختار برنامه** است (چند کار روی هم). Parallelism دربارهٔ **سخت‌افزار** است (چند واحد اجرا در یک لحظه).

می‌توان Concurrent بود و Parallel نبود (یک Core، Time-Slicing). می‌توان Parallel بود بدون طراحی Concurrent پیچیده (مثلاً یک حلقهٔ برداری روی GPU — خارج از این مجموعه).

## ۱.۵ CPU-bound در برابر I/O-bound

قبل از ساخت Thread بپرسید کار مال کدام دسته است:

- **CPU-bound:** محاسبه، فشرده‌سازی، Hash سنگین. Thread اضافهٔ بیش از تعداد Core معمولاً کندتر می‌کند (Switch و Contention).
- **I/O-bound:** شبکه، دیسک، دیتابیس. Thread (یا بهتر: Virtual Thread / Async) در زمان انتظار CPU را آزاد می‌کند تا کار دیگری پیش برود.

عدد جادویی «تعداد Thread = تعداد Core» فقط برای CPU-bound تقریبی است؛ برای I/O غلط است.

## ۱.۶ Thread جاوا روی OS

تا قبل از Virtual Thread (فصل ۲۳):

- هر `java.lang.Thread` معمولاً یک **Platform Thread** است: یک OS Thread.
- ساخت و Stack آن نسبت به یک Task سبک، گران است.
- مسدود شدن روی I/O آن OS Thread را هم بند می‌کند.

Virtual Thread این نگاشت ۱:۱ را برای کار I/O عوض می‌کند؛ اما مفاهیم Race و JMM سر جایشان می‌مانند.

## ۱.۷ آزمایش فکری

سرویس وب روی ماشینی با ۴ Core، برای هر Request یک Thread جدید می‌سازد. در ساعت شلوغی ۲۰۰۰ اتصال باز هم‌زمان دارید که بیشتر وقت را منتظر دیتابیس‌اند.

1. آیا ۲۰۰۰ Thread یعنی ۲۰۰۰ برابر سرعت؟ خیر؛ حداکثر حدود ۴ کار CPU موازی.
2. هزینهٔ اصلی چیست؟ حافظهٔ Stack، Switch، و فشار روی Connection Pool دیتابیس.
3. راه‌حل جهت‌دار چیست؟ محدود کردن Concurrency با Pool / Semaphore، یا Virtual Thread + محدود کردن منبع پایین‌دستی — نه «Thread بی‌نهایت».

## ۱.۸ جمع‌بندی

Process مرز حافظه است؛ Thread واحد اجرا داخل آن مرز است. Concurrency یعنی چند کار روی هم پیش می‌روند؛ Parallelism یعنی واقعاً هم‌زمان روی چند Core. نوع کار (CPU در برابر I/O) تعیین می‌کند چند Thread مفید است.

---

**قبلی:** [فهرست مجموعه](00-README.md) · **بعدی:** [۲. مدل ذهنی: چرا Thread و حافظهٔ مشترک](02-mental-model-why-threads-and-shared-memory.md)
