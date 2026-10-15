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

# ۵. Exception، try-with-resources و بستن منابع

**هدف یادگیری:** سلسله‌مراتب خطاهای IO را بشناسید، منابع را با `try-with-resources` درست ببندید، و الگوی Leak و ترتیب `close` را درک کنید.

**پیش‌نیاز:** [فصل ۴](04-mental-model-stream-channel-buffer.md) — دانستن اینکه Stream/Channel به FD وصل‌اند.

**خروجی پایان فصل:** بتوانید کد IO بدون `finally` دستی شکننده بنویسید، `IOException` را از Unchecked درست جدا کنید، و Suppressed Exception را در Stack Trace بخوانید.

---

## ۵.۱ چرا بستن منبع اجباری است؟

هر Stream/Channel باز معمولاً یک **File Descriptor / Handle** نگه می‌دارد. Garbage Collector ممکن است Finalizer/`Cleaner` دیر اجرا کند یا در نسخه‌های جدید روی خیلی از Streamها تکیهٔ شما به Finalization خطرناک باشد. تا `close` نشود:

- سهمیهٔ FD پر می‌شود؛
- قفل فایل روی بعضی OSها آزاد نمی‌شود؛
- Bufferهای داخلی Flush نمی‌شوند و داده روی دیسک ناقص می‌ماند.

پس: **موفقیت منطقی برنامه ≠ آزاد شدن منبع OS** مگر صریح ببندید (یا try-with-resources ببندد).

## ۵.۲ سلسله‌مراتب رایج Exceptionها

```
IOException
├── FileNotFoundException      // باز کردن مسیر ناموجود / غیرقابل دسترس
├── EOFException               // انتظار بایت بیشتر در DataInput؛ پایان زودرس
├── InterruptedIOException     // وقفه هنگام IO (کم‌کاربردتر امروز)
└── ... (بسیاری از زیرکلاس‌های شبکه و فایل)
```

و پل به دنیای Unchecked:

| نوع | نقش |
|-----|-----|
| `IOException` | Checked؛ بیشتر APIهای کلاسیک IO |
| `UncheckedIOException` | Wrapper برای وقتی Lambda/`Stream` API نمی‌خواهد checked پرتاب کند |
| `FileSystemException` و زیرکلاس‌ها (NIO.2) | خطاهای غنی‌تر مسیر/`Files` |

```java
try {
    Files.readString(Path.of("missing.txt"));
} catch (NoSuchFileException e) {
    // دقیق‌تر از FileNotFoundException در مسیر NIO.2
} catch (IOException e) {
    // سایر خطاهای IO
}
```

`EOFException` معمولاً یعنی «فرمت باینری انتظار فیلد داشت، ولی داده تمام شد» — نه هر `-1` برگشتی از `InputStream.read` (آنجا EOF عادی با `-1` سیگنال می‌شود، نه لزوماً Exception).

## ۵.۳ AutoCloseable و Closeable

```java
public interface AutoCloseable {
    void close() throws Exception;
}
public interface Closeable extends AutoCloseable {
    void close() throws IOException;
}
```

تقریباً همهٔ Stream/Channelهای IO، `Closeable`‌اند. هر چیزی که در `try (...)` می‌گذارید باید `AutoCloseable` باشد.

## ۵.۴ try-with-resources — شکل درست پیش‌فرض

```java
try (InputStream in = Files.newInputStream(path);
     OutputStream out = Files.newOutputStream(copy)) {
    in.transferTo(out); // جاوا ۹+
} // اینجا close خودکار؛ حتی اگر Exception رخ دهد
```

قواعد مهم:

1. منابع را **از بیرون به داخل** اعلام کنید؛ بستن **برعکس ترتیب اعلام** انجام می‌شود (LIFO).
2. اگر ساخت منبع دوم شکست بخورد، اولی همچنان بسته می‌شود.
3. نیازی به `close` دستی در `finally` نیست — تکرار خطرناک است.

شکل قدیمی شکننده (فقط برای فهم تاریخچه):

```java
InputStream in = null;
try {
    in = new FileInputStream("a.bin");
    // ...
} finally {
    if (in != null) {
        in.close(); // خودش می‌تواند IOException بدهد و Exception اصلی را بپوشاند
    }
}
```

try-with-resources همین دام را مدیریت می‌کند.

## ۵.۵ Suppressed Exceptions

اگر بدنه `IOException` پرتاب کند و هنگام `close` هم خطا بخورد، خطای `close` به‌عنوان **Suppressed (سرکوب‌شده / پیوست)** به Exception اصلی وصل می‌شود — نه جایگزین آن.

```java
try (RiskyStream r = new RiskyStream()) {
    throw new IOException("body failed");
} catch (IOException e) {
    System.out.println(e.getMessage()); // body failed
    for (Throwable s : e.getSuppressed()) {
        System.out.println("suppressed: " + s);
    }
}
```

در لاگ Production همیشه `getSuppressed()` را هم ببینید؛ وگرنه علت Flush ناموفق پنهان می‌ماند.

## ۵.۶ ترتیب close چرا مهم است؟

فرض کنید لایهٔ بیرونی `BufferedOutputStream` و لایهٔ درونی `FileOutputStream` است:

```java
try (OutputStream file = new FileOutputStream("out.bin");
     OutputStream buffered = new BufferedOutputStream(file)) {
    buffered.write(data);
} // ابتدا buffered.close() → flush سپس بستن زیرین
```

اگر فقط زیرین را ببندید و بافر را رها کنید، دادهٔ داخل Buffer کاربر ممکن است هرگز Flush نشود. اگر ترتیب را خودتان دستی اشتباه بچینید، یا دو بار `close` روی زنجیره بزنید، رفتار مبهم می‌شود. try-with-resources با اعلام درست زنجیره، همین را حل می‌کند.

نکته: بستن Wrapper معمولاً زیرین را هم می‌بندد. دو بار بستن معمولاً بی‌اثر/امن طراحی شده، ولی تکیه بر «دو Owner برای یک Stream» منبع باگ است — **یک مالک مشخص** داشته باشید.

## ۵.۷ الگوهای رایج Leak

```java
// بد: گم شدن مرجع قبل از close
InputStream in = new FileInputStream("a.bin");
if (tooLarge(in)) {
    return; // leak
}
in.close();

// بد: Exception بین open و close بدون try-with
OutputStream out = new FileOutputStream("b.bin");
out.write(compute()); // اگر پرتاب کند، close نمی‌رسد
out.close();

// بد: بستن در Thread دیگر بدون هماهنگی
// بد: باز کردن در حلقه بدون بستن هر iteration
for (Path p : paths) {
    InputStream in = Files.newInputStream(p); // leak تجمعی
    process(in);
}
```

شکل خوب حلقه:

```java
for (Path p : paths) {
    try (InputStream in = Files.newInputStream(p)) {
        process(in);
    }
}
```

## ۵.۸ تبدیل به Unchecked — آگاهانه

```java
try {
    Files.copy(src, dst);
} catch (IOException e) {
    throw new UncheckedIOException(e);
}
```

مفید در Lambdaها؛ خطرناک اگر در مرز API عمومی فقط Unchecked بدهید و قرارداد را مستند نکنید. فراخواننده باید بداند هنوز خطای IO ممکن است.

## ۵.۹ دام‌های رایج

- بلعیدن `IOException` با `catch (Exception ignored)`.
- `close` دستی بعد از try-with-resources (زائد و گیج‌کننده).
- تکیه به Finalizer برای بستن فایل.
- فراموش کردن اینکه `close` روی Stream خروجی یعنی Flush ضمنی — ولی خطای Flush را باید دید.
- فرض اینکه `-1` از `read` باید `EOFException` شود.
- باز کردن فایل در Constructor شیء بدون اینکه کلاس `Closeable` باشد و فراخواننده بداند کی ببندد.

## ۵.۱۰ چک‌لیست

- [ ] هر منبع IO را با try-with-resources باز می‌کنم مگر دلیل قوی داشته باشم.
- [ ] ترتیب اعلام منابع و مفهوم LIFO در close را بلدم.
- [ ] Suppressed را در تشخیص خطا می‌خوانم.
- [ ] `FileNotFoundException` / `NoSuchFileException` / `EOFException` را قاطی نمی‌کنم.
- [ ] الگوی return زودرس با منبع باز را حذف کرده‌ام.

---

**قبلی:** [۴. مدل ذهنی Stream، Channel و Buffer](04-mental-model-stream-channel-buffer.md)  
**بعدی:** [۶. سلسله‌مراتب InputStream و OutputStream](06-inputstream-outputstream-hierarchy.md)
