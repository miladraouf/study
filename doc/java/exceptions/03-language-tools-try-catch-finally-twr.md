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

# ۳. ابزار زبان: throw، throws، try/catch/finally و try-with-resources

**هدف یادگیری:** سازوکارهای زبان را طوری بلد باشید که بفهمید هر کدام چه اثری روی Stack Trace و Cause می‌گذارند.

**پیش‌نیاز:** [فصل ۲](02-throwable-hierarchy-checked-unchecked-error.md)

**خروجی پایان فصل:** یک متد I/O را با try-with-resources درست می‌نویسید و می‌دانید `catch` خالی یا `printStackTrace` چرا در Production خطرناک است.

---

## ۱. throw و throws

```java
void withdraw(int amount) {
    if (amount <= 0) {
        throw new IllegalArgumentException("amount must be > 0");
    }
    // ...
}

void readConfig() throws IOException {
    Files.readString(Path.of("config.json"));
}
```

- `throw` یعنی **همین الان** یک Throwable پرتاب کن.
- `throws` یعنی **ممکن است** این Checked از متد خارج شود (قرارداد با Caller).

در Trace، خطِ `throw` (یا خط APIای که throw کرده) معمولاً نزدیک بالای Stack است.

## ۲. try / catch / finally

```java
try {
    doWork();
} catch (IOException e) {
    log.warn("IO failed: {}", e.toString());
    throw e; // یا Wrap
} finally {
    // همیشه (تقریباً) اجرا می‌شود — حتی اگر return/throw باشد
}
```

قواعد مهم برای Debug:

- چند `catch` از **خاص به عام** بچینید؛ وگرنه کامپایلر/منطق می‌شکند.
- `catch (Exception e)` خیلی پهن است؛ جزئیات نوع در لاگ از بین نمی‌رود اگر `e` را درست لاگ کنید، اما تصمیم‌گیری سخت می‌شود.
- `finally` برای Cleanup است، نه برای پنهان کردن خطا. اگر داخل `finally` هم throw کنید، Exception اصلی ممکن است Suppressed شود یا جایش را بگیرد (فصل ۶).

## ۳. try-with-resources (TWR)

```java
try (InputStream in = Files.newInputStream(path)) {
    return in.readAllBytes();
}
```

منابع `AutoCloseable` خودکار بسته می‌شوند. اگر هم بدنه و هم `close()` پرتاب کنند:

- Exception بدنه اصلی می‌ماند؛
- Exception مربوط به `close` به‌صورت **Suppressed** به آن وصل می‌شود.

در لاگ دنبال خطوط `Suppressed:` بگردید — اغلب نشت/خطای بستن منبع را آنجا می‌بینید.

## ۴. catch و بلعیدن خطا (Swallowing)

```java
} catch (Exception e) {
    // خالی یا فقط e.printStackTrace()
}
```

این یکی از دلایل «برنامه عجیب کار می‌کند ولی لاگ کامل نیست» است. اگر می‌گیرید، حداقل:

1. لاگ با کل Exception (`logger.error("...", e)`);
2. یا ترجمه به نوع دامنه‌ای با Cause؛
3. یا rethrow.

## ۵. Multi-catch

```java
} catch (IOException | SQLException e) {
    throw new IllegalStateException("resource failure", e);
}
```

متغیر `e` effectively final است؛ Cause را حفظ کنید (آرگومان دوم سازنده).

## ۶. اثر روی آنچه در ترمینال می‌بینید

| کار شما | اثر در لاگ |
|---------|------------|
| هیچ catch در مسیر | Uncaught؛ Trace کامل از Thread |
| catch + log + ignore | ممکن است فقط یک خط؛ یا هیچ |
| catch + wrap با Cause | چند بلوک `Caused by:` |
| catch + new بدون Cause | **علت اصلی گم می‌شود** — بدترین الگو برای Debug |
| TWR با خطای close | `Suppressed:` |

## ۷. تمرین کوتاه

این کد را از نظر Debug ارزیابی کنید:

```java
try {
    return repo.find(id);
} catch (Exception e) {
    return null;
}
```

مشکل: Caller نمی‌فهمد Failure بوده؛ Stack Trace از بین می‌رود؛ بعداً NPE جای دیگر ظاهر می‌شود و شما را گمراه می‌کند.

## ۸. جمع‌بندی

ابزار زبان مشخص می‌کند Exception چطور بالا می‌رود و چقدر اطلاعات در لاگ می‌ماند. قبل از خواندن Traceهای پیچیده، این قراردادها را در کد خودتان رعایت کنید.

---

**قبلی:** [۲. سلسله‌مراتب](02-throwable-hierarchy-checked-unchecked-error.md) · **بعدی:** [۴. اولین تماس عملی](04-first-contact-printing-and-logging.md)
