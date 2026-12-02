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

# ۷. یافتن کلاس: Classpath، Module Path و خطاهای رایج بارگذاری

**هدف یادگیری:** بفهمید JVM کلاس را از کجا می‌آورد و پیام‌های Load Failure را درست ترجمه کنید.

**پیش‌نیاز:** [فصل ۶](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md)

**خروجی پایان فصل:** وقتی فروشگاه بالا نمی‌آید، `ClassNotFoundException` را از `NoClassDefFoundError` جدا می‌کنید و می‌گویید کدام JAR بایت کلاس سفارش را آورده است.

---

## ۷.۱ سه قدم تا کلاس قابل استفاده شود

وقتی کد به `com.shop.OrderService` ارجاع می‌دهد، JVM اول تشخیص می‌دهد کدام ClassLoader مسئول است. بعد بایت‌ها را از Classpath یا ماژول یا منبع سفارشی می‌خواند. بعد Link و Initialize می‌کند. شکست هر مرحله پیام خودش را دارد. فرآیند ممکن است پیش از `main` بمیرد و ۴۲ هرگز به پورت نرسد.

`java -cp` فهرست JAR را می‌دهد. روی ویندوز جداکننده نقطه‌ویرگول است و روی یونیکس دونقطه. ترتیب مهم است. تا پیش از سخت‌گیری JPMS اولین تعریف برنده است. داخل JAR فایل `.class` با مسیر بسته است و `META-INF/MANIFEST.MF` در حالت `-jar` ممکن است `Main-Class` و `Class-Path` داشته باشد. اگر Main-Class غلط باشد راه‌انداز اصلاً به سرویس سفارش نمی‌رسد.

از جاوا ۹ Module Path ماژول صریح با `module-info.java` است. `exports` و `opens` و `requires` کپسوله‌سازی را سخت‌تر می‌کنند. بسیاری از برنامه‌های قدیمی هنوز دنیای Classpath‌اند و ماژول‌ها را automatic می‌بینند. عمق بارکننده و JPMS در فصل ۱۲ است. `IllegalAccessError` در این دنیا رایج‌تر از گذشته است.

## ۷.۲ پیدا نشدن با ناسازگاری باینری یکی نیست

`ClassNotFoundException` یعنی `Class.forName` یا بارکنندهٔ صریح کلاس را پیدا نکرد. اغلب در API قدیمی چک‌شونده است. `NoClassDefFoundError` یعنی کلاس موقع کامپایل بوده و موقع اجرا برای Resolve یا Initialize پیدا نشد، یا Init قبلی همان کلاس شکست خورده و خطا کش شده. `NoSuchMethodError` و `NoSuchFieldError` نسخهٔ باینری ناسازگارند.

وابستگی جهنم. `VerifyError` بایت‌کد نامعتبر یا ابزار خراب است. `ExceptionInInitializerError` یعنی `<clinit>` استثنا داده و علت ریشه در Cause است. قانون سرانگشتی این است که اولی اغلب «پیدا نشد» است و دومی اغلب «موقع نیاز واقعی در پیوند یا Init مشکل است».

دو نسخه از یک کتابخانه روی Classpath خطای عجیب متد در تولید می‌سازد و در تست نسخهٔ دیگری Resolve شده. قفل وابستگی، جابه‌جایی سایه، یا بارکنندهٔ جدا در کارگزار برنامه درمان سمت ساخت است. سؤال زیرساخت این است که کدام Loader کدام بایت را آورد. `jcmd VM.classloader_stats` و `Foo.class.getClassLoader()` همان را نشان می‌دهند.

`jar tf` بگوید کلاس داخل Artifact هست یا نه. درخت Maven تعارض نسخه را نشان می‌دهد. `-verbose:class` موقتاً می‌گوید کلاس از کدام JAR بار شد. در JPMS `--show-module-resolution` گراف را نشان می‌دهد.

fat-JAR ناقص اگر افزونهٔ Shade متد را جا انداخته باشد، کلاس هست و متد نیست و `NoSuchMethodError` می‌آید. تفاوت حروف بسته روی دیسک بی‌تفاوت به حروف در برابر CI لینوکسی، کلاس را «نیست» نشان می‌دهد. چند binding همزمان SLF4J لاگ را قاطی می‌کند و گاهی کلاس را دو بار به شکل ناسازگار می‌آورد. موجودی در هیچ‌کدام از این‌ها کم نشده. فرآیند یا بالا نیامده یا در اولین استفادهٔ کلاس مرده است.

## ۷.۳ جمع‌بندی

کلاس سفارش از یک بارکننده و یک JAR می‌آید. پیدا نشدن با شکست Init و با نسخهٔ ناسازگار سه پیام متفاوت است. اولین تعریف روی Classpath برنده است تا وقتی ماژول خلافش را بگوید. `-verbose:class` حدس «حتماً داخل JAR است» را تمام می‌کند.

فصل بعد همان شکست را وقتی فرآیند بالا آمده و درخواست داخل متد مرده، از روی قاب‌های پشته می‌خواند.

---

**قبلی:** [۶. ابزارهای تشخیص](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md)  
**بعدی:** [۸. Stack Trace عمیق](08-stack-traces-exceptions-and-frames.md)
