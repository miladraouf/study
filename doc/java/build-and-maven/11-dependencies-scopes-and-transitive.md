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

# ۱۱. وابستگی: مستقیم، گذرا و Scope

**هدف یادگیری:** بفهمید میون کدام JAR را برای کدام زمان روی Classpath می‌گذارد و چرا یک کتابخانه در POM شما نیست ولی در ساخت هست.

**پیش‌نیاز:** [فصل ۱۰](10-lifecycle-phases-goals-and-plugins.md)

**خروجی پایان فصل:** یک `dependency:tree` را بخوانید، Scope را تفسیر کنید، و بگویید یک JAR در JAR نهایی شما کپی می‌شود یا نه.

---

## ۱۱.۱ Scope مرز زمان و مرز انتشار است

وابستگی ارجاع به آرتیفکت دیگری است با مختصات. اعلان یعنی هنگام ساخت آن آرتیفکت باید Resolve شود و طبق Scope روی Classpath مناسب بیاید. Gson بدون Scope یعنی compile. نسخه را اینجا یا در dependencyManagement ثابت کنید. نسخهٔ خالی در عمل یعنی از مدیریت نسخه بیاید و اگر هیچ جا مدیریت نشده Resolve می‌شکند. بازهٔ نسخه مثل [1.0,2.0) ساخت را غیرقابل‌تکرار می‌کند. [فصل ۲۱](21-conflicts-mediation-and-enforcer.md).

compile برای Compile اصلی و Runtime و تست بله و مصرف‌کننده آن را گذرا می‌بیند. runtime برای Compile اصلی خیر و برای Runtime و تست بله. provided برای Compile بله و Runtime خیر چون توقع می‌رود محیط بدهد و مصرف‌کننده نمی‌بیند. test فقط تست. system شبیه provided با مسیر فایل محلی است و استفاده نکنید چون ساخت را به ماشین گره می‌زند. import فقط داخل dependencyManagement برای آوردن BOM. [فصل ۱۷](17-versions-bom-and-dependency-management.md). runtime برای درایور JDBC کلاسیک است. کد شما به API استاندارد وصل است و درایور فقط موقع اجرا لازم است. اگر اشتباهاً کلاس درایور را در سورس import کنید Compile می‌شکند و این شکست مفید است. provided برای API سرولت روی کانتینر. کامپایلر HttpServlet را می‌بیند ولی JAR سرور را داخل WAR کپی نمی‌کنید. test برای JUnit. اگر Scope را فراموش کنید و JUnit روی compile بماند مشتریان شما هم به JUnit وابسته می‌شوند. JAR شما کلاس‌های وابستگی را داخل خودش کپی نمی‌کند مگر shade. Scope فقط می‌گوید classpath و POM منتشرشده چطور باشند. [فصل ۲۰](20-packaging-and-runtime-classpath.md). درایور پستگرس سفارش مشتری ۴۲ را runtime بگذارید نه compile اگر فقط موقع اجرا لازم است.

## ۱۱.۲ گذرا از POM وابسته‌تان می‌آید و exclusion شاخه را قطع می‌کند

هر آرتیفکت یک POM دارد. میون POM همان وابستگی را می‌خواند و وابستگی‌های compile و runtime آن را هم می‌آورد. این‌ها گذرا هستند. شما gson نوشته‌اید اگر گسون به چیز دیگری وابسته باشد آن هم روی درخت ظاهر می‌شود. JUnit با test وابستگی‌هایش برای تست شما می‌آید و به مصرف‌کننده تحمیل نمی‌شود. optional گذرا منتقل نمی‌شود. قراردادش این است که اگر خودت لازم داری مستقیم اعلان کن. dependency:tree درخت را نشان می‌دهد و انتهای خط Scope است. verbose برای دیدن چرا یک نسخه حذف شده. نزدیک‌ترین تعریف برنده است نه لزوماً بالاترین شماره. [فصل ۲۱](21-conflicts-mediation-and-enforcer.md). list فقط مختصات نهایی. اگر کتابخانه‌ای وابسته‌ای می‌آورد که نمی‌خواهید exclusion بدون نسخه کل آن artifactId را از آن شاخه حذف می‌کند. اگر برنامه در Runtime همان کلاس را لازم داشته باشد Compile ممکن است هنوز سبز بماند و Run بشکند. بعد از exclusion دوباره درخت را ببینید. درخت تصمیم میون برای Classpath ساخت است. سرور تولید ممکن است JAR اضافه از agent ببیند که در درخت نیست. برعکس provided در درخت هست و در java -jar تنها نیست. برای این‌که ببینید POM منتشرشده به مصرف‌کننده چه خواهد گفت به Scopeها نگاه کنید نه به پوشهٔ target که همهٔ JARهای Compile را برای راحتی ساخت دانلود کرده. ساخت موفق یعنی Resolve و Compile تمام شده نه این‌که یک فرایند با همین درخت الان بالا آمده. تمرین: JUnit با test، بعد عمداً Scope را بردارید تا مشتری هم JUnit بگیرد، Gson را اضافه کنید و ببینید کلاس‌های Gson داخل JAR شما نیستند بعد بدون Gson روی Classpath اجرا کنید و خطای Runtime را با Compile مقایسه کنید.

## ۱۱.۳ جمع‌بندی

مستقیم را شما می‌نویسید. گذرا از درخت می‌آید. Scope تعیین می‌کند کی روی Classpath باشد و کی به مصرف‌کننده برسد. فصل بعد مسیر JAR از اینترنت تا مخزن محلی را دنبال می‌کند.

---

**قبلی:** [۱۰. Lifecycle و Plugin](10-lifecycle-phases-goals-and-plugins.md)  
**بعدی:** [۱۲. مخزن محلی و راه دور](12-repositories-local-central-install-deploy.md)
