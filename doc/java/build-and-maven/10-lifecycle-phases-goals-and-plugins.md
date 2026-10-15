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

# ۱۰. Lifecycle، Phase، Goal و Plugin

**هدف یادگیری:** فرق فاز و Goal را طوری یاد بگیرید که بدانید یک فرمان تا کجا پیش می‌رود و چه چیزی را اجرا نمی‌کند.

**پیش‌نیاز:** [فصل ۹](09-standard-directory-layout.md)

**خروجی پایان فصل:** برای `mvn test`، `mvn package` و `compiler:compile` بگویید کدام فازها طی می‌شوند و خروجی محتمل روی دیسک چیست.

---

## ۱۰.۱ سه واژه

- **Phase (فاز):** یک نام در فهرست مرتب چرخه، مثل `compile` یا `package`. فاز خالی از منطق است.
- **Plugin (افزونه):** یک Artifact که کد اجرایی Build را دارد، مثل Maven Compiler Plugin.
- **Goal (هدف):** یک کار مشخص داخل Plugin، مثل `compile` داخل Compiler Plugin. نام خط فرمان: `compiler:compile`.

اتصال Goal به فاز را **binding** می‌گویند. packaging نوع `jar` یک دسته binding پیش‌فرض دارد. شما می‌توانید binding اضافه کنید.

## ۱۰.۲ چرخهٔ default در Maven ۳

تا فاز خواسته‌شده، از بالا به پایین اجرا می‌شود:

| فاز | نقش در مدل ذهنی |
|---|---|
| `validate` | بررسی اولیه که پروژه اطلاعات کافی دارد |
| `initialize` | مقداردهی |
| `generate-sources` | ساخت سورس اضافه |
| `process-sources` | پردازش سورس |
| `generate-resources` | ساخت resource |
| `process-resources` | کپی resourceهای اصلی به `target/classes` |
| `compile` | ترجمهٔ سورس اصلی |
| `process-classes` | پردازش `.class`، مثلاً بهبود بایت‌کد |
| `generate-test-sources` | سورس تست تولیدشده |
| `process-test-sources` | پردازش آن |
| `generate-test-resources` | resource تست |
| `process-test-resources` | کپی resource تست |
| `test-compile` | ترجمهٔ تست |
| `process-test-classes` | پردازش کلاس تست |
| `test` | اجرای تست واحد |
| `prepare-package` | کار درست قبل از بسته‌بندی |
| `package` | ساخت JAR/WAR |
| `pre-integration-test` | آماده‌سازی محیط یکپارچه |
| `integration-test` | تست یکپارچه |
| `post-integration-test` | جمع کردن محیط |
| `verify` | بررسی نهایی کیفیت |
| `install` | کپی Artifact در مخزن محلی |
| `deploy` | ارسال به مخزن راه دور |

همهٔ این فازها همیشه Plugin مخصوص شما را ندارند. فازِ بدون binding سریع رد می‌شود. وجود اسم فاز یعنی «جا برای کار هست» نه «الان کار سنگینی اینجاست».

چرخهٔ `clean` جداست: `pre-clean`، `clean`، `post-clean`. فرمان `mvn clean package` دو چرخه را درخواست می‌کند: اول پاک‌سازی، بعد default تا `package`.

فازهای `pre-integration-test` و `post-integration-test` در Maven ۴ با مدل `before:` و `after:` جایگزین شده‌اند. رفتار روزمرهٔ Maven ۳٫۹ همان جدول بالاست. تفاوت‌ها در [فصل ۲۶](26-maven-4-versus-3-9.md).

## ۱۰.۳ binding پیش‌فرض برای JAR

برای packaging برابر `jar`، اتصال‌های معروف این‌ها هستند:

| فاز | Goal |
|---|---|
| `process-resources` | `resources:resources` |
| `compile` | `compiler:compile` |
| `process-test-resources` | `resources:testResources` |
| `test-compile` | `compiler:testCompile` |
| `test` | `surefire:test` |
| `package` | `jar:jar` |
| `install` | `install:install` |
| `deploy` | `deploy:deploy` |

پس `mvn compile` یعنی: تا فاز `compile`، از جمله کپی resource و ترجمهٔ سورس اصلی. **تست اجرا نمی‌شود. JAR ساخته نمی‌شود. برنامه Run نمی‌شود.**

`mvn package` تا `jar:jar` می‌رود و بنابراین `surefire:test` را هم زده است. شکست تست یعنی JARِ فاز `package` ساخته نمی‌شود، چون چرخه همان‌جا قطع می‌شود.

`mvn test` تا تست می‌رود و JAR نمی‌سازد. کلاس‌ها در `target/classes` هستند.

## ۱۰.۴ `mvn package` با `mvn jar:jar` یکی نیست

`jar:jar` یک Goal است. اگر مستقیم صدا بزنید، منطق «همهٔ فازهای قبلی» الزاماً مثل وقتی که فاز `package` را خواسته‌اید طی نمی‌شود. ممکن است JAR از کلاس‌های کهنهٔ `target` ساخته شود چون `compile` در این مسیر انجام نشده. عادت سالم: برای ساخت متعارف، **فاز** را صدا بزنید (`package`، `verify`). Goal مستقیم برای کار موردی و تشخیص است (`dependency:tree`، `help:describe`).

## ۱۰.۵ رد شدن از تست، معنی‌اش را بدانید

```bash
mvn package -DskipTests
```

تست‌ها را اجرا نمی‌کند اما سورس تست هنوز compile می‌شود (در مسیر معمول). 

```bash
mvn package -Dmaven.test.skip=true
```

هم compile تست و هم اجرای آن را رد می‌کند (قرارداد رایج Compiler Plugin و Surefire).

Build سبز با این پرچم‌ها یعنی «بسته‌بندی بدون شواهد تست»، نه «کیفیت تأیید شد». در CI این پرچم باید استثنا باشد و دلیل داشته باشد. `verify` را وقتی بخواهید که چک‌های بعد از بسته‌بندی (و تست یکپارچه اگر وصل کرده باشید) بخشی از تعریف «تمام» باشند.

## ۱۰.۶ اضافه کردن یک binding

اگر بخواهید قبل از بسته‌بندی یک کار اضافه شود، execution را به فاز وصل می‌کنید:

```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-enforcer-plugin</artifactId>
  <version>3.5.0</version>
  <executions>
    <execution>
      <goals>
        <goal>enforce</goal>
      </goals>
      <phase>validate</phase>
    </execution>
  </executions>
</plugin>
```

نسخه را روی Plugin سنجاق کنید. Plugin بدون نسخه از مجموعهٔ پیش‌فرض Maven نسخه می‌گیرد و با ارتقای Maven ممکن است رفتارش عوض شود. چرا اجراشدن Plugin موضوع اعتماد است: [فصل ۲۴](24-supply-chain-and-trusted-builds.md).

## ۱۰.۷ ترتیب را از لاگ بخوانید

یک Build واقعی را با لاگ معمولی بزنید و خط‌های `---`:

```text
--- compiler:3.13.0:compile (default-compile) @ hello ---
--- surefire:3.5.0:test (default-test) @ hello ---
--- jar:3.4.2:jar (default-jar) @ hello ---
```

هر خط: نام Plugin، نسخه، Goal، شناسهٔ execution، و نام ماژول. این خط‌ها جواب «Maven الان چه کار می‌کند» هستند. اگر خطا بعد از خط compiler آمده، در ترجمه هستید. اگر بعد از surefire آمده، ترجمه رد شده و تست شکست خورده. [فصل ۱۹](19-reading-build-failures.md).

## ۱۰.۸ تمرین

روی پروژهٔ فصل ۷ این‌ها را جدا اجرا کنید و محتوای `target/` را بعد از هر کدام ببینید:

1. `mvn compile`
2. `mvn test`
3. `mvn package`
4. `mvn clean`

سؤال: بعد از `compile` آیا JAR هست؟ بعد از `test` آیا کلاس تست در `target/test-classes` هست؟ بعد از `clean` آیا `target` مانده؟

---

**قبلی:** [۹. چیدمان پوشه‌ها](09-standard-directory-layout.md)  
**بعدی:** [۱۱. وابستگی‌ها](11-dependencies-scopes-and-transitive.md)
