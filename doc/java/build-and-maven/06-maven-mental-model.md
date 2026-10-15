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

# ۶. مدل ذهنی Maven: قرارداد، POM، چرخه، مخزن

**هدف یادگیری:** چهار قطعهٔ Maven را در یک تصویر جا بدهید تا فرمان‌ها دیگر نام‌های جادویی نباشند.

**پیش‌نیاز:** [فصل ۵](05-why-a-build-tool-exists.md)

**خروجی پایان فصل:** مسیر یک فرمان `mvn package` را از روی POM تا فایل داخل `target/` با چهار واژه توضیح دهید.

---

## ۶.۱ Maven در یک جمله

Maven پروژه‌ای را با **POM** می‌شناسد، فایل‌ها را طبق **قرارداد پوشه** پیدا می‌کند، یک **Lifecycle** را تا فاز خواسته‌شده اجرا می‌کند، و برای هر کار واقعی یک **Plugin** را صدا می‌زند. JARهای لازم را از **Repository** روی Classpath همان کار می‌گذارد.

هیچ‌کدام از این پنج کلمه جایگزین `javac` یا `java` نیست.

## ۶.۲ POM سند پروژه است

POM (Project Object Model) فایل XML، معمولاً `pom.xml`، است که هویت، وابستگی، و تنظیم ساخت را نگه می‌دارد. نمونهٔ حداقلی:

```xml
<project>
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.example</groupId>
  <artifactId>hello</artifactId>
  <version>1.0.0</version>
</project>
```

`modelVersion` نسخهٔ **طرح POM** است نه نسخهٔ برنامهٔ شما و نه نسخهٔ خود Maven. مقدار `4.0.0` سال‌هاست طرح غالب است. Maven ۴ طرح `4.1.0` را برای قابلیت‌های تازه اضافه کرده و هنوز می‌تواند همین `4.0.0` را بسازد؛ [فصل ۲۶](26-maven-4-versus-3-9.md).

آنچه در POM نمی‌نویسید هم مهم است. اگر packaging ننویسید، پیش‌فرض `jar` است. اگر مسیر سورس ننویسید، `src/main/java` فرض می‌شود. این‌ها از Super POM و قرارداد می‌آیند؛ [فصل ۱۴](14-effective-pom-inheritance-and-super-pom.md). POMای که می‌بینید POM کامل نیست؛ POM مؤثر = POM شما + والدها + پیش‌فرض‌ها.

## ۶.۳ قرارداد به‌جای پیکربندی

Convention over configuration یعنی اگر شبیه بقیه باشید، POM کوتاه است. Maven برای پروژهٔ JAR انتظار دارد:

```text
src/main/java          سورس اصلی
src/main/resources     فایل‌های غیرجاوا که کپی می‌شوند
src/test/java          سورس تست
src/test/resources     فایل مخصوص تست
target                 خروجی ساخت؛ معمولاً commit نمی‌شود
```

اگر سورس را جای دیگری بگذارید، Maven آن را «نمی‌بیند» و Build ممکن است سبز و خالی باشد: هیچ فایلی برای Compile نبوده. این شکستِ با سکوت است. چیدمان کامل در [فصل ۹](09-standard-directory-layout.md).

## ۶.۴ Lifecycle فهرست کار مرتب است

Lifecycle (چرخهٔ حیات) توالی نام‌گذاری‌شدهٔ فازهاست. سه چرخهٔ آشنا:

- **default:** از اعتبارسنجی تا `deploy`؛ همان که `mvn package` روی آن راه می‌رود.
- **clean:** پاک کردن خروجی ساخت (`mvn clean`).
- **site:** ساخت سایت مستندات پروژه (`mvn site`). چرخهٔ جداست.

فازها مرحله‌اند نه برنامه. فاز `compile` خودش کد ترجمه ندارد؛ به Goalهایی وصل است که Pluginها فراهم می‌کنند. برای packaging از نوع `jar`، به فاز `compile` به‌صورت پیش‌فرض Goalی به نام `compiler:compile` وصل است.

وقتی می‌نویسید `mvn package`، Maven فاز `package` **و همهٔ فازهای قبل از آن** در همان چرخه را اجرا می‌کند. پس تست‌ها هم اجرا می‌شوند. این بزرگ‌ترین غافلگیری کسی است که فکر می‌کند `package` فقط ZIP کردن است. فهرست را [فصل ۱۰](10-lifecycle-phases-goals-and-plugins.md) نگه می‌دارد.

## ۶.۵ Plugin جای کار واقعی است

هستهٔ Maven ترتیب و مدل را می‌داند. کارها در Plugin است: کامپایل، کپی resource، تست، ساخت JAR، نصب در مخزن محلی. هر Plugin چند Goal دارد. نام کامل Goal شبیه `group:artifact:goal` است اما روی خط فرمان اغلب `plugin:goal` دیده می‌شود، مثل `compiler:compile`.

دو راه اجرا:

- **توصیفی:** `mvn test` یک فاز را تا ته اجرا می‌کند و هر Goal بسته‌شده به فازهای طی‌شده را.
- **مستقیم:** `mvn dependency:tree` فقط همان Goal را (به‌همراه پیش‌نیازهایی که خود Maven برای ساخت پروژه لازم می‌داند) صدا می‌زند و لزوماً معنی «تمام چرخه تا آن اسم» نیست.

فرق این دو را اگر قاطی کنید، یا تست‌ها بی‌دلیل اجرا می‌شوند یا فکر می‌کنید یک Goal فازهای قبلی را با همان نام طی کرده است.

## ۶.۶ Repository کتابخانه را از روی مختصات می‌دهد

Repository (مخزن) محل Artifactهاست با مسیر قابل‌محاسبه از `groupId` و `artifactId` و `version`. Maven Central مخزن عمومی پیش‌فرض است. روی ماشین شما `~/.m2/repository` کش و مخزن محلی است.

ترتیب ذهنی:

1. POM می‌گوید به `org.junit.jupiter:junit-jupiter:5.11.0` نیاز دارم.
2. Maven اول محلی را نگاه می‌کند.
3. اگر نبود، از مخزن راه دور می‌گیرد و محلی ذخیره می‌کند.
4. همان فایل را روی Classpath هدف (کامپایل یا تست) می‌گذارد.

`install` یعنی «Artifact همین پروژه را در مخزن محلی بگذار». `deploy` یعنی «به مخزن راه دوری که در POM گفته‌ام بفرست». هیچ‌کدام برنامه را اجرا نمی‌کنند. [فصل ۱۲](12-repositories-local-central-install-deploy.md).

## ۶.۷ تصویر یک `mvn package`

برای یک پروژهٔ JAR تک‌ماژوله، فشرده:

1. Maven پیدا می‌کند کدام `pom.xml` (پوشهٔ جاری، مگر `-f` بدهید).
2. POM مؤثر را می‌سازد.
3. وابستگی‌ها را Resolve می‌کند. اگر یکی پیدا نشود، Build همین‌جا، قبل از دیدن منطق برنامه، می‌میرد.
4. فازها را تا `package` طی می‌کند: resource کپی می‌شود، `compiler:compile` سورس را به `target/classes` می‌برد، تست‌ها کامپایل و اجرا می‌شوند، `jar:jar` فایل را در `target/` می‌سازد.
5. Process مربوط به Maven تمام می‌شود. JAR روی دیسک مانده. سروری در کار نیست.

## ۶.۸ چیزهایی که Maven «نمی‌فهمد»

Maven نمی‌داند دامنهٔ کسب‌وکار شما چیست. نمی‌داند کدام متد باید صدا زده شود. معنی تست‌ها را نمی‌داند؛ فقط Surefire را اجرا می‌کند و کد خروج را می‌بیند. اگر تست بنویسید که هیچ assertion ندارد و سبز است، Maven صادقانه سبز می‌گوید.

همچنین Maven به‌صورت پیش‌فرض Process اپلیکیشن را زنده نگه نمی‌دارد. برای آن کار Goal دیگری لازم است (`exec:java` یا راه‌اندازی جدا) و آن دیگر «پایان Build» نیست؛ شروع Run است. [فصل ۱۳](13-running-the-artifact.md).

---

**قبلی:** [۵. چرا ابزار Build](05-why-a-build-tool-exists.md)  
**بعدی:** [۷. نصب، Wrapper و اولین پروژه](07-install-jdk-wrapper-and-first-project.md)
