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

# ۹. کاتالوگ Exceptionهای رایج JDK و معنی عملی

**هدف یادگیری:** با دیدن نام Exception در خط اول، فرضیهٔ اولیهٔ درست بسازید تا سریع‌تر به فایل درست برسید.

**پیش‌نیاز:** [فصل ۸](08-filtering-your-code-vs-framework-frames.md)

**خروجی پایان فصل:** برای هر Exception جدول زیر، «اولین سؤال Debug» را بلدید.

---

## ۱. Null و قراردادها

| Exception | معنی عملی | اولین سؤال |
|-----------|-----------|------------|
| `NullPointerException` | فراخوانی/دسترسی روی Reference تهی | کدام متغیر null بوده؟ از کدام فریم Application آمده؟ |
| `IllegalArgumentException` | ورودی متد قرارداد را نقض کرده | کدام آرگومان؟ چه پیش‌شرطی؟ |
| `IllegalStateException` | شیء در State نامعتبر برای این عمل است | قبل از این فراخوانی چه Stateای لازم بود؟ |
| `UnsupportedOperationException` | عمل برای این پیاده‌سازی تعریف نشده | آیا روی Collection غیرقابل‌تغییر `add` کرده‌اید؟ API اشتباه؟ |

## ۲. ایندکس، قالب، نوع

| Exception | معنی عملی | اولین سؤال |
|-----------|-----------|------------|
| `IndexOutOfBoundsException` / `ArrayIndexOutOfBoundsException` | ایندکس خارج از بازه | اندازهٔ واقعی در برابر ایندکس؟ |
| `StringIndexOutOfBoundsException` | برش/دسترسی نادرست رشته | طول رشته و ایندکس |
| `ClassCastException` | Cast به نوع ناسازگار | چه نوعی واقعاً بوده؟ (گاهی لیست خام / JSON) |
| `NumberFormatException` | پارس عدد از رشتهٔ نامعتبر | ورودی خام چه بود؟ |
| `DateTimeParseException` | پارس تاریخ/زمان ناموفق | Format و locale |

## ۳. مجموعه و اختیاری

| Exception | معنی عملی | اولین سؤال |
|-----------|-----------|------------|
| `NoSuchElementException` | `Iterator.next` / `Optional.get` روی خالی | چرا Optional خالی فرض شده پر است؟ |
| `ConcurrentModificationException` | تغییر ساختار Collection حین Iterate | آیا در حلقه remove کرده‌اید؟ Thread دیگر؟ |

## ۴. I/O و شبکه

| Exception | معنی عملی | اولین سؤال |
|-----------|-----------|------------|
| `IOException` | خطای I/O عمومی | فایل؟ سوکت؟ پیام Cause؟ |
| `FileNotFoundException` | مسیر/فایل نیست یا قابل‌باز شدن نیست | مسیر واقعی در Runtime؟ Working directory؟ |
| `EOFException` | پایان غیرمنتظرهٔ جریان | پروتکل/طول پیام |
| `SocketTimeoutException` | Timeout شبکه | Deadline کم است یا سرویس مقابل گیر کرده؟ |
| `ConnectException` | اتصال برقرار نشد | Host/Port بالا است؟ Firewall؟ |
| `UnknownHostException` | DNS نام را resolve نکرد | نام Host درست است؟ DNS محیط؟ |

## ۵. همزمانی

| Exception | معنی عملی | اولین سؤال |
|-----------|-----------|------------|
| `InterruptedException` | Thread هنگام wait/sleep/join قطع شده | آیا Interrupt را بلعیده‌اید؟ Flag را restore کرده‌اید؟ |
| `TimeoutException` | عملیات در مهلت تمام نشد | مهلت واقع‌بینانه؟ گیر در قفل/I/O؟ |
| `RejectionExecutionException` | Executor کار را نپذیرفت | صف پر؟ Shutdown؟ |
| `CompletionException` | خطا داخل `CompletableFuture` | Cause درونی چیست؟ (فصل ۱۵) |
| `ExecutionException` | خطا داخل `Future.get` | `getCause()` را بخوانید |

## ۶. بازتاب، کلاس، ماژول

| Exception | معنی عملی | اولین سؤال |
|-----------|-----------|------------|
| `ClassNotFoundException` | ClassLoader کلاس را پیدا نکرد | Classpath؟ نام Fully Qualified؟ |
| `NoClassDefFoundError` | کلاس قبلاً دیده شده ولی حالا لود نمی‌شود | Init شکست؟ وابستگی گم در Runtime؟ |
| `NoSuchMethodError` / `NoSuchFieldError` | نسخهٔ باینری ناسازگار | Conflict نسخهٔ Library؟ |
| `ExceptionInInitializerError` | خطا در static init | Cause را باز کنید |
| `InvocationTargetException` | متد Reflectشده پرتاب کرده | `getCause()` |

## ۷. حافظه و Stack

| Exception / Error | معنی عملی | اولین سؤال |
|-------------------|-----------|------------|
| `OutOfMemoryError` | حافظه کافی نیست | کدام ناحیه؟ Leak؟ حجم داده؟ |
| `StackOverflowError` | عمق Stack زیاد | بازگشت بی‌نهایت؟ چرخهٔ equals/hashCode/JSON؟ |
| `NegativeArraySizeException` | اندازهٔ آرایه منفی | محاسبهٔ size |

## ۸. نکتهٔ عملی برای لاگ فریم‌ورک

بسیاری از خطاهای دیتابیس به‌صورت مستقیم `SQLException` در ترمینال ظاهر نمی‌شوند؛ داخل Cause زیر:

- `DataAccessException`
- `PersistenceException`
- `DataIntegrityViolationException`

هستند. همیشه به کاتالوگ JDK در **لایهٔ Cause** هم نگاه کنید.

## ۹. جمع‌بندی

نام Exception فرضیه می‌سازد؛ Trace محل را می‌گوید؛ Cause حقیقت را. این کاتالوگ را کنار دست بگذارید تا وقتی ترمینال شلوغ است وقت را روی حدس کلی تلف نکنید.

---

**قبلی:** [۸. فیلتر فریم‌ها](08-filtering-your-code-vs-framework-frames.md) · **بعدی:** [۱۰. Wrapping و Rethrow](10-wrapping-rethrow-and-preserving-cause.md)
