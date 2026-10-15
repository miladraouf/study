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

# ۳. از Source تا اجرا: javac، Class File و Interpreter

**هدف یادگیری:** زنجیرهٔ Compile → Load → Verify → Execute را مرحله‌به‌مرحله بفهمید.

**پیش‌نیاز:** [فصل ۲](02-jdk-jre-jvm-and-hotspot-mental-model.md)

**خروجی پایان فصل:** نقش `javac` را از JVM جدا کنید، ساختار سطح‌بالای Class File را بشناسید، و تفاوت Interpreter با JIT را بگویید.

---

## ۳.۱ دو کامپایل، نه یکی

جاوا Dual-stage است:

1. **Compile زمان توسعه (`javac`):** `.java` → `.class` (Bytecode مستقل از OS/CPU).
2. **Compile زمان اجرا (JIT):** Bytecode داغ → Native Machine Code برای CPU میزبان.

به همین دلیل یک JAR روی Linux و Windows (با JVM مناسب) اجرا می‌شود، ولی بهینه‌سازی نهایی روی همان ماشینی که اجرا می‌کند شکل می‌گیرد.

Build toolهایی مثل Maven/Gradle در نهایت همان `javac` (یا Compiler API) را فراخوانی می‌کنند؛ جزئیات Plugin خارج از دامنه است، مفهوم یکی است.

## ۳.۲ Class File چیست؟

فایل باینری با Magic Number معروف `CAFEBABE` که شامل موارد زیر است:

- نسخهٔ فرمت (وابسته به نسخهٔ جاوا که با آن Compile شده)
- Constant Pool (استخر ثابت‌ها: نام کلاس، رشته‌ها، Descriptor متدها، …)
- اطلاعات کلاس: Superclass، Interfaceها، Access Flags
- Fieldها و Methodها به‌همراه Attributeها
- برای هر متد: Attributeی به نام `Code` شامل Bytecode و Exception Table

شما معمولاً Class File را با `javap` می‌خوانید، نه با Hex Editor. جزئیات Instructionها در [فصل ۱۱](11-bytecode-and-reading-methods-with-javap.md).

```bash
javap -v -p Main.class
```

## ۳.۳ مراحل ورود یک کلاس به JVM

طبق مدل استاندارد، تقریباً:

1. **Loading:** بایت‌های Class File خوانده و ساختار اولیه ساخته می‌شود.
2. **Linking:**
   - **Verification:** Bytecode امن و خوش‌فرم است؟
   - **Preparation:** حافظه برای static fieldها، مقدار پیش‌فرض
   - **Resolution:** ارجاع‌های سمبلیک به ارجاع مستقیم (lazy ممکن است)
3. **Initialization:** اجرای `<clinit>` (بلوک‌ها و مقداردهی static) — دقیقاً طبق قواعد «اولین استفادهٔ فعال»

خطاهای این مسیر (`VerifyError`، `ExceptionInInitializerError`، `NoClassDefFoundError`) در [فصل ۷](07-finding-classes-classpath-modules-and-load-errors.md) و [۸](08-stack-traces-exceptions-and-frames.md) باز می‌شوند.

## ۳.۴ Interpreter چه کار می‌کند؟

در شروع، بسیاری از متدها **تفسیر** می‌شوند: VM Instruction به Instruction می‌خواند و عمل می‌کند. مزیت:

- استارت سریع‌تر (منتظر Compile سنگین نمی‌مانید)
- جمع‌آوری Profile (کدام شاخه پرتکرار است، نوع Receiver چیست)

وقتی یک متد «داغ» شد، JIT آن را کامپایل می‌کند. کد کامپایل‌شده در **Code Cache** می‌نشیند. جزئیات در [فصل ۱۷](17-jit-tiered-compilation-inlining-deopt.md).

## ۳.۵ `main` از کجا پیدا می‌شود؟

Launcher کلاس معرفی‌شده با `-jar` / نام کلاس را Load می‌کند، متد

```text
public static void main(String[] args)
```

را Resolve می‌کند و یک Thread اپلیکیشن برای اجرای آن می‌سازد. اگر Signature اشتباه باشد، خطا در همین لایه است — نه «منطق کسب‌وکار».

## ۳.۶ Ahead-of-Time در برابر مدل کلاسیک

مسیر کلاسیک HotSpot: Bytecode + JIT.

مسیرهای مکمل (فقط نقشهٔ ذهنی؛ جزئیات [فصل ۲۱](21-production-ops-containers-cds-aot-native-image.md)):

- **CDS / AppCDS:** آرشیو کلاس‌های ازپیش‌بارگذاری‌شده برای استارت سریع‌تر
- **GraalVM Native Image:** کامپایل AOT به باینری Native — مدل متفاوت (Closed World)

## ۳.۷ تمرین سریع

1. یک کلاس تک‌متدی بنویسید و Compile کنید.
2. `javap -c YourClass` را ببینید.
3. همان برنامه را با `java` اجرا کنید و حس کنید هنوز «کد ماشین شما» در فایل Class نیست.

---

**قبلی:** [۲. JDK و HotSpot](02-jdk-jre-jvm-and-hotspot-mental-model.md)  
**بعدی:** [۴. نواحی حافظهٔ Runtime](04-runtime-data-areas-heap-stack-metaspace.md)
