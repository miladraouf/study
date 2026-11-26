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

# ۱۶. Pluginهایی که کار واقعی را می‌کنند

**هدف یادگیری:** چهار افزونهٔ پیش‌فرض مسیر JAR را بشناسید و بدانید ورودی و خروجی هر کدام روی دیسک کجاست.

**پیش‌نیاز:** [فصل ۱۵](15-multi-module-and-reactor.md)

**خروجی پایان فصل:** یک خطای ساخت را به Compiler، Resources، Surefire یا Jar نسبت دهید و تنظیم حداقل هر کدام را در POM پیدا کنید.

---

## ۱۶.۱ کامپایلر ترجمه می‌کند و منابع کپی می‌شوند

Compiler Plugin در Goal compile سورس main را به target/classes می‌برد و در testCompile سورس تست را به test-classes. پشت صحنه Compiler API یا javac است. تنظیم پایدار برای انتخاب نسخهٔ زبان روی خط‌های تازهٔ جاوا release است. release هم زبان پذیرفته‌شده و هم API کتابخانهٔ استاندارد همان نسخه را با هم تنظیم می‌کند. جفت قدیمی source و target فقط شکل زبان و نسخهٔ بایت‌کد را می‌گوید و ممکن است اجازه دهد API جدیدی را صدا بزنید که در JDK مقصد وجود ندارد. خطا دیرتر موقع اجرا روی آن JDK دیده می‌شود. همان اختلاف زمان [فصل ۴](04-three-times-compile-build-and-runtime.md). نسخهٔ خود افزونه را در pluginManagement والد قفل کنید. encoding را UTF-8 بگذارید تا حرف فارسی روی ماشین با locale دیگر نشکند. Annotation Processor اگر در مسیر پردازنده باشد حین همین Goal اجرا می‌شود. Processor شکست‌خورده خطای Compile است حتی اگر سورس دست‌نویس شما درست باشد. سرویس سفارش را با release هفده ببندید تا روی سرور هفده غافلگیر نشوید.

Resources Plugin محتوای main/resources را به classes کپی می‌کند. Filtering اگر روشن باشد جای‌نگهدار را با property زمان ساخت عوض می‌کند. اگر روشن نباشد فایل همان بایت‌ها را دارد. Filtering روشن روی فایل دودویی بایت را خراب می‌کند چون آن را متن فرض کرده. فیلتر را به properties و xml محدود کنید. [فصل ۱۸](18-profiles-properties-and-filtering.md). اگر resource را بعد از ساخت دستی در classes عوض کنید java از روی classes تغییر را می‌بیند ولی package بعدی ممکن است JAR را از نو و بدون آن تغییر بسازد. مرجع پوشهٔ src است.

## ۱۶.۲ Surefire واحد است و Failsafe یکپارچه و Jar فقط classes را می‌بندد

Surefire به فاز test وصل است. کلاس‌ها را با نام الگو پیدا می‌کند معمولاً یک JVM جدا fork می‌کند Test classpath را می‌دهد و اگر تست شکست بخورد کد خروج غیرصفر برمی‌گرداند. گزارش در surefire-reports است. تنظیم حافظهٔ تست مال این افزونه است argLine نه MAVEN_OPTS. وقتی پوشش کد و Surefire هر دو argLine می‌خواهند باید ادغام را رعایت کنید وگرنه یکی اثر دیگری را پاک می‌کند. skipTests اجرا را رد می‌کند. maven.test.skip کامپایل تست را هم. تست قرمز را با این پرچم‌ها در CI مخفی نکنید. Failsafe برای تست یکپارچه است. معمولاً integration-test اجرا می‌کند و verify را محل شکستن ساخت می‌گذارد تا post-integration-test فرصت خاموش کردن محیط را داشته باشد. اگر فقط Goal تست را بدون verify وصل کنید شکست تست یکپارچه ممکن است ساخت را قرمز نکند. لاگش تست fail شد دارد و در پایان BUILD SUCCESS. نام کلاس‌ها را الگوی IT نگه دارید تا Surefire آن‌ها را به‌اشتباه در فاز test نبرد. Jar Plugin در فاز package محتوای classes را در JAR می‌گذارد. کلاس تست وارد نمی‌شود. وابستگی‌ها وارد نمی‌شوند. Main-Class فقط با پیکربندی Manifest. [فصل ۱۳](13-running-the-artifact.md). برای WAR به‌جای این افزونه War Plugin است و WEB-INF/lib وابستگی‌های compile و runtime را کپی می‌کند. پس جملهٔ JAR کتابخانه وابستگی را داخل خودش ندارد برای WAR ساده درست نیست. نوع packaging را همیشه در جمله بیاورید. [فصل ۲۰](20-packaging-and-runtime-classpath.md). افزونه هم آرتیفکت است. بدون نسخهٔ صریح به پیش‌فرض همان توزیع میون وابسته‌اید. Wrapper نسخهٔ میون را ثابت می‌کند. قفل کردن نسخهٔ Compiler و Surefire و Jar در والد رفتار را کامل‌تر می‌کند. help:describe جزئیات پارامتر همان افزونه را می‌گوید به شرطی که نسخه همان باشد که پروژه استفاده می‌کند. تمرین: خط نحوی غلط آخرین --- قبل از خطا compiler باشد. assertion غلط خط قبل surefire و JAR ساخته نشود. app.properties را با jar tf داخل JAR پیدا کنید.

## ۱۶.۳ جمع‌بندی

هر خط --- یک Goal است. خطا را به همان افزونه نسبت دهید. فصل بعد نسخه را یک جا مدیریت می‌کند.

---

**قبلی:** [۱۵. Reactor](15-multi-module-and-reactor.md)  
**بعدی:** [۱۷. نسخه و BOM](17-versions-bom-and-dependency-management.md)
