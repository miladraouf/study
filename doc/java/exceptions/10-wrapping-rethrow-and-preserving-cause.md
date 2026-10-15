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

**هدف یادگیری:** Exception را طوری Wrap و پرتاب مجدد کنید که در لاگ، هم Context دامنه بماند هم Root Cause.

**پیش‌نیاز:** [فصل ۶](06-caused-by-suppressed-and-more-lines.md) و [فصل ۹](09-common-jdk-exceptions-catalog.md)

**خروجی پایان فصل:** الگوی درست و غلط Wrap را تشخیص می‌دهید و یک Exception دامنه‌ای با Cause می‌نویسید.

---

## ۱. چرا Wrap می‌کنیم؟

لایه‌های بالاتر نباید به `SQLException` خام وابسته شوند. ترجمه به نوع دامنه:

- قرارداد API لایه را تمیز نگه می‌دارد؛
- پیام Contextual می‌دهد (`orderId=…`)؛
- اما **فقط اگر Cause حفظ شود** Debug ممکن می‌ماند.

## ۲. الگوی درست

```java
try {
    repository.insert(order);
} catch (DataAccessException e) {
    throw new OrderPersistenceException(
        "failed to persist orderId=" + order.getId(), e);
}
```

در لاگ:

```text
OrderPersistenceException: failed to persist orderId=42
Caused by: ... Duplicate entry ...
```

هم Context دارید هم حقیقت.

## ۳. الگوهای غلط

### ۳.۱ بدون Cause

```java
throw new OrderPersistenceException("failed to persist");
```

پیام SQL از بین می‌رود.

### ۳.۲ فقط message از پایین

```java
throw new OrderPersistenceException(e.getMessage());
```

نوع و Stack لایهٔ پایین گم می‌شود؛ گاهی `getMessage()` تهی است.

### ۳.۳ لاگ + Wrap تکراری در هر لایه

اگر هر لایه هم `log.error(..., e)` کند و هم Wrap کند، یک خطا سه بار کامل در ترمینال ظاهر می‌شود (فصل ۱۲ و ۱۳).

قانون: **معمولاً یک‌بار در مرز نهایی لاگ کامل بزنید**؛ لایه‌های میانی یا Wrap کنند یا لاگ — نه هر دو با Trace کامل، مگر Debug موقت.

## ۴. Rethrow همان Exception

```java
} catch (IOException e) {
    metrics.increment("io.fail");
    throw e;
}
```

Stack Trace معمولاً همان نقطهٔ پرتاب اصلی را نگه می‌دارد (نه خط rethrow). برای افزودن Context بهتر است Wrap کنید.

از جاوا ۷ به بعد `catch` و rethrow با نوع دقیق‌تر هم ممکن است؛ مهم این است Cause را نشکنید.

## ۵. `initCause` در برابر سازنده

ترجیح با سازنده‌ای که Cause می‌گیرد. `initCause` فقط وقتی یک‌بار و قبل از پرتاب مجاز است؛ دوبار صدا زدن خطا می‌دهد.

## ۶. ترجمهٔ Checked به Unchecked

در کد مدرن رایج است:

```java
} catch (IOException e) {
    throw new UncheckedIOException(e);
}
```

یا Exception دامنه‌ای Unchecked. در خواندن لاگ: لایهٔ بیرونی Unchecked، Cause همان IO.

## ۷. چک‌لیست قبل از merge کد Wrap

- [ ] Cause به‌عنوان پارامتر سازنده داده شده؟
- [ ] پیام شامل شناسهٔ کسب‌وکاری مفید است؟
- [ ] نوع جدید برای Caller معنی دارد؟
- [ ] در همان لایه Trace کامل دوباره لاگ نشده؟

## ۸. جمع‌بندی

Wrap بدون Cause دشمن Debug است. Context را اضافه کنید؛ ریشه را نگه دارید.

---

**قبلی:** [۹. کاتالوگ](09-common-jdk-exceptions-catalog.md) · **بعدی:** [۱۱. نویز Framework](11-framework-noise-spring-servlet-jdbc-hibernate.md)
