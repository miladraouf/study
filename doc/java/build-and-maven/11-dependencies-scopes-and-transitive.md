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

# ۱۱. وابستگی: مستقیم، گذرا و Scope

**هدف یادگیری:** بفهمید Maven کدام JAR را برای کدام زمان روی Classpath می‌گذارد و چرا یک کتابخانه «در POM شما نیست» ولی در Build هست.

**پیش‌نیاز:** [فصل ۱۰](10-lifecycle-phases-goals-and-plugins.md)

**خروجی پایان فصل:** یک `dependency:tree` را بخوانید، Scope را تفسیر کنید، و بگویید یک JAR در JAR نهایی شما کپی می‌شود یا نه.

---

## ۱۱.۱ وابستگی مستقیم

وابستگی (Dependency) ارجاع به Artifact دیگری است با مختصات. این اعلان یعنی «هنگام ساخت، آن Artifact باید Resolve شود و طبق Scope روی Classpath مناسب بیاید».

```xml
<dependencies>
  <dependency>
    <groupId>com.google.code.gson</groupId>
    <artifactId>gson</artifactId>
    <version>2.11.0</version>
  </dependency>
</dependencies>
```

Scope نوشته نشده یعنی `compile`. نسخه را این‌جا یا در `dependencyManagement` ثابت کنید. نسخهٔ رها (خالی) در عمل یعنی «از مدیریت نسخه بیاید»؛ اگر هیچ جا مدیریت نشده باشد Resolve می‌شکند. بازهٔ نسخه مثل `[1.0,2.0)` Build را غیرقابل‌تکرار می‌کند؛ در [فصل ۲۱](21-conflicts-mediation-and-enforcer.md) چرا.

## ۱۱.۲ Scope مرز زمان و مرز انتشار است

| Scope | Compile اصلی | Runtime برنامه (از دید Maven) | تست | آیا مصرف‌کنندهٔ شما آن را می‌بیند؟ |
|---|---|---|---|---|
| `compile` | بله | بله | بله | بله، گذرا |
| `runtime` | خیر | بله | بله | بله، گذرا |
| `provided` | بله | خیر (توقع می‌رود محیط بدهد) | بله | خیر |
| `test` | خیر | خیر | بله | خیر |
| `system` | شبیه provided با مسیر فایل محلی | — | — | استفاده نکنید؛ Build را به ماشین گره می‌زند |
| `import` | فقط داخل `dependencyManagement` برای آوردن BOM | — | — | [فصل ۱۷](17-versions-bom-and-dependency-management.md) |

خواندن جدول:

- `runtime` برای درایور JDBC کلاسیک است: کد شما به SQL API استاندارد (که `provided` یا بخشی از JDK است) وصل است و درایور فقط موقع اجرا لازم است. اگر اشتباهاً کلاس درایور را در سورس import کنید، Compile می‌شکند و این شکست مفید است.
- `provided` برای API سرولت روی کانتینر: کامپایلر باید `HttpServlet` را ببیند، اما JAR سرور را داخل WAR خودتان کپی نمی‌کنید.
- `test` برای JUnit و کتابخانهٔ جعل (mock). اگر Scope را فراموش کنید و JUnit روی `compile` بماند، مشتریان شما هم به JUnit وابسته می‌شوند.

**JAR شما کلاس‌های وابستگی را داخل خودش کپی نمی‌کند** مگر پلاگین shade یا معادل داشته باشید. Scope فقط می‌گوید classpath و POM منتشرشده چطور باشند. تفاوت با JAR چاق در [فصل ۲۰](20-packaging-and-runtime-classpath.md).

## ۱۱.۳ وابستگی گذرا

هر Artifact یک POM دارد. Maven POM همان وابستگی را می‌خواند و وابستگی‌های `compile` و `runtime` آن را هم می‌آورد. این‌ها وابستگی گذرا (Transitive) هستند.

شما `gson` را نوشته‌اید؛ اگر گسون به چیز دیگری وابسته باشد، آن هم روی درخت ظاهر می‌شود. شما JUnit را با `test` نوشته‌اید؛ وابستگی‌هایش برای تست شما می‌آیند و به مصرف‌کنندهٔ JAR شما تحمیل نمی‌شوند.

وابستگی که در POM وابسته‌تان `optional` باشد، گذرا منتقل نمی‌شود. قراردادش این است: «اگر خودت لازم داری، مستقیم اعلان کن.»

## ۱۱.۴ دیدن درخت

```bash
mvn dependency:tree
```

نمونهٔ خواندن:

```text
com.example:hello:jar:1.0.0
\- com.google.code.gson:gson:jar:2.11.0:compile
```

انتهای خط Scope است. برای دیدن اینکه چرا یک نسخه حذف شده:

```bash
mvn dependency:tree -Dverbose
```

در لاگ verbose ممکن است `(version managed from ...)` یا نکتهٔ conflict ببینید. قانون انتخاب نسخه در تعارض را [فصل ۲۱](21-conflicts-mediation-and-enforcer.md) دقیق می‌گوید: نزدیک‌ترین تعریف برنده است، نه لزوماً بالاترین شماره.

فهرست فقط مختصات نهایی:

```bash
mvn dependency:list
```

## ۱۱.۵ Exclusion قطع کردن یک شاخه است

اگر کتابخانه‌ای وابسته‌ای می‌آورد که نمی‌خواهید (مثلاً یک logging که با انتخاب شما می‌جنگد):

```xml
<dependency>
  <groupId>com.example</groupId>
  <artifactId>some-lib</artifactId>
  <version>1.2.0</version>
  <exclusions>
    <exclusion>
      <groupId>commons-logging</groupId>
      <artifactId>commons-logging</artifactId>
    </exclusion>
  </exclusions>
</dependency>
```

Exclusion نسخه ندارد؛ کل آن `artifactId` از آن شاخه حذف می‌شود. اگر برنامه در Runtime همان کلاس را لازم داشته باشد، Compile ممکن است هنوز سبز بماند (چون مستقیم استفاده نکرده‌اید) و Run بشکند. بعد از exclusion دوباره `dependency:tree` را ببینید.

## ۱۱.۶ آنچه درخت نشان می‌دهد و اجرا نمی‌کند

درخت، تصمیم Maven برای Classpath **ساخت** است. سرور تولید ممکن است JAR اضافه از یک agent یا یک کلاس‌لودر مشترک ببیند که در درخت نیست. برعکس، `provided` در درخت هست و در `java -jar` تنها نیست.

برای اینکه ببینید POM منتشرشده به مصرف‌کننده چه خواهد گفت، به Scopeها نگاه کنید نه به پوشهٔ `target` که همهٔ JARهای Compile را برای راحتی Build دانلود کرده. Build موفق یعنی Resolve و Compile تمام شده، نه اینکه یک Process با همین درخت الان بالا آمده.

## ۱۱.۷ تمرین

1. JUnit را با `test` اضافه کنید و درخت را ببینید.
2. یک‌بار Scope را عمداً بردارید (می‌شود `compile`) و فرق مفهومی را بنویسید: مشتری شما هم JUnit می‌گیرد.
3. Gson را اضافه کنید، یک خط کد با `Gson` کامپایل کنید، JAR را با `jar tf` ببینید که کلاس‌های Gson داخل‌اش نیستند. بعد بدون Gson روی Classpath اجرا کنید و خطای Runtime را با خطای Compile مقایسه کنید.

---

**قبلی:** [۱۰. Lifecycle](10-lifecycle-phases-goals-and-plugins.md)  
**بعدی:** [۱۲. مخزن‌ها](12-repositories-local-central-install-deploy.md)
