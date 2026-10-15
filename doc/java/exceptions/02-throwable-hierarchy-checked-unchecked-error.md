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

# ۲. سلسله‌مراتب Throwable: Checked، Unchecked و Error

**هدف یادگیری:** درخت `Throwable` را بشناسید و هنگام دیدن نام یک کلاس در لاگ، فوراً بگویید Checked است یا Unchecked و چه رفتاری از برنامه انتظار می‌رود.

**پیش‌نیاز:** [فصل ۱](01-exception-mental-model.md)

**خروجی پایان فصل:** برای ۱۰ Exception رایج می‌توانید نوع را تشخیص دهید و بگویید آیا کامپایلر مجبورتان به handle می‌کند یا نه.

---

## ۱. درخت اصلی

```text
Throwable
├── Error          (معمولاً نباید catch شود)
└── Exception
    ├── RuntimeException   ← Unchecked
    │     ├── NullPointerException
    │     ├── IllegalArgumentException
    │     ├── IllegalStateException
    │     ├── ClassCastException
    │     └── ...
    └── (بقیهٔ Exceptionها) ← Checked
          ├── IOException
          ├── SQLException
          ├── InterruptedException
          └── ...
```

همهٔ آنچه در لاگ به‌عنوان «Exception» می‌بینید در نهایت زیر `Throwable` است؛ اما رفتار کامپایلر و قرارداد تیم برای `Error` و `RuntimeException` فرق دارد.

## ۲. Checked Exception

Checked یعنی کامپایلر مجبورتان می‌کند یکی از این دو را انجام دهید:

- در signature متد `throws` بنویسید؛ یا
- همان‌جا `catch` کنید.

نمونه‌ها: `IOException`، `SQLException`، `TimeoutException` (بسته به سلسله)، بسیاری از خطاهای I/O و برخی APIهای قدیمی‌تر.

**معنی عملی در لاگ:** کسی جایی مجبور بوده این نوع را handle یا declare کند. اغلب می‌بینید لایه‌ای آن را Wrap کرده و به‌صورت Unchecked بالا فرستاده (به‌ویژه در Spring).

## ۳. Unchecked Exception (`RuntimeException` و زیرکلاس‌ها)

کامپایلر اجباری برای `throws`/`catch` ندارد. قرارداد رایج:

- نشان‌دهندهٔ Bug یا پیش‌شرط نقض‌شده؛ یا
- خطای برنامه‌نویسی قابل‌اجتناب با چک قبلی.

نمونه‌ها: `NullPointerException`، `IllegalArgumentException`، `IndexOutOfBoundsException`، `UnsupportedOperationException`.

**معنی عملی در لاگ:** معمولاً باید به کد Caller نگاه کنید؛ «چرا این پیش‌شرط برقرار نبود؟»

## ۴. Error

زیرکلاس‌های `Error` معمولاً مشکلات JVM/محیط‌اند که برنامهٔ معمولی نباید «درمان» کند:

| Error | معنی تقریبی |
|-------|-------------|
| `OutOfMemoryError` | Heap / Native تمام شده |
| `StackOverflowError` | بازگشت بی‌نهایت یا Stack خیلی عمیق |
| `NoClassDefFoundError` | کلاس در Runtime پیدا نشد (اغلب Classpath/Init) |
| `ExceptionInInitializerError` | خطا هنگام `<clinit>` کلاس |

در لاگ اگر `Error` دیدید، اول زیرساخت و محیط را جدی بگیرید؛ `catch (Throwable t)` برای «بلعیدن» Error تقریباً همیشه اشتباه است.

## ۵. جدول تصمیم سریع هنگام دیدن نام در ترمینال

| اگر دیدید… | اول چه فکری کنید؟ |
|-------------|-------------------|
| `NullPointerException` | Reference تهی؛ کدام متغیر؟ کدام فریم Application؟ |
| `IllegalArgumentException` / `IllegalStateException` | قرارداد API نقض شده؛ ورودی یا State |
| `ClassCastException` | فرض نوع غلط؛ گاهی با Generics erasure |
| `IOException` / زیرکلاس‌ها | I/O، فایل، شبکه |
| `SQLException` | دیتابیس؛ اغلب داخل Cause زیر یک Exception فریم‌ورک |
| `OutOfMemoryError` | حافظه؛ نه یک `if` ساده |
| `StackOverflowError` | بازگشت یا چرخه؛ عمق Trace را ببینید |
| `ExceptionInInitializerError` | Cause درونی را بخوانید (فصل ۶) |

## ۶. چرا این تمایز برای خواندن لاگ مهم است؟

1. **Severity ذهنی:** `Error` ≠ یک Validation ساده.
2. **محل اصلاح:** Unchecked بیشتر در منطق Caller؛ Checked بیشتر در مرز I/O با ترجمهٔ درست.
3. **الگوی Wrap:** فریم‌ورک‌ها Checked را می‌گیرند و Unchecked می‌فرستند — پیام بیرونی گمراه‌کننده می‌شود اگر Cause را نخوانید.

## ۷. نکته دربارهٔ `Throwable` در catch

```java
catch (Throwable t) { ... }
```

همه‌چیز را می‌گیرد؛ از جمله Error. در کد Application معمولاً فقط در مرز نهایی (مثلاً Filter سراسری) با لاگ کامل و سپس rethrow یا پاسخ کنترل‌شده مجاز است — آن هم با احتیاط.

## ۸. جمع‌بندی

نام کلاس Exception در خط اول Trace اولین سیگنال است. Checked/Unchecked/Error را تشخیص دهید تا مسیر Debug را درست انتخاب کنید.

---

**قبلی:** [۱. مدل ذهنی](01-exception-mental-model.md) · **بعدی:** [۳. ابزار زبان](03-language-tools-try-catch-finally-twr.md)
