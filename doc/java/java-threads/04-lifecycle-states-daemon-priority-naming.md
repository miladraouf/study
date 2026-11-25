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

# ۴. چرخهٔ حیات، State، Daemon، اولویت و نام

**هدف یادگیری:** ماشین‌حالت `Thread.State` را بخوانید، اثر Daemon روی خروج JVM را بفهمید، و اولویت را بیش از حد جدی نگیرید.

**پیش‌نیاز:** [فصل ۳](03-creating-threads-thread-runnable-start-vs-run.md)

**خروجی پایان فصل:** برای نخ موجودی در دامپ می‌گویید منتظر چیست، و چرا JVM با وجود نخ پس‌زمینه خارج شد یا نشد.

---

## ۴.۱ حالت یعنی الان منتظر چیست و از پایان برنمی‌گردد

`java.lang.Thread.State` همان چیزی است که دیباگر و گاهی `getState` نشان می‌دهد. با حالت داخلی سیستم‌عامل دقیقاً یکی نیست. `NEW` ساخته شده و `start` نشده. `RUNNABLE` در حال اجرا یا آمادهٔ زمان‌بندی است و ممکن است هنوز منتظر پردازنده باشد. `BLOCKED` منتظر گرفتن قفل ذاتی `synchronized` است. `WAITING` انتظار بی‌مهلت است، `Object.wait` یا `join` یا `LockSupport.park`. `TIMED_WAITING` انتظار با مهلت است، `sleep` یا `wait` با زمان یا `join` با زمان. `TERMINATED` یعنی `run` برگشته یا با استثنا تمام شده. مسیر این است. از `NEW` با `start` به `RUNNABLE` می‌روید، بین `BLOCKED` و `WAITING` و `TIMED_WAITING` رفت‌وبرگشت دارید، و به `TERMINATED` می‌رسید. برگشت از پایان به اجرا ممکن نیست. همان شیء نخ را دوباره شروع نمی‌کنید.

در دامپ، نخ روی `ReentrantLock` معمولاً `WAITING` است نه `BLOCKED`. `BLOCKED` مخصوص مانیتور `synchronized` است. جزئیات در [فصل ۲۰](20-deadlock-livelock-starvation-and-dumps.md) و [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md) است. اگر دو درخواست موجودی را با `synchronized` بگیرند، دومی `BLOCKED` است. اگر با `ReentrantLock` بگیرند، دومی `WAITING` روی `park` است و جست‌وجوی فقط `BLOCKED` بن‌بست را پنهان می‌کند. `isAlive` یعنی شروع شده و هنوز تمام نشده. `getId` در نسخه‌های جدید منسوخ است و از JDK ۱۹ به بعد `threadId` را ترجیح دهید. نام را با سازنده یا `setName` پیش از `start` بگذارید تا اولین دامپ تمیز باشد.

## ۴.۲ Daemon برای JVM دلیل زنده ماندن نیست

JVM وقتی هیچ نخ غیر Daemon زنده نباشد خارج می‌شود. Daemon یعنی پس‌زمینه. اگر کار اصلی تمام شد، مرا با فرآیند بکش. `setDaemon(true)` باید پیش از `start` باشد وگرنه `IllegalThreadStateException` می‌گیرید. نخ‌های GC و Finalizer و بعضی نخ‌های داخلی JVM از همین جنس‌اند. کار با اثر جانبی مهم را Daemon نکنید. نوشتن فایل یا commit ممکن است وسط کار کشته شود و در خاموشی سخت به `finally` قابل‌اتکا تکیه نکنید. استخر پیش‌فرض `Executors` معمولاً نخ غیر Daemon می‌سازد. اگر `shutdown` نکنید برنامه تمام نمی‌شود. فصل ۱۲ همان خاموشی را باز می‌کند.

اولویت از `MIN_PRIORITY` یعنی ۱ تا `MAX_PRIORITY` یعنی ۱۰ است و پیش‌فرض ۵. این فقط راهنمایی به زمان‌بند است و بین سیستم‌عامل‌ها ضعیف و غیرقابل‌اتکا. برای درستی برنامه روی اولویت حساب نکنید. اگر یک کار باید بر دیگری پیشی بگیرد، صف اولویت‌دار یا استخر جدا یا Semaphore بگذارید، نه `setPriority(10)`. نخ تخلیهٔ پرداخت با اولویت ۱۰ جلوی نخ موجودی را تضمین نمی‌کند.

## ۴.۳ استثنای گرفته‌نشده نخ را تمام می‌کند و بقیه را نمی‌کشد

وقتی `run` با استثنای گرفته‌نشده تمام شود، نخ `TERMINATED` می‌شود. اگر Handler نباشد JVM معمولاً رد را روی `System.err` چاپ می‌کند. بقیهٔ نخ‌ها ادامه می‌دهند و برنامه لزوماً کرش نمی‌کند. باگ در کارگر ساکت می‌ماند. Handler در [فصل ۱۰](10-uncaught-exceptions-and-threadlocal-basics.md) است. در دامپ علاوه بر نخ‌های شما نخ GC و JIT و `Signal Dispatcher` و `Finalizer` یا `Cleaner` را می‌بینید. آن‌ها را با نخ اپ قاطی نکنید. صدها `http-nio-...` یا `pool-1-thread-...` مال کانتینر یا Executor شماست.

`main` یک Daemon برای ضربان قلب هر ثانیه می‌سازد، `start` می‌کند، و بلافاصله برمی‌گردد. برنامه سریع تمام می‌شود و هیچ ضربانی نمی‌بینید، چون بعد از پایان `main` هیچ نخ کاربر نمانده و JVM همان Daemon را می‌کشد. راه این است که کار دیدنی غیر Daemon باشد و با قلاب خاموشی یا `CountDownLatch` یا `join` به کار اصلی وصل شود. امید به Daemon برای کاری که باید دیده شود کافی نیست.

## ۴.۴ جمع‌بندی

State می‌گوید نخ الان منتظر چیست. Daemon می‌گوید JVM برای من زنده نمی‌ماند. اولویت تزئین است نه قرارداد. نام، و دانستن این‌که استثنا نخ را تمام می‌کند بدون این‌که بقیه را بکشد، نیمی از اشکال‌زدایی روزمره است.

فصل بعد همان حالت `RUNNABLE` را روی یک فیلد مشترک می‌گذارد و نشان می‌دهد چرا `++` موجودی هم به‌روزرسانی را گم می‌کند و هم ممکن است آخرین مقدار را اصلاً نبیند.

---

**قبلی:** [۳. ساخت Thread](03-creating-threads-thread-runnable-start-vs-run.md) · **بعدی:** [۵. دادهٔ مشترک و Race](05-shared-state-races-and-visibility-intro.md)
