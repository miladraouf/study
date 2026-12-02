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

# ۲. Starter، BOM و آنچه Classpath واقعاً فعال می‌کند

**هدف یادگیری:** فرق Dependency Management (مدیریت نسخه) و فعال‌شدن واقعی Bean را بفهمید؛ بدانید یک Starter چه JARهایی را می‌آورد و Auto-Configuration چه وقت آن‌ها را به Bean تبدیل می‌کند.

**پیش‌نیاز:** فصل ۱. ساخت Artifact در [build-and-maven](../build-and-maven/00-README.md) و [java-backend](../java-backend/00-README.md) (فصل ۹) کمک می‌کند، ولی شرط این فصل نیست.

**خروجی پایان فصل:** با دیدن `pom.xml` فروشگاه می‌گویید Tomcat و Jackson فقط روی Classpath هستند یا تا شرط `@Conditional` به Context وارد شده‌اند، پیش از آنکه مشتری ۴۲ `POST /orders` بزند.

---

## ۲.۱ BOM نسخه را قفل می‌کند و هنوز شنونده‌ای نمی‌سازد

مشتری ۴۲ هنوز درخواستی نفرستاده. روی دیسک یک `pom.xml` است. `spring-boot-starter-parent`، یا BOM به نام `spring-boot-dependencies`، یک Bill of Materials است. فهرست نسخهٔ سازگار کتابخانه‌ها را اعلام می‌کند.

تا وقتی خودتان وابستگی را Declare نکنید، کلاسی Load نمی‌شود و هیچ Beanی ساخته نمی‌شود. Parent برنامه را Start نمی‌کند. فقط وقتی Maven وابستگی را Resolve می‌کند، می‌داند Tomcat و Jackson را با کدام نسخه بیاورد تا با هم نجنگند.

```xml
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.4.0</version>
</parent>

<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
</dependencies>
```

نسخهٔ Tomcat و Jackson را در این قطعه ننوشته‌اید. Parent آن را مدیریت می‌کند. اگر فقط Parent را داشته باشید و `starter-web` را Declare نکنید، فرآیند `main` حتی کلاس سرور توکار را روی Classpath ندارد. `POST /orders` به پورت نمی‌رسد، چون اصلاً چیزی برای گوش دادن ساخته نمی‌شود. BOM قول سازگاری نسخه است، نه قول بالا آمدن فروشگاه.

اگر نسخهٔ Jackson را دستی بالاتر از مجموعهٔ Boot ببرید، BOM دیگر آن خانه را قفل نکرده است. ترجمهٔ JSON چای و فنجان ممکن است در مرزی بشکند که Boot با هم تست نکرده. این شکست مال نبودن Starter نیست. مال سوراخ کردن قفل نسخه است، بعد از آنکه Resolve تمام شده و JAR دیگری سوار شده است.

## ۲.۲ Starter نامزد می‌آورد، قابلیت را روشن نمی‌کند

Starter معمولاً کد دامنه ندارد. کارش کشیدن JARهای هم‌خانواده به Artifact است. `spring-boot-starter-web` Tomcat، Spring MVC و Jackson را نامزد می‌کند. تضمین نمی‌کند کنترلری برای `/orders` نوشته باشید.

`spring-boot-starter-data-jpa` Hibernate و DataSource و تراکنش را نامزد می‌کند و تضمین نمی‌کند URL پایگاه درست باشد. `spring-boot-starter-actuator` نقطهٔ عملیاتی را نامزد می‌کند و تضمین نمی‌کند در Production بدون محافظ در معرض باشد. `spring-boot-starter-security` یک SecurityFilterChain پیش‌فرض می‌آورد و مدل هویت شما را نمی‌سازد. جزئیات هویت در [spring-security](../spring-security/00-README.md) است.

وجود کلاس `DataSource` روی Classpath شرط لازم بسیاری از Auto-Configهاست، نه شرط کافی. اگر ویژگی اتصال نباشد، Context ممکن است در Startup بشکند، قبل از آنکه مشتری ۴۲ به پورت برسد. آن شکست یعنی نامزد دیده شده و ساخت Bean نصفه مانده است. چرخهٔ استخر و SQL بعد از ساخته شدن موفق DataSource در [java-persistence](../java-persistence/00-README.md) است. تا آن ساخت تمام نشود، سفارش در حافظهٔ کلاینت می‌ماند.

پس سه جمله را جدا نگه دارید. Starter JAR را به Artifact می‌آورد. Classpath کلاس را قابل Load می‌کند. شرط Auto-Configuration تصمیم می‌گیرد Bean ثبت شود یا نه. دیدن کلاس در IDE یعنی مرحلهٔ دوم ممکن است. یعنی Bean سفارش یا مبدل JSON در Context هست، نه.

## ۲.۳ سه مرحله تا قبل از اولین درخواست

Maven یا Gradle اول وابستگی را Resolve می‌کند و JAR را داخل Artifact می‌گذارد. این کار زمان ساخت است، نه زمان `POST`. بعد، در Startup، ClassLoader آن کلاس‌ها را قابل Load می‌کند. هنوز Bean نیست.

در refresh ظرف، شرط‌هایی مثل `@ConditionalOnClass` و `@ConditionalOnMissingBean` تصمیم می‌گیرند BeanDefinition وارد Context شود یا رد شود. این مرحلهٔ سوم در فصل ۱۶ باز می‌شود. تا refresh تمام نشود، پورت مال مشتری نیست.

اگر JAR جکسون هست، `MappingJackson2HttpMessageConverter` می‌تواند ثبت شود تا بدنهٔ چای و فنجان به شیء جاوا تبدیل شود. اگر خودتان همان مبدل را `@Bean` کرده باشید، شرط OnMissingBean شکست می‌خورد و Auto-Config عقب می‌نشیند. مال شما می‌ماند. اگر JAR را Exclude کرده باشید، شرط اصلاً کلاس را پیدا نمی‌کند و بدنهٔ JSON ممکن است اصلاً خوانده نشود، حتی اگر کنترلر درست باشد. دیدن کلاس در ویرایشگر این سه حالت را یکی نشان می‌دهد. گزارش شرط‌ها با `--debug` در Startup چاپ می‌شود و در فصل ۲۲ به درد عیب‌یابی می‌خورد.

Exclude از مرحلهٔ اول، یعنی Classpath، حذف می‌کند. `spring.autoconfigure.exclude` از مرحلهٔ سوم جلوگیری می‌کند، در حالی که JAR هنوز حاضر است. کلاس هست ولی Bean نیست، با کلاس اصلاً نیست، دو عیب‌یابی متفاوت دارند. جایگزینی Tomcat با Undertow از جنس اول است. JAR تامکت نباید بیاید، وگرنه دو سرور نامزد می‌شوند. حذف یک Auto-Config خاص، در حالی که کلاس را برای جای دیگر می‌خواهید، از جنس دوم است.

`mvn -q dependency:tree` را قبل از حدس دربارهٔ Bean ببینید. دو نسخه از یک Artifact، مثلاً Jackson، یعنی Parent نتوانسته یکی کند و مبدل درخواست ممکن است با نسخه‌ای بالا بیاید که انتظار ندارید. `starter-jdbc` کنار `starter-data-jpa` معمولاً تکرار خطرناک نیست، چون دومی اولی را می‌آورد و `@ConditionalOnMissingBean` یک DataSource را نگه می‌دارد، نه دو تا. وابستگی Test که اشتباهاً در Scope کامپایل مانده، در Production یک Auto-Config اضافه را بیدار می‌کند و مسیری را باز می‌کند که فقط برای آزمون بود.

نسخهٔ دستی روی کتابخانهٔ مدیریت‌شده همان سوراخ BOM است. `starter-actuator` هم به‌معنی «همهٔ Endpointها در معرضند» نیست. Exposure پیش‌فرض اغلب فقط `health` است و فصل ۱۱ آن را جدا می‌کند. درایور JDBC بدون URL یعنی کلاس حاضر است، Auto-Config تلاش می‌کند DataSource بسازد، و Startup می‌شکند.

این شکست مال BOM نیست. مال شرط ناقص ویژگی است. فرآیند به Ready نمی‌رسد و سفارش ۴۲ هرگز به متد `place` نمی‌رسد.

## ۲.۴ آزمایش فکری

همکارتان می‌گوید Starter وب را اضافه کرده و فروشگاه باید سفارش بگیرد. `POST /orders` اتصال را رد می‌کند. درخت وابستگی `starter-web` را نشان می‌دهد، ولی در لاگ Startup شرط Tomcat رد شده چون JAR تامکت Exclude شده و جایگزین هم Declare نشده است. Classpath نامزد وب را نصفه دارد. MVC شاید باشد و شنونده نه. health هم جواب نمی‌دهد، چون سروری پورت را نگرفته است.

حالت دوم: پورت باز است و ۴۰۴ می‌گیرید. آن‌وقت Starter کارش را کرده و سرور هست. نبودن کنترلر یا اشتباه اسکن، مال فصل ۱ است نه مال BOM. حالت سوم: Startup روی DataSource می‌میرد.

درایور روی درخت هست و URL نیست. کلاس نامزد شده و شرط ساخت ناتمام است. در هر سه حالت، تا مرحله را نام نبرید، اضافه کردن نسخهٔ تازهٔ Parent هیچ درخواستی را به چای و فنجان نمی‌رساند.

## ۲.۵ جمع‌بندی

برای این فروشگاه، BOM فقط نسخه را قفل می‌کند. Starter نامزدها را به Artifact می‌آورد. Auto-Configuration در Startup تصمیم می‌گیرد کدام نامزد Bean شود تا بعداً بدنهٔ سفارش خوانده شود و پورت باز بماند. Exclude از Classpath با خاموش کردن یک پیکربندی خودکار یکی نیست.

فصل بعد همان تصمیم را داخل `SpringApplication.run` دنبال می‌کند، از لحظهٔ شروع `main` تا وقتی Context آماده است و اولین `POST` می‌تواند وارد شود.

---

[← قبلی](01-spring-vs-spring-boot-mental-model.md) | [فهرست](00-README.md) | [بعدی →](03-springapplication-run-to-applicationcontext.md)
