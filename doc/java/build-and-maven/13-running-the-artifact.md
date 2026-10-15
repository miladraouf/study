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

# ۱۳. اجرای چیزی که ساخته‌اید

**هدف یادگیری:** بعد از Build موفق، Process اپلیکیشن را آگاهانه شروع کنید و بفهمید چرا خیلی از شکست‌های «اجرا» به Maven برنمی‌گردند.

**پیش‌نیاز:** [فصل ۱۲](12-repositories-local-central-install-deploy.md)

**خروجی پایان فصل:** یک JAR با `Main-Class` بسازید، فرق `java -jar` و `exec:java` و دکمهٔ IDE را بگویید، و Classpath هر کدام را حدس بزنید.

---

## ۱۳.۱ Build تمام شده، Run هنوز شروع نشده

`BUILD SUCCESS` یعنی Process مربوط به Maven با کد خروج صفر تمام شده است. هیچ پورت گوش نمی‌دهد مگر پلاگینی صریحاً سرور را در همان Build بالا آورده باشد (این کار در Build معمولی عجیب و شکننده است).

برای Run شما یک فرمان جدید می‌خواهید. آن فرمان JVM تازه است؛ `MAVEN_OPTS` روی آن اثری ندارد.

## ۱۳.۲ `java -jar` فقط ریشهٔ همان JAR است

Launcher وقتی `-jar` می‌بیند Manifest را می‌خواند. برای نقطهٔ ورود، Jar Plugin باید `mainClass` را بداند:

```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-jar-plugin</artifactId>
  <version>3.4.2</version>
  <configuration>
    <archive>
      <manifest>
        <mainClass>com.example.hello.Hello</mainClass>
      </manifest>
    </archive>
  </configuration>
</plugin>
```

بعد از `mvn package`:

```bash
java -jar target/hello-1.0.0.jar
```

Classpath این حالت همان JAR است، به‌اضافهٔ ورودی‌های `Class-Path` در Manifest اگر خودتان ساخته باشید. وابستگی‌های `compile` که در `.m2` هستند **خودکار کنار `-jar` نمی‌آیند**. Gson داخل کد شما در این حالت یعنی `ClassNotFoundException` در Runtime، با Build سبز.

این رفتار غلطِ Maven نیست. قرارداد `java -jar` همین است و در [فصل ۳](03-java-javac-class-jar-and-launcher.md) بدون Maven هم دیده شد.

## ۱۳.۳ Classpath صریح

اگر Manifest ندارید یا وابستگی بیرون از JAR است:

```bash
java -cp target/hello-1.0.0.jar com.example.hello.Hello
```

با وابستگی، باید JARهای لازم را هم به `-cp` اضافه کنید. ساختن این فهرست با دست همان درد [فصل ۵](05-why-a-build-tool-exists.md) است. راه‌های رسمی‌تر:

- خروجی گرفتن classpath از Dependency Plugin در زمان راه‌اندازی؛
- JAR چاق که کلاس‌های وابسته را داخل یک JAR می‌ریزد؛
- image یا توزیع‌ای که پوشهٔ `lib/` را کنار اسکریپت اجرا می‌گذارد.

مقایسه در [فصل ۲۰](20-packaging-and-runtime-classpath.md). تا آن فصل، اگر فقط می‌خواهید **در توسعه** برنامه را ببینید، راهِ بعدی کوتاه‌تر است.

## ۱۳.۴ `exec:java` یک Run از داخل ابزار است

Exec Maven Plugin می‌تواند کلاس `main` را در یک JVM (بسته به تنظیم، همان JVM یا تازه) اجرا کند و Classpath ساخت را به آن بدهد:

```bash
mvn -q exec:java -Dexec.mainClass=com.example.hello.Hello
```

برای این کار Plugin باید در POM (با نسخه) یا در خط فرمان قابل Resolve باشد. این فرمان **جایگزین** `package` نیست. ترتیب درست ذهنی: اول مطمئن شوید کامپایل شده (`compile` در صورت نیاز طی می‌شود چون Goalهای اجرایی اغلب پروژه را تا حد لازم می‌سازند) و بعد کلاس اجرا می‌شود.

آنچه می‌بینید stdout همان Run است. وقتی Process برگردد، دوباره در پوسته هستید. اگر برنامه سرور باشد و برنگردد، یعنی Runtime هنوز زنده است؛ قطع کردنش Build را «خراب» نکرده، Run را متوقف کرده.

`exec:java` برای تولید معمولاً روش انتشار نیست. روی سرور شما Maven نصب نمی‌کنید تا برنامه بالا بیاید؛ Artifact را اجرا می‌کنید. استثنای تیم‌های خاص را با عادت عوض نکنید.

## ۱۳.۵ دکمهٔ Run در IDE

IDE معمولاً classpath خودش را از روی classpath حل‌شدهٔ Maven می‌سازد، classpath‌ای غنی که شامل وابستگی‌های `compile` و `runtime` است، و `main` را با آن اجرا می‌کند. به همین دلیل IDE کار می‌کند و `java -jar` نه.

وقتی رفتار IDE و JAR فرق دارد، این سه را بنویسید:

1. فرمان مؤثر IDE (بعضی IDEها آن را در لاگ Run نشان می‌دهند)؛
2. آیا `-jar` بوده یا `-cp` بلند؛
3. آیا همان `target/classes` بوده نه JAR بسته‌شده. اجرای از `target/classes` حتی می‌تواند با resourceهای کپی‌نشده در JAR نهایی فرق داشته باشد.

## ۱۳.۶ تست، Run برنامه نیست

`mvn test` کلاس‌هایی را اجرا می‌کند که Surefire پیدا کند، در fork پیش‌فرض یک JVM جدا، با Test classpath. اگر `main` را داخل تست صدا بزنید، آن هم یک جور اجراست، ولی با درخت تست و چرخهٔ عمر تست. سبز بودنش شرط لازم کیفیت است و معادل بالا بودن سرویس نیست.

Failsafe برای تست یکپارچه به فاز `integration-test` وصل می‌شود، جدا از Surefire. اگر کسی پلاگین را به فاز وصل نکرده باشد، `mvn verify` آن تست‌ها را اجرا نمی‌کند و باز هم `BUILD SUCCESS` می‌دهد. نبود خروجی تست را با موفقیت منطقی عوض نکنید. پیکربندی در [فصل ۱۶](16-plugins-that-do-the-work.md).

## ۱۳.۷ آرگومان و تنظیم مال Runtime است

این‌ها را Maven موقع `package` داخل رفتار برنامه نمی‌ریزد مگر resource را فیلتر کرده باشید یا خود برنامه فایل ساخته‌شده را بخواند:

```bash
java -jar target/hello-1.0.0.jar --port=8080
```

آرگومان مال `main` است. پروفایل Maven (`-Pprod`) فقط اگر در همان فرمان `mvn` باشد روی Build اثر دارد، نه روی `java` یک ساعت بعد. این قاطی شدن بسیار رایج است. Profile در [فصل ۱۸](18-profiles-properties-and-filtering.md).

## ۱۳.۸ تمرین

1. بدون `mainClass`، `java -jar` را بزنید و متن خطا را بخوانید: Build سالم، Manifest ناقص.
2. `mainClass` را اضافه کنید، دوباره package بگیرید، اجرا کنید.
3. یک وابستگی واقعی به کد اضافه کنید، `package` بگیرید، `-jar` را بزنید و `ClassNotFoundException` را ببینید.
4. همان را با `exec:java` اجرا کنید و ببینید چرا این یکی کلاس را پیدا می‌کند.

چهار قدم، فشردهٔ کل این مجموعه‌اند.

---

**قبلی:** [۱۲. مخزن‌ها](12-repositories-local-central-install-deploy.md)  
**بعدی:** [۱۴. POM مؤثر و وراثت](14-effective-pom-inheritance-and-super-pom.md)
