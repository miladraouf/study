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

# ۱۲. ClassLoader عمیق و JPMS

**هدف یادگیری:** سلسله‌مراتب ClassLoader، هویت کلاس، و قواعد JPMS را به هم وصل کنید.

**پیش‌نیاز:** [فصل ۱۱](11-bytecode-and-reading-methods-with-javap.md) و [فصل ۷](07-finding-classes-classpath-modules-and-load-errors.md)

**خروجی پایان فصل:** می‌گویید چرا دو کلاس سفارش با یک نام باینری ناسازگارند، واگذاری به والد چطور جلوی جایگزینی `Object` را می‌گیرد، و `exports` بدون `public` بودن کافی نیست.

---

## ۱۲.۱ نام کلاس به‌تنهایی نوع نیست

هویت یک کلاس در JVM جفت نام باینری و ClassLoader تعریف‌کننده است. `com.shop.Order` که Loader-A بار کرده با همان نام در Loader-B دو نوع جدا است. تبدیل بین آن‌ها `ClassCastException` عجیب می‌دهد، در حالی که سورس «همان کلاس» را نشان می‌دهد. این ریشهٔ درد افزونه و کارگزار برنامه است. سفارش افزونه را نمی‌شود به متد هسته داد، چون دو نوع‌اند نه دو نمونه.

مدل کلاسیک اول به والد واگذار می‌کند. Bootstrap بومی است و هسته مثل `Object` را بار می‌کند. بعد Platform. بعد System یا Application که `-cp` را می‌بیند.

درخواست Load معمولاً اول به والد می‌رود تا کسی کلاس هسته را با نسخهٔ خودش عوض نکند. بعضی محیط‌ها، مثل کانتینر Servlet برای وب‌اپ، برای کلاس خود برنامه فرزند-اول هستند. بارکنندهٔ سفارشی برای افزونه، جداسازی، بازنشانی داغ، و رمزگشایی در پرواز است. ریسک‌ها نشت Metaspace است اگر Loader و کلاس‌هایش جمع نشوند، نقض واگذاری و ناامنی، و در نسخه‌های قدیمی‌تر قفل و بن‌بست هنگام بارگذاری موازی. اگر Loader قدیمی بعد از استقرار تازه زنده بماند، کلاس سفارش قبلی در Metaspace می‌ماند و Heap ممکن است خلوت باشد.

## ۱۲.۲ ماژول حتی public را بدون exports پنهان می‌کند

`module-info` با `requires` وابستگی را اعلام می‌کند، با `exports` بسته‌ای را برای کامپایل و اجرا در دسترس دیگران می‌گذارد، با `opens` بازتاب را برای چارچوب مجاز می‌کند، و با `provides` و `uses` Service Loader را قوی‌تر می‌کند. تغییر ذهنی این است که کپسوله‌سازی بین ماژول‌ها در سطح بسته است. `public` بودن کافی نیست اگر بسته export نشده باشد. کد Classpath کلاسیک وارد Unnamed Module می‌شود و برای سازگاری خوانایی گسترده دارد. JAR روی Module Path بدون `module-info` Automatic Module است. این پل مهاجرت است نه طراحی نهایی.

Spring و Hibernate اغلب بازتاب عمیق می‌خواهند. از جاوا ۱۶ محدودیت سخت‌تر شده و گاهی `--add-opens java.base/java.lang=ALL-UNNAMED` لازم می‌شود. در تولید این پرچم را آگاهانه و مستند بگذارید. نشانهٔ وابستگی به کپسوله‌سازی شکسته است، نه یک پیش‌فرض بی‌خطر.

`ServiceLoader` با `META-INF/services` یا بخش `provides` پیاده‌سازی را پیدا می‌کند. شکستش اغلب «پیاده‌سازی پیدا نشد» در اجراست نه خطای کامپایل. فروشگاه بالا می‌آید و اولین سفارش می‌فهمد پیاده‌سازی قیمت نیست.

## ۱۲.۳ جمع‌بندی

نوع برابر است با نام به‌علاوهٔ بارکننده. واگذاری به والد هسته را از جایگزینی حفظ می‌کند و Loader زنده Metaspace را نگه می‌دارد. `exports` مرز ماژول است و پرچم باز کردن بازتاب را مستند کنید.

مسیر کلاس از دیسک تا نوع زمان اجرا و خواندن بایت‌کد تا این‌جا کامل است. فصل بعد ثابت می‌کند کدام ارجاع هنوز شیء سفارش مرده را زنده نگه داشته است.

---

**قبلی:** [۱۱. Bytecode](11-bytecode-and-reading-methods-with-javap.md)  
**بعدی:** [۱۳. نشت حافظه و Heap Dump](13-memory-leaks-heap-dumps-and-common-patterns.md)
