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

# ۱۴. POM مؤثر، Super POM و وراثت

**هدف یادگیری:** POM روی دیسک را از POM مؤثر جدا کنید و مسیر ارث‌بری مقدارها را دنبال کنید.

**پیش‌نیاز:** [فصل ۱۳](13-running-the-artifact.md)

**خروجی پایان فصل:** `help:effective-pom` را بخوانید و برای یک مقدار بگویید از فرزند آمده، از والد، یا از پیش‌فرض Maven.

---

## ۱۴.۱ سه لایه روی هم

POMای که کامپایلرِ Maven در نهایت می‌بیند ترکیب این‌هاست:

1. **Super POM:** پیش‌فرض‌های خود Maven؛ چیدمان پوشه، مخزن Central، نسخه‌های پیش‌فرض بعضی Pluginهای هسته، و bindingهای مربوط به packaging.
2. **والدها:** از نزدیک‌ترین والد تا ریشه. هر والد یک POM با packaging معمولاً `pom` است.
3. **POM همین پروژه:** آنچه در `pom.xml` می‌نویسید.

نتیجه را POM مؤثر (Effective POM) می‌نامند. اگر در فایل شما `<packaging>` نیست و با این حال JAR ساخته می‌شود، منبعش Super POM است. اگر نسخهٔ Compiler Plugin را ننوشته‌اید و باز هم کامپایل انجام می‌شود، نسخه از مجموعهٔ Plugin پیش‌فرض همان نسخهٔ Maven آمده است.

دیدن حقیقت:

```bash
mvn help:effective-pom
```

خروجی بلند است. آن را در فایل بریزید و جست‌وجو کنید:

```bash
mvn -q help:effective-pom -Doutput=effective.xml
```

هر بار که «من این را ننوشتم، پس چرا این‌طور است» پیش آمد، اول اینجا را ببینید.

## ۱۴.۲ والد با مختصات پیدا می‌شود

```xml
<parent>
  <groupId>com.example</groupId>
  <artifactId>billing-parent</artifactId>
  <version>1.4.0</version>
</parent>
```

Maven والد را مثل هر Artifact دیگری Resolve می‌کند: راکتور، بعد محلی، بعد راه دور. اگر والد فقط روی ماشین همکار `install` شده باشد، Build شما والد را پیدا نمی‌کند. این خطای Resolve والد است، نه خطای سورس.

در پروژهٔ چندماژوله، فرزند اغلب مسیر نسبی را هم می‌دهد تا قبل از نصب، والد از دیسک خوانده شود:

```xml
<parent>
  <groupId>com.example</groupId>
  <artifactId>billing-parent</artifactId>
  <version>1.4.0</version>
  <relativePath>../pom.xml</relativePath>
</parent>
```

`relativePath` پیش‌فرضش `../pom.xml` است. اگر والد آنجا نباشد، Maven سراغ مخزن می‌رود. اگر POM غلطی را در مسیر نسبی پیدا کند، از همان استفاده می‌کند. وقتی ساختار پوشه را عوض می‌کنید، این مسیر را دوباره چک کنید.

## ۱۴.۳ چه چیزی به ارث می‌رسد

فرزند به‌طور معمول به ارث می‌برد:

- `groupId` و `version` اگر خودش ننوشته باشد؛
- `properties`؛
- `dependencyManagement` و `pluginManagement`؛
- وابستگی‌ها و Pluginهایی که والد در بخش‌های اصلی (نه فقط management) آورده باشد؛
- تنظیم `build` در حد قواعد ادغام Maven.

فرق دو بخش خیلی مهم است:

- وجود یک Plugin در `<plugins>` والد یعنی **در فرزند هم اجرا می‌شود** مگر رد شود.
- وجودش فقط در `<pluginManagement>` یعنی «اگر فرزند این Plugin را خواست، نسخه و تنظیم پیش‌فرض این است». خودبه‌خود اجرا نمی‌شود.

همین الگو برای `<dependencies>` در برابر `<dependencyManagement>`: اولی واقعاً وابسته می‌کند، دومی فقط نسخه را مدیریت می‌کند. دومی را [فصل ۱۷](17-versions-bom-and-dependency-management.md) باز می‌کند.

## ۱۴.۴ ادغام، نه جایگزینی کور

اگر والد یک Plugin را پیکربندی کند و فرزند همان Plugin را دوباره بنویسد، Maven بخش‌ها را با قواعد خودش ادغام می‌کند. برای `<executions>` شناسه مهم است. execution با `id` یکسان ممکن است روی همان قبلی اثر بگذارد؛ `id` متفاوت یک اجرای اضافه است.

اشتباه رایج: کپی کردن بلوک Plugin از اینترنت داخل POM فرزند، بدون دیدن اینکه والد همان Goal را به همان فاز وصل کرده. نتیجه دو بار اجرا شدن Enforcer یا دو بار تست است. Effective POM تعداد executionها را نشان می‌دهد.

برای قطع وراثت یک وابستگی یا Plugin، Maven عنصر حذف و استثنا دارد (`exclusions` برای وابستگی، و برای Plugin گاهی `inherited` برابر `false` در سمت والد). قبل از جنگ با ادغام، هدف را مشخص کنید: نمی‌خواهید اجرا شود، یا فقط نسخه را عوض می‌کنید؟

## ۱۴.۵ properties و جایگذاری

`${project.version}` و `${project.groupId}` و propertyهای خودتان در POM مؤثر قبل از استفادهٔ Pluginها حل می‌شوند. یک property در فرزند، property همنام والد را برای همان پروژه می‌پوشاند.

چیزهایی که حل نمی‌شوند تا وقتی منبع‌شان موجود باشد: متغیر محیط با `${env.NAME}` فقط اگر همان محیط Build آن را داشته باشد. CI این متغیر را دارد و لپ‌تاپ نه؛ POM یکی است و رفتار دو تا. این هنوز Build-time است نه Runtime برنامه.

## ۱۴.۶ BOM و والد را قاطی نکنید

والد یعنی «چطور ساخته شوم و چه چیزی به ارث ببرم». BOM یعنی «فهرست نسخه‌های وابستگی که می‌خواهم وارد `dependencyManagement` کنم» و با Scope برابر `import` می‌آید. یک POM می‌تواند هر دو نقش را بازی کند و این قاطی‌کننده است. در Maven ۴ نوع packaging جدا برای `bom` پیشنهاد شده تا نقش‌ها کمتر قاطی شوند. تا وقتی روی ۳٫۹ هستید، با خواندن مؤثر POM بپرسید: این بلوک build را عوض می‌کند یا فقط نسخهٔ کتابخانه را؟

## ۱۴.۷ تمرین

1. پروژهٔ `hello` را با `help:effective-pom` بیرون بریزید.
2. مسیر `sourceDirectory` و نسخهٔ `maven-compiler-plugin` را پیدا کنید. اگر در `pom.xml` شما نیستند، از پیش‌فرض آمده‌اند.
3. یک property به نام `demo.message` در POM بگذارید و در effective دوباره ببینیدش.

---

**قبلی:** [۱۳. اجرای Artifact](13-running-the-artifact.md)  
**بعدی:** [۱۵. چندماژوله و Reactor](15-multi-module-and-reactor.md)
