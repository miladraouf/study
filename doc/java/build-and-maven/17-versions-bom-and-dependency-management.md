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

# ۱۷. نسخه، dependencyManagement و BOM

**هدف یادگیری:** نسخه را یک جا مدیریت کنید و فرق «وابسته هستم» با «اگر وابسته شدی این نسخه را بردار» را در POM بخوانید.

**پیش‌نیاز:** [فصل ۱۶](16-plugins-that-do-the-work.md)

**خروجی پایان فصل:** یک BOM را با import وارد کنید، وابستگی را بدون نسخهٔ محلی اعلان کنید، و در درخت ببینید نسخه از کجا آمده.

---

## ۱۷.۱ مدیریت نسخه تحمیل وابستگی نیست

اگر در ده ماژول نسخهٔ Jackson نوشته شود دیر یا زود دو عدد مختلف می‌ماند. میانجی‌گری میون یک عدد را روی classpath می‌گذارد و دیگری را حذف می‌کند. [فصل ۲۱](21-conflicts-mediation-and-enforcer.md). حتی اگر ساخت سبز باشد رفتار Runtime مال نسخه‌ای است که برنده شد نه مال هر عددی که جایی در POM نوشته شده. هدف این فصل این است که عدد یک منبع داشته باشد. dependencyManagement می‌گوید اگر جایی در این پروژه این مختصات بدون نسخه یا در تعارض آمد نسخه و Scope مدیریت‌شده این است. تا وقتی یک dependency واقعی به gson اضافه نکنید gson روی Classpath نیست و داخل آرتیفکت شما هم اثر اجرایی ندارد. این برعکس dependencies است. فرزندهای یک والد بلوک management را به ارث می‌برند و می‌توانند وابستگی را بدون version بنویسند. اگر management نسخه را نداشته باشد حذف version خطای Resolve است. صورتحساب فروشگاه Jackson را در management نگه می‌دارد تا هر ماژول عدد جدا ننویسد.

BOM پروژه‌ای است با packaging pom که عمدتاً dependencyManagement دارد و JAR کد ندارد. مصرف‌کننده آن را با type pom و scope import وارد می‌کند. اثرش وارد کردن فهرست نسخهٔ BOM به فهرست شماست. بعد وابستگی واقعی به jackson-databind را بدون نسخه می‌نویسید و عدد از BOM می‌آید. BOM شما را به آن کتابخانه وابسته نمی‌کند. فقط جلوی عددهای ناهماهنگ را می‌گیرد. هنوز باید وابستگی مستقیم همان قطعه‌ای را که import می‌کنید اعلام کنید. در میون ۴ packaging اختصاصی bom هست. روی ۳.۹ همان type pom و scope import را رعایت کنید. اگر دو منبع برای یک مختصات نسخه بدهند اعلان نسخه در خود dependencies همان POM مدیریت را می‌پوشاند. dependencyManagement نزدیک‌تر فرزند بر والد غلبه می‌کند. بین importها ترتیب اعلان مهم است. به‌جای حفظ کردن همهٔ حالت‌ها بعد از تغییر BOM درخت را با includes فیلتر کنید. اگر نسخه با انتظار فرق دارد effective POM را برای همان artifactId جست‌وجو کنید.

## ۱۷.۲ property لایهٔ نازک است و pluginManagement قرینه است

بعضی والدها نسخه را در property می‌گذارند و در management از آن استفاده می‌کنند. برای یک خانواده قابل‌قبول است. اگر هر وابستگی یک property بی‌ربط داشته باشد POM شلوغ می‌شود بدون فایدهٔ BOM. BOM را وقتی ترجیح دهید که ناشر کتابخانه خودش هماهنگی نسخه‌ها را تضمین کرده مثل Jackson یا JUnit یا بوم اسپرینگ. عدد را در property و دوباره سخت داخل version ننویسید. یک منبع کافی است. pluginManagement همان ایده برای افزونه‌هاست. نسخه و تنظیم پیش‌فرض اگر فرزند افزونه را خواست. خودبه‌خود اجرا نمی‌شود. قفل کردن Compiler و Surefire در والد همراه Wrapper نسخهٔ میون رفتار ساخت سرویس سفارش را پایدار می‌کند.

## ۱۷.۳ جمع‌بندی

management نسخه می‌دهد نه وابستگی. BOM فهرست هماهنگ است. درخت را بعد از تغییر بخوانید. فصل بعد Profile را فقط روی ساخت نگه می‌دارد نه روی java یک ساعت بعد.

---

**قبلی:** [۱۶. Pluginهای اصلی](16-plugins-that-do-the-work.md)  
**بعدی:** [۱۸. Profile و Filtering](18-profiles-properties-and-filtering.md)
