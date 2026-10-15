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

# ۸. API کلاسیک File و محدودیت‌هایش

**هدف یادگیری:** متدهای پرکاربرد `java.io.File` را بشناسید، محدودیت‌های تاریخی‌اش را بفهمید، و ذهنیت مهاجرت به `Path` / `Files` (NIO.2) را پیدا کنید.

**پیش‌نیاز:** [فصل ۷ — Reader و Writer](07-reader-writer-hierarchy.md)؛ آشنایی با مفهوم Path از دید OS ([فصل ۱](01-prerequisites-files-fd-and-bytes.md)).

**خروجی پایان فصل:** با `File` یک Directory بسازید، لیست کنید و Rename/Delete کنید؛ بتوانید بگویید چرا برای کد جدید `java.nio.file.Path` بهتر است و کجا هنوز `File` در APIهای قدیمی ظاهر می‌شود.

---

## ۸.۱ `java.io.File` چیست؟

`File` یک **Abstraction مسیر** است؛ خودش محتوای فایل را نمی‌خواند. بیشتر متدها Metadata (فراداده) و عملیات فایل‌سیستم را برمی‌گردانند — اغلب با `boolean` به‌جای Exception دقیق.

```java
File dir = new File("data");
File f = new File(dir, "report.txt");

System.out.println(f.getName());      // report.txt
System.out.println(f.getAbsolutePath());
System.out.println(f.getParent());    // data (ممکن است نسبی باشد)
```

دو سازندهٔ رایج: مسیر یک‌رشته‌ای، یا `(parent, child)`.

## ۸.۲ وجود، نوع و اندازه

```java
File f = new File("data/report.txt");

if (!f.exists()) {
    System.out.println("وجود ندارد");
}
if (f.isFile()) { /* فایل معمولی */ }
if (f.isDirectory()) { /* پوشه */ }

long bytes = f.length(); // برای Directory معنی‌دار/قابل‌اتکا نیست
long modified = f.lastModified(); // epoch milli
```

`canRead` / `canWrite` / `canExecute` نشان‌دهندهٔ Permission (مجوز) تقریبی‌اند؛ روی برخی OS و ACLهای پیچیده دقیق نیستند.

## ۸.۳ ساخت Directory و فایل

```java
File dir = new File("logs/2026/09");
if (!dir.mkdirs()) {
    // false یعنی ساخته نشد یا از قبل بوده — مبهم!
}
File out = new File(dir, "app.log");
boolean created = out.createNewFile(); // فقط اگر نبود
```

تفاوت مهم:

- `mkdir()` فقط یک سطح؛
- `mkdirs()` والدین را هم می‌سازد.

شکست را با `false` می‌فهمید — نه با پیام «دیسک پر است» یا «دسترسی ندارید». این یکی از بزرگ‌ترین ضعف‌های API کلاسیک است.

## ۸.۴ لیست محتوا

```java
File dir = new File("data");
String[] names = dir.list();           // فقط نام؛ null اگر dir نباشد
File[] children = dir.listFiles();     // File برای هر فرزند

File[] txt = dir.listFiles((d, name) -> name.endsWith(".txt"));
```

اگر مسیر Directory نباشد یا I/O خطا بدهد، `list`/`listFiles` ممکن است `null` برگردانند — همیشه null-check کنید. برای درخت عمیق، API کلاسیک Recursion دستی می‌خواهد؛ NIO.2 با `walk` راحت‌تر است.

## ۸.۵ Rename، Delete و Canonical Path

```java
File src = new File("a.txt");
File dst = new File("b.txt");

boolean renamed = src.renameTo(dst); // بین Volumeها اغلب fail
boolean deleted = dst.delete();      // Directory خالی نباشد → false

File f = new File("../data/./x.txt");
File canonical = f.getCanonicalFile(); // مسیر یکتا، Symlink Resolve می‌شود (بسته به OS)
System.out.println(canonical.getPath());
```

`getAbsolutePath()` مسیر مطلق می‌سازد ولی لزوماً Normalize و Resolve کامل نیست؛ `getCanonicalPath()` سخت‌گیرانه‌تر (و I/O دارد، Exception هم می‌دهد).

## ۸.۶ مشکلات Encoding مسیر روی Windows قدیمی

تاریخچه: `File` و بسیاری APIهای بومی روی Windows با Encoding پیش‌فرض سیستم (نه لزوماً UTF-8) حرف می‌زدند. نام فایل با کاراکترهای خارج از Code Page ممکن بود خراب یا غیرقابل‌دسترس شود.

در JDKهای مدرن و با UTF-8 Mode، وضعیت بهتر شده؛ ولی:

- هنوز کد قدیمی و JNI/Native ممکن است فرض Code Page داشته باشد؛
- مقایسهٔ رشتهٔ مسیر بین OSها شکننده است (`\` در برابر `/`)؛
- `File` مدل روشنی برای Symbolic Link (پیوند نمادین) و Hard Link نمی‌دهد.

```java
// تشخیص Symlink با File practically ضعیف است
File f = new File("link-to-dir");
// isDirectory() ممکن است هدف Link را دنبال کند — رفتار وابسته به OS/نسخه
```

NIO.2 با `Files.isSymbolicLink` و Optionهای `NOFOLLOW_LINKS` صریح‌تر است.

## ۸.۷ نبود Attribute API خوب

با `File` تقریباً فقط `lastModified`، طول، و چند flag دسترسی دارید. موارد زیر سخت یا ناممکن‌اند:

- Owner / Group (مالک)
- POSIX Permission دقیق
- ACL ویندوز
- Creation Time در برابر Last Access
- File Store و فضای آزاد به‌صورت یکپارچه

NIO.2: `Files.readAttributes`، `PosixFileAttributes`، `DosFileAttributes`، `FileStore`.

## ۸.۸ ذهنیت مهاجرت به Path

| کار | کلاسیک | مدرن |
|-----|--------|------|
| مسیر | `new File("a/b")` | `Path.of("a", "b")` |
| وجود | `f.exists()` | `Files.exists(path)` |
| ساخت پوشه | `mkdirs()` | `Files.createDirectories` |
| کپی | دستی با Stream | `Files.copy` |
| پیمایش | `listFiles` بازگشتی | `Files.walk` / `find` |
| خطا | `boolean` | `IOException` با معنی |

پل سازگاری:

```java
File legacy = new File("data/x.txt");
Path path = legacy.toPath();

Path modern = Path.of("data/x.txt");
File back = modern.toFile(); // برای APIهایی که هنوز File می‌خواهند
```

قانون دوره: **کد جدید با `Path`/`Files`؛ `File` فقط برای سازگاری با Library قدیمی.**

## ۸.۹ دام‌های رایج

- نادیده گرفتن مقدار برگشتی `mkdir`/`delete`/`renameTo`.
- فرض اینکه `renameTo` بین دیسک‌ها کار می‌کند — اغلب نه؛ از `Files.move` با Option مناسب استفاده کنید.
- `list()` بدون null-check → `NullPointerException`.
- ساختن مسیر با چسباندن رشته و `/` بدون توجه به جداکننده — بهتر `new File(parent, child)` یا `Path.resolve`.
- مقایسهٔ `getAbsolutePath()` به‌عنوان هویت فایل — به‌جای آن Canonical یا `Files.isSameFile`.

---

**قبلی:** [۷. سلسله‌مراتب Reader و Writer](07-reader-writer-hierarchy.md)  
**بعدی:** [۹. Buffering، Filter Stream و چاپ متنی](09-buffering-filters-and-printing.md)
