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

**هدف یادگیری:** با دیدن نام استثنا در خط اول، فرضیهٔ اولیهٔ درست بسازید تا سریع‌تر به فایل درست برسید.

**پیش‌نیاز:** [فصل ۸](08-filtering-your-code-vs-framework-frames.md)

**خروجی پایان فصل:** برای استثناهای رایج سفارش، اولین سوال اشکال‌زدایی را بدون ورق زدن سند می‌پرسید.

---

## ۹.۱ نام کلاس فرضیه است و Trace محل را می‌گوید

`NullPointerException` یعنی فراخوانی یا دسترسی روی مرجع تهی. کدام متغیر null بوده و از کدام فریم اپلیکیشن آمده. `IllegalArgumentException` یعنی ورودی متد قرارداد را نقض کرده. کدام آرگومان و چه پیش‌شرطی. تعداد فنجان منفی از این جنس است. `IllegalStateException` یعنی شیء در حالت نامعتبر برای این عمل است. پیش از این فراخوانی چه حالتی لازم بود. لغو سفارشی که هنوز ثبت نشده این‌جاست. `UnsupportedOperationException` یعنی عمل برای این پیاده‌سازی تعریف نشده. آیا روی مجموعهٔ غیرقابل‌تغییر `add` کرده‌اید یا API را اشتباه صدا زده‌اید.

`IndexOutOfBoundsException` و `ArrayIndexOutOfBoundsException` یعنی ایندکس خارج از بازه. اندازهٔ واقعی در برابر ایندکس چیست. `StringIndexOutOfBoundsException` برش یا دسترسی نادرست رشته است. طول رشته و ایندکس را بسنجید. `ClassCastException` تبدیل به نوع ناسازگار است. چه نوعی واقعاً بوده. گاهی فهرست خام یا JSON. `NumberFormatException` پارس عدد از رشتهٔ نامعتبر است. ورودی خام چه بود. تعداد فنجان اگر به‌جای عدد متن آمده همین است. `DateTimeParseException` پارس تاریخ یا زمان ناموفق است. قالب و locale را ببینید.

`NoSuchElementException` یعنی `Iterator.next` یا `Optional.get` روی خالی. چرا خالی فرض شده پر است. همان دام فصل ۱ اگر کنترلر موجودی فنجان را با `get` باز کند. `ConcurrentModificationException` یعنی ساختار مجموعه حین پیمایش عوض شده. آیا در حلقه `remove` کرده‌اید یا نخ دیگر همان فهرست خطوط سفارش را دست زده.

## ۹.۲ ورودی‌خروجی، هم‌زمانی، و کلاس هر کدام سوال اول جدا دارند

`IOException` خطای ورودی‌خروجی عمومی است. فایل است یا سوکت، و پیام Cause چیست. `FileNotFoundException` یعنی مسیر یا فایل نیست یا باز نمی‌شود. مسیر واقعی در زمان اجرا و پوشهٔ کاری را بسنجید. `EOFException` پایان غیرمنتظرهٔ جریان است. پروتکل یا طول پیام. `SocketTimeoutException` مهلت شبکه است. ضرب‌الاجل کم است یا سرویس مقابل گیر کرده. `ConnectException` یعنی اتصال برقرار نشد. میزبان و درگاه بالا هستند یا دیوار آتش. `UnknownHostException` یعنی DNS نام را حل نکرد. نام میزبان درست است و DNS محیط چیست.

`InterruptedException` یعنی نخ هنگام انتظار یا خواب یا `join` قطع شده. آیا قطع را بلعیده‌اید و پرچم را برگردانده‌اید. `TimeoutException` یعنی عمل در مهلت تمام نشد. مهلت واقع‌بینانه است یا گیر در قفل و ورودی‌خروجی. `RejectedExecutionException` یعنی Executor کار را نپذیرفت. صف پر است یا خاموشی. `CompletionException` خطا داخل `CompletableFuture` است. Cause درونی چیست. فصل ۱۵. `ExecutionException` خطا داخل `Future.get` است. `getCause` را بخوانید.

`ClassNotFoundException` یعنی ClassLoader کلاس را پیدا نکرد. Classpath و نام کامل. `NoClassDefFoundError` یعنی کلاس قبلاً دیده شده ولی حالا بار نمی‌شود. مقداردهی شکست خورده یا وابستگی در زمان اجرا گم است. `NoSuchMethodError` و `NoSuchFieldError` نسخهٔ باینری ناسازگارند. تعارض نسخهٔ کتابخانه. `ExceptionInInitializerError` خطا در مقداردهی ایستا است. Cause را باز کنید. `InvocationTargetException` یعنی متد بازتاب‌شده پرتاب کرده. `getCause`. `OutOfMemoryError` یعنی حافظه کافی نیست. کدام ناحیه، نشت، یا حجم داده. `StackOverflowError` عمق پشته زیاد است. بازگشت بی‌نهایت یا چرخهٔ `equals` و `hashCode` و JSON. `NegativeArraySizeException` اندازهٔ آرایه منفی است. محاسبهٔ size را ببینید.

بسیاری از خطاهای پایگاه به‌صورت مستقیم `SQLException` در ترمینال ظاهر نمی‌شوند. داخل Cause زیر `DataAccessException`، `PersistenceException`، یا `DataIntegrityViolationException` هستند. کاتالوگ JDK را در لایهٔ Cause هم نگاه کنید. تکراری بودن کد سفارش مشتری ۴۲ اغلب آن‌جاست نه در نام استثنای اسپرینگ.

## ۹.۳ جمع‌بندی

نام استثنا فرضیه می‌سازد. Trace محل را می‌گوید. Cause حقیقت را. این نام‌ها را کنار دست بگذارید تا وقتی ترمینال شلوغ است وقت را روی حدس کلی تلف نکنید.

فصل بعد نشان می‌دهد ترجمه به استثنای دامنه فقط وقتی قابل‌اشکال‌زدایی است که همان Cause را به سازنده بدهید.

---

**قبلی:** [۸. فیلتر فریم‌ها](08-filtering-your-code-vs-framework-frames.md) · **بعدی:** [۱۰. Wrapping و Rethrow](10-wrapping-rethrow-and-preserving-cause.md)
