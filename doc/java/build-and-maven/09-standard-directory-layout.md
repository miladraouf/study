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

# ۹. چیدمان استاندارد پوشه‌ها

**هدف یادگیری:** هر فایل را در پوشه‌ای بگذارید که Maven بدون تنظیم اضافه آن را جزو سورس، تست، یا خروجی بداند.

**پیش‌نیاز:** [فصل ۸](08-pom-coordinates-and-identity.md)

**خروجی پایان فصل:** برای یک فایل بگویید آیا در Compile اصلی می‌آید، فقط در تست دیده می‌شود، داخل JAR کپی می‌شود، یا اصلاً دیده نمی‌شود.

---

## ۹.۱ درخت پیش‌فرض

```text
project/
  pom.xml
  src/
    main/
      java/                 سورس تولید
      resources/            فایل‌هایی که کنار کلاس‌ها کپی می‌شوند
    test/
      java/                 سورس تست
      resources/            فقط روی classpath تست
  target/
    classes/                خروجی compile اصلی
    test-classes/           خروجی compile تست
    surefire-reports/       گزارش تست
    project-1.0.0.jar
```

نام `main` یعنی «مربوط به Artifact مصرف‌کننده». نام `test` یعنی «فقط برای Build و اطمینان». این دو درخت عمداً جدا هستند تا کلاس تست داخل JAR مشتریان نرود.

## ۹.۲ قرارداد نام با package زبان

زیر `src/main/java` مسیر پوشه باید package جاوا را آینه کند:

```text
src/main/java/com/example/hello/Hello.java
```

و خط اول فایل:

```java
package com.example.hello;
```

اگر فایل را درست زیر `java/` بگذارید ولی package چیز دیگری باشد، `javac` خطا می‌دهد. اگر package درست باشد ولی فایل را در `src/hello/` بگذارید، Maven آن را به کامپایلر نمی‌دهد. دو خطا از دو لایهٔ مختلف‌اند.

## ۹.۳ resources ترجمه نمی‌شوند

هر چه زیر `src/main/resources` باشد در فاز `process-resources` به `target/classes` کپی می‌شود و بعد داخل JAR، با همان مسیر نسبی، کنار کلاس‌ها قرار می‌گیرد.

```text
src/main/resources/application.properties
    → target/classes/application.properties
    → داخل JAR در ریشهٔ بایگانی
```

```text
src/main/resources/com/example/hello/messages.txt
    → target/classes/com/example/hello/messages.txt
```

برنامه با ClassLoader و مسیر کلاسی (`/com/example/hello/messages.txt` یا نسبی به کلاس) این فایل را در Runtime می‌خواند. اگر فایل را کنار `pom.xml` رها کنید، Maven آن را نمی‌بیند و Runtime فایل را پیدا نمی‌کند، با آنکه روی دیسک پروژه هست.

فایل زیر `src/test/resources` فقط به `target/test-classes` می‌رود. تست می‌تواند آن را بخواند. برنامهٔ بسته‌بندی‌شده نه.

## ۹.۴ `target` محل دورریختنی

`target/` محصول Build است. `mvn clean` آن را حذف می‌کند. محتوای آن را دستی ویرایش نکنید و commit نکنید. اگر کلاسی فقط آنجا وجود دارد و سورسش نیست، با اولین clean ناپدید می‌شود.

خروجی IDE گاهی به جای دیگری می‌رود (`out/` در بعضی تنظیم‌ها). آن پوشه هم حقیقت جداگانه‌ای است. برای هم‌خوانی با CI، خروجی Maven یعنی `target/` را مرجع بگیرید.

## ۹.۵ جاهایی که Maven نادیده می‌گیرد

- هر `.java` بیرون از ریشهٔ سورس پیکربندی‌شده؛
- فایل تست زیر `src/main/java` (کامپایلر آن را سورس اصلی می‌بیند و اگر فقط به JUnit ارجاع دهد ممکن است Compile اصلی قرمز شود)؛
- Resource بیرون از پوشهٔ resources؛
- به‌صورت پیش‌فرض، تست‌هایی که نامشان با الگوی Surefire نمی‌خواند (`*Test.java`، `Test*.java`، `*Tests.java`، و بعضی الگوهای نزدیک). کلاس `HelperTest.java` اجرا می‌شود؛ کلاس `HelperTestsSupport.java` لزوماً نه. الگوی دقیق به نسخهٔ Surefire بستگی دارد و باید در مستند همان Plugin چک شود.

قرارداد نام تست بخشی از چیدمان است: فایل در پوشهٔ درست ولی با نام غلط یعنی کامپایل می‌شود و اجرا نمی‌شود. Build سبزِ بی‌تست از اینجا می‌آید.

## ۹.۶ عوض کردن پیش‌فرض ممکن است و هزینه دارد

در POM می‌توان `sourceDirectory` را عوض کرد. Maven ۴ عنصر `sources` را برای چند ریشهٔ سورس هم اضافه کرده. این کار وقتی درست است که با یک درخت قدیمی طرفید. هزینه: IDE، مستند، و همکار دیگر همان را انتظار ندارند. تا الزام نیست، چیدمان استاندارد را نگه دارید.

تولید کد (مثلاً خروجی یک پلاگین) معمولاً زیر `target/generated-sources/...` می‌رود و با تنظیم همان پلاگین به ریشهٔ کامپایل اضافه می‌شود. آن فایل‌ها را در `src` کپی نکنید مگر سیاست پروژه این باشد که سورس تولیدشده نسخه شود.

## ۹.۷ تمرین تشخیص

| فایل | نتیجهٔ مورد انتظار |
|---|---|
| `src/main/java/.../App.java` | داخل `target/classes` و JAR |
| `src/main/resources/db/seed.sql` | داخل JAR با مسیر `db/seed.sql` |
| `src/test/java/.../AppTest.java` | اجرا در تست، غایب از JAR |
| `notes/readme.txt` کنار POM | در Build نادیده |
| `src/main/java/AppTest.java` بدون پوشهٔ test | سورس اصلی؛ وابستهٔ تست ممکن است Compile را بشکند |

یک بار `jar tf target/hello-1.0.0.jar` (فهرست محتوای بایگانی) را بزنید و ببینید کدام مسیرها واقعاً داخل Artifact هستند. این عادت، بحث «فایل هست یا نیست» را تمام می‌کند.

---

**قبلی:** [۸. مختصات](08-pom-coordinates-and-identity.md)  
**بعدی:** [۱۰. Lifecycle و Plugin](10-lifecycle-phases-goals-and-plugins.md)
