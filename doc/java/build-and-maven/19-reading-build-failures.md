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

# ۱۹. خواندن شکست Build

**هدف یادگیری:** از روی لاگ تشخیص دهید شکست مال Resolve است، مال Compile، مال تست، یا مال پیکربندی Plugin.

**پیش‌نیاز:** [فصل ۱۸](18-profiles-properties-and-filtering.md)

**خروجی پایان فصل:** یک لاگ قرمز را در چند خط خلاصه کنید: فاز، ماژول، Plugin، و اولین علت نه طولانی‌ترین stack.

---

## ۱۹.۱ لایه‌ای که قرمز شده

هر شکست را در این ترتیب طبقه‌بندی کنید. لایهٔ بالاتر را درست کنید قبل از اینکه لایهٔ پایین‌تر را تفسیر کنید، چون دومی ممکن است اصلاً اجرا نشده باشد.

| نشانه در لاگ | لایه | هنوز نباید فرض کنید |
|---|---|---|
| `Non-resolvable parent POM` یا `Could not find artifact ... parent` | هویت والد | هیچ کلاس شما بررسی نشده |
| `Could not resolve dependencies` / `Could not find artifact` | Resolve وابستگی | سورس غلط است |
| `COMPILATION ERROR` / `cannot find symbol` | Compiler | تست بد است |
| `There are test failures` / `Failures:` | Surefire یا Failsafe | JAR عیب منطقی در production است؛ فقط این تست‌ها شکسته‌اند |
| `Failed to execute goal ... jar` یا `enforcer` | Plugin بعد از کامپایل | حتماً اشکال نحوی جاواست |
| کد خروج غیرصفر بدون تست و بدون compile | پیکربندی، اسکریپت، یا کیفیت | — |

پایان لاگ Maven معمولاً می‌گوید کدام Goal شکست:

```text
[ERROR] Failed to execute goal org.apache.maven.plugins:maven-compiler-plugin:3.13.0:compile (default-compile) on project hello: Compilation failure
```

این یک خط، Plugin و نسخه و Goal و ماژول را دارد. بقیهٔ جزئیات را بالاتر، نزدیک همان بلوک، بخوانید نه از وسط stack فریم‌ورک.

## ۱۹.۲ Resolve

نام مختصات را از خطا بردارید و این سؤال‌ها را بکنید:

- آیا `groupId` و `artifactId` و `version` با آنچه واقعاً منتشر شده یکی است؟
- آیا نسخه `SNAPSHOT` است و مخزن snapshot در settings هست؟
- آیا `-o` (آفلاین) روشن است و فایل محلی نیست؟
- آیا mirror شرکت آن مسیر را پروکسی می‌کند؟
- در راکتور، آیا نسخهٔ ماژول خواهر دقیقاً همان است؟

دانلود مجدد بی‌هدف کل `.m2` این سؤال‌ها را جواب نمی‌دهد. یک مختصات را دنبال کنید.

`401` یا `403` از مخزن یعنی هویت در `<server>` غلط است یا حق ندارید. این خطای XML شما نیست. `400` گاهی یعنی سعی کرده‌اید Release غیرقابل‌بازنویسی را دوباره `deploy` کنید.

## ۱۹.۳ Compile

`cannot find symbol` یعنی از نظر کامپایلر آن نام در سورس و در Compile classpath نیست. سه شاخه:

- واقعاً تایپو در نام متد یا کلاس؛
- import به کلاسی است که وابستگی‌اش `test` یا غایب است و شما از سورس `main` استفاده کرده‌اید؛
- تولید کد (annotation processor) اجرا نشده و کلاسی که باید ساخته می‌شد نیست.

`package x does not exist` معمولاً JAR غلط یا نسخهٔ غلط است. درخت وابستگی را همان موقع بگیرید. اگر JAR در درخت هست و هنوز پکیج پیدا نمی‌شود، شاید کلاس در ماژول JPMS است و مسیر ماژول با classpath فرق دارد، یا source آزمایشی زیر پوشهٔ غلط است.

هشدار را با خطا عوض نکنید. هشدار deprecated کامپایل را قرمز نمی‌کند مگر تنظیم `-Werror` یا Enforcer این کار را کرده باشد.

## ۱۹.۴ تست

Surefire می‌نویسد چند تست اجرا شد، چند تا شکست، چند تا خطا. Failure یعنی assertion. Error یعنی Exception ناخواسته. گزارش `target/surefire-reports` همان را بدون درهم‌ریختگی راکتور موازی نشان می‌دهد.

اگر هیچ تستی اجرا نشده و شما انتظار داشته‌اید، Build ممکن است هنوز سبز باشد. الگوهای نام و تعداد `Tests run:` را چک کنید. سبزِ خالی را موفقیت حساب نکنید.

یک تست که فقط روی یک سیستم‌عامل شکست می‌خورد اغلب به فایل‌سیستم، خط جدید، منطقهٔ زمانی، یا ترتیب تست وابسته است. این باگ برنامه یا تست است که **در Runtime تست** دیده شده. دوباره Compile کردن بدون خواندن assertion زمان می‌سوزاند.

## ۱۹.۵ جایی که Maven مقصر به نظر می‌رسد

- دو نسخه Maven (سیستمی در برابر Wrapper).
- JDK مربوط به `mvn -version` غیر از JDK مربوط به IDE.
- POM مؤثر غیر از POM فایل، به‌خاطر پروفایل یا والد.
- اجرای `jar:jar` بدون فازهای قبلی و استفاده از `target` کهنه.
- `clean` نکردن وقتی خروجی تولیدشدهٔ فاسد مانده. `clean` درمان همه‌چیز نیست، ولی برای خروجی تولیدشده لازم است.

برای دیدن علت بلندتر:

```bash
mvn -e test
```

`-e` stack خود Maven است. `-X` خیلی پرحرف است و برای وقتی که محل تقریبی را می‌دانید و دنبال تصمیم Resolver یا Plugin می‌گردید. همیشه اول بدون `-X` طبقه را پیدا کنید. ابزارهای بیشتر در [فصل ۲۵](25-diagnosing-and-speeding-the-build.md).

## ۱۹.۶ بعد از Build سبز، خطا مال این فصل نیست

`ClassNotFoundException` هنگام `java -jar`، اتصال رد شده به دیتابیس، و HTTP 500، شکست Build نیستند. به [فصل ۱۳](13-running-the-artifact.md) و [فصل ۲۰](20-packaging-and-runtime-classpath.md) بروید. اگر تیم عادت کند این‌ها را هم «Maven وصل است» بخواند، محل دیباگ همیشه یک فاز عقب می‌ماند.

## ۱۹.۷ تمرین

عمداً این چهار شکست را بسازید و فقط خط `Failed to execute goal` را در دفترچه کپی کنید:

1. وابستگی با نسخهٔ جعلی `9.9.9-does-not-exist`.
2. یک سمبل جاوای غلط.
3. یک assertion غلط.
4. `mainClass` را به نام کلاسی که وجود ندارد بدهید و ببینید این یکی **ساخت را قرمز نمی‌کند**؛ اجرای `java -jar` قرمز می‌شود. این تمرین، مرز فصل است.

---

**قبلی:** [۱۸. Profile و Filtering](18-profiles-properties-and-filtering.md)  
**بعدی:** [۲۰. بسته‌بندی و Classpath اجرا](20-packaging-and-runtime-classpath.md)
