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

# ۷. سلسله‌مراتب Reader و Writer

**هدف یادگیری:** سلسله‌مراتب کاراکتری را بشناسید، تفاوتش با جریان بایت را بگویید، و برای متن مجموعهٔ نویسهٔ صریح و میانگیر درست انتخاب کنید.

**پیش‌نیاز:** [فصل ۶](06-inputstream-outputstream-hierarchy.md) و مجموعهٔ نویسه از [فصل ۳](03-bytes-vs-characters-and-charset.md).

**خروجی پایان فصل:** یادداشت سفارش را با `BufferedReader` یا پل `InputStreamReader` و UTF-8 می‌نویسید، دام `FileReader` قدیمی را می‌دانید، و `lines` را جایی به کار می‌برید که خط‌به‌خط بشمارد نه این‌که کل فایل را در حافظه بریزد.

---

## ۷.۱ خواننده برای متن است و تصویر را فاسد می‌کند

جریان بایت واحدش `byte` است. خواننده و نویسنده واحدشان `char` است، UTF-16 در جاوا. برای متن طراحی شده‌اند. زیر پوست هنوز بایت از دیسک یا شبکه می‌آید و مجموعهٔ نویسه بین بایت و `char` می‌نشیند. اگر داده تصویر یا ZIP یا پروتکل باینری است به جریان یا کانال بروید نه خواننده. `new FileReader("image.png")` داده را فاسد می‌کند چون بایت تصویر را کاراکتر تفسیر می‌کند. رسید متنی مشتری ۴۲ خواننده می‌خواهد. پیوست PNG همان سفارش جریان بایت.

نسخه‌های قدیمی `FileReader` و `FileWriter` از مجموعهٔ نویسهٔ پیش‌فرض JVM استفاده می‌کردند. روی ویندوز قدیمی اغلب یک صفحهٔ کد محلی. فایلی که روی یک ماشین UTF-8 است روی ماشین دیگر خراب خوانده می‌شود. از جاوا ۱۱ سازنده با `Charset` اضافه شد. در کد تازه باز هم پل صریح بهتر است. `Files.newBufferedReader` و `newBufferedWriter` با `StandardCharsets.UTF_8` روی مسیر و خواهر `out.txt`. اگر مجبور به `FileReader` هستید حداقل UTF-8 را بدهید. `read` یک‌به‌یک کاراکتر معمولاً کند است. میانگیر کنید.

## ۷.۲ پل بایت را به خط تبدیل می‌کند و بستن بیرونی درونی را هم می‌بندد

`InputStreamReader` و `OutputStreamWriter` یک جریان بایت می‌گیرند و با مجموعهٔ نویسه رمزگشایی یا رمزگذاری می‌کنند. فایل را باز کنید، خواننده با UTF-8، `BufferedReader`، و تا `readLine` تهی نشده خط را چاپ کنید. برای نوشتن نویسنده با UTF-8 و `BufferedWriter` و `write("سلام، دنیا")` و `newLine`. مجموعهٔ نویسه را همیشه صریح بنویسید. خواندن کاراکتربه‌کاراکتر بدون میانگیر یعنی فراخوانی سیستم زیاد. `BufferedReader` بافر داخلی دارد و `readLine` برای متن خط‌به‌خط مناسب است. می‌توانید اندازه را ۸۱۹۲ بدهید. `BufferedWriter` پیش از بستن یا `flush` ممکن است داده را نگه دارد. در try-with-resources با بستن درست خالی می‌شود. اگر طرف دیگر باید بلافاصله ببیند خودتان `flush` بزنید. لاگی که فرآیند دیگر همین حالا باید بخواند بدون خالی کردن هنوز در میانگیر شماست.

برای متن در حافظه `StringReader` روی `"line1\nline2\n"` و `readLine` برابر `line1`. `CharArrayWriter` و `toCharArray`. `StringWriter` و `toString` برای جمع کردن خروجی. کاربرد رایج گرفتن خروجی متدی است که `Writer` می‌گیرد، بدون لمس دیسک. تست قالب رسید همین است.

`PrintWriter` متدهای `print` و `println` و `printf` دارد و استثنا را به‌صورت پیش‌فرض قورت می‌دهد. باید `checkError` بزنید. برای لاگ و خروجی متنی راحت است. برای پروتکل حساس به خطا مراقب باشید. سازنده با `OutputStreamWriter` و UTF-8 و `true` یعنی خالی کردن خودکار روی `println`. `printf(Locale.ROOT, "count=%d%n", 42)` عدد را وابسته به زبان محلی عجیب نمی‌کند. مقایسه با `PrintStream` در [فصل ۹](09-buffering-filters-and-printing.md) است.

از جاوا ۸ `BufferedReader.lines` یک `Stream<String>` می‌دهد. فیلتر خط‌هایی که `ERROR` دارند و `count`. جریان را با بستن خواننده تمام کنید. معمولاً همان try روی خواننده کافی است. برای فایل خیلی بزرگ `lines` هنوز خط‌به‌خط می‌خواند و کل فایل را در حافظه نمی‌ریزد مگر جمع کنید. از جاوا ۱۱ `Files.readString` و `writeString` برای فایل کوچک مناسب‌اند. فصل ۱۰. شمارش خطای لاگ شبانه را با `lines` بشمارید نه با خواندن یک‌جا.

## ۷.۳ جمع‌بندی

فایل متنی روزمره `Files.newBufferedReader` و Writer با UTF-8 است. بایت از شبکه به‌علاوهٔ متن یعنی پل و میانگیر. خروجی فرمت‌دار `PrintWriter` با آگاهی از خطا. تست بدون فایل `StringReader` و `StringWriter`. دادهٔ باینری جریان یا کانال است نه خواننده. فایل کوچک یک‌جا `readString` و `writeString`. `FileReader` بدون مجموعهٔ نویسه روی محیط چندزبانه، فراموش کردن میانگیر، فرض این‌که `readLine` جداکنندهٔ خط را هم برمی‌گرداند، و خواندن UTF-8 با Latin-1 که متن درهم می‌سازد، دام‌های این لایه‌اند. بستن فقط `BufferedReader` در زنجیرهٔ استاندارد معمولاً درونی را هم می‌بندد. زنجیره را خودتان با try-with-resources بسازید و به دو مالک تکیه نکنید.

فصل بعد همان مسیر را با کلاس قدیمی `File` نشان می‌دهد و می‌گوید چرا `false` برگشتی به‌جای استثنا، دیسک پر را از «از قبل وجود داشت» جدا نمی‌کند.

---

**قبلی:** [۶. سلسله‌مراتب InputStream و OutputStream](06-inputstream-outputstream-hierarchy.md)  
**بعدی:** [۸. API کلاسیک File و محدودیت‌هایش](08-classic-file-api-and-limits.md)
