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

# راهنمای جامع Functional Interface، Lambda، Method Reference و پکیج `java.util.function`

این مجموعه برای برنامه‌نویس جاوایی است که Lambda (عبارت لامبدا) را «دیده» یا در Stream (جریان) کپی‌پیست کرده، اما می‌خواهد دقیق بداند Functional Interface (رابط تابعی) چیست، Method Reference (ارجاع به متد) چه زمانی درست است، و هر تایپ داخل `java.util.function` برای چه سناریویی ساخته شده است.

> از Java 8 به بعد، جاوا بدون ترک OOP (برنامه‌نویسی شیءگرا) یک لایهٔ Functional Programming (برنامه‌نویسی تابعی) اضافه کرد: رفتار را مثل داده پاس می‌دهید. هستهٔ این لایه همان SAM Interfaceها و پکیج `java.util.function` است.

## ۱. موضوع در یک نگاه

سه مفهوم که باید در یک تصویر ببینید:

1. **Functional Interface** — Interfaceای با دقیقاً یک Abstract Method (متد انتزاعی)؛ هدفِ Lambda و Method Reference است.
2. **Lambda / Method Reference** — دو شکل کوتاه برای پیاده‌سازی همان یک متد، بدون نوشتن کلاس Anonymous (ناشناس) کامل.
3. **`java.util.function`** — مجموعهٔ تایپ‌های استاندارد (`Predicate`, `Function`, `Consumer`, `Supplier`, …) تا APIهای JDK و کد شما قرارداد مشترک داشته باشند.

جریان ذهنی روزمره:

```text
نیاز به «رفتار قابل‌پاس» 
  → انتخاب/تعریف Functional Interface
  → پیاده‌سازی با Lambda یا Method Reference
  → (اختیاری) Composition با andThen / and / or / …
```

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- تعریف SAM، `@FunctionalInterface`، و تفاوت با Interface معمولی؛
- نحو Lambda، Target Typing (نوع‌هدف)، Capture (گرفتن متغیر محلی)، و Effectively Final؛
- چهار شکل Method Reference و معیار انتخاب در برابر Lambda؛
- همهٔ خانواده‌های اصلی `java.util.function` و Primitive Specializationها؛
- Composition، Default Methodهای کمکی، و الگوهای روزمره با Collection / Stream / Optional / Comparator؛
- طراحی Custom Functional Interface و قرارداد API؛
- Exception (استثنا) داخل Lambda، Generics و Wildcard؛
- لایهٔ Runtime: `invokedynamic`، `LambdaMetafactory`، و نکات Performance (عملکرد)؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش کامل Stream API از صفر (فقط جایی که به Functional Interface وصل می‌شود)؛
- Reactive / Project Reactor به‌عنوان موضوع اصلی (→ [java-reactive](../java-reactive/00-README.md))؛
- جزئیات کامل JIT و Escape Analysis (→ [java-internals](../java-internals/00-README.md))؛
- سینتکس پایهٔ جاوا برای کسی که Interface و Generic ندیده.

پیش‌فرض مخاطب: کلاس، Interface، Generic پایه، Collection، و حداقل یک بار دیدن `list.forEach(x -> …)`.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [از Anonymous Class تا مدل ذهنی رفتار به‌عنوان داده](01-from-anonymous-class-to-behavior-as-data.md)
2. [Functional Interface: SAM، `@FunctionalInterface` و قراردادها](02-functional-interface-sam-and-annotation.md)
3. [Lambda: نحو، Target Typing، Capture و Effectively Final](03-lambda-syntax-target-typing-and-capture.md)
4. [Method Reference: چهار شکل و معیار انتخاب](04-method-references-four-kinds.md)

خروجی این سطح: می‌توانید برای یک Callback بگویید کدام Functional Interface مناسب است، آن را با Lambda یا Method Reference بنویسید، و تفاوت Capture با فیلد شیء را توضیح دهید.

### سطح دوم: Daily Use (استفادهٔ روزمره از `java.util.function`)

5. [نقشهٔ پکیج `java.util.function` و طبقه‌بندی تایپ‌ها](05-java-util-function-package-map.md)
6. [Predicate و BiPredicate: فیلتر، ترکیب و نفی](06-predicate-and-bipredicate.md)
7. [Function، BiFunction، UnaryOperator و BinaryOperator](07-function-bifunction-operators.md)
8. [Consumer، BiConsumer و Supplier](08-consumer-biconsumer-supplier.md)
9. [Composition: `andThen`، `compose`، `and`، `or`، `negate`](09-composition-andthen-compose-and-or.md)

خروجی این سطح: بدون نگاه به Javadoc می‌گویید کدام تایپ برای «ورودی→خروجی»، «شرط»، «اثر جانبی» یا «تولید مقدار» است و زنجیرهٔ Composition ساده می‌نویسید.

### سطح سوم: Intermediate (میانی)

10. [Primitive Specialization: جلوگیری از Boxing](10-primitive-specializations.md)
11. [ساخت Functional Interface سفارشی و راهنمای طراحی](11-custom-functional-interfaces.md)
12. [اتصال به APIهای روزمره: Collection، Stream، Optional، Comparator](12-everyday-apis-collections-stream-optional-comparator.md)
13. [دام‌های رایج، خوانایی و عیب‌یابی](13-pitfalls-readability-and-debugging.md)

خروجی این سطح: برای API خودتان تصمیم می‌گیرید تایپ استاندارد کافی است یا سفارشی؛ کد Lambda را خوانا نگه می‌دارید؛ و خطای Type Inference را درست می‌خوانید.

### سطح چهارم: Advanced و Expert

14. [Generics، Wildcard و PECS در تایپ‌های تابعی](14-generics-wildcards-and-pecs.md)
15. [Checked Exception داخل Lambda: الگوها و محدودیت‌ها](15-checked-exceptions-in-lambdas.md)
16. [طراحی API با Functional Interface](16-api-design-with-functional-interfaces.md)
17. [داخلی Runtime: invokedynamic، Metafactory و Performance](17-runtime-internals-invokedynamic-and-performance.md)
18. [آزمایشگاه عملی و پروژه‌های Expert](18-hands-on-labs-and-expert-projects.md)
19. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](19-reference-glossary-and-checklists.md)

خروجی این سطح: API عمومی با Consumer/Function طراحی می‌کنید، هزینهٔ Boxing و Capture را می‌سنجید، و با `javap` شکل کامپایل Lambda را بررسی می‌کنید.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر فقط مدل ذهنی می‌خواهید: فصل‌های ۱ تا ۴.
2. اگر هر روز Stream / `forEach` / `Optional` می‌نویسید: ۵ تا ۹ را کامل تمرین کنید.
3. اگر Library یا لایهٔ Domain می‌نویسید: ۱۰ تا ۱۶.
4. اگر Performance یا جزئیات Bytecode مهم است: ۱۷ و ۱۸.
5. فصل ۱۹ را کنار دست بگذارید؛ جدول انتخاب تایپ و واژه‌نامه برای مرور سریع است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است.

## ۵. محیط پیشنهادی برای تمرین

- JDK 17 یا ۲۱ LTS (حداقل Java 8 برای هستهٔ موضوع؛ مثال‌ها روی ۱۷+ تست‌پذیرند)
- IDE با پشتیبانی Type Inference (IntelliJ / Eclipse / VS Code + Extension)
- ترمینال برای `javac` و در فصل ۱۷ برای `javap -c -p`

نسخه را با `java -version` ثبت کنید؛ شکل برخی Default Methodها و APIهای کمکی بین نسخه‌ها پایدار است، اما مثال‌های جانبی (مثل Record) به نسخه وابسته است.
