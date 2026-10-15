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

# ۲. JDK، JRE، JVM و مدل ذهنی HotSpot

**هدف یادگیری:** لایه‌های پلتفرم جاوا را از هم جدا کنید و بدانید HotSpot دقیقاً چه نقشی دارد.

**پیش‌نیاز:** [فصل ۱](01-prerequisites-process-thread-and-virtual-memory.md)

**خروجی پایان فصل:** تفاوت JDK/JRE/JVM را دقیق بگویید، اجزای اصلی HotSpot را نام ببرید، و مشخص کنید Spec در برابر Implementation کجاست.

---

## ۲.۱ سه واژه که اغلب قاطی می‌شوند

| واژه | چیست؟ |
|------|--------|
| **JVM (Java Virtual Machine)** | مشخصات + پیاده‌سازی ماشینی که Bytecode را اجرا می‌کند |
| **JRE (Java Runtime Environment)** | JVM + کتابخانه‌های استاندارد لازم برای اجرا (امروز کمتر به‌صورت محصول جدا عرضه می‌شود) |
| **JDK (Java Development Kit)** | JRE/Runtime + ابزار توسعه: `javac`، `javap`، `jcmd`، Debugger و … |

در عمل امروز تقریباً همیشه **JDK** نصب می‌کنید حتی برای Production، چون ابزار تشخیص همراه آن حیاتی است. توزیع‌هایی مثل Eclipse Temurin، Amazon Corretto، Azul Zulu، Oracle JDK همگی یک **Implementation** از مشخصات را می‌دهند.

## ۲.۲ Spec در برابر Implementation

- **Java Language Specification:** قواعد زبان (سینتکس، Type، Semantics).
- **JVM Specification:** فرمت Class File، مجموعهٔ Instructionهای Bytecode، قواعد Verify و مدل اجرایی.
- **HotSpot:** پیاده‌سازی غالب JVM در OpenJDK؛ جایی که GC، JIT و ClassLoader واقعی زندگی می‌کنند.

اگر چیزی در «Spec» باشد اما در نسخهٔ JVM شما فرق کند، یا Extension است یا جزئیات Implementation (مثل الگوریتم GC پیش‌فرض).

پیاده‌سازی‌های دیگر (آشنایی کوتاه): Eclipse OpenJ9، GraalVM (با Compiler متفاوت)، و سابق بر این JRockit. این مجموعه روی **HotSpot / OpenJDK** متمرکز است.

## ۲.۳ مدل ذهنی لایه‌ای HotSpot

از بالا به پایین:

1. **کد شما و Libraryها** (Bytecode داخل `.class` / `.jar`)
2. **Java Class Library** (`java.base` و ماژول‌های دیگر)
3. **VM Runtime:** Class Loading، Linking، Exception، Synchronization، GC، Thread
4. **Execution Engine:** Interpreter + JIT Compilers (C1/C2 یا معادل)
5. **Native Layer:** کد C/C++ خود VM، JNI، تعامل با OS

کار شما معمولاً در لایهٔ ۱ و ۲ است؛ کندی و OOM اغلب از تعامل ۳ و ۴ با محدودیت ۵ و OS می‌آید.

## ۲.۴ Distributor و نسخه

```text
java -version
```

خروجی نمونه را این‌طور بخوانید:

- **Version (مثلاً 21.0.x):** ویژگی‌های زبان و API و پیش‌فرض‌های GC/Runtime
- **Build / Vendor:** Temurin، Oracle، Corretto، …
- **VM:** معمولاً `HotSpot`

LTSهای رایج برای یادگیری و Production: **۱۷** و **۲۱**. مثال‌های این مجموعه با فرض ۱۷+ نوشته شده‌اند مگر خلافش گفته شود.

## ۲.۵ چه چیزی «داخل JDK» است که زیرساخت حساب می‌شود؟

- **Launcher:** `java` — Process را می‌سازد، آرگومان‌ها و Agentها را اعمال می‌کند.
- **Shared libraries:** پیاده‌سازی VM و کتابخانه‌های Native.
- **Standard Class Library:** بخشی از پلتفرم؛ رفتار `String`، `ConcurrentHashMap` و … اینجا است.
- **Tooling:** `jcmd`، `jmap`، `javap`، `jfr` — بدون این‌ها زیرساخت را نمی‌بینید.

## ۲.۶ تصویر یک استارت ساده

```bash
java -Xmx512m -XX:+UseG1GC -jar app.jar
```

تقریباً این اتفاق می‌افتد:

1. OS Process ساخته می‌شود.
2. HotSpot مقداردهی اولیه می‌شود (Heap، GC، Threadهای داخلی).
3. کلاس اصلی از JAR بارگذاری و متد `main` پیدا می‌شود.
4. Interpreter اجرا را شروع می‌کند؛ بعداً JIT وارد می‌شود.
5. Shutdown Hook و خروج منظم در پایان (یا Crash).

جزئیات Compile و Class File در [فصل ۳](03-from-source-to-execution-javac-classfile-interpreter.md).

## ۲.۷ دام رایج

- نصب چند JDK و اشتباه بودن `JAVA_HOME` / `PATH` → نسخهٔ غیرمنتظره در CI.
- فرض اینکه «JRE سبک‌تر برای Production» همیشه بهتر است؛ بدون ابزار تشخیص، Incident طولانی می‌شود.
- قاطی کردن **زبان جاوا** با **یک نسخهٔ خاص HotSpot**.

---

**قبلی:** [۱. پیش‌نیازها](01-prerequisites-process-thread-and-virtual-memory.md)  
**بعدی:** [۳. از Source تا اجرا](03-from-source-to-execution-javac-classfile-interpreter.md)
