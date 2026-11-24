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

# ۹. از Source تا Artifact قابل اجرا

**هدف یادگیری:** چرخهٔ تبدیل کد منبع به چیزی که واقعاً در سرور اجرا می‌شود را ببینید؛ تفاوت Compile، Build، Package و Run را قاطی نکنید؛ و Classpath Runtime را به مسیر Request وصل کنید.

**پیش‌نیاز:** فصل ۱. عمق کامل → [build-and-maven](../build-and-maven/00-README.md).

**خروجی پایان فصل:** مسیر `src` → `.class` → JAR → `java -jar` / Image را مرحله‌بندی می‌کنید و می‌گویید Auto-Configuration از کجا روی Classpath پیدا می‌شود.

---

## ۹.۱ چهار زمان که نباید قاطی شوند

| مفهوم | معنی |
|--------|------|
| Compile | `.java` → `.class` (Bytecode) |
| Build | Compile + تست + بسته‌بندی + کارهای Plugin |
| Package / Artifact | خروجی قابل انتقال: JAR/WAR |
| Run / Runtime | Process جدید + JVM + بارگذاری کلاس‌ها |

Maven/Gradle Build Tool هستند؛ خودِ JVM را جایگزین نمی‌کنند.

---

## ۹.۲ چرخهٔ روزمرهٔ Spring Boot

```text
منبع در src/main/java + resources
  → compiler Plugin → target/classes
  → وابستگی‌ها از Repository محلی/راه دور
  → spring-boot:repackage → Executable JAR
  → java -jar app.jar
  → Main-Class: JarLauncher / لایه‌های BOOT-INF
  → main() شما → SpringApplication.run
```

داخل Fat JAR: کلاس‌های شما + وابستگی‌ها + Loader. آنچه Scan می‌شود همان Classpath Runtime است.

---

## ۹.۳ Resourceها بخشی از Artifactاند

`application.yml`، قالب‌ها، `db/migration` — اگر در Build وارد Artifact نشوند، در Runtime «نیست».

چرخه:

```text
src/main/resources → کپی به classpath خروجی → ClassLoader.getResource
```

Profile و Override بیرونی بعداً در فصل ۱۶ و [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md).

---

## ۹.۴ از Artifact تا اولین Request

1. OS Process با `java` شروع می‌شود.
2. JVM بالا می‌آید؛ کلاس‌های اولیه Load می‌شوند.
3. Spring Context آماده می‌شود؛ Tomcat روی Port گوش می‌دهد.
4. تازه مسیر فصل ۲ برای هر Request شروع می‌شود.

کندی «اولین Request» اغلب ترکیبی از Class Loading، JIT گرم‌شدن و Lazy Init است — نه لزوماً منطق دامنه.

---

## ۹.۵ نسخه، Reproducibility و محیط

- همان Commit باید همان Artifact قابل بازتولید را بسازد (تا حد ممکن)
- وابستگی Snapshot در Production خطر تغییر خاموش دارد
- JDK Build و JDK Runtime را ثبت کنید

جزئیات: فصل‌های CI-friendly در [build-and-maven](../build-and-maven/00-README.md).

---

## ۹.۶ چک‌لیست

- [ ] می‌دانم `mvn package` برنامه را برای کاربر Run نمی‌کند.
- [ ] می‌دانم کلاس گم‌شده در Runtime یعنی Classpath Artifact ناقص است.
- [ ] تفاوت JAR کتابخانه‌ای و Executable Spring Boot را بلدم.

---

## ۹.۷ جمع‌بندی Foundations

تا اینجا: لایه‌ها، چرخهٔ Request، شکاف‌های زبان، Object/Collection/Generic/Annotation، Exception و مسیر Build. از فصل ۱۰ وارد قرارداد HTTP و Container می‌شویم.

---

[← قبلی](08-exceptions-on-the-request-path.md) | [فهرست](00-README.md) | [بعدی →](10-http-and-client-server-contract.md)
