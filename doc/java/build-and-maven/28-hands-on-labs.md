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

# ۲۸. آزمایشگاه عملی

**هدف یادگیری:** مسیر صفر تا کار روزمره را روی یک پروژهٔ کوچک با دست اجرا کنید و خروجی هر قدم را با مدل ذهنی مقایسه کنید.

**پیش‌نیاز:** [فصل ۲۷](27-maven-gradle-and-scripts.md). برای هر آزمایش، فصل گفته‌شده را دم دست داشته باشید.

**خروجی پایان فصل:** پوشهٔ آزمایش را دور بریزید و از حافظه بگویید `compile` و `package` و `install` و `java -jar` هر کدام کدام Process را می‌سازند و کدام فایل را به جا می‌گذارند.

---

آزمایش‌ها را به ترتیب انجام دهید. هر کدام یک مشاهدهٔ مکتوب می‌خواهد: یک جمله، نه اسکرین‌شات نامرتب. اگر شکست با پیش‌بینی‌تان فرق داشت، همان‌جا لاگ را با [فصل ۱۹](19-reading-build-failures.md) طبقه کنید و جلو بروید.

## آزمایش ۱. بدون Maven

طبق [فصل ۳](03-java-javac-class-jar-and-launcher.md) کلاس `com.example.hello.Hello` را با `javac` و `java -cp` بسازید و اجرا کنید. بعد یک resource را فراموش کنید و ببینید کپی دستی لازم است.

مشاهده: Compile بدون JVM برنامه، و Run بدون تغییر دوبارهٔ سورس.

## آزمایش ۲. اولین POM

همان کلاس را به چیدمان [فصل ۹](09-standard-directory-layout.md) ببرید و POM [فصل ۷](07-install-jdk-wrapper-and-first-project.md) را بگذارید. `mvn compile`، سپس `mvn test`، سپس `mvn package`. بعد از هر کدام وجود `target/classes`، `target/surefire-reports` و فایل JAR را یادداشت کنید. انتظار: بعد از `compile` هنوز JAR نیست.

## آزمایش ۳. مرز اجرا

`java -jar` را قبل از تنظیم `mainClass` و بعد از آن بزنید. یک کتابخانه مثل Gson را به کد و به `<dependencies>` اضافه کنید. `package` سبز و `java -jar` قرمز را یک‌بار با چشم خودتان ببینید. سپس `exec:java`. [فصل ۱۳](13-running-the-artifact.md).

مشاهده: سه classpath ذهنی را در یک جدول کوچک بنویسید: تست، `-jar`، و `exec`.

## آزمایش ۴. Scope

JUnit را یک‌بار با `test` و یک‌بار — در شاخهٔ دور ریختنی — با حذف scope اضافه کنید. `dependency:tree` را نگه دارید. JAR را با `jar tf` ببینید که کلاس تست داخلش نیست. [فصل ۱۱](11-dependencies-scopes-and-transitive.md).

## آزمایش ۵. مخزن محلی

`mvn install` و پیدا کردن مسیر زیر `.m2/repository` طبق مختصات [فصل ۸](08-pom-coordinates-and-identity.md). یک پروژهٔ دوم که به اولی وابسته است را با `-o` کامپایل کنید. [فصل ۱۲](12-repositories-local-central-install-deploy.md).

## آزمایش ۶. والد و BOM

یک POM والد با `dependencyManagement` برای Gson بسازید. ماژول فرزند نسخه را ننویسد. نسخه را فقط در والد عوض کنید و درخت را ببینید. [فصل ۱۴](14-effective-pom-inheritance-and-super-pom.md) و [فصل ۱۷](17-versions-bom-and-dependency-management.md).

## آزمایش ۷. راکتور

`core` و `app` از [فصل ۱۵](15-multi-module-and-reactor.md). از ریشه package بگیرید. بعد فقط داخل `app` بدون install، و نتیجه را بنویسید. عمداً نسخهٔ `core` را یکی فرق بدهید و ببینید Resolve به مخزن می‌رود.

## آزمایش ۸. فیلتر و زمان

`app.properties` با `${app.message}` و دو بار package، با پروفایل و بی‌پروفایل. محتوا را از داخل JAR بخوانید نه از سورس. سپس JAR را فردا، بدون Maven، اجرا کنید و بپذیرید که پیام ثابتِ Build است. [فصل ۱۸](18-profiles-properties-and-filtering.md).

## آزمایش ۹. چهار شکست

همان چهار مورد انتهای [فصل ۱۹](19-reading-build-failures.md): نسخهٔ جعلی، سمبل غلط، assertion غلط، `mainClass` غلط. برای چهارمی تأکید کنید Build سبز می‌ماند.

## آزمایش ۱۰. تکرار هش

دو JAR پشت سر هم، مقایسهٔ هش، بعد `project.build.outputTimestamp` ثابت، مقایسهٔ دوباره. [فصل ۲۳](23-reproducible-and-ci-friendly-builds.md). اگر هش یکسان شد، یک جمله بنویسید که هنوز چه چیزهایی (JDK، Plugin، وابستگی) را قفل نکرده‌اید.

## آزمایش ۱۱. خواندن یک POM غریبه

یک پروژهٔ متن‌باز کوچک را فقط بخوانید، نسازید اگر محیط اجازه نمی‌دهد. این‌ها را استخراج کنید:

- مختصات و packaging؛
- والد یا نبود والد؛
- سه وابستگی با scope؛
- Pluginهایی که execution اختصاصی دارند؛
- آیا Wrapper هست.

اگر ساختید، اولین خط قرمز را با جدول فصل ۱۹ نام‌گذاری کنید و همان را درمان کنید، نه همهٔ هشدارها را با هم.

## آزمایش ۱۲. توضیح برای همکار

بدون نگاه به جزوه، در ده جمله برای کسی که فقط IDE دیده توضیح دهید:

1. Build با Run فرق دارد.
2. `mvn package` تست را هم اجرا می‌کند.
3. JAR پیش‌فرض وابستگی را درون خود ندارد.
4. `install` انتشار برای تیم نیست.
5. نسخهٔ بالاتر همیشه برندهٔ تعارض نیست.

اگر جمله‌ای گیر کرد، همان فصل را دوباره تمرین کنید نه اینکه متن را حفظ کنید.

---

**قبلی:** [۲۷. Maven و Gradle](27-maven-gradle-and-scripts.md)  
**بعدی:** [۲۹. واژه‌نامه و چک‌لیست](29-glossary-and-checklists.md)
