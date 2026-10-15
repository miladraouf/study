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

# ۷. یافتن کلاس: Classpath، Module Path و خطاهای رایج بارگذاری

**هدف یادگیری:** بفهمید JVM کلاس را از کجا می‌آورد و پیام‌های Load Failure را درست ترجمه کنید.

**پیش‌نیاز:** [فصل ۶](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md)

**خروجی پایان فصل:** تفاوت `ClassNotFoundException` و `NoClassDefFoundError` را بگویید، Classpath را Debug کنید، و نقش Module Path را در حد عملی بدانید.

---

## ۷.۱ سؤال اصلی Runtime

وقتی کدی به کلاس `com.example.Foo` ارجاع می‌دهد، JVM باید:

1. تشخیص دهد **کدام ClassLoader** مسئول است.
2. بایت‌های کلاس را از **Classpath**، **Module**، یا منبع سفارشی بخواند.
3. Link و Initialize کند.

شکست در هر مرحله پیام متفاوتی دارد.

## ۷.۲ Classpath کلاسیک

```bash
java -cp 'app.jar:lib/*' com.example.Main
```

روی Windows جداکننده `;` است. ترتیب مهم است: اولین تعریف برنده‌است (تا قبل از JPMS سخت‌گیری‌ها).

محتوای JAR: فایل‌های `.class` با Path متناظر Package، به‌علاوه `META-INF/MANIFEST.MF` که در `-jar` ممکن است `Main-Class` و `Class-Path` داشته باشد.

## ۷.۳ Module Path و JPMS

از جاوا ۹:

- **Module Path:** ماژول‌های صریح با `module-info.java`
- Encapsulation قوی‌تر: `exports` / `opens` / `requires`

بسیاری از اپ‌های قدیمی هنوز بیشتر «Classpath world» هستند و ماژول‌ها را automatic module می‌بینند. عمق ClassLoader و JPMS در [فصل ۱۲](12-classloaders-deep-dive-and-jpms.md).

## ۷.۴ جدول خطاهای بارگذاری

| خطا | معنی رایج |
|-----|-----------|
| `ClassNotFoundException` | `Class.forName` / Loader صریحاً پیدا نکرد (اغلب checked در API قدیمی) |
| `NoClassDefFoundError` | کلاس موقع Compile بوده، موقع اجرا برای Initialize/Resolve پیدا نشد یا قبلاً Init شکست خورده |
| `NoSuchMethodError` / `NoSuchFieldError` | نسخهٔ باینری ناسازگار (Dependency Hell) |
| `VerifyError` | Bytecode نامعتبر یا نسخه/ابزار خراب |
| `ExceptionInInitializerError` | `<clinit>` Exception پرتاب کرده؛ علت ریشه را در Cause ببینید |
| `IllegalAccessError` | نقض دسترسی؛ در JPMS خیلی رایج‌تر |

قانون سرانگشتی: **`ClassNotFoundException`** اغلب «پیدا نشد»؛ **`NoClassDefFoundError`** اغلب «موقع نیاز واقعی درLinkage/Init مشکل» — گاهی به‌خاطر شکست قبلی Init همان کلاس.

## ۷.۵ Dependency Hell

دو نسخه از یک Library روی Classpath:

- خطاهای عجیب `NoSuchMethodError` در Production
- رفتار متفاوت در Test (نسخهٔ دیگر Resolve شده)

راه‌حل‌ها در سطح Build: Dependency Lock، Shadow/Relocation، یا جداسازی ClassLoader (در Application Server). در سطح فهم زیرساخت: **کدام Loader کدام بایت را آورد؟**

```bash
jcmd <pid> VM.classloader_stats
# و در کد:
Foo.class.getClassLoader()
```

## ۷.۶ تکنیک Debug سریع

1. `jar tf app.jar | findstr Foo` (یا `grep`) — آیا کلاس داخل Artifact هست؟
2. درخت وابستگی Maven/Gradle — تداخل نسخه؟
3. `-verbose:class` موقتی — ببینید کلاس از کدام JAR Load شد.
4. در JPMS: `--show-module-resolution` برای دیدن گراف.

## ۷.۷ دام رایج

- fat-JAR ناقص (Plugin Shade متد را جا انداخته)
- فرق Case در نام Package روی دیسک‌های Case-insensitive در برابر Linux CI
- چند `slf4j` Binding همزمان

---

**قبلی:** [۶. ابزارهای تشخیص](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md)  
**بعدی:** [۸. Stack Trace عمیق](08-stack-traces-exceptions-and-frames.md)
