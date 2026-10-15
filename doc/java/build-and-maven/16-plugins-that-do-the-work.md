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

# ۱۶. Pluginهایی که کار واقعی را می‌کنند

**هدف یادگیری:** چهار Plugin پیش‌فرض مسیر JAR را بشناسید و بدانید ورودی و خروجی هر کدام روی دیسک کجاست.

**پیش‌نیاز:** [فصل ۱۵](15-multi-module-and-reactor.md)

**خروجی پایان فصل:** یک خطای ساخت را به Compiler، Resources، Surefire یا Jar نسبت دهید و تنظیم حداقل هر کدام را در POM پیدا کنید.

---

## ۱۶.۱ Compiler Plugin همان ترجمه است

`maven-compiler-plugin` در Goal `compile` سورس `src/main/java` را به `target/classes` می‌برد و در `testCompile` سورس تست را به `target/test-classes`. پشت صحنه Compiler API جاوا یا `javac` است.

تنظیم پایدار برای انتخاب نسخهٔ زبان، روی خط‌های تازهٔ جاوا، `release` است:

```xml
<properties>
  <maven.compiler.release>17</maven.compiler.release>
</properties>
```

`release` هم زبان پذیرفته‌شده و هم API کتابخانهٔ استاندارد همان نسخه را با هم تنظیم می‌کند. جفت قدیمی‌تر `source` و `target` فقط شکل زبان و نسخهٔ بایت‌کد را می‌گوید و ممکن است اجازه دهد API جدیدی را صدا بزنید که در JDK مقصد وجود ندارد؛ خطا دیرتر، موقع اجرا روی آن JDK، دیده می‌شود. این همان اختلاف زمان [فصل ۴](04-three-times-compile-build-and-runtime.md) است.

نسخهٔ خود Plugin را در `pluginManagement` والد قفل کنید. encoding پیش‌فرض را UTF-8 بگذارید (`project.build.sourceEncoding`) تا حرف فارسی یا نماد در سورس روی ماشین با locale دیگر نشکند.

Annotation Processor اگر در مسیر پردازنده باشد حین همین Goal اجرا می‌شود. Processor شکست‌خورده خطای Compile است، حتی اگر سورس دست‌نویس شما درست باشد.

## ۱۶.۲ Resources Plugin کپی است نه ترجمه

Goal `resources` محتوای `src/main/resources` را به `target/classes` کپی می‌کند. Filtering اگر روشن باشد، جای‌نگهدار `${...}` را با property زمان Build عوض می‌کند. اگر روشن نباشد، فایل همان بایت‌ها را دارد.

عارضهٔ رایج: Filtering روشن روی فایل دودویی (تصویر، فونت، keystore) بایت را خراب می‌کند چون آن را متن فرض کرده. فیلتر را به الگوی `*.properties` و `*.xml` محدود کنید. جزئیات در [فصل ۱۸](18-profiles-properties-and-filtering.md).

اگر resource را بعد از Build دستی در `target/classes` عوض کنید، `java` از روی `target/classes` تغییر را می‌بیند ولی `mvn package` بعدی ممکن است JAR را از نو و بدون آن تغییر بسازد. مرجع، پوشهٔ `src` است.

## ۱۶.۳ Surefire تست واحد را اجرا می‌کند

`maven-surefire-plugin` به فاز `test` وصل است. کلاس‌ها را با نام الگو پیدا می‌کند، معمولاً یک JVM جدا fork می‌کند، Test classpath را می‌دهد، و اگر تست شکست بخورد کد خروج غیرصفر برمی‌گرداند. Maven آن را شکست Build می‌کند.

گزارش در `target/surefire-reports` است. وقتی خروجی ترمینال شلوغ است، فایل `.txt` همان نام تست را باز کنید.

تنظیم حافظهٔ تست مال این Plugin است (`argLine`)، نه مال `MAVEN_OPTS`. `argLine` اگر ناآگاهانه از جایی دیگر هم ست شود ممکن است جایگزین شود نه الحاق. وقتی پوشش کد (JaCoCo) و Surefire هر دو `argLine` می‌خواهند، باید ادغام را در مستند همان دو Plugin رعایت کنید وگرنه یکی اثر دیگری را پاک می‌کند.

رد کردن تست:

- `-DskipTests` اجرا را رد می‌کند؛
- `-Dmaven.test.skip=true` کامپایل تست را هم رد می‌کند.

تست قرمز را با این پرچم‌ها در CI مخفی نکنید.

## ۱۶.۴ Failsafe جای Surefire نیست

`maven-failsafe-plugin` برای تست یکپارچه است: معمولاً `integration-test` اجرا می‌کند و `verify` را محلِ شکستن Build می‌گذارد تا فاز `post-integration-test` همچنان فرصت خاموش کردن محیط را داشته باشد. اگر فقط Goal تست را بدون `verify` وصل کنید، شکست تست یکپارچه ممکن است Build را قرمز نکند. این باگ پیکربندی است که لاگش «تست fail شد» دارد و در پایان `BUILD SUCCESS`.

نام کلاس‌ها را الگوی Failsafe (`*IT.java` و مانند آن) نگه دارید تا Surefire آن‌ها را به‌اشتباه در فاز `test` نبرد.

## ۱۶.۵ Jar Plugin بایگانی می‌سازد

`maven-jar-plugin` در فاز `package` محتوای `target/classes` را در JAR می‌گذارد. کلاس تست وارد نمی‌شود. وابستگی‌ها وارد نمی‌شوند. `Main-Class` فقط با پیکربندی Manifest می‌آید؛ [فصل ۱۳](13-running-the-artifact.md).

فایل‌های اضافی Manifest، مثل `Class-Path` نسبی، قرارداد اجرای بعدی را می‌سازد. اگر آن مسیرها روی سرور وجود نداشته باشند، JAR «کامل» شما در Runtime ناقص است.

برای WAR، به‌جای این Plugin، War Plugin است و چیدمان `WEB-INF/lib` وابستگی‌های `compile` و `runtime` را **کپی** می‌کند. پس «JAR کتابخانه وابستگی را داخل خودش ندارد» برای WAR ساده درست نیست. نوع packaging را همیشه در جمله بیاورید. ادامه در [فصل ۲۰](20-packaging-and-runtime-classpath.md).

## ۱۶.۶ نسخهٔ Plugin بخشی از تعریف Build است

Plugin هم Artifact است و از مخزن می‌آید. بدون نسخهٔ صریح، شما به پیش‌فرض همان توزیع Maven وابسته‌اید. Wrapper نسخهٔ Maven را ثابت می‌کند و این خوب است؛ قفل کردن نسخهٔ Compiler و Surefire و Jar در والد، باقی ماندن رفتار را کامل‌تر می‌کند.

Goal تشخیص:

```bash
mvn help:describe -Dplugin=compiler -Ddetail
```

خروجی، پارامترهای همان Plugin را می‌گوید. این از حفظ کردن همهٔ XML بهتر است؛ به شرطی که نسخهٔ Plugin همان باشد که پروژه واقعاً استفاده می‌کند.

## ۱۶.۷ تمرین

1. عمداً یک خط نحوی غلط در `main` بگذارید و ببینید آخرین `---` قبل از خطا `compiler` است.
2. آن را درست کنید و یک assertion غلط در تست بگذارید؛ خط قبل از شکست `surefire` باشد و JAR ساخته نشود.
3. `src/main/resources/app.properties` را اضافه کنید، package بگیرید، با `jar tf` داخل JAR پیدایش کنید.

---

**قبلی:** [۱۵. Reactor](15-multi-module-and-reactor.md)  
**بعدی:** [۱۷. نسخه و BOM](17-versions-bom-and-dependency-management.md)
