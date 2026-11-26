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

# ۱۰. NIO.2 روزمره: Path و Files

**هدف یادگیری:** کارهای روزمرهٔ فایل را با `Path` و `Files` انجام دهید. ساخت مسیر، خواندن و نوشتن متن و بایت، کپی و جابه‌جایی، و پیمایش پوشه.

**پیش‌نیاز:** [فصل ۹](09-buffering-filters-and-printing.md)؛ محدودیت‌های `File` از [فصل ۸](08-classic-file-api-and-limits.md).

**خروجی پایان فصل:** ابزاری می‌نویسید که پوشه بسازد، فایل UTF-8 بخواند و بنویسد، با `walk` فایل پیدا کند، و با گزینه‌های باز و کپی امن کپی کند.

---

## ۱۰.۱ مسیر تغییرناپذیر است و اجزایش را سیستم‌عامل جدا می‌کند

از جاوا ۱۱ ترجیح با `Path.of` است. `Paths.get` معادل قدیمی‌تر است. `Path.of("data", "logs", "app.log")` و `Paths.get("data/logs/app.log")` و روی ویندوز اجزای `C:` و کاربران. مسیر تغییرناپذیر است و متدها مسیر تازه برمی‌گردانند. `base.resolve("src/Main.java")` فرزند را زیر پروژه می‌گذارد. `relativize` از والد فرزند به فایل دیگر می‌رسد. `a/../b/./c` با `normalize` می‌شود `b/c`. اگر آرگومان `resolve` مطلق باشد معمولاً جایگزین پایه می‌شود. رفتار را تست کنید. `relativize` هر دو را نسبی یا هر دو را مطلق هم‌ریشه می‌خواهد وگرنه ممکن است استثنا بخورد. `normalize` نقطه و نقطه نقطه را ساده می‌کند ولی پیوند نمادین را حل نمی‌کند. برای آن `toRealPath` که ورودی‌خروجی دارد و پیوند را دنبال می‌کند. مسیر ورودی کاربر برای رسید را نرمال کنید پیش از این‌که زیر پوشهٔ داده حل شود.

`Files.writeString` با UTF-8 یادداشت می‌نویسد و `readString` همان را می‌خواند. `readAllBytes` و `write` برای باینری کوچک. برای فایل بزرگ کل محتوا را در حافظه نریزید. `newBufferedReader` و `newBufferedWriter` با `CREATE` و `TRUNCATE_EXISTING`، خط را بخوانید، بزرگ بنویسید، خط تازه. خروجی شبانه را این‌طور خط‌به‌خط ببرید نه با `readAllBytes` چند گیگابایتی که `OutOfMemoryError` می‌دهد.

## ۱۰.۲ گزینهٔ باز قرارداد نوشتن را صریح می‌کند

`CREATE` اگر نبود می‌سازد. `CREATE_NEW` فقط اگر نبود وگرنه شکست. `APPEND` انتها می‌نویسد. `TRUNCATE_EXISTING` اول خالی می‌کند. `WRITE` و `READ` حالت دسترسی‌اند. `DELETE_ON_CLOSE` بعد از بستن حذف می‌کند، موقت. `SYNC` و `DSYNC` خالی کردن به دیسک را سخت‌گیر می‌کنند. `writeString` روی `audit.log` با `CREATE` و `APPEND` رویداد را ته فایل می‌چسباند. ممیزی سفارش مشتری ۴۲ را این‌طور اضافه کنید نه با باز کردن و بازنویسی کل فایل.

`createDirectories` روی والد مقصد، بعد `copy` با `REPLACE_EXISTING`. `move` با جایگزینی و `ATOMIC_MOVE` که ممکن است روی همهٔ فایل‌سیستم‌ها پشتیبانی نشود و بین دیسک‌ها `AtomicMoveNotSupportedException` بدهد. برای تغییر نام داخل یک حجم ایده‌آل است. `delete` اگر نباشد استثنا می‌دهد. `deleteIfExists` بولی برمی‌گرداند. `createDirectories` روی `var/log/app` والدین را هم می‌سازد. `exists` و `isDirectory` و `isRegularFile` و `isReadable` را با `LinkOption.NOFOLLOW_LINKS` می‌توانید روی پیوند کنترل کنید.

## ۱۰.۳ پیمایش را ببندید وگرنه توصیف‌گر پوشه نشت می‌کند

`newDirectoryStream(root, "*.java")` فقط جاواهای همان سطح را می‌دهد. `walk(root, 3)` تا عمق سه، فایل معمولی با پسوند md را چاپ می‌کند. `find` با پیش‌بین روی ویژگی و نامی که با `Test` شروع می‌شود. `walk` و `find` را در try-with-resources ببندید تا Handle پوشه روی درخت بزرگ نشت نکند. جست‌وجوی همهٔ رسیدهای متنی فروشگاه را این‌طور ببندید نه با بازگشت دستی روی `File` بدون بستن.

الگوی روزمره این است. مسیر را با `Path.of` بسازید و اگر ورودی کاربر است نرمال کنید. برای متن `readString` یا `writeString` یا خوانندهٔ میانگیر با UTF-8. برای کپی و جابه‌جایی `copy` و `move` با گزینهٔ صریح. برای درخت `walk` یا `find`. خطا را با `IOException` مدیریت کنید. پیام و نوع از `boolean` کلاسیک بهتر است. جزئیات ویژگی و دیده‌بان و امنیت مسیر در فصل‌های بعد است. دام‌ها این‌هاست. نبستن `walk`. `relativize` بین نسبی و مطلق. فرض پشتیبانی همیشگی حرکت اتمی روی شبکه. `readAllBytes` روی چند گیگابایت. پیمایش مسیر با `resolve(userInput)` بدون اعتبارسنجی که در [فصل ۲۱](21-security-temp-files-and-leak-prevention.md) می‌آید.

## ۱۰.۴ جمع‌بندی

کد تازه با `Path` و `Files` است. متن را با UTF-8 صریح بنویسید. کپی و جابه‌جایی را با گزینه بگویید چه می‌خواهید. پیمایش را مثل جریان ببندید.

فصل بعد همان بایت را typed می‌کند. عدد جادویی و نسخه و رشته با پیشوند طول، برای فایلی که متن خط‌محور نیست.

---

**قبلی:** [۹. Buffering، Filter Stream و چاپ متنی](09-buffering-filters-and-printing.md)  
**بعدی:** [۱۱. DataInput / DataOutput و فرمت باینری](11-datainput-dataoutput-and-binary.md)
