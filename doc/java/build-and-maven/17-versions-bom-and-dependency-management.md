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

# ۱۷. نسخه، dependencyManagement و BOM

**هدف یادگیری:** نسخه را یک جا مدیریت کنید و فرق «وابسته هستم» با «اگر وابسته شدی این نسخه را بردار» را در POM بخوانید.

**پیش‌نیاز:** [فصل ۱۶](16-plugins-that-do-the-work.md)

**خروجی پایان فصل:** یک BOM را با `import` وارد کنید، وابستگی را بدون نسخهٔ محلی اعلان کنید، و در درخت ببینید نسخه از کجا آمده.

---

## ۱۷.۱ چرا نسخهٔ پراکنده درد است

اگر در ده ماژول، نسخهٔ Jackson نوشته شود، دیر یا زود دو عدد مختلف می‌ماند. میانجی‌گری Maven یک عدد را روی classpath می‌گذارد و دیگری را حذف می‌کند؛ [فصل ۲۱](21-conflicts-mediation-and-enforcer.md). حتی اگر Build سبز باشد، رفتار Runtime مال نسخه‌ای است که برنده شد، نه مال هر عددی که جایی در POM نوشته شده.

هدف این فصل این است که عدد، یک منبع داشته باشد.

## ۱۷.۲ dependencyManagement نسخه را تحمیل نمی‌کند

این بلوک می‌گوید: **اگر** جایی در این پروژه این مختصات بدون نسخه (یا در تعارض) آمد، نسخه و Scope مدیریت‌شده این است.

```xml
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>com.google.code.gson</groupId>
      <artifactId>gson</artifactId>
      <version>2.11.0</version>
    </dependency>
  </dependencies>
</dependencyManagement>
```

تا وقتی یک `<dependency>` واقعی به gson اضافه نکنید، gson روی Classpath نیست و داخل Artifact شما هم اثر اجرایی ندارد. این برعکس `<dependencies>` است.

فرزندهای یک والد، بلوک management را به ارث می‌برند و می‌توانند وابستگی را **بدون** `<version>` بنویسند. اگر management نسخه را نداشته باشد، حذف `<version>` خطای Resolve است.

## ۱۷.۳ BOM یک POM از جنس فهرست نسخه است

BOM (Bill of Materials) پروژه‌ای است با packaging `pom` که عمدتاً `dependencyManagement` دارد و JAR کد ندارد. مصرف‌کننده آن را import می‌کند:

```xml
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>com.fasterxml.jackson</groupId>
      <artifactId>jackson-bom</artifactId>
      <version>2.18.0</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>
```

`import` فقط در `dependencyManagement` معنی دارد. اثرش وارد کردن فهرست نسخهٔ BOM به فهرست شماست. بعد، وابستگی واقعی به `jackson-databind` را بدون نسخه می‌نویسید و عدد از BOM می‌آید.

BOM شما را به آن کتابخانه وابسته نمی‌کند. فقط جلوی عددهای ناهماهنگ را می‌گیرد. هنوز باید وابستگی مستقیم همان قطعه‌ای را که import می‌کنید اعلام کنید.

در Maven ۴ packaging اختصاصی `bom` هست تا این نقش با «والد ساخت» عوضی گرفته نشود. روی ۳٫۹ همان `type` برابر `pom` و `scope` برابر `import` را رعایت کنید.

## ۱۷.۴ ترتیب و غلبه

اگر دو منبع برای یک مختصات نسخه بدهند، قواعد تقریبی روزمره:

- اعلان نسخه در خود `<dependencies>` همان POM، مدیریت را می‌پوشاند؛
- `dependencyManagement` نزدیک‌تر (فرزند) بر والد غلبه می‌کند؛
- بین importها، ترتیب اعلان مهم است و اولین import معمولاً بر نسخهٔ همان مختصات غلبه دارد مگر مدیریت مستقیم‌تری باشد.

به‌جای حفظ کردن همهٔ حالت‌ها، بعد از تغییر BOM این را بزنید:

```bash
mvn dependency:tree -Dincludes=com.fasterxml.jackson.core
```

اگر نسخه با آنچه انتظار دارید فرق دارد، effective POM را برای همان `artifactId` جست‌وجو کنید.

## ۱۷.۵ property به‌عنوان لایهٔ نازک

بعضی والدها نسخه را در property می‌گذارند:

```xml
<properties>
  <gson.version>2.11.0</gson.version>
</properties>
```

و در management از `${gson.version}` استفاده می‌کنند. این برای یک خانواده قابل‌قبول است. اگر هر وابستگی یک property بی‌ربط داشته باشد، POM شلوغ می‌شود بدون فایدهٔ BOM. BOM را وقتی ترجیح دهید که ناشر کتابخانه خودش هماهنگی نسخه‌ها را تضمین کرده (مثل Jackson، JUnit، یا بوم اسپرینگ).

عدد را در property و دوباره سخت داخل `<version>` ننویسید. یک منبع کافی است.

## ۱۷.۶ pluginManagement قرینهٔ همین ایده است

نسخهٔ Plugin را در والد تحت `pluginManagement` بگذارید. ماژول فقط وقتی Plugin را در `<plugins>` می‌آورد که execution اضافه می‌خواهد، و نسخه را تکرار نمی‌کند. Plugin که فقط در management است اجرا نمی‌شود. این قرینه را از [فصل ۱۴](14-effective-pom-inheritance-and-super-pom.md) تکرار می‌کنیم چون بیشترین باگ ساختاری POM همین جابه‌جایی است: management را در `<plugins>` می‌گذارند و Goalها روی همهٔ ماژول‌ها بی‌خودی اجرا می‌شوند.

## ۱۷.۷ نسخهٔ خود محصول

نسخهٔ `billing-app` مال همین مباحث عدد کتابخانه نیست. آن را با سیاست انتشار جلو می‌برید: `SNAPSHOT` در توسعه، شمارهٔ ثابت هنگام Release. وابستگی داخلی بین ماژول‌ها باید همان شماره را سهم کنند وگرنه راکتور آن را وابستگی بیرونی حساب می‌کند. [فصل ۱۵](15-multi-module-and-reactor.md) و [فصل ۲۲](22-publishing-snapshots-and-releases.md).

## ۱۷.۸ تمرین

1. در یک والد، gson را فقط در `dependencyManagement` بگذارید و درخت را ببینید: gson نباید بیاید.
2. در ماژول، dependency بدون version اضافه کنید و درخت را دوباره ببینید.
3. نسخه را فقط در والد عوض کنید و مطمئن شوید درخت عوض شده، بدون ویرایش ماژول.

---

**قبلی:** [۱۶. Pluginهای اصلی](16-plugins-that-do-the-work.md)  
**بعدی:** [۱۸. Profile و Filtering](18-profiles-properties-and-filtering.md)
