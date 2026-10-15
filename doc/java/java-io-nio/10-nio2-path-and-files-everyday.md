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

# ۱۰. NIO.2 روزمره: Path و Files

**هدف یادگیری:** کارهای روزمرهٔ فایل را با `java.nio.file.Path` و `Files` انجام دهید: ساخت مسیر، خواندن/نوشتن متن و بایت، کپی/جابه‌جایی، و پیمایش Directory.

**پیش‌نیاز:** [فصل ۹ — Buffering و Filter](09-buffering-filters-and-printing.md)؛ محدودیت‌های `File` از [فصل ۸](08-classic-file-api-and-limits.md).

**خروجی پایان فصل:** یک ابزار کوچک می‌نویسید که Directory بسازد، فایل UTF-8 بخواند/بنویسد، با `walk` فایل‌ها را پیدا کند، و با `StandardOpenOption` / `StandardCopyOption` کپی امن انجام دهد.

---

## ۱۰.۱ ساخت Path: `Paths.get` و `Path.of`

از جاوا ۱۱ ترجیح با `Path.of` است؛ `Paths.get` معادل قدیمی‌تر است.

```java
Path p1 = Path.of("data", "logs", "app.log");
Path p2 = Paths.get("data/logs/app.log");
Path abs = Path.of("C:", "Users", "me", "file.txt"); // اجزا؛ جداکننده OS اعمال می‌شود
```

`Path` Immutable (تغییرناپذیر) است؛ متدها Path جدید برمی‌گردانند.

## ۱۰.۲ resolve، relativize، normalize

```java
Path base = Path.of("project");
Path child = base.resolve("src/Main.java");     // project/src/Main.java
Path other = Path.of("project/src/Util.java");
Path rel = child.getParent().relativize(other); // Util.java

Path messy = Path.of("a/../b/./c");
Path clean = messy.normalize();                 // b/c
```

- `resolve`: اگر آرگومان مطلق باشد، معمولاً جایگزین پایه می‌شود (رفتار را تست کنید).
- `relativize`: هر دو باید نسبی یا هر دو مطلق هم‌ریشه باشند؛ وگرنه ممکن است Exception بخورید.
- `normalize`: `.` و `..` را ساده می‌کند ولی Symlink را Resolve نمی‌کند — برای آن `toRealPath()`.

```java
Path real = Path.of("link-or-path").toRealPath(); // I/O؛ Symlinkها را دنبال می‌کند
```

## ۱۰.۳ خواندن و نوشتن متن و بایت

```java
Path path = Path.of("notes.txt");

Files.writeString(path, "سلام\nخط ۲\n", StandardCharsets.UTF_8);
String all = Files.readString(path, StandardCharsets.UTF_8);

byte[] bytes = Files.readAllBytes(Path.of("blob.bin"));
Files.write(Path.of("blob-copy.bin"), bytes);
```

برای فایل بزرگ، کل محتوا را در حافظه نریزید:

```java
try (BufferedReader br = Files.newBufferedReader(path, StandardCharsets.UTF_8);
     BufferedWriter bw = Files.newBufferedWriter(
             Path.of("out.txt"),
             StandardCharsets.UTF_8,
             StandardOpenOption.CREATE,
             StandardOpenOption.TRUNCATE_EXISTING)) {
    String line;
    while ((line = br.readLine()) != null) {
        bw.write(line.toUpperCase(Locale.ROOT));
        bw.newLine();
    }
}
```

## ۱۰.۴ StandardOpenOption

| Option | معنی |
|--------|------|
| `CREATE` | اگر نبود بساز |
| `CREATE_NEW` | فقط اگر نبود؛ وگرنه fail |
| `APPEND` | انتها بنویس |
| `TRUNCATE_EXISTING` | اول خالی کن |
| `WRITE` / `READ` | حالت دسترسی |
| `DELETE_ON_CLOSE` | بعد از بستن حذف (موقت) |
| `SYNC` / `DSYNC` | سخت‌گیری Flush به دیسک |

```java
Files.writeString(
        Path.of("audit.log"),
        "event\n",
        StandardCharsets.UTF_8,
        StandardOpenOption.CREATE,
        StandardOpenOption.APPEND);
```

## ۱۰.۵ کپی، جابه‌جایی، حذف

```java
Path src = Path.of("a.txt");
Path dst = Path.of("backup/a.txt");
Files.createDirectories(dst.getParent());

Files.copy(src, dst, StandardCopyOption.REPLACE_EXISTING);
Files.move(src, Path.of("archive/a.txt"),
        StandardCopyOption.REPLACE_EXISTING,
        StandardCopyOption.ATOMIC_MOVE); // ممکن است روی همهٔ FSها پشتیبانی نشود

Files.delete(Path.of("temp.txt"));           // نبود → Exception
boolean gone = Files.deleteIfExists(Path.of("temp.txt"));
```

`ATOMIC_MOVE` یا بین دیسک‌ها ممکن است `AtomicMoveNotSupportedException` بدهد — برای Rename داخل یک Volume ایده‌آل است.

## ۱۰.۶ createDirectories و بررسی نوع

```java
Files.createDirectories(Path.of("var/log/app")); // والدین هم

Path p = Path.of("var/log/app");
boolean exists = Files.exists(p);
boolean isDir = Files.isDirectory(p);
boolean isRegular = Files.isRegularFile(p);
boolean readable = Files.isReadable(p);
```

`exists` با `LinkOption.NOFOLLOW_LINKS` رفتار روی Symlink را کنترل می‌کند.

## ۱۰.۷ list، walk، find

```java
Path root = Path.of("project");

try (DirectoryStream<Path> ds = Files.newDirectoryStream(root, "*.java")) {
    for (Path p : ds) {
        System.out.println(p);
    }
}

try (Stream<Path> walk = Files.walk(root, 3)) { // عمق حداکثر ۳
    walk.filter(Files::isRegularFile)
        .filter(p -> p.toString().endsWith(".md"))
        .forEach(System.out::println);
}

try (Stream<Path> found = Files.find(root, Integer.MAX_VALUE,
        (path, attrs) -> attrs.isRegularFile()
                && path.getFileName().toString().startsWith("Test"))) {
    found.forEach(System.out::println);
}
```

`walk`/`find` را در try-with-resources ببندید تا Directory Handleها نشت نکنند.

## ۱۰.۸ الگوی روزمره پیشنهادی

1. مسیر را با `Path.of` بساز و `normalize` کن اگر ورودی کاربر است.
2. برای متن: `readString`/`writeString` یا `newBufferedReader` + UTF-8.
3. برای کپی/جابه‌جایی: `Files.copy`/`move` با Option صریح.
4. برای درخت: `walk`/`find`، نه Recursion دستی روی `File`.
5. خطا را با `IOException` مدیریت کن — پیام و نوع Exception از `boolean` کلاسیک بهتر است.

جزئیات Attribute، WatchService و امنیت Path در فصل‌های پیشرفته‌تر می‌آید.

## ۱۰.۹ دام‌های رایج

- `Files.walk` را نبستن → نشت منبع روی Directoryهای بزرگ.
- `relativize` بین مسیرهایی که یکی نسبی و یکی مطلق است.
- فرض پشتیبانی همیشگی `ATOMIC_MOVE` روی همهٔ فایل‌سیستم‌ها و شبکه.
- `readAllBytes` روی فایل چند گیگابایتی → `OutOfMemoryError`.
- Path Traversal: `resolve(userInput)` بدون اعتبارسنجی — در [فصل ۲۱](21-security-temp-files-and-leak-prevention.md).

---

**قبلی:** [۹. Buffering، Filter Stream و چاپ متنی](09-buffering-filters-and-printing.md)  
**بعدی:** [۱۱. DataInput / DataOutput و فرمت باینری](11-datainput-dataoutput-and-binary.md)
