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

# ۱۰. Validation و `@ControllerAdvice`

**هدف یادگیری:** اعتبارسنجی را بین تبدیل نوع، Bean Validation و استثنای دامنه جدا کنید و ببینید `@ControllerAdvice` در کدام نقطهٔ مسیر Request استثنا را به Response تبدیل می‌کند.

**پیش‌نیاز:** فصل ۹. مسیر کلی Exception در [java-backend](../java-backend/00-README.md) (فصل ۸ و ۱۵).

**خروجی پایان فصل:** برای ورودی نامعتبر، ۴۰۰ با جزئیات فیلد برمی‌گردانید و برای خطای دامنه یک Handler مشخص دارید که Status را قورت نمی‌دهد.

---

## ۱۰.۱ سه لحظهٔ متفاوت «خطا»

```text
خواندن JSON
  → شکست تبدیل نوع          MethodArgumentNotValid / HttpMessageNotReadable → ۴۰۰
  → @Valid و Constraint     MethodArgumentNotValidException → ۴۰۰
  → ورود به Service
  → قاعدهٔ دامنه            استثنای خودتان → Statusی که شما انتخاب می‌کنید
  → خطاهای پیش‌بینی‌نشده    → ۵۰۰ بدون افشای Stack
```

`@NotNull` روی فیلد JSON اگر مقدار `null` باشد Constraint است. اگر کلاینت رشته بفرستد و فیلد `Long` باشد، هنوز به Constraint نرسیده‌اید؛ تبدیل شکست خورده.

`spring-boot-starter-validation` پیاده‌سازی Hibernate Validator را روی Classpath می‌گذارد. بدون آن، `@Valid` اثر Bean Validation ندارد و ممکن است بی‌صدا رد شود یا در Startup هشدار بدهد. وجود Annotation در کد منبع کافی نیست (فصل ۲).

---

## ۱۰.۲ `@Valid` روی بدنه

```java
public record CreateOrderRequest(
        @NotBlank String sku,
        @Positive int quantity) {}

@PostMapping
ResponseEntity<OrderResponse> create(@Valid @RequestBody CreateOrderRequest body) {
    return ResponseEntity.status(HttpStatus.CREATED).body(orders.create(body));
}
```

`@Valid` به Argument Resolver می‌گوید بعد از ساخت شیء، Validator را صدا بزند. اگر نقض باشد، متد Controller اجرا نمی‌شود. این نکته برای تراکنش مهم است: Service و `@Transactional` هنوز شروع نشده‌اند، پس Rollbackای در کار نیست چون کاری انجام نشده.

برای اعتبارسنجی پارامتر تکی (`@RequestParam @Min(1) int page`) باید `@Validated` روی کلاس Controller باشد تا AOP متد، Constraint را ببیند. این یک Advice جدا از `@Valid` بدنه است و استثنای آن `ConstraintViolationException` است نه `MethodArgumentNotValidException`. بسیاری از APIها یکی را Handle می‌کنند و دیگری را به ۵۰۰ تبدیل می‌کنند.

---

## ۱۰.۳ `@ControllerAdvice`

```java
@RestControllerAdvice
public class ApiErrors {

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ResponseEntity<ProblemDetail> invalid(MethodArgumentNotValidException ex) {
        ProblemDetail problem = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        problem.setTitle("Validation failed");
        problem.setProperty("fields", ex.getBindingResult().getFieldErrors().stream()
                .map(err -> err.getField() + ": " + err.getDefaultMessage())
                .toList());
        return ResponseEntity.badRequest().body(problem);
    }

    @ExceptionHandler(OrderNotFoundException.class)
    ProblemDetail missing(OrderNotFoundException ex) {
        ProblemDetail problem = ProblemDetail.forStatus(HttpStatus.NOT_FOUND);
        problem.setDetail(ex.getMessage());
        return problem;
    }
}
```

`@RestControllerAdvice` یعنی بدنهٔ Handler خودش `@ResponseBody` است. Advice یک Bean است و در مسیر Return Value / Exception از `DispatcherServlet` صدا زده می‌شود، بعد از خروج استثنا از Controller و Interceptorهای مربوط. Filterهای Servlet این Advice را نمی‌بینند؛ آن‌ها بیرون DispatcherServletاند (فصل ۱۳).

`ProblemDetail` در Spring ۶ شکل RFC 7807 است و Boot آن را به `application/problem+json` تبدیل می‌کند. برای API جدید بهتر از نقشهٔ آزاد `{error: ...}` است چون کلاینت فیلد `status` و `title` را ثابت دارد.

---

## ۱۰.۴ ترتیب انتخاب Handler

اگر چند `@ExceptionHandler` قابل اعمال باشند، خاص‌تر (زیرکلاس نزدیک‌تر) برنده است. Advice با `@Order` کوچک‌تر زودتر بررسی می‌شود. یک Handler برای `Exception.class` همه‌چیز را می‌بلعد اگر خاص‌ترها ثبت نشده باشند.

استثنای دامنه را به `ResponseStatusException` ترجمه کنید فقط وقتی نمی‌خواهید نوع جدا داشته باشید. برای خطاهای پایدار دامنه، نوع مشخص و Handler مشخص خواناتر است.

خطای ۵۰۰ نباید پیام داخلی SQL را به کلاینت بدهد. جزئیات را لاگ کنید (فصل ۱۱) و به کلاینت عنوان پایدار بدهید. افشای Stack در Production یک نقص است، نه کمک به فرانت.

---

## ۱۰.۵ اعتبار در لایهٔ دامنه

Bean Validation مرز ورودی HTTP است. قاعده‌ای که باید در پیام‌رسان یا Job هم صادق باشد را فقط در Annotation کنترلر نگذارید. Service باید همان قاعده را دوباره تضمین کند یا اعتبارسنج مشترک صدا بزند. وگرنه مسیر غیر HTTP قاعده را دور می‌زند.

`BindingResult` بلافاصله بعد از آرگومان `@Valid` یعنی «استثنا نده؛ نتیجه را به من بده». اگر آن پارامتر را بگذارید و خودتان چک نکنید، درخواست نامعتبر وارد Service می‌شود. این دام خاموش است.

---

## ۱۰.۶ چک‌لیست

- [ ] تبدیل نوع را از Constraint جدا می‌کنم.
- [ ] می‌دانم بدون Starter اعتبارسنجی، `@Valid` جادو نیست.
- [ ] `ConstraintViolationException` و `MethodArgumentNotValidException` هر دو Handler دارند.
- [ ] Advice را بیرون از Filter می‌دانم.
- [ ] بدنهٔ ۵۰۰ را از جزئیات داخلی خالی می‌کنم.

---

## ۱۰.۷ جمع‌بندی

Validation در مرز متد و قبل از دامنه است. Advice استثنا را بعد از Controller به پاسخ HTTP برمی‌گرداند. فصل بعد مشاهدهٔ همین مسیر را با لاگ و Actuator روزمره ممکن می‌کند.

---

[← قبلی](09-rest-controllers-mapping-and-binding.md) | [فهرست](00-README.md) | [بعدی →](11-logging-and-actuator-basics.md)
