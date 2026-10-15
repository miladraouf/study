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

# ۲۰. WatchService، Attribute و عملیات اتمیک فایل‌سیستم

**هدف یادگیری:** تغییرات Directory را با `WatchService` ببینید؛ Attributeهای فایل را بخوانید/بنویسید؛ و عملیات اتمیک مثل `ATOMIC_MOVE` و `CREATE_NEW` را درست به کار ببرید.

**پیش‌نیاز:** [فصل ۱۰ — Path و Files](10-nio2-path-and-files-everyday.md) و آشنایی با [فصل ۱۹](19-asynchronous-channels.md) برای تمایز «رویداد فایل‌سیستم» از AIO.

**خروجی پایان فصل:** یک پوشه را برای `ENTRY_CREATE`/`MODIFY`/`DELETE` ثبت می‌کنید؛ `BasicFileAttributes` می‌خوانید؛ و یک جایگزینی امن فایل با `move` اتمیک طراحی می‌کنید.

**قبلی:** [فصل ۱۹](19-asynchronous-channels.md) | **بعدی:** [فصل ۲۱ — امنیت Path و ضد leak](21-security-temp-files-and-leak-prevention.md)

---

## ۲۰.۱ WatchService چیست؟

`WatchService` (سرویس نظارت) در `java.nio.file` به شما امکان می‌دهد بدون Poll دستی مداوم، از تغییرات Directory باخبر شوید: ایجاد، تغییر، حذف Entry.

جریان کلی:

1. `FileSystems.getDefault().newWatchService()`
2. روی یک `Path` متد `register` با انواع رویداد
3. حلقهٔ `take()` یا `poll()` روی `WatchKey`
4. پردازش `WatchEvent`ها و `reset` کردن Key

```java
try (WatchService watcher = FileSystems.getDefault().newWatchService()) {
    Path dir = Path.of("inbox");
    dir.register(watcher,
            StandardWatchEventKinds.ENTRY_CREATE,
            StandardWatchEventKinds.ENTRY_MODIFY,
            StandardWatchEventKinds.ENTRY_DELETE);

    while (true) {
        WatchKey key = watcher.take(); // بلوکه تا رویداد
        for (WatchEvent<?> event : key.pollEvents()) {
            WatchEvent.Kind<?> kind = event.kind();
            if (kind == StandardWatchEventKinds.OVERFLOW) {
                System.out.println("overflow — رویداد از دست رفته");
                continue;
            }
            @SuppressWarnings("unchecked")
            WatchEvent<Path> ev = (WatchEvent<Path>) event;
            Path name = ev.context(); // نام نسبی داخل Directory
            System.out.println(kind.name() + " -> " + name);
        }
        if (!key.reset()) {
            break; // Directory دیگر معتبر نیست
        }
    }
}
```

`context()` معمولاً نام نسبی Entry است، نه Path مطلق؛ برای Path کامل: `dir.resolve(name)`.

---

## ۲۰.۲ انواع رویداد و محدودیت‌ها

| Kind | معنی تقریبی |
|------|-------------|
| `ENTRY_CREATE` | Entry جدید |
| `ENTRY_MODIFY` | محتوای Attribute/داده تغییر کرده (بسته به OS) |
| `ENTRY_DELETE` | Entry حذف شده |
| `OVERFLOW` | صف رویداد پر شده؛ ممکن است چیزی از دست رفته باشد |

محدودیت‌های مهم:

- **فقط Directory** ثبت می‌شود، نه تک‌فایل به‌صورت جدا در همهٔ پیاده‌سازی‌ها به یک شکل.
- رویداد **Recursive** برای زیردرخت به‌صورت داخلی وجود ندارد؛ باید هر زیرپوشه را جدا register کنید یا خودتان Tree را پیمایش کنید.
- روی بعضی سیستم‌عامل‌ها پیاده‌سازی به **Polling** (نظرسنجی دوره‌ای) نزدیک است؛ تأخیر و مصرف CPU بیشتر و احتمال ادغام رویدادها.
- ویرایشگرها گاهی «بنویس روی temp سپس rename» می‌کنند → چند رویداد پشت‌سرهم؛ منطق شما باید Debounce یا Idempotent باشد.
- `OVERFLOW` را جدی بگیرید؛ در بار بالا ممکن است مجبور شوید Directory را دوباره Scan کنید.

---

## ۲۰.۳ BasicFileAttributes و خواندن Attribute

```java
Path file = Path.of("report.txt");
BasicFileAttributes attrs = Files.readAttributes(file, BasicFileAttributes.class);

System.out.println("size=" + attrs.size());
System.out.println("isRegularFile=" + attrs.isRegularFile());
System.out.println("isDirectory=" + attrs.isDirectory());
System.out.println("isSymbolicLink=" + attrs.isSymbolicLink());
System.out.println("created=" + attrs.creationTime());
System.out.println("modified=" + attrs.lastModifiedTime());
System.out.println("accessed=" + attrs.lastAccessTime());
```

برای یک Attribute منفرد:

```java
FileTime mtime = Files.getLastModifiedTime(file);
long size = Files.size(file);
```

نوشتن زمان تغییر (اگر فایل‌سیستم و OS اجازه دهند):

```java
Files.setLastModifiedTime(file, FileTime.from(Instant.now()));
```

---

## ۲۰.۴ PosixFilePermissions (سطح بالا)

روی سیستم‌های POSIX (مثل Linux/macOS) می‌توانید Permission را به‌صورت نمادین بخوانید/بنویسید:

```java
Set<PosixFilePermission> perms = Files.getPosixFilePermissions(file);
System.out.println(PosixFilePermissions.toString(perms)); // مثلاً rw-r--r--

Set<PosixFilePermission> newPerms =
        PosixFilePermissions.fromString("rwxr-x---");
Files.setPosixFilePermissions(file, newPerms);
```

روی Windows این API یا پشتیبانی نمی‌شود یا رفتار محدود دارد؛ قبل از Production با `Files.getFileStore` و قابلیت‌ها چک کنید. ACL ویندوز موضوع جداست و در این فصل عمیق نمی‌شود.

---

## ۲۰.۵ عملیات اتمیک: ATOMIC_MOVE و CREATE_NEW

### جایگزینی امن تنظیمات

الگوی رایج: نوشتن در فایل موقت در همان Directory، سپس `move` با `ATOMIC_MOVE` روی هدف نهایی تا خواننده‌ها نیمه‌کاره نبینند.

```java
Path target = Path.of("config.json");
Path tmp = Path.of("config.json.tmp");

Files.writeString(tmp, "{\"ok\":true}", StandardCharsets.UTF_8);
try {
    Files.move(tmp, target,
            StandardCopyOption.ATOMIC_MOVE,
            StandardCopyOption.REPLACE_EXISTING);
} catch (AtomicMoveNotSupportedException e) {
    // Fallback: move معمولی — اتمیک تضمین نیست
    Files.move(tmp, target, StandardCopyOption.REPLACE_EXISTING);
}
```

`ATOMIC_MOVE` فقط وقتی معنی‌دار است که مبدأ و مقصد روی یک FileStore باشند؛ بین دیسک‌های مختلف معمولاً پشتیبانی نمی‌شود.

### CREATE_NEW — جلوگیری از بازنویسی تصادفی

```java
Path out = Path.of("unique-id.dat");
try (OutputStream os = Files.newOutputStream(out, StandardOpenOption.CREATE_NEW)) {
    os.write(new byte[] {1, 2, 3});
} catch (FileAlreadyExistsException e) {
    System.out.println("قبلاً وجود دارد — بازنویسی نشد");
}
```

`CREATE_NEW` برای قفل نرم «فقط اگر نبود بساز» مفید است؛ جایگزین Distributed Lock کامل نیست.

---

## ۲۰.۶ FileStore و فضای دیسک

```java
FileStore store = Files.getFileStore(Path.of("."));
System.out.println("type=" + store.type());
System.out.println("total=" + store.getTotalSpace());
System.out.println("usable=" + store.getUsableSpace());
System.out.println("unallocated=" + store.getUnallocatedSpace());
System.out.println("readOnly=" + store.isReadOnly());
```

قبل از نوشتن فایل بزرگ، `getUsableSpace` را چک کنید. Attribute با نام رشته‌ای هم ممکن است:

```java
Object size = Files.getAttribute(file, "basic:size");
Files.setAttribute(file, "basic:lastModifiedTime", FileTime.fromMillis(0L));
```

Viewهای رایج: `basic`، `posix`، `owner`، `dos`. در کد قابل‌حمل با `supportsFileAttributeView` شرط بگذارید.

---

## ۲۰.۷ دام‌ها و جای درست WatchService

- فرض اینکه هر Save در IDE دقیقاً یک `ENTRY_MODIFY` است.
- فراموش کردن `key.reset()` → دیگر رویدادی نمی‌آید.
- Register نکردن زیرپوشه‌های جدید بعد از `ENTRY_CREATE`.
- `ATOMIC_MOVE` بین دو درایو بدون Catch برای `AtomicMoveNotSupportedException`.
- تکیه بر Permission POSIX روی Windows بدون Abstraction.
- حلقهٔ `take()` بدون Shutdown → برای سرویس واقعی Interrupt و بستن `WatchService` لازم است.

مناسب: Hot-reload تنظیمات، Inbox فایل، ابزار Dev. نامناسب به‌تنهایی به‌عنوان منبع حقیقت Distributed؛ اگر OS فقط Poll ضعیف دارد، Scan دوره‌ای + Hash گاهی قابل‌اعتمادتر است.

---

**قبلی:** [۱۹. Asynchronous Channelها](19-asynchronous-channels.md)  
**بعدی:** [۲۱. امنیت Path، فایل موقت، و ضد leak](21-security-temp-files-and-leak-prevention.md)
