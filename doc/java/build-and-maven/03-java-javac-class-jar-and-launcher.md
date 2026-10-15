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

# ۳. مسیر دستی جاوا: javac، فایل class، JAR و java

**هدف یادگیری:** یک برنامهٔ کوچک را بدون Maven از Source تا Process ببرید تا بعداً هر فاز Maven را روی همین مسیر منطبق کنید.

**پیش‌نیاز:** [فصل ۲](02-translation-compiler-bytecode-and-linking.md)

**خروجی پایان فصل:** `javac`، ساخت JAR، و `java` را خودتان اجرا کنید و بگویید هر کدام کدام پوشه را می‌خواند و کدام فایل را می‌نویسد.

---

## ۳.۱ JDK کدام ابزارها را می‌آورد

JDK (بستهٔ توسعهٔ جاوا) هم ابزار ساخت دارد و هم اجرای برنامه. دو فرمان این فصل:

- `javac`: Compiler. سورس را به `.class` ترجمه می‌کند.
- `java`: Launcher. یک Process با JVM می‌سازد و کلاس را Load می‌کند.

`java -version` نشان می‌دهد Launcher از کدام نسخه است. برای ساخت و اجرا، نسخه‌ای که IDE استفاده می‌کند و نسخه‌ای که در ترمینال در PATH است باید هماهنگ باشد. جزئیات نصب در [فصل ۷](07-install-jdk-wrapper-and-first-project.md).

## ۳.۲ یک کلاس و Compile

پوشهٔ تمرین بسازید و فایل `Hello.java` را **بدون** ساختار Maven بگذارید:

```java
public class Hello {
    public static void main(String[] args) {
        System.out.println("hello from runtime");
    }
}
```

```bash
javac Hello.java
java Hello
```

آنچه رخ می‌دهد:

1. `javac` در کنار سورس، فایل `Hello.class` را می‌نویسد. اگر خطا بدهد، Process برنامه ساخته نشده.
2. `java Hello` کلاس `Hello` را از پوشهٔ جاری (جزئی از Classpath پیش‌فرض) بارگذاری می‌کند و `main` را صدا می‌زند. متن روی خروجی مال Runtime است.

هنوز Package در کار نیست. هنوز وابستگی بیرونی نیست. این کوچک‌ترین Build و کوچک‌ترین Run است.

## ۳.۳ Package در زبان جاوا با Package در Maven

واژهٔ Package در زبان جاوا یعنی فضای نام پوشه‌ای مثل `com.example.hello`. فایل باید در همان مسیر پوشه باشد و خط `package` با مسیر یکی باشد.

```text
src/com/example/hello/Hello.java
```

```java
package com.example.hello;

public class Hello {
    public static void main(String[] args) {
        System.out.println("hello");
    }
}
```

از ریشهٔ همان درخت:

```bash
javac src/com/example/hello/Hello.java
java -cp src com.example.hello.Hello
```

`-cp` یعنی Classpath صریح. نام کلاس، نام کامل (`binary name`) است نه نام فایل. اگر فقط `java Hello` بزنید، JVM کلاس را پیدا نمی‌کند: Compile موفق بوده و Run به‌خاطر مسیر غلط شکست خورده.

در Maven، «packaging» یعنی نوع Artifact (`jar`، `war`، …) و با کلمهٔ `package` در سورس فرق دارد. هر دو در این مجموعه می‌آیند؛ هر بار زمینه مشخص می‌شود.

## ۳.۴ Classpath چند ریشه دارد

Classpath فهرستی از پوشه‌ها و JARهاست که JVM و همچنین `javac` برای پیدا کردن کلاس می‌گردند. جداکننده در ویندوز `;` و در یونیکس `:` است.

```bash
javac -cp libs/junit-jupiter-api.jar -d out src/com/example/hello/Hello.java
java -cp "out;libs/something.jar" com.example.hello.Hello
```

`-d out` خروجی `.class` را داخل پوشهٔ `out` می‌گذارد تا با سورس قاطی نشود. Maven همین ایده را با `target/classes` استاندارد می‌کند؛ [فصل ۹](09-standard-directory-layout.md).

اگر JAR را داخل `-cp` بگذارید، یعنی «محتوای این ZIP هم ریشهٔ کلاس است». خودِ نام فایل JAR کلاس نیست.

## ۳.۵ از classهای پراکنده تا JAR

وقتی کلاس‌ها در `out` هستند:

```bash
jar --create --file hello.jar --main-class com.example.hello.Hello -C out .
java -jar hello.jar
```

`--main-class` در Manifest ثبت می‌کند کدام کلاس نقطهٔ ورود است. `java -jar` آن را می‌خواند.

نکتهٔ مهم Classpath: با `-jar`، Classpath بیرونی خط فرمان معمولاً نادیده گرفته می‌شود و ریشهٔ اصلی همان JAR است. وابستگی‌های بیرون باید در `Class-Path` داخل Manifest بیایند یا با روش دیگری (مثل JAR چاق یا ماژول) به Process برسند. این همان جایی است که افراد تعجب می‌کنند JAR برنامه «سالم» است ولی کلاس کتابخانه پیدا نمی‌شود. ادامه در [فصل ۱۳](13-running-the-artifact.md) و [فصل ۲۰](20-packaging-and-runtime-classpath.md).

## ۳.۶ Resource چیزی است که کامپایل نمی‌شود

فایل‌هایی مثل `app.properties` دستور زبان نیستند. `javac` آن‌ها را ترجمه نمی‌کند. باید خودتان کنار کلاس‌ها کپی‌شان کنید تا ClassLoader بعداً پیدایشان کند.

```text
out/com/example/hello/Hello.class
out/app.properties
```

Maven این کپی را در فاز `process-resources` با Resources Plugin انجام می‌دهد. اگر فقط `javac` را در ذهن دارید، ناپدید شدن فایل تنظیمات بعد از Build عجیب است؛ اگر Build را مجموع کارها بدانید، جا می‌افتد.

## ۳.۷ یک وابستگی دستی، درد واقعی

فرض کنید کلاس شما از `com.google.gson.Gson` استفاده می‌کند:

1. JAR مربوط به Gson را باید از جایی بگیرید. نسخه را خودتان انتخاب می‌کنید.
2. همان JAR را روی Classpath مربوط به `javac` می‌گذارید وگرنه Compile می‌شکند.
3. همان نسخه را بعداً روی Classpath مربوط به `java` می‌گذارید وگرنه Runtime می‌شکند.
4. Gson خودش ممکن است به JAR دیگری نیاز داشته باشد. آن را هم باید پیدا کنید.

این کار با یک کتابخانه ممکن است خسته‌کننده و با ده‌ها کتابخانه خطاپذیر است: نسخه‌های ناسازگار، JAR تکراری، فراموشی کپی در پوشهٔ اجرا. [فصل ۵](05-why-a-build-tool-exists.md) از همین درد به وجود Maven می‌رسد. Maven دانلود و Classpath را **برای Build** اداره می‌کند؛ شما هنوز باید بدانید اجرای نهایی کدام JARها را می‌بیند.

## ۳.۸ آنچه IDE پنهان می‌کند

وقتی دکمهٔ Run در IDE را می‌زنید، IDE معمولاً:

- سورس را Compile می‌کند (یا از خروجی قبلی استفاده می‌کند)؛
- Resource را کپی می‌کند؛
- یک Process با `java` و یک Classpath بلند می‌سازد؛
- خروجی Process را در پنل نشان می‌دهد.

این Build به‌علاوهٔ Run است، در یک کلیک. اگر IDE سبز است و `java -jar` شما شکست می‌خورد، اغلب Classpath IDE غنی‌تر از JAR تنهاست. مقایسهٔ این دو مسیر از حدس «Maven خراب است» جلوگیری می‌کند.

## ۳.۹ تمرین

1. برنامهٔ `Hello` را Compile و Run کنید.
2. عمداً `java Hello` را با package غلط بزنید و متن خطا را نگه دارید.
3. JAR بسازید و با `-jar` اجرا کنید.
4. یک `app.properties` کنار سورس بگذارید و ببینید داخل JAR نیست مگر خودتان `-C` یا مسیر را داده باشید.

وقتی Maven در [فصل ۱۰](10-lifecycle-phases-goals-and-plugins.md) از `compiler:compile` و `jar:jar` حرف زد، این تمرین همان کارهاست.

---

**قبلی:** [۲. ترجمهٔ برنامه](02-translation-compiler-bytecode-and-linking.md)  
**بعدی:** [۴. سه زمان](04-three-times-compile-build-and-runtime.md)
