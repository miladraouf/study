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

# ۲۱. امنیت Path، فایل موقت، و ضد leak

**هدف یادگیری:** Path Traversal را در ورودی کاربر مهار کنید؛ فایل موقت را با پیش‌فرض امن بسازید؛ و الگوی بستن منبع (Stream، Channel، Selector) را طوری نهادینه کنید که Handle و حافظه نشت نکند.

**پیش‌نیاز:** [فصل ۱۰](10-nio2-path-and-files-everyday.md)، [فصل ۵](05-exceptions-try-with-resources-and-closing.md)، Attribute و move اتمیک در [فصل ۲۰](20-watchservice-attributes-atomic-ops.md).

**خروجی پایان فصل:** تابعی می‌نویسید که Path کاربر را داخل یک Root امن نگه می‌دارد؛ `Files.createTempFile` را درست به کار می‌برید؛ و چک‌لیست ضد leak برای Channel/Selector دارید — بدون نیاز به Exploit یا PoC حمله.

**قبلی:** [فصل ۲۰](20-watchservice-attributes-atomic-ops.md) | **بعدی:** [فصل ۲۲ — داخلی و Performance](22-internals-and-performance.md)

---

## ۲۱.۱ چرا IO یک سطح حمله است؟

هر جا برنامه Path، نام فایل، یا محتوای فایل را از کاربر/شبکه می‌گیرد، سه کلاس ریسک رایج است:

1. **Path Traversal** — خروج از Directory مجاز با `..` و جداکننده‌ها.
2. **نشت اطلاعات** — لاگ کردن Secret، Token، یا محتوای حساس فایل.
3. **Resource Leak** — باز ماندن File Descriptor / Handle تا حد `Too many open files`.

این فصل آموزش دفاعی و سطح بالاست؛ هدف توانمندسازی مهاجم نیست.

---

## ۲۱.۲ جلوگیری از Path Traversal با normalize و startsWith

ایده: Path ورودی را Resolve کنید، `normalize` کنید، سپس بررسی کنید نتیجه هنوز زیر Root مجاز است.

```java
public static Path safeResolve(Path root, String userRelative) throws IOException {
    Path base = root.toAbsolutePath().normalize();
    Path resolved = base.resolve(userRelative).normalize();

    if (!resolved.startsWith(base)) {
        throw new SecurityException("Path خارج از ریشهٔ مجاز: " + userRelative);
    }
    return resolved;
}

// مثال استفاده
Path root = Path.of("/var/app/uploads").toAbsolutePath().normalize();
Path file = safeResolve(root, userProvidedName);
try (InputStream in = Files.newInputStream(file)) {
    // خواندن امن‌تر نسبت به Path خام کاربر
}
```

نکته‌ها:

- `normalize` نمادهای `.` و `..` را تا حد قواعد Path جمع می‌کند؛ جایگزین کنترل دسترسی OS نیست.
- Symlink (پیوند نمادین) می‌تواند از Root «منطقی» خارج شود؛ در سیستم حساس، سیاست Follow Link را صریح کنید (`NOFOLLOW_LINKS` جایی که API اجازه می‌دهد) یا Link را قبل از استفاده بررسی کنید.
- مقایسه را روی Absolute + Normalized انجام دهید؛ مقایسهٔ رشتهٔ خام فریبنده است.
- نام فایل را از Header/URL بدون Restrict کاراکتر قبول نکنید؛ در صورت امکان از شناسهٔ داخلی (UUID) به‌جای نام کاربر استفاده کنید.

---

## ۲۱.۳ فایل موقت امن

`Files.createTempFile` / `createTempDirectory` پیش‌فرض‌های بهتری نسبت به ساخت دستی نام تصادفی ضعیف دارند:

```java
Path tmp = Files.createTempFile("report-", ".csv");
try {
    Files.writeString(tmp, csvContent, StandardCharsets.UTF_8);
    process(tmp);
} finally {
    Files.deleteIfExists(tmp);
}
```

یا با Directory مشخص:

```java
Path dir = Path.of(System.getProperty("java.io.tmpdir"));
Path tmp = Files.createTempFile(dir, "job-", ".bin");
```

چرا مهم است:

- نام تصادفی کافی برای جلوگیری از برخورد ساده.
- روی POSIX معمولاً Permission محدودتر برای مالک تنظیم می‌شود (جزئیات وابسته به پیاده‌سازی/نسخه).
- ساخت دستی مثل `new File("/tmp/data.txt")` با نام ثابت → مسابقه و ریسک دستکاری توسط فرایند دیگر روی سیستم چندکاربره.

### deleteOnExit — با احتیاط

```java
tmp.toFile().deleteOnExit();
```

دام‌ها:

- حذف فقط هنگام خاموش شدن JVM؛ اگر فرایند ماه‌ها زنده بماند، دیسک پر می‌شود.
- ترتیب حذف و شکست حذف تضمین قوی ندارد.
- برای سرویس طولانی‌عمر: حذف صریح در `finally` یا پس از پردازش ارجح است؛ `deleteOnExit` فقط مکمل سبک است.

---

## ۲۱.۴ TOCTOU به زبان ساده

**TOCTOU (Time-of-Check to Time-of-Use)** یعنی بین لحظهٔ چک (مثلاً «فایل وجود دارد؟ مجاز است؟») و لحظهٔ استفاده، وضعیت عوض شود.

مثال ذهنی: چک می‌کنید Path داخل Root است، بعد Symlink عوض می‌شود، بعد باز می‌کنید. کاهش ریسک در سطح اپلیکیشن:

- باز کردن با Optionهای محدود (`NOFOLLOW_LINKS` در APIهایی که پشتیبانی می‌کنند).
- استفاده از `CREATE_NEW` وقتی باید فایل جدید منحصربه‌فرد ساخته شود.
- کوتاه کردن پنجرهٔ چک/استفاده؛ اعتماد نهایی به Permission OS و Isolation فرایند.

جزئیات حمله خارج از دامنهٔ این دوره است؛ کافی است بدانید «چک کردم پس برای همیشه امن است» در فایل‌سیستم مشترک همیشه درست نیست.

---

## ۲۱.۵ لاگ نکردن Secret از فایل‌ها

- محتوای فایل Config که Password دارد را در Log سطح Info نریزید.
- Exception Message گاهی Path کامل یا تکهٔ داده دارد؛ در Production فیلتر کنید.
- در Debug محلی هم از Commit کردن Dump فایل‌های واقعی دارای Secret خودداری کنید.
- برای تشخیص مشکل، Metadata (اندازه، Hash کوتاه، Correlation Id) معمولاً کافی است نه کل Body.

---

## ۲۱.۶ همیشه try-with-resources

```java
try (InputStream in = Files.newInputStream(path);
     OutputStream out = Files.newOutputStream(copy)) {
    in.transferTo(out);
}
```

برای NIO:

```java
try (FileChannel ch = FileChannel.open(path, StandardOpenOption.READ);
     FileChannel out = FileChannel.open(dest, StandardOpenOption.CREATE, StandardOpenOption.WRITE)) {
    ch.transferTo(0, ch.size(), out);
}
```

قواعد:

- هر چیزی که `Closeable` / `AutoCloseable` است را در try-with-resources بگذارید.
- چند منبع در یک try از راست به چپ بسته می‌شوند (ترتیب اعلان برعکس در close)؛ وابستگی را درست بچینید.
- `close` روی Channel، Socket زیرین را هم می‌بندد — دوبار بستن معمولاً امن است ولی مالکیت را روشن کنید.

---

## ۲۱.۷ بستن Channel و Selector

```java
Selector selector = Selector.open();
try {
    ServerSocketChannel server = ServerSocketChannel.open();
    server.configureBlocking(false);
    server.bind(new InetSocketAddress(8080));
    server.register(selector, SelectionKey.OP_ACCEPT);
    // حلقهٔ select ...
} finally {
    selector.close(); // Keyها Cancel و Channelهای ثبت‌شده بسته می‌شوند؟ — رفتار را در Doc نسخه چک کنید؛ Channel سرور را صریح هم ببندید
}
```

بهتر: هم `Selector` هم Channelهای اصلی را صریح در try-with-resources مدیریت کنید. Key لغوشده را نگه ندارید. در AIO، بستن را در پایان آخرین Callback یا با Cancellation هماهنگ کنید (فصل ۱۹).

علائم leak:

- رشد تعداد Handle در OS
- `SocketException` / IOException مربوط به too many open files
- Finalize/Cleaner دیر برای Direct Buffer (فصل ۲۲) — جدا از FD ولی شبیه «منبع تمام‌شدنی»

---

## ۲۱.۸ چک‌لیست دفاعی کوتاه

1. Path کاربر → `resolve` + `normalize` + `startsWith(root)`.
2. نام فایل کاربر را مستقیم روی دیسک عمومی ننویسید مگر Sanitize شده.
3. Temp با `Files.createTempFile`؛ حذف صریح.
4. Secret در Log نیاید.
5. همهٔ Stream/Channel/Selector با try-with-resources یا `finally` قطعی.
6. Permission و Root جدا برای Upload در سرویس واقعی.
7. از کپی کردن «نمونهٔ حمله» در مستندات تیم خودداری کنید؛ فقط الگوی دفاع را آموزش دهید.

---

## ۲۱.۹ مرز این فصل

داخل: پیشگیری در لایهٔ اپلیکیشن جاوا، عادت بستن منبع، فایل موقت.

خارج: نوشتن Exploit، دور زدن Sandbox، و جزئیات CVE خاص. برای سخت‌سازی سرور به OS، Container، و Policy شبکه هم نیاز دارید — IO امن فقط یک لایه است.

---

**قبلی:** [۲۰. WatchService و Attribute](20-watchservice-attributes-atomic-ops.md)  
**بعدی:** [۲۲. جزئیات داخلی و Performance](22-internals-and-performance.md)
