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

# ۱۵. Validation، Serialization و Response

**هدف یادگیری:** چرخهٔ ورود داده (Deserialize + Validate) و خروج داده (Serialize + Status) را بفهمید؛ بدانید MessageConverter کجا در مسیر اجراست.

**پیش‌نیاز:** فصل ۱۴.

**خروجی پایان فصل:** نقطهٔ شکست ۴۰۰ اعتبارسنجی را از ۵۰۰ منطق دامنه جدا می‌کنید و می‌گویید Jackson کی وارد می‌شود.

---

## ۱۵.۱ ورود: بایت → شیء

```text
Body خام (JSON)
  → HttpMessageConverter (مثلاً Jackson)
  → نمونهٔ DTO
  → اگر @Valid: Bean Validation
  → ورود به متد Controller
```

`Content-Type` غلط → Converter پیدا نمی‌شود → ۴۱۵.

---

## ۱۵.۲ Validation Lifecycle

```java
public record CreateOrderRequest(
    @NotBlank String customerId,
    @Positive BigDecimal amount
) {}
```

1. Annotationهای محدودیت روی فیلد/رکورد
2. Validator اجرا می‌شود
3. نقض → `MethodArgumentNotValidException`
4. `@ControllerAdvice` معمولاً به ۴۰۰ نگاشت می‌کند

Validation قرارداد ورودی است؛ جایگزینی برای Invariant عمیق دامنه نیست.

---

## ۱۵.۳ خروج: شیء → بایت

```text
مقدار برگشتی / ResponseEntity
  → ReturnValueHandler
  → MessageConverter
  → نوشتن Status + Header + Body
```

`ResponseEntity` کنترل صریح Status/Header می‌دهد. برای خطاها همان مسیر با DTO خطا.

---

## ۱۵.۴ دام‌های Serialization

- حلقهٔ ارجاع دوطرفه Entity بدون DTO → StackOverflow یا JSON عجیب
- Lazy Proxyی Hibernate بیرون از Session → خطا هنگام Serialize
- `LocalDateTime` بدون تنظیم Jackson/Format → رشتهٔ غیرمنتظره

همیشه DTO مرز API را از Entity جدا کنید مگر دلیل قوی داشته باشید.

---

## ۱۵.۵ جمع‌بندی

Validation و Serialization لایه‌های لبه هستند؛ منطق دامنه را آلوده نکنید. فصل بعد پیکربندی بیرونی را به همین Runtime وصل می‌کند.

---

[← قبلی](14-dispatcherservlet-to-controller-service.md) | [فهرست](00-README.md) | [بعدی →](16-externalized-config-and-profiles.md)
