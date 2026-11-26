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

# ۱۰. Wrapping، Rethrow و حفظ Cause

**هدف یادگیری:** استثنا را طوری بپیچید و دوباره پرتاب کنید که در لاگ هم زمینهٔ دامنه بماند هم علت ریشه.

**پیش‌نیاز:** [فصل ۶](06-caused-by-suppressed-and-more-lines.md) و [فصل ۹](09-common-jdk-exceptions-catalog.md)

**خروجی پایان فصل:** الگوی درست و غلط پیچیدن را برای ذخیرهٔ سفارش تشخیص می‌دهید و یک استثنای دامنه‌ای با Cause می‌نویسید.

---

## ۱۰.۱ لایهٔ بالا نباید به SQL خام وابسته شود و نباید حقیقت را هم دور بریزد

لایه‌های بالاتر نباید به `SQLException` خام وابسته شوند. ترجمه به نوع دامنه قرارداد API لایه را تمیز نگه می‌دارد و پیام زمینه‌دار می‌دهد، مثل شناسهٔ سفارش. اشکال‌زدایی فقط اگر Cause حفظ شود ممکن می‌ماند. الگوی درست این است. `repository.insert(order)` را در try بگذارید، `DataAccessException` را بگیرید، و `throw new OrderPersistenceException("failed to persist orderId=" + order.getId(), e)` کنید. در لاگ `OrderPersistenceException: failed to persist orderId=42` می‌آید و زیرش `Caused by` ورود تکراری. هم زمینه دارید هم حقیقت. مشتری ۴۲ را از پیام دامنه می‌شناسید و قید یکتا را از Cause.

بدون Cause، `throw new OrderPersistenceException("failed to persist")` پیام SQL را از بین می‌برد. فقط پیام پایین، `throw new OrderPersistenceException(e.getMessage())`، نوع و پشتهٔ لایهٔ پایین را گم می‌کند و گاهی `getMessage` تهی است. اگر هر لایه هم `log.error(..., e)` کند و هم بپیچد، یک خطا سه بار کامل در ترمینال ظاهر می‌شود. فصل ۱۲ و ۱۳. قانون این است که معمولاً یک‌بار در مرز نهایی لاگ کامل بزنید. لایه‌های میانی یا بپیچند یا لاگ کنند، نه هر دو با Trace کامل، مگر اشکال‌زدایی موقت. سرویس که هم لاگ کرده و هم پیچانده، و کنترلر دوباره لاگ کرده، سه بار همان تکراری بودن کد سفارش را نشان می‌دهد و چشم فکر می‌کند سه حادثه است.

## ۱۰.۲ پرتاب دوبارهٔ همان شیء زمینه اضافه نمی‌کند

`catch (IOException e)` می‌تواند متریک `io.fail` را زیاد کند و `throw e` کند. Stack Trace معمولاً همان نقطهٔ پرتاب اصلی را نگه می‌دارد نه خط پرتاب دوباره. برای افزودن زمینه بهتر است بپیچید. از جاوا ۷ به بعد گرفتن و پرتاب دوباره با نوع دقیق‌تر هم ممکن است. مهم این است Cause را نشکنید. ترجیح با سازنده‌ای است که Cause می‌گیرد. `initCause` فقط وقتی یک‌بار و پیش از پرتاب مجاز است. دوبار صدا زدن خطا می‌دهد.

در کد مدرن ترجمهٔ بررسی‌شونده به بررسی‌نشده رایج است. `catch (IOException e)` و `throw new UncheckedIOException(e)`، یا استثنای دامنه‌ای بررسی‌نشده. در خواندن لاگ لایهٔ بیرونی بررسی‌نشده است و Cause همان ورودی‌خروجی. پیش از ادغام این‌ها را بپرسید. Cause به‌عنوان پارامتر سازنده داده شده. پیام شناسهٔ کسب‌وکار مفید دارد. نوع تازه برای صداکننده معنی دارد. در همان لایه Trace کامل دوباره لاگ نشده.

## ۱۰.۳ جمع‌بندی

پیچیدن بدون Cause دشمن اشکال‌زدایی است. زمینه را اضافه کنید و ریشه را نگه دارید. `orderId=42` بدون `Caused by` فقط برچسب است.

فصل بعد همان Trace بادکردهٔ اسپرینگ را لایه لایه می‌کند تا درایور و کنترلر را با هم عوض نگیرید.

---

**قبلی:** [۹. کاتالوگ](09-common-jdk-exceptions-catalog.md) · **بعدی:** [۱۱. نویز Framework](11-framework-noise-spring-servlet-jdbc-hibernate.md)
