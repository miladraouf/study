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

# ۱۰. Lifecycle، Phase، Goal و Plugin

**هدف یادگیری:** فرق فاز و Goal را طوری یاد بگیرید که بدانید یک فرمان تا کجا پیش می‌رود و چه چیزی را اجرا نمی‌کند.

**پیش‌نیاز:** [فصل ۹](09-standard-directory-layout.md)

**خروجی پایان فصل:** برای `mvn test`، `mvn package` و `compiler:compile` بگویید کدام فازها طی می‌شوند و خروجی محتمل روی دیسک چیست.

---

## ۱۰.۱ فاز جا برای کار است و Goal خود کار است

فاز یک نام در فهرست مرتب چرخه است مثل compile یا package و خالی از منطق است. افزونه یک آرتیفکت که کد اجرایی ساخت را دارد مثل Compiler Plugin. Goal یک کار مشخص داخل افزونه مثل compile داخل Compiler Plugin با نام خط فرمان compiler:compile. اتصال Goal به فاز را binding می‌گویند. packaging نوع jar یک دسته binding پیش‌فرض دارد و شما می‌توانید binding اضافه کنید. در چرخهٔ default تا فاز خواسته‌شده از بالا به پایین اجرا می‌شود. validate و initialize و تولید و پردازش سورس و منبع، compile ترجمهٔ سورس اصلی، بعد تست‌کامپایل و test، بعد package و در صورت نیاز integration و verify و install و deploy. همهٔ این فازها همیشه افزونهٔ مخصوص شما را ندارند. فاز بدون binding سریع رد می‌شود. وجود اسم فاز یعنی جا برای کار هست نه این‌که الان کار سنگینی اینجاست. چرخهٔ clean جداست. mvn clean package دو چرخه را درخواست می‌کند اول پاک‌سازی بعد default تا package. فازهای پیش و پس یکپارچه در میون ۴ با مدل before و after جایگزین شده‌اند. رفتار روزمرهٔ ۳.۹ همان جدول کلاسیک است. [فصل ۲۶](26-maven-4-versus-3-9.md).

برای packaging برابر jar اتصال‌های معروف این‌هاست. process-resources به resources:resources. compile به compiler:compile. process-test-resources به resources:testResources. test-compile به compiler:testCompile. test به surefire:test. package به jar:jar. install به install:install. deploy به deploy:deploy. پس mvn compile یعنی تا فاز compile از جمله کپی منبع و ترجمهٔ سورس اصلی. تست اجرا نمی‌شود. JAR ساخته نمی‌شود. برنامه Run نمی‌شود. mvn package تا jar:jar می‌رود و بنابراین surefire:test را هم زده است. شکست تست یعنی JAR فاز package ساخته نمی‌شود چون چرخه همان‌جا قطع می‌شود. mvn test تا تست می‌رود و JAR نمی‌سازد. کلاس‌ها در target/classes هستند. ساخت شبانهٔ سرویس سفارش اگر تست موجودی قرمز شود بسته نمی‌سازد حتی اگر ترجمه سبز بوده باشد.

## ۱۰.۲ فاز را صدا بزنید نه Goal بسته‌بندی را به‌تنهایی

jar:jar یک Goal است. اگر مستقیم صدا بزنید منطق همهٔ فازهای قبلی الزاماً مثل وقتی که فاز package را خواسته‌اید طی نمی‌شود. ممکن است JAR از کلاس‌های کهنهٔ target ساخته شود چون compile در این مسیر انجام نشده. عادت سالم برای ساخت متعارف فاز را صدا بزنید. Goal مستقیم برای کار موردی و تشخیص مثل dependency:tree. skipTests تست‌ها را اجرا نمی‌کند اما سورس تست هنوز compile می‌شود در مسیر معمول. maven.test.skip هم compile تست و هم اجرا را رد می‌کند. ساخت سبز با این پرچم‌ها یعنی بسته‌بندی بدون شواهد تست نه کیفیت تأیید شد. در CI این پرچم باید استثنا باشد. verify را وقتی بخواهید که چک‌های بعد از بسته‌بندی بخشی از تعریف تمام باشند. اگر بخواهید قبل از بسته‌بندی کار اضافه شود execution را به فاز وصل می‌کنید مثل enforcer روی validate. نسخه را روی افزونه سنجاق کنید. افزونه بدون نسخه از مجموعهٔ پیش‌فرض میون نسخه می‌گیرد و با ارتقای میون ممکن است رفتارش عوض شود. [فصل ۲۴](24-supply-chain-and-trusted-builds.md). لاگ معمولی خط‌های --- را نشان می‌دهد. نام افزونه، نسخه، Goal، شناسهٔ execution، نام ماژول. اگر خطا بعد از compiler آمده در ترجمه هستید. اگر بعد از surefire آمده ترجمه رد شده و تست شکست خورده. [فصل ۱۹](19-reading-build-failures.md). تمرین روی پروژهٔ فصل ۷: بعد از compile آیا JAR هست؟ بعد از test آیا کلاس تست در test-classes هست؟ بعد از clean آیا target مانده؟

## ۱۰.۳ جمع‌بندی

فاز مرحله است. Goal کار است. package تست را هم می‌زند مگر صریح رد کنید. فصل بعد وابستگی و Scope و گذرا را باز می‌کند.

---

**قبلی:** [۹. چیدمان پوشه‌ها](09-standard-directory-layout.md)  
**بعدی:** [۱۱. وابستگی‌ها](11-dependencies-scopes-and-transitive.md)
