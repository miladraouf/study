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

# ۱۸. Profile، Property و Filtering

**هدف یادگیری:** بدانید Profile فقط ساخت را عوض می‌کند، و Filtering چه بایت‌هایی را قبل از رسیدن به Runtime بازنویسی می‌کند.

**پیش‌نیاز:** [فصل ۱۷](17-versions-bom-and-dependency-management.md)

**خروجی پایان فصل:** یک property را داخل یک فایل resource جایگزین کنید و نشان دهید که `java -jar` بدون زدن دوبارهٔ میون، Profile تازه‌ای اعمال نمی‌کند.

---

## ۱۸.۱ property زمان ساخت است نه متغیر محیط اجرای فردا

در POM مقدار نام‌دار مثل app.message. رجوع با ${...}. project.version نسخهٔ همین پروژه. project.basedir پوشهٔ همین ماژول. project.build.directory معمولاً target. env.VAR متغیر محیط همین فرایند مربوط به میون. غلط رایج این است که env.DATABASE_URL را در POM بگذارید و انتظار داشته باشید برنامه هنگام Run آن را از POM بخواند. POM در Runtime خوانده نمی‌شود. فقط اگر هنگام ساخت چیزی داخل یک resource نوشته شده باشد برنامه فایل ساخته‌شده را می‌بیند. Profile یک بلوک POM است که اگر فعال شود وابستگی و Plugin و property یا حتی resource اضافه را وارد POM مؤثر می‌کند. فعال‌سازی با Pprod. بدون آن آن property وجود ندارد مگر جای دیگری تعریف شده باشد. فعال‌سازی خودکار با JDK یا وجود فایل ممکن است ولی پنهان خواندن ساخت را سخت می‌کند. برای چیزهای مهم فعال بودن را صریح کنید و در لاگ CI بنویسید. help:active-profiles و effective-pom آنچه فعال است را نشان می‌دهند.

سناریوی غلط: عصر package با prod نزده‌اید شب روی سرور java -jar با Pprod می‌زنید. پرچم P مال java نیست. Profileای که موقع ساخت فعال نبوده داخل آرتیفکت نیست. سناریوی درست محدود: package با prod یک resource را با مقدار تولید می‌سازد و همان فایل داخل JAR می‌رود. از این به بعد آن مقدار ثابت آن آرتیفکت است تا دوباره بسازید. این الگو برای چیزی که بین محیط‌ها فرق دارد مثل آدرس پایگاه خطرناک است چون آرتیفکت دیگر برای هر محیط یکسان نیست. اصل [فصل ۲۳](23-reproducible-and-ci-friendly-builds.md) این است که یک آرتیفکت را به محیط‌ها ببرید و تنظیم محیط را از بیرون بدهید. Profile را برای تفاوت نوع ساخت بگذارید مثلاً تست اضافه یا یک Plugin تحلیل نه برای رمز تولید. رمز اصلاً از راه POM داخل JAR جاسازی نشود. اتصال پایگاه سفارش مشتری ۴۲ را با متغیر محیط سرور بدهید نه با پروفایل که سه JAR جدا برای سه محیط بسازد.

## ۱۸.۲ Filtering متن را بازنویسی می‌کند نه دودویی را

Filtering روشن روی properties جای‌نگهدار را عوض می‌کند. روی تصویر و فونت و keystore بایت را خراب می‌کند. دو بلوک resource یکی با filtering برای properties و یکی بدون برای بقیه. بعد از package محتوای فایل داخل JAR را با jar xf یا ابزار مشابه ببینید. اگر هنوز ${app.message} خام است filtering روشن نبوده یا Profile فعال نبوده. اگر مقدار prod داخل JAR است و شما بدون P دوباره package نزده‌اید هنوز همان عکس قبلی را اجرا می‌کنید. تمرین: property را در properties جایگزین کنید، با و بدون Profile دو JAR بسازید، با java -jar بدون میون نشان دهید Profile تازه اعمال نمی‌شود.

## ۱۸.۳ جمع‌بندی

Profile ساخت را عوض می‌کند نه فرایند یک ساعت بعد را. Filtering زمان ساخت است. تنظیم محیط را بیرون آرتیفکت نگه دارید. فصل بعد شکست ساخت را از لاگ می‌خواند.

---

**قبلی:** [۱۷. نسخه و BOM](17-versions-bom-and-dependency-management.md)  
**بعدی:** [۱۹. خواندن شکست ساخت](19-reading-build-failures.md)
