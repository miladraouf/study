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

# راهنمای جامع Compile، Build، Run و Maven؛ از صفر تا سطح Expert

این مجموعه برای کسی است که واژه‌های Compile (ترجمهٔ سورس)، Build (ساخت)، Run (اجرا) و Runtime (زمان اجرا) را شنیده، اما آن‌ها را روی هم می‌اندازد؛ و به همین دلیل نمی‌فهمد وقتی `mvn compile` یا `mvn package` یا `mvn install` را می‌زند، Maven واقعاً چه کاری می‌کند و چه کاری **نمی‌کند**.

> Maven کامپایلر نیست و JVM (ماشین مجازی جاوا) هم نیست. Maven یک Build Tool (ابزار ساخت) است: ترتیب کارها را می‌داند، وابستگی‌ها را از Repository (مخزن) می‌آورد، و Plugin (افزونه) مناسب را صدا می‌زند. خودِ ترجمهٔ `.java` به `.class` را Compiler Plugin انجام می‌دهد که در نهایت همان `javac` است. خودِ اجرای برنامه را JVM انجام می‌دهد، معمولاً دیرتر و در Process (فرایند) دیگری.

## ۱. موضوع در یک نگاه

یک جمله که اگر جا بیفتد بقیهٔ Maven روشن می‌شود:

**Compile یک مرحله داخل Build است. Build برنامه را نمی‌دوزد به اجرا. Run یعنی یک Process جدید که Runtime داخل آن زنده است.**

در جاوا، مسیر روزمره این است:

1. شما Source (سورس) را در `.java` می‌نویسید.
2. `javac` آن را به Bytecode (بایت‌کد) داخل فایل `.class` ترجمه می‌کند. این Compile است.
3. فایل‌های `.class` به‌همراه Resource (منبع)هایی مثل `application.properties` در یک JAR بسته‌بندی می‌شوند. این بخشِ Package (بسته‌بندی) از Build است.
4. بعدها فرمان `java` یک Process می‌سازد، JVM را بالا می‌آورد، کلاس‌ها را از Classpath (مسیر کلاس‌ها) بارگذاری می‌کند و `main` را صدا می‌زند. این Run است و تا وقتی Process زنده است در Runtime هستید.

Maven قدم‌های ۱ تا ۳ را **قابل تکرار** می‌کند. قدم ۴ جزو Build پیش‌فرض نیست. اگر `mvn test` تست را اجرا می‌کند، آن اجرا، اجرای اپلیکیشن شما برای کاربر نیست؛ JVM جداگانه‌ای است که Surefire برای تست بالا می‌آورد.

سه پرسش قبل از هر فرمان Maven:

- **الان در کدام زمان هستم:** Compile، بقیهٔ Build، یا Runtime اپلیکیشن؟
- **این Classpath مال کیست:** کامپایلر، تست، یا پروسهٔ در حال اجرای برنامه؟
- **خروجی این فرمان کجا می‌ماند:** پوشهٔ `target/`، مخزن محلی `~/.m2`، یا یک مخزن راه دور؟

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- واژگان Compile، Build، Package، Run، Runtime و تفاوت زمان‌ها؛
- مدل ذهنی ترجمه: Compiler، Bytecode، JAR، و اینکه Linking (اتصال) در جاوا شبیه C نیست؛
- زنجیرهٔ دستی `javac` و `java` تا معلوم شود Maven چه چیزی را خودکار کرده؛
- مختصات پروژه، چیدمان پوشه‌ها، POM (فایل مدل پروژه)؛
- Lifecycle (چرخهٔ حیات)، Phase (فاز)، Goal (هدف) و Plugin؛
- Dependency (وابستگی)، Scope (دامنه)، وابستگی گذرا، درخت وابستگی؛
- مخزن محلی، Maven Central، `install` در برابر `deploy`؛
- چرا `mvn package` برنامه را Run نمی‌کند و راه‌های درست اجرا؛
- POM مؤثر، وراثت، پروژهٔ چندماژوله و Reactor (راکتور ساخت)؛
- Pluginهای اصلی: Compiler، Resources، Surefire، JAR؛
- Version (نسخه)، BOM (صورتحساب مواد)، `dependencyManagement`؛
- Profile (پروفایل)، Property (ویژگی) و Filtering (جایگزینی در منابع)؛
- خواندن خطا: شکست Resolve، شکست Compile، شکست Test؛
- JAR نازک، JAR چاق، Classpath زمان اجرا؛
- میانجی‌گری تعارض نسخه، Enforcer، حذف وابستگی؛
- Snapshot در برابر Release، انتشار Artifact (مصنوع ساخت)؛
- Build تکرارپذیر، نسخهٔ مناسب CI، Maven Wrapper؛
- اعتماد به مخزن و Plugin، در حد دفاعی؛
- تشخیص و سرعت Build، و تفاوت مدل Maven ۴ (هنوز GA نشده) با ۳٫۹؛
- مقایسهٔ مدل Maven با Gradle و اسکریپت؛
- آزمایشگاه، واژه‌نامه و چک‌لیست.

عمداً خارج از دامنه (جز ارجاع):

- درون JVM، Garbage Collection، JIT و حافظه: [هسته و زیرساخت جاوا](../java-internals/00-README.md)؛
- طراحی Pipeline و CD: [مجموعهٔ CI/CD](../../devops/ci-cd/00-README.md)؛ اینجا فقط خروجی Build که CI مصرف می‌کند می‌آید؛
- آموزش Spring Boot به‌عنوان فریم‌ورک؛ فقط جایی که Packaging مخصوص آن Classpath را عوض می‌کند؛
- نوشتن کامپایلر یا JVM؛
- نفوذ، دور زدن امضا، یا سوءاستفاده از زنجیرهٔ تأمین.

پیش‌فرض مخاطب: با فایل و پوشه و خط فرمان آشنا هستید. دانستن عمیق جاوا لازم نیست؛ هر جا به JDK و `main` نیاز است همان‌جا ساخته می‌شود.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

۱. [واژگان: Compile، Build، Package، Run و Runtime](01-vocabulary-compile-build-run-runtime.md)
۲. [ترجمهٔ برنامه: Compiler، Bytecode، بومی و اتصال](02-translation-compiler-bytecode-and-linking.md)
۳. [مسیر دستی جاوا: javac، فایل class، JAR و java](03-java-javac-class-jar-and-launcher.md)
۴. [سه زمان: Compile-time، Build-time و Runtime](04-three-times-compile-build-and-runtime.md)
۵. [چرا ابزار Build وجود دارد](05-why-a-build-tool-exists.md)

خروجی این سطح: روی کاغذ تفکیک می‌کنید «فایل ساخته شد»، «ساخته شد و تست شد»، «فرایند اجرا شد». می‌توانید همان برنامه را بدون Maven بسازید و اجرا کنید و بگویید Maven بعداً کدام درد را برمی‌دارد.

### سطح دوم: Daily Use (کار روزمره با Maven)

۶. [مدل ذهنی Maven: قرارداد، POM، چرخه، مخزن](06-maven-mental-model.md)
۷. [نصب، JDK، Wrapper و اولین پروژه](07-install-jdk-wrapper-and-first-project.md)
۸. [مختصات و هویت پروژه در POM](08-pom-coordinates-and-identity.md)
۹. [چیدمان استاندارد پوشه‌ها](09-standard-directory-layout.md)
۱۰. [Lifecycle، Phase، Goal و Plugin](10-lifecycle-phases-goals-and-plugins.md)
۱۱. [وابستگی: مستقیم، گذرا و Scope](11-dependencies-scopes-and-transitive.md)
۱۲. [مخزن محلی، Central، install و deploy](12-repositories-local-central-install-deploy.md)
۱۳. [اجرای چیزی که ساخته‌اید](13-running-the-artifact.md)

خروجی این سطح: یک پروژهٔ تک‌ماژوله را با `mvn` می‌سازید، می‌دانید هر فاز تا کجا پیش می‌رود، وابستگی را در درخت می‌بینید، و برنامه را جدا از Build اجرا می‌کنید.

### سطح سوم: Intermediate (میانی)

۱۴. [POM مؤثر، Super POM و وراثت](14-effective-pom-inheritance-and-super-pom.md)
۱۵. [پروژهٔ چندماژوله و Reactor](15-multi-module-and-reactor.md)
۱۶. [Pluginهایی که کار واقعی را می‌کنند](16-plugins-that-do-the-work.md)
۱۷. [نسخه، dependencyManagement و BOM](17-versions-bom-and-dependency-management.md)
۱۸. [Profile، Property و Filtering](18-profiles-properties-and-filtering.md)
۱۹. [خواندن شکست Build](19-reading-build-failures.md)

خروجی این سطح: POM مؤثر را می‌خوانید، می‌فهمید نسخه از کجا آمده، یک راکتور کوچک را درست مرتب می‌کنید، و خطای لاگ را به Resolve یا Compile یا Test نسبت می‌دهید.

### سطح چهارم: Advanced و Expert

۲۰. [بسته‌بندی و Classpath زمان اجرا](20-packaging-and-runtime-classpath.md)
۲۱. [تعارض نسخه، میانجی‌گری و Enforcer](21-conflicts-mediation-and-enforcer.md)
۲۲. [انتشار: Snapshot، Release و مخزن تیمی](22-publishing-snapshots-and-releases.md)
۲۳. [Build تکرارپذیر و نسخهٔ مناسب CI](23-reproducible-and-ci-friendly-builds.md)
۲۴. [اعتماد به Build و زنجیرهٔ تأمین](24-supply-chain-and-trusted-builds.md)
۲۵. [تشخیص، اشکال‌زدایی و سرعت Build](25-diagnosing-and-speeding-the-build.md)
۲۶. [Maven ۴ در برابر مدل ۳٫۹](26-maven-4-versus-3-9.md)
۲۷. [Maven، Gradle و اسکریپت](27-maven-gradle-and-scripts.md)
۲۸. [آزمایشگاه عملی](28-hands-on-labs.md)
۲۹. [واژه‌نامه و چک‌لیست‌ها](29-glossary-and-checklists.md)

خروجی این سطح: Classpath ساخت را از Classpath اجرا جدا می‌کنید، تعارض نسخه را با قانون میانجی‌گری توضیح می‌دهید، Artifact قابل انتشار و تکرارپذیر تحویل می‌دهید، و می‌دانید Maven ۴ کدام فرض Maven ۳ را عوض کرده است.

## ۴. نحوهٔ استفاده

۱. اگر واژه‌ها قاطی‌اند: فصل‌های ۱ تا ۵ را با تمرین ترمینال بخوانید.
۲. اگر هر روز `mvn` می‌زنید ولی معنی فازها مبهم است: ۶ تا ۱۳.
۳. اگر POM بزرگ، والد، یا چند ماژول دارید: ۱۴ تا ۱۹.
۴. اگر انتشار، تعارض وابستگی، یا کندی Build مال شماست: ۲۰ تا ۲۷.
۵. فصل ۲۸ تمرین است. فصل ۲۹ را کنار دست بگذارید.

هر فصل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی و بعدی دارد. جزئیات هر سرفصل فقط در فایل خودش است.

## ۵. محیط پیشنهادی

- JDK ۱۷ یا ۲۱ (برای اجرای خودِ Maven ۴، جاوا ۱۷ الزامی است؛ برای Compile کردن پروژه به نسخهٔ قدیمی همچنان Toolchain ممکن است).
- Maven ۳٫۹ به‌عنوان نسخهٔ پایدار این مجموعه. Maven ۴٫۰ تا تاریخ این متن (مهر ۱۴۰۵ / اکتبر ۲۰۲۶) هنوز GA نشده و آخرین خط آن Release Candidate است؛ فصل ۲۶ همان را توضیح می‌دهد.
- یک پوشهٔ تمرینی خارج از پروژه‌های کاری.
- اختیاری: IDE تا ببینید همان POM را چطور به Classpath ترجمه می‌کند. فرمان‌ها را حداقل یک‌بار در ترمینال بزنید تا IDE جادو به نظر نرسد.

نسخه را ثبت کنید:

```bash
java -version
mvn -version
```

اگر `mvn -version` یک JDK را نشان دهد و IDE یک JDK دیگر را، بسیاری از «Maven عجیب است»‌ها از همین شکاف می‌آیند. جزئیات در [فصل ۷](07-install-jdk-wrapper-and-first-project.md).
