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

# ۱۲. مخزن محلی، Central، install و deploy

**هدف یادگیری:** مسیر یک JAR از اینترنت تا Classpath را دنبال کنید و معنی `install` را از `deploy` و از Run جدا کنید.

**پیش‌نیاز:** [فصل ۱۱](11-dependencies-scopes-and-transitive.md)

**خروجی پایان فصل:** بعد از `mvn install` فایل را زیر `.m2` پیدا کنید و توضیح دهید چرا پروژهٔ دوم در اینترنت دنبال همان Artifact نمی‌گردد.

---

## ۱۲.۱ مخزن چیست

مخزن (Repository) انبار Artifact به‌اضافهٔ POM و اغلب checksum و metadata است. Maven فایل را با مختصات به مسیر ترجمه می‌کند، نه با جست‌وجوی متنی مثل یک فروشگاه.

دو گونهٔ عملی:

- **محلی:** روی دیسک شما، پیش‌فرض `~/.m2/repository`. هم کش دانلودهاست و هم جایی که `install` خروجی خودتان را می‌گذارد.
- **راه دور:** Maven Central و مخزن شرکت. Build از این‌ها چیزی را می‌گیرد که محلی نیست یا، برای Snapshot، نیاز به تازه‌سازی دارد.

POM فرزند و JAR و گاهی `-sources.jar` کنار هم در همان پوشهٔ نسخه می‌نشینند. بدون POM، Maven نمی‌تواند وابستگی گذرا را حساب کند.

## ۱۲.۲ ترتیب Resolve

مدل ذهنی کافی برای کار روزمره:

1. اگر Artifact از ماژول دیگری در **همین** Build چندماژوله است، Reactor همان خروجی را به کار می‌برد. [فصل ۱۵](15-multi-module-and-reactor.md).
2. وگرنه مخزن محلی را می‌بیند.
3. وگرنه به ترتیب مخزن‌های راه دورِ مؤثر (پیش‌فرض Central، به‌اضافهٔ آنچه در POM یا `settings.xml` آمده).
4. فایل دانلودشده در محلی ذخیره می‌شود تا دفعهٔ بعد شبکه لازم نباشد.

شکست با متن شبیه `Could not resolve dependencies` یا `Could not find artifact` یعنی این زنجیره تمام شده و مختصات پیدا نشده. علت‌های رایج: نسخهٔ غلط، Snapshot منتشر نشده، مخزن شرکت در `settings.xml` این ماشین نیست، یا VPN قطع است. این شکست قبل از `javac` است. [فصل ۱۹](19-reading-build-failures.md).

## ۱۲.۳ Central پیش‌فرض است نه تنها گزینه

Maven Central مخزن عمومی است که مختصات بسیاری از کتابخانه‌های متن‌باز را دارد. اگر شرکت مخزن داخلی (Nexus یا Artifactory یا معادل) دارد، معمولاً در `settings.xml` به شکل mirror یا repository اضافی معرفی می‌شود.

Mirror یعنی «درخواست‌های این گروه مخزن را به این نشانی بفرست». یک mirror با `mirrorOf` برابر `*` تمام درخواست‌ها، از جمله Central، را به مخزن شرکت می‌برد. اگر آن مخزن کتابخانه را پروکسی نکند، Build شما Central را «نمی‌بیند» حتی اگر اینترنت آزاد باشد. این تنظیم روی ماشین است؛ همکارتان با settings دیگر نتیجهٔ دیگر می‌گیرد.

## ۱۲.۴ `install` انتشار به دنیا نیست

```bash
mvn install
```

فازهای تا `install` را اجرا می‌کند و Artifact و POM را در مخزن **محلی همین کاربر** کپی می‌کند. اثرها:

- پروژهٔ دیگری روی همین ماشین می‌تواند همان مختصات را بدون دانلود اینترنتی Resolve کند؛
- سرور تولید چیزی دریافت نکرده؛
- همکارتان همان فایل را ندارد مگر خودش هم بسازد یا شما `deploy` کنید؛
- برنامهٔ شما اجرا نشده.

اگر نسخه `1.0.0` ثابت باشد و دوباره `install` کنید، فایل محلی عوض می‌شود. مخزن محلی مثل Central قرارداد «نسخهٔ منتشرشده تغییرناپذیر است» را اجبار نمی‌کند. برای کار تیمی این خطرناک است؛ Release رسمی باید از مسیر مخزن راه دور بیاید. [فصل ۲۲](22-publishing-snapshots-and-releases.md).

## ۱۲.۵ `deploy` به مخزن راه دور می‌فرستد

فاز `deploy` Goal پیش‌فرض `deploy:deploy` را دارد و نیاز به `distributionManagement` در POM (یا تنظیم معادل) دارد:

```xml
<distributionManagement>
  <repository>
    <id>company</id>
    <url>https://repo.example.com/releases</url>
  </repository>
  <snapshotRepository>
    <id>company</id>
    <url>https://repo.example.com/snapshots</url>
  </snapshotRepository>
</distributionManagement>
```

شناسهٔ `id` باید با یک `<server>` در `settings.xml` جور باشد که نام کاربری و رمز **فقط روی ماشین یا CI** است، نه داخل Git.

اگر `distributionManagement` نباشد، `mvn deploy` با خطای پیکربندی می‌شکند، نه با خطای Compile.

## ۱۲.۶ کش خراب و اعتماد به فایل موجود

Maven اگر Release را در محلی پیدا کند، دوباره دانلود نمی‌کند. اگر آن فایل نیمه‌کاره یا اشتباهاً با محتوایی دیگر `install` شده باشد، Build همان را استفاده می‌کند و شما فکر می‌کنید Central جواب داده. برای آزمایش، حذف پوشهٔ همان نسخه زیر `.m2/repository/...` مجبور به Resolve تازه می‌کند. این کار را فقط برای مختصاتی بکنید که می‌فهمید؛ پاک کردن کل `.m2` Buildها را کند می‌کند و چیز عجیب را الزاماً درست نمی‌کند.

Checksum خراب را Maven گزارش می‌کند. نادیده گرفتن مکرر این هشدار یعنی شما با Artifactای می‌سازید که هویتش قطعی نیست. بحث اعتماد در [فصل ۲۴](24-supply-chain-and-trusted-builds.md).

## ۱۲.۷ metadata و Snapshot

برای نسخهٔ Release، نام فایل معلوم است. برای `1.0.0-SNAPSHOT`، مخزن فایل `maven-metadata.xml` دارد که می‌گوید آخرین timestamp کدام است. Build ممکن است گاه‌به‌گاه متادیتا را تازه کند. دو نفر در یک روز می‌توانند SNAPSHOT ظاهراً یکسانی داشته باشند که بایت‌هایشان فرق دارد. به همین دلیل CI تولید نباید به Snapshot شناور تکیه کند.

## ۱۲.۸ تمرین

1. `mvn install` را روی `hello` بزنید.
2. فایل JAR و POM را زیر `.m2/repository/com/example/hello/1.0.0/` پیدا کنید.
3. POM نصب‌شده را باز کنید و ببینید همان مدل پروژه است که مصرف‌کننده بعداً می‌خواند (در Maven ۳). تفاوت consumer POM مال Maven ۴ است؛ [فصل ۲۶](26-maven-4-versus-3-9.md).
4. یک پوشهٔ دیگر با POM تازه بسازید که به `com.example:hello:1.0.0` وابسته است و `mvn -o compile` را بزنید. پرچم `-o` حالت آفلاین است. Compile سبز یعنی Resolve از محلی کافی بوده.

---

**قبلی:** [۱۱. وابستگی‌ها](11-dependencies-scopes-and-transitive.md)  
**بعدی:** [۱۳. اجرای Artifact](13-running-the-artifact.md)
