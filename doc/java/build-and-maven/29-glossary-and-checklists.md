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

# ۲۹. واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرجع فشرده برای وقتی که فصل را خوانده‌اید و وسط کار روزانه به تعریف یا فهرست کنترل نیاز دارید.

**پیش‌نیاز:** مسیر اصلی مجموعه، به‌ویژه [فصل ۱](01-vocabulary-compile-build-run-runtime.md) و [فصل ۱۰](10-lifecycle-phases-goals-and-plugins.md). این فصل موضوع تازهٔ عمیق اضافه نمی‌کند.

**خروجی پایان فصل:** بتوانید با همین صفحه یک Build ناآشنا را تا محل درست (سورس، POM، مخزن، یا Runtime) بفرستید.

---

## ۲۹.۱ واژه‌نامه

| واژه | معنی در این مجموعه |
|---|---|
| Source | متنی که انسان نگه می‌دارد، معمولاً زیر `src/` |
| Compile | ترجمهٔ سورس به `.class`؛ شروع برنامه نیست |
| Build | کل ساخت تا فاز خواسته‌شده، شامل Compile |
| Package | بسته‌بندی خروجی در Artifact؛ هم یک فاز است هم در محاوره اسم عمل |
| Artifact | خروجی دارای مختصات: JAR، WAR، POM، … |
| Run | شروع Process برنامه |
| Runtime | بازهٔ زنده بودن همان Process |
| JDK | توزیع شامل `javac` و `java` و کتابخانه |
| `javac` | کامپایلر | 
| `java` | لانچر JVM |
| Bytecode | محتوای اجرایی داخل `.class` برای JVM |
| Classpath | فهرست ریشهٔ جست‌وجوی کلاس |
| JAR | بایگانی ZIP با قرارداد جاوا؛ به‌خودی خود لینک بومی نیست |
| POM | مدل پروژه در `pom.xml` |
| POM مؤثر | POM بعد از ادغام Super POM و والد و پروفایل |
| مختصات | `groupId` و `artifactId` و `version` و در صورت نیاز type و classifier |
| Lifecycle | چرخهٔ فازهای مرتب؛ default و clean و site |
| Phase | نام مرحله مثل `compile` |
| Plugin | کدی که کار فاز را انجام می‌دهد |
| Goal | یک کار داخل Plugin، مثل `compiler:compile` |
| Binding | وصل بودن Goal به فاز |
| Dependency | ارجاع به Artifact دیگر |
| Scope | محدودهٔ استفاده: `compile`، `runtime`، `provided`، `test`، … |
| Transitive | وابستگی‌ای که از POM وابسته‌ها می‌آید |
| Mediation | قانون انتخاب یک نسخه وقتی چند درخواست هست؛ نزدیک‌ترین برنده است |
| Repository | مخزن Artifact |
| Local repo | معمولاً `~/.m2/repository` |
| `install` | کپی Artifact در مخزن محلی |
| `deploy` | ارسال به مخزن راه دور |
| Snapshot | نسخهٔ قابل‌جایگزینی که به `-SNAPSHOT` ختم می‌شود |
| Release | نسخهٔ تغییرناپذیر، بدون آن پسوند |
| Reactor | مجموعهٔ ماژول‌های یک اجرای Maven و ترتیب‌شان |
| BOM | POM فهرست نسخه برای `dependencyManagement` |
| Profile | دستهٔ تنظیم که فقط اگر فعال شود وارد POM مؤثر می‌شود |
| Filtering | جایگزینی `${...}` در resource هنگام Build |
| Wrapper | `mvnw` برای سنجاق کردن نسخهٔ Maven |
| Consumer POM | در Maven ۴، POM سبک‌تری که برای مصرف‌کننده منتشر می‌شود |

## ۲۹.۲ فرمان‌ها از روی قصد

| می‌خواهید | فرمان متعارف | اثر جانبی که فراموش می‌شود |
|---|---|---|
| فقط ترجمهٔ اصلی و resource | `mvn compile` | تست و JAR اجرا نمی‌شوند |
| تست واحد | `mvn test` | JAR فاز package ساخته نمی‌شود |
| JAR یا WAR | `mvn package` | تست‌ها هم اجرا می‌شوند |
| همان، به‌اضافهٔ چک بعد از بسته | `mvn verify` | اگر Failsafe را درست نبسته‌اید ممکن است تست یکپارچه در کار نباشد |
| قابل‌استفاده روی همین ماشین برای پروژهٔ دیگر | `mvn install` | تیم و سرور آن را ندارند |
| انتشار | `mvn deploy` | نیاز به `distributionManagement` و رمز در settings |
| درخت نسخه | `mvn dependency:tree` | خودش برنامه را اجرا نمی‌کند |
| دیدن حقیقت POM | `mvn help:effective-pom` | طولانی است؛ جست‌وجو کنید |
| اجرای موقت در توسعه | `mvn exec:java` با `mainClass` | معادل استقرار تولید نیست |

پاک‌سازی جداست: `mvn clean package` هم چرخهٔ clean را می‌زند هم default را.

## ۲۹.۳ چک‌لیست «Build قرمز است»

1. `mvn -version` و تطبیق JDK با انتظار پروژه.
2. خط `Failed to execute goal` : نام Plugin و ماژول.
3. اگر resolve است: مختصات، Snapshot، mirror، آفلاین، نسخهٔ راکتور.
4. اگر compile است: symbol، scope، پوشهٔ سورس، processor.
5. اگر test است: گزارش surefire، نه حدس از روی نصف لاگ موازی.
6. پروفایل فعال و effective POM اگر رفتار با فایل روی دیسک نمی‌خواند.
7. یک‌بار بدون `-X`. با `-X` فقط بعد از فرضیه، و نه روی لاگ عمومی پر از راز.

## ۲۹.۴ چک‌لیست «Build سبز است ولی برنامه نه»

1. آیا اصلاً Process جدید ساخته‌اید یا هنوز در حال نگاه به `BUILD SUCCESS` هستید؟
2. `-jar` است یا classpath غنی IDE؟
3. `jar tf` : کلاس و resource مورد انتظار داخل Artifact هست؟
4. وابستگی `provided` یا `runtime` کجا باید برسد و نرسیده؟
5. دو نسخه در درخت با verbose؛ برنده همانی است که توقع دارید؟
6. تنظیم و آرگومان مال محیط اجراست نه `-P` موقع `java`.
7. Artifactای که سرور گرفته همان هش CI است نه `target` لپ‌تاپ.

## ۲۹.۵ چک‌لیست انتشار

1. نسخه Snapshot نیست اگر قرار است تغییرناپذیر باشد.
2. Wrapper و نسخهٔ Pluginها در بازبینی معلوم‌اند.
3. `outputTimestamp` و قفل JDK برای تکرار ساخت.
4. POM نصب‌شده را خوانده‌اید؛ وابستگی `test` نشت نکرده.
5. رمز در Git نیست.
6. مخزن Release بازنویسی نمی‌شود.
7. همان فایل، نه ساخت مجدد با پروفایل دیگر، به محیط بعدی می‌رود.

## ۲۹.۶ جملهٔ جمع‌بند

Maven ترتیب و classpath ساخت را اداره می‌کند. `javac` ترجمه می‌کند. JVM در یک Process دیگر، بعدها، با classpath خودش اجرا می‌کند. هر وقت واژه‌ها دوباره قاطی شدند، بپرسید خروجی این لحظه فایل است یا Process. اگر فایل است، فاز و مخزن را ببینید. اگر Process است، از این مجموعه به [هستهٔ جاوا](../java-internals/00-README.md) و به تنظیم همان استقرار بروید، نه به یک `clean` دیگر.

---

**قبلی:** [۲۸. آزمایشگاه](28-hands-on-labs.md)  
**بعدی:** [فهرست مجموعه](00-README.md)
