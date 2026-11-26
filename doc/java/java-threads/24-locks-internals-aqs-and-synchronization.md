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

# ۲۴. داخل قفل‌ها: Monitor، AQS و Synchronization

**هدف یادگیری:** تصویر داخلی قفل ذاتی و `AbstractQueuedSynchronizer` را داشته باشید تا دامپ، رقابت، و فرق `synchronized` با `ReentrantLock` را از روی مکانیزم بگویید نه از روی حفظ API.

**پیش‌نیاز:** [فصل ۷](07-synchronized-monitors-and-intrinsic-locks.md)، [فصل ۱۴](14-explicit-locks-reentrantlock-rwlock-condition.md)، [فصل ۱۹](19-java-memory-model-and-happens-before.md). جزئیات HotSpot: [java-internals — فصل ۱۶](../java-internals/16-locks-internals-monitors-synchronized-aqs.md)

**خروجی پایان فصل:** مسیر سریع بدون رقابت را از باد شدن به ObjectMonitor جدا می‌کنید، صف AQS و نقش `LockSupport.park` را شرح می‌دهید، و می‌گویید چرا `BLOCKED` مخصوص مانیتور است.

---

## ۲۴.۱ هر دو انحصار و انتشار حافظه می‌خواهند و زبان دامپشان فرق دارد

قفل ذاتی با بایت‌کد `monitorenter` و `monitorexit` است. JVM روی Mark Word سرآیند شیء آن را بهینه کرده. AQS کتابخانهٔ جاواست. یک حالت عددی و یک صف منتظر. `ReentrantLock` و `Semaphore` و `CountDownLatch` و `FutureTask` و خیلی از صف‌ها روی آن سوارند. انتخاب API اغلب سادگی در برابر قابلیت است. از نظر حافظه هر دو مانع دارند. موجودی اگر با `synchronized` گرفته شود در دامپ `BLOCKED` است. اگر با `ReentrantLock` گرفته شود `WAITING` روی park است. جست‌وجوی فقط یکی صف را نصفه نشان می‌دهد.

در HotSpot سرآیند شیء Mark Word دارد که در مسیر بدون رقابت قفل را سبک نگه می‌دارد. تاریخچه شامل قفل نازک است و قفل متمایل در JDKهای جدیدتر منسوخ یا حذف شده. جزئیات دقیق نسخه را بخوانید نه از حافظهٔ یک مقالهٔ قدیمی. وقتی رقابت واقعی می‌شود قفل باد می‌شود به `ObjectMonitor` با صف ورود و صف `wait`. نخ منتظر ورود در دامپ `BLOCKED (on object monitor)` است. `wait` و `notify` روی همین مانیتورند و صف انتظار از صف ورود جداست. به همین دلیل `notify` اشتباه می‌تواند منتظری را بیدار کند که شرطش هنوز غلط است. فصل ۸. بازورود یعنی شمارنده در مانیتور. همان نخ دوباره `monitorenter` می‌کند بدون خواب.

## ۲۴.۲ AQS اول CAS می‌زند و اگر نشد park می‌کند

`AbstractQueuedSynchronizer` یک `int state` دارد، یا long در نسخهٔ بلند، و یک صف دوطرفه از گره‌های نخ منتظر. زیرکلاس معنی حالت را تعریف می‌کند. در `ReentrantLock` صفر آزاد است و بزرگ‌تر از صفر تعداد نگه‌داشتن است و مالک جدا نگه داشته می‌شود. در `Semaphore` تعداد مجوز باقی است. در `CountDownLatch` شمارندهٔ باقی است و صفر یعنی باز. در `ReentrantReadWriteLock` بیت‌های خواننده و نویسنده در همان حالت فشرده‌اند. مسیر این است. اول CAS روی حالت، بدون صف. شکست یعنی گره بساز، به صف وصل کن، و اگر لازم شد `LockSupport.park`. باز کردن حالت را آزاد می‌کند و جانشین را `unpark` می‌کند. قفل عادلانه فقط اگر صف خالی است یا نوبت توست CAS می‌زند. توان کمتر و گرسنگی کمتر.

`park` یعنی این نخ را تا `unpark` یا قطع یا گاهی بیداری جعلی بخوابان. برخلاف `wait` به مانیتور شیء کاربر وصل نیست. دامپ می‌گوید `WAITING (parking)` و `parking to wait for` یک `ReentrantLock$NonfairSync`. `unpark` می‌تواند مجوز یک‌تایی را از قبل بگذارد تا park بعدی فوری برگردد. این طراحی گم شدن بیداری را بین «می‌خواهم بخوابم» و خود park کم می‌کند. `Condition` در AQS صف جدا از صف قفل دارد. `await` قفل را کاملاً رها می‌کند، همهٔ نگه‌داشتن‌ها را، به صف Condition می‌رود و park می‌شود. بعد از signal باید قفل را مثل ورود اولیه دوباره بگیرد. شمارندهٔ بازورود حفظ می‌شود. تولیدکنندهٔ بافر فقط صف خالی را بیدار می‌کند نه صف ورود قفل را.

## ۲۴.۳ مسیر بدون رقابت را با قفل هوشمندتر عوض نکنید

مسیر بدون رقابت مانیتور در JVM با CAS روی Mark Word بسیار کوتاه است و JIT آن را خوب می‌شناسد. حذف قفل، درشت کردن، و باد شدن فقط در رقابت. `ReentrantLock` انعطاف دارد ولی یک لایهٔ شیء و فراخوانی جاوا اضافه می‌کند. قانون تجربی تکرارشده این است. بدون نیاز به `tryLock` یا Condition، `synchronized` را ترجیح دهید مگر پروفایل خلاف بگوید. در دامپ `BLOCKED` به‌علاوهٔ `waiting to lock` یعنی ObjectMonitor. صاحب را با همان آدرس پیدا کنید. `parking to wait for` یعنی AQS. در بعضی JDKها `locked ownable synchronizers` مالک را نشان می‌دهد. `wait` یعنی `WAITING (on object monitor)` در صف انتظار نه صف ورود. اگر همه روی یک `ArrayBlockingQueue` park کرده‌اند، ظرفیت صفر شده یا مصرف‌کننده مرده. این فشار برگشتی است نه قفل طراحی شما.

همگام‌ساز سفارشی تقریباً ننویسید. اگر نوشتید فقط با ارث از AQS، با `tryAcquire` و `tryRelease` درست، و تست jcstress. باگ گم شدن بیداری در park دستی بسیار آسان است.

## ۲۴.۴ جمع‌بندی

مانیتور قفل داخل شیء و JVM است. AQS حالت به‌علاوهٔ صف به‌علاوهٔ park در کتابخانه است. هر دو در رقابت نخ را می‌خوابانند. دامپ زبان این دو دنیا را متفاوت حرف می‌زند. مسیر بدون رقابت را جدی بگیرید. رقابت را با دانه‌بندی و طراحی کم کنید نه با قفل هوشمندتر به‌تنهایی.

فصل بعد همان رقابت را از خط کش پردازنده اندازه می‌گیرد. اشتراک کاذب متریک موجودی، و این‌که عوض کردن نوع قفل صف داغ را حذف نمی‌کند.

---

**قبلی:** [۲۳. Virtual Thread](23-virtual-threads-and-structured-concurrency.md) · **بعدی:** [۲۵. Performance و Contention](25-performance-contention-false-sharing-and-tuning.md)
