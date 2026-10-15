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

# ۱۸. Profile، Property و Filtering

**هدف یادگیری:** بدانید Profile فقط Build را عوض می‌کند، و Filtering چه بایت‌هایی را قبل از رسیدن به Runtime بازنویسی می‌کند.

**پیش‌نیاز:** [فصل ۱۷](17-versions-bom-and-dependency-management.md)

**خروجی پایان فصل:** یک property را داخل یک فایل resource جایگزین کنید و نشان دهید که `java -jar` بدون زدن دوبارهٔ Maven، Profile تازه‌ای اعمال نمی‌کند.

---

## ۱۸.۱ Property مقدار نام‌دار زمان ساخت است

در POM:

```xml
<properties>
  <app.message>hello</app.message>
</properties>
```

رجوع با `${app.message}`. خواص معروف:

| عبارت | معنی |
|---|---|
| `${project.version}` | نسخهٔ همین پروژه |
| `${project.basedir}` | پوشهٔ همین ماژول |
| `${project.build.directory}` | معمولاً `target` |
| `${env.VAR}` | متغیر محیط همین Process مربوط به Maven |

غلط رایج این است که `${env.DATABASE_URL}` را در POM بگذارید و انتظار داشته باشید برنامه هنگام Run آن را از POM بخواند. POM در Runtime خوانده نمی‌شود. فقط اگر هنگام Build چیزی داخل یک resource نوشته شده باشد، برنامه فایل ساخته‌شده را می‌بیند.

## ۱۸.۲ Profile مجموعهٔ تنظیم شرطی است

Profile (پروفایل) یک بلوک POM است که اگر فعال شود، وابستگی، Plugin، property یا حتی resource اضافه را وارد POM مؤثر می‌کند.

```xml
<profiles>
  <profile>
    <id>prod</id>
    <properties>
      <app.message>hello-prod</app.message>
    </properties>
  </profile>
</profiles>
```

فعال‌سازی:

```bash
mvn -Pprod package
```

بدون `-Pprod` آن property وجود ندارد مگر جای دیگری تعریف شده باشد. فعال‌سازی خودکار با JDK، وجود فایل، یا property هم ممکن است، ولی فعال‌سازی پنهان خواندن Build را سخت می‌کند. برای چیزهای مهم، فعال بودن را صریح کنید و در لاگ CI بنویسید.

دیدن آنچه فعال است:

```bash
mvn -Pprod help:active-profiles
mvn -Pprod help:effective-pom
```

## ۱۸.۳ Profile محیط اجرا را جابه‌جا نمی‌کند

سناریوی غلط: عصر `mvn -Pprod package` نزده‌اید، شب روی سرور `java -jar app.jar -Pprod` می‌زنید. پرچم `-P` مال `java` نیست؛ آرگومان غریبهٔ برنامه است یا خطا. Profileای که موقع ساخت فعال نبوده، داخل Artifact نیست.

سناریوی درستِ محدود: `mvn -Pprod package` یک resource را با مقدار تولید می‌سازد و همان فایل داخل JAR می‌رود. از این به بعد آن مقدار ثابتِ آن Artifact است تا دوباره بسازید. این الگو برای چیزی که بین محیط‌ها فرق دارد (آدرس دیتابیس) خطرناک است چون Artifact دیگر برای هر محیط یکسان نیست. اصل [فصل ۲۳](23-reproducible-and-ci-friendly-builds.md) این است که یک Artifact را به محیط‌ها ببرید و تنظیم محیط را از بیرون بدهید (متغیر محیط، فایل بیرونی). Profile را برای تفاوت **نوع ساخت** بگذارید: مثلاً تست اضافه، یا یک Plugin تحلیل، نه برای رمز تولید.

رمز اصلاً از راه POM داخل JAR جاسازی نشود.

## ۱۸.۴ Filtering بازنویسی متن است

در POM:

```xml
<build>
  <resources>
    <resource>
      <directory>src/main/resources</directory>
      <filtering>true</filtering>
      <includes>
        <include>**/*.properties</include>
      </includes>
    </resource>
    <resource>
      <directory>src/main/resources</directory>
      <filtering>false</filtering>
      <excludes>
        <exclude>**/*.properties</exclude>
      </excludes>
    </resource>
  </resources>
</build>
```

و در `src/main/resources/app.properties`:

```properties
message=${app.message}
```

بعد از `mvn -Pprod package` داخل JAR باید `message=hello-prod` باشد نه عبارت `${...}`. اگر فیلتر خاموش باشد، برنامه همان `${app.message}` را حرف به حرف می‌خواند و Maven دیگر آنجا نیست که چیزی را عوض کند.

دو resource باریک (یکی با فیلتر و شامل، یکی بدون فیلتر و مستثنی) جلوی خراب شدن فایل دودویی را می‌گیرد. اگر فقط یک بلوک با `filtering` روشن برای کل پوشه بگذارید، تصاویر را هم متن فرض کرده‌اید.

جای‌نگهدار پیش‌فرض `${...}` است. اگر فایلی خود این الگو را به‌عنوان متن واقعی می‌خواهد (بعضی قالب‌ها)، محدودساز را عوض کنید یا آن فایل را از فیلتر بیرون بگذارید.

## ۱۸.۵ settings و پروفایل ماشین

`settings.xml` هم `<profiles>` دارد. آن پروفایل می‌تواند مخزن را اضافه کند. چون در Git پروژه نیست، بخشی از تعریف قابل‌بازسازی پروژه هم نیست. برای مخزن شرکت، یا settings را از مسیر استاندارد تیم توزیع کنید، یا فقط همان را در CI اسرار گونه نگه دارید. فرق «Build در خانه سبز است» اغلب همین پروفایل خاموش روی ماشین دوم است.

## ۱۸.۶ تمرین

1. یک `app.properties` با `${app.message}` بسازید و بدون فیلتر package بگیرید. محتوای داخل JAR را بخوانید.
2. فیلتر را روشن کنید، با و بدون `-Pprod` دو JAR بسازید (نام نسخه را عوض کنید یا خروجی را جابه‌جا کنید) و محتوا را مقایسه کنید.
3. JAR اول را با `java -jar` اجرا کنید و اگر برنامه پیام را چاپ می‌کند، ببینید پیام مال زمان Build است.

---

**قبلی:** [۱۷. نسخه و BOM](17-versions-bom-and-dependency-management.md)  
**بعدی:** [۱۹. خواندن شکست Build](19-reading-build-failures.md)
