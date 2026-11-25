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

# ۱۵. Concurrent Collection و BlockingQueue

**هدف یادگیری:** ساختار آمادهٔ `java.util.concurrent` را به‌جای `synchronized` دور فهرست انتخاب کنید، و محدودیت «عمل تکی امن است، ترکیب دو عمل نه» را جدی بگیرید.

**پیش‌نیاز:** [فصل ۱۲](12-executors-thread-pools-and-rejection-policies.md)؛ تولیدکننده و مصرف‌کننده از [فصل ۸](08-wait-notify-and-producer-consumer.md)

**خروجی پایان فصل:** برای کش موجودی، صف کار، و عکس خواندنی کلاس درست را نام می‌برید و یک خط لوله با `BlockingQueue` می‌نویسید.

---

## ۱۵.۱ عمل تکی امن است و بررسی بعد عمل هنوز مسابقه دارد

`containsKey` و بعد `put` روی `ConcurrentHashMap` هنوز مسابقه دارد. متد مرکب اتمی را بگذارید. `putIfAbsent`، `compute`، `computeIfAbsent`، `merge`. `cache.computeIfAbsent(id, this::loadFromDb)` بار را داخل همان عمل می‌آورد. در این Map برای یک کلید معمولاً محاسبات هم‌زمان سریال می‌شوند. تابع را گران و با اثر جانبی قفل‌دار ننویسید. اگر تابع همان Map را دوباره قفل کند بن‌بست ممکن است. کش قیمت چای اگر `contains` و بعد `put` باشد، دو درخواست هر دو پایگاه را می‌زنند و هر دو می‌نویسند.

`ConcurrentHashMap` برای عمل تکی thread-safe است. پیمایش weakly consistent است. `ConcurrentModificationException` نمی‌دهد و ممکن است تغییر حین پیمایش را ببیند یا نبیند. کلید و مقدار null مجاز نیست. جایگزین `Hashtable` و `Collections.synchronizedMap` برای خواندن زیاد است. `size` تقریبی و گران‌تر از `HashMap` تک‌نخی است. برای منطق کسب‌وکار به `size == 0` حساس نباشید. `isEmpty` هم لحظه‌ای است. برای شمارندهٔ هر کلید `merge(k, 1, Integer::sum)` یا `LongAdder` داخل مقدار، با دقت. موجودی را با `size` این Map تصمیم نگیرید.

`CopyOnWriteArrayList` و `CopyOnWriteArraySet` هر نوشتن یک کپی از آرایه می‌سازند. پیمایش روی عکس پایدار است و خواننده قفل نمی‌گیرد. برای شنوندهٔ کم‌تغییر و فهرست پیکربندی نادر مناسب است. برای نوشتن زیاد نامناسب است چون هر `add` هزینهٔ خطی دارد. فهرست شنوندهٔ «موجودی تمام شد» اگر شب یک بار عوض شود این‌جاست. اگر هر سفارش به آن اضافه کند، کپی مدام حافظه را می‌خورد.

## ۱۵.۲ صف کران‌دار فشار را به تولیدکننده برمی‌گرداند

`ArrayBlockingQueue` کران‌دار است، روی آرایه، با یک قفل ساده. `LinkedBlockingQueue` می‌تواند کران داشته باشد و برای گذاشتن و برداشتن دو قفل دارد. `SynchronousQueue` ظرفیت صفر است و تحویل دست‌به‌دست. `PriorityBlockingQueue` اولویت دارد و بی‌کران است. `DelayQueue` عنصر را فقط بعد از تأخیر قابل برداشتن می‌کند. `LinkedTransferQueue` اگر مصرف‌کننده حاضر باشد فوری تحویل می‌دهد. `put` و `take` تا جا یا عنصر مسدود می‌شوند. `offer` و `poll` غیرمسدودند یا مهلت دارند. `add` روی صف پر استثنا می‌دهد.

خط لوله این است. صف ۲۵۶تایی. تولیدکننده در حلقه `put` می‌کند و اگر قطع شد پرچم را برمی‌گرداند. مصرف‌کننده تا وقتی قطع نشده `take` می‌کند و پردازش می‌کند و همان استثنا را با Restore تمام می‌کند. نام نخ‌ها `producer` و `consumer` است تا دامپ معلوم باشد کدام طرف خوابیده. کران صف فشار برگشتی است. صف بی‌کران یعنی تولیدکننده می‌تواند حافظه را پر کند. سفارش تصویر اگر سریع‌تر از تغییر اندازه بیاید، ۲۵۶ تا در صف می‌ماند و بعدی منتظر جا می‌شود، نه این‌که Heap تا کشته شدن فرآیند رشد کند.

`ConcurrentLinkedQueue` مسدود نمی‌شود، بی‌کران است، و `offer` و `poll` بدون parkاند. برای وقتی مسدود شدن نمی‌خواهید و خودتان اندازه را کنترل می‌کنید. `size` پیمایش است و خطی. `Collections.synchronizedX` پوشش قفل درشت روی مجموعهٔ معمولی است. پیمایش باید `synchronized` روی همان پوشش باشد. برای کد تازه معمولاً Map هم‌زمان یا کپی‌هنگام‌نوشتن یا حبس بهتر است. `Vector` و `Hashtable` میراث‌اند. API قدیمی و قفل درشت.

## ۱۵.۳ جمع‌بندی

پیمایش‌گر هم‌زمان ممکن است عنصری را که بعد از ساختش اضافه شده نبیند. اگر در دامپ یا باگ «گاهی عنصر نیست» دیدید، عکس دقیق را با کپی زیر قفل یا ساختار تغییرناپذیر منتشرشده بگیرید نه با امید به پیمایش زنده. Map پرخواندن و پرنوشتن هم‌زمان `ConcurrentHashMap` است. فهرست شنوندهٔ نادر `CopyOnWriteArrayList`. کار بین نخ‌ها با سقف `ArrayBlockingQueue`. تحویل بدون بافر `SynchronousQueue`. اولویت `PriorityBlockingQueue` به‌علاوهٔ سقف بیرونی، چون خودش بی‌کران است.

ساختار هم‌زمان عمل تکی را امن می‌کند نه منطق کسب‌وکار چندگامه را. صف کران‌دار فشار برگشتی است. `compute` را به contains و put ترجیح دهید.

فصل بعد هماهنگی جریان را از محافظت داده جدا می‌کند. چفت یک‌بار، مانع تکرارشونده، و مجوز برای سقف پایگاه.

---

**قبلی:** [۱۴. قفل صریح](14-explicit-locks-reentrantlock-rwlock-condition.md) · **بعدی:** [۱۶. Synchronizerها](16-synchronizers-latch-barrier-semaphore-phaser.md)
