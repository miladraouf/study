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

**خروجی پایان فصل:** با دیدن `pom.xml` می‌گویید کدام قابلیت فقط روی Classpath است و کدام تا شرط `@Conditional` به Context وارد می‌شود.

---

## ۲.۱ BOM نسخه را قفل می‌کند، Bean نمی‌سازد

`spring-boot-starter-parent` (یا BOM به‌صورت `spring-boot-dependencies`) یک Bill of Materials است: نسخهٔ سازگار کتابخانه‌ها را اعلام می‌کند. تا وقتی Dependency را واقعاً Declare نکنید، کلاسی Load نمی‌شود و هیچ Beanی ساخته نمی‌شود.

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

نسخهٔ Tomcat و Jackson را شما ننوشته‌اید؛ Parent آن را مدیریت می‌کند. خود Parent برنامه را Start نمی‌کند.

---

## ۲.۲ Starter یک POM تجمیعی است

Starter معمولاً کد اجرایی کمی دارد یا اصلاً ندارد. کارش کشیدن وابستگی‌های هم‌خانواده است.

| Starter | چه چیزی را نامزد می‌کند | چه چیزی را تضمین نمی‌کند |
|---------|-------------------------|---------------------------|
| `spring-boot-starter-web` | Tomcat، Spring MVC، Jackson | اینکه حتماً Controller دارید |
| `spring-boot-starter-data-jpa` | Hibernate، DataSource، Transaction | اینکه URL پایگاه‌داده درست است |
| `spring-boot-starter-actuator` | Endpointهای عملیاتی | اینکه در Production بدون محافظ در معرض باشند |
| `spring-boot-starter-security` | SecurityFilterChain پیش‌فرض | مدل هویت شما؛ جزئیات در [spring-security](../spring-security/00-README.md) |

وجود کلاس `DataSource` روی Classpath شرط لازم بسیاری از Auto-Configهاست، نه شرط کافی. اگر Propertyهای اتصال نباشند، Context ممکن است در Startup شکست بخورد. چرخهٔ Pool و SQL در [java-persistence](../java-persistence/00-README.md) است.

---

## ۲.۳ از Classpath تا Bean: سه مرحله

```text
۱. Resolve وابستگی (Maven/Gradle)  → JAR داخل Artifact
۲. ClassLoader در Startup          → کلاس قابل Load است
۳. Condition در refresh            → BeanDefinition وارد Context می‌شود یا رد می‌شود
```

مرحلهٔ ۳ همان `@ConditionalOnClass` و `@ConditionalOnMissingBean` است (فصل ۱۶). مثال ذهنی:

- JAR جکسون هست → `MappingJackson2HttpMessageConverter` می‌تواند ثبت شود.
- شما خودتان همان Converter را `@Bean` کرده‌اید → شرط OnMissingBean شکست می‌خورد و Auto-Config عقب می‌نشیند.
- JAR را Exclude کرده‌اید → Condition اصلاً کلاس را پیدا نمی‌کند.

دیدن کلاس در IDE به‌معنی ثبت Bean نیست. گزارش شرط‌ها با `--debug` در Startup چاپ می‌شود (فصل ۲۲).

---

## ۲.۴ چه چیزی را Exclude کنید و چرا

گاهی Starter چیزی می‌آورد که نمی‌خواهید. مثال رایج: جایگزینی Tomcat با Undertow، یا حذف Hibernate Validator.

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-web</artifactId>
    <exclusions>
        <exclusion>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-tomcat</artifactId>
        </exclusion>
    </exclusions>
</dependency>
```

Exclude از مرحلهٔ ۱ (Classpath) حذف می‌کند. `spring.autoconfigure.exclude` از مرحلهٔ ۳ (ثبت Auto-Config) جلوگیری می‌کند در حالی که JAR هنوز حاضر است. این دو را قاطی نکنید: کلاس هست ولی Bean نیست، با کلاس اصلاً نیست، دو عیب‌یابی متفاوت دارند.

---

## ۲.۵ درخت وابستگی را بخوانید

فرمان عملی:

```text
mvn -q dependency:tree -Dincludes=org.springframework.boot
```

به دنبال این نشانه‌ها باشید:

- دو نسخه از یک Artifact (مثلاً Jackson) که Parent باید یکی می‌کرد.
- `starter-jdbc` و `starter-data-jpa` با هم؛ دومی معمولاً اولی را هم می‌آورد. Bean تکراری با `@ConditionalOnMissingBean` حل می‌شود، نه با «هر کدام یک DataSource».
- وابستگی Test که اشتباهاً در Scope پیش‌فرض Compile مانده و در Production یک Auto-Config اضافه را بیدار می‌کند.

---

## ۲.۶ دام رایج

1. **نسخهٔ دستی روی یک کتابخانهٔ مدیریت‌شده.** Boot مجموعه را با هم تست کرده. بالابردن تنها Jackson بدون دلیل، MessageConverter را در مرز ناسازگاری می‌برد.
2. **فرض اینکه Starter یعنی قابلیت روشن است.** `starter-actuator` Endpoint را می‌سازد؛ Exposure پیش‌فرض فقط `health` است (فصل ۱۱).
3. **اضافه‌کردن درایور JDBC بدون URL.** کلاس حاضر است، Auto-Config تلاش می‌کند DataSource بسازد، Startup می‌شکند. این شکست مال BOM نیست؛ مال شرط ناقص Property است.

---

## ۲.۷ چک‌لیست

- [ ] BOM را از Declare واقعی Dependency جدا می‌کنم.
- [ ] می‌دانم Starter عمدتاً POM است نه منطق دامنه.
- [ ] Exclude از Classpath را با `spring.autoconfigure.exclude` اشتباه نمی‌گیرم.
- [ ] قبل از عیب‌یابی Bean، `dependency:tree` را می‌بینم.

---

## ۲.۸ جمع‌بندی

Classpath فهرست نامزدهاست. Auto-Configuration با شرط تصمیم می‌گیرد کدام نامزد Bean شود. فصل بعد همان تصمیم را داخل `SpringApplication.run` تا لحظهٔ Ready دنبال می‌کند.

---

[← قبلی](01-spring-vs-spring-boot-mental-model.md) | [فهرست](00-README.md) | [بعدی →](03-springapplication-run-to-applicationcontext.md)
