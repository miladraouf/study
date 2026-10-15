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

# ۷. نصب، JDK، Wrapper و اولین پروژه

**هدف یادگیری:** Maven را طوری روی ماشین و داخل پروژه بگذارید که نسخهٔ JDK و نسخهٔ خود Maven مبهم نماند.

**پیش‌نیاز:** [فصل ۶](06-maven-mental-model.md)

**خروجی پایان فصل:** `mvn -version` را تفسیر کنید، فرق `mvn` و `mvnw` را بگویید، و یک پروژهٔ حداقلی را تا `target/*.jar` ببرید.

---

## ۷.۱ Maven جدا از JDK نصب می‌شود

JDK ابزار `javac` و `java` را دارد. Maven یک برنامهٔ جاوایی جدا است که آن ابزارها را **به کار می‌گیرد**. نصب Maven روی سیستم یعنی فرمان `mvn` در PATH. اجرای خود Maven به یک JDK نیاز دارد، نه فقط یک محیط اجرای ناقص بدون `javac`، چون Build باید بتواند کامپایل کند.

خروجی نمونه:

```text
Apache Maven 3.9.9
Java version: 21.0.2, vendor: Eclipse Adoptium
Java home: C:\Program Files\Eclipse Adoptium\jdk-21.0.2
```

سه چیز را هر بار بخوانید:

- نسخهٔ Maven (این مجموعه خط ۳٫۹ را پایه می‌گیرد)؛
- نسخهٔ Java که **Maven** با آن بالا آمده؛
- `Java home`. اگر این مسیر با JDK پروژه در IDE یکی نباشد، «روی IDE سبز است و در ترمینال نه» طبیعی است.

متغیر `JAVA_HOME` باید به ریشهٔ JDK اشاره کند. Maven برای پیدا کردن کامپایلر از همین خانه استفاده می‌کند، مگر Toolchain مسیر دیگری داده باشد.

## ۷.۲ چیزهایی که در خط فرمان قاطی می‌شوند

| نام | چیست |
|---|---|
| `java` | اجرای JVM |
| `javac` | کامپایلر |
| `mvn` | Maven نصب‌شده روی سیستم |
| `mvnw` / `mvnw.cmd` | Maven Wrapper داخل پروژه |
| `JAVA_HOME` | JDKای که ابزارها باید بردارند |
| `MAVEN_OPTS` | پرچم‌های JVM خودِ Maven، مثلاً حافظهٔ Build |

کم بودن حافظهٔ `MAVEN_OPTS` شکست Build است. کم بودن حافظهٔ اپلیکیشن هنگام `java -jar` موضوع دیگری است. به [فصل ۴](04-three-times-compile-build-and-runtime.md) برگردید.

## ۷.۳ Wrapper نسخه را به پروژه سنجاق می‌کند

Maven Wrapper اسکریپتی در مخزن کد است (`mvnw` و `mvnw.cmd`) به‌همراه تنظیم در `.mvn/wrapper/`. کسی که پروژه را می‌گیرد، با `./mvnw -version` همان نسخهٔ Maven توافق‌شده را می‌گیرد، حتی اگر `mvn` سراسری‌اش قدیمی‌تر باشد. Wrapper در صورت نیاز توزیع Maven را دانلود می‌کند.

چرا مهم است: رفتار دقیق بعضی Pluginها و باگ‌ها به نسخهٔ Maven وابسته است. CI و لپ‌تاپ اگر Wrapper مشترک را بزنند، یک محور اختلاف کمتر دارند. جزئیات تکرارپذیری در [فصل ۲۳](23-reproducible-and-ci-friendly-builds.md) و اعتماد به اسکریپتی که دانلود می‌کند در [فصل ۲۴](24-supply-chain-and-trusted-builds.md).

در ویندوز:

```bat
mvnw.cmd -version
mvnw.cmd clean package
```

اگر هم `mvn` و هم `mvnw` دارید، در مستند تیم بنویسید کدام منبع حقیقت است. زدن یکی و دیباگ با دیگری، نسخه را قاطی می‌کند.

## ۷.۴ اولین POM، بدون جادوی archetype

Archetype قالب پروژه می‌سازد و برای شروع مفید است، اما فایل‌های اضافی می‌آورد و مسیر را پنهان می‌کند. برای یادگیری، درخت را خودتان بسازید:

```text
hello/
  pom.xml
  src/main/java/com/example/hello/Hello.java
```

`pom.xml`:

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.example</groupId>
  <artifactId>hello</artifactId>
  <version>1.0.0</version>
  <properties>
    <maven.compiler.release>17</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
</project>
```

`Hello.java` همان کلاس با `package com.example.hello` و متد `main`. نکته: مسیر پوشه باید با `package` یکی باشد و زیر `src/main/java` باشد.

سپس در پوشهٔ `hello`:

```bash
mvn -q package
java -jar target/hello-1.0.0.jar
```

اگر Manifest نقطهٔ ورود نداشته باشد، `java -jar` شکست می‌خورد در حالی که `mvn package` موفق بوده. این دقیقاً جدایی Package از Run است. برای JAR قابل‌اجرا باید `mainClass` را به Jar Plugin بدهید؛ پیکربندی در [فصل ۱۳](13-running-the-artifact.md). تا آن موقع کلاس را با Classpath هم می‌توانید اجرا کنید:

```bash
java -cp target/hello-1.0.0.jar com.example.hello.Hello
```

## ۷.۵ `target` خروجی است نه Source

بعد از Build پوشهٔ `target/` ساخته می‌شود: کلاس‌ها، گزارش تست، JAR. این پوشه را می‌توان حذف کرد. `mvn clean` همین کار را می‌کند. فایل‌های `target/` را در Git نگذارید. اگر کسی کلاس داخل `target` را دستی عوض کند، Build بعدی آن را از نو می‌نویسد؛ مرجع حقیقت سورس و POM است.

## ۷.۶ تنظیم‌هایی که مال پروژه نیستند

`settings.xml` تنظیم **ماشین یا کاربر** است نه بخشی از کد برنامه:

- مسیر پیش‌فرض کاربر: `~/.m2/settings.xml`
- تنظیم سراسری نصب Maven: داخل پوشهٔ `conf` توزیع Maven

این فایل مخزن جایگزین، آینه، و رمز مخزن خصوصی را نگه می‌دارد. چون کنار POM در Git نیست، دو نفر با POM یکسان می‌توانند Build متفاوت ببینند. وقتی «فقط روی ماشین من دانلود می‌شود» رخ داد، اول settings را مقایسه کنید نه سورس را. ساختار مخزن در [فصل ۱۲](12-repositories-local-central-install-deploy.md).

رمز را داخل POM commit نکنید. POM به مخزن کد و اغلب به مخزن Artifact هم راه پیدا می‌کند.

## ۷.۷ تمرین

1. `java -version` و `mvn -version` (یا `mvnw`) را کنار هم بگذارید و Java home را یادداشت کنید.
2. پروژهٔ `hello` را بسازید و `package` بگیرید.
3. `target` را پاک کنید، دوباره `package` بزنید، و ببینید خروجی بازمی‌گردد.
4. یک فایل `.java` را بیرون از `src/main/java` بگذارید و ببینید داخل JAR نمی‌آید.

---

**قبلی:** [۶. مدل ذهنی Maven](06-maven-mental-model.md)  
**بعدی:** [۸. مختصات و هویت](08-pom-coordinates-and-identity.md)
