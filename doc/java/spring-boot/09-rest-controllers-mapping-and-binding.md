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

# ۹. کنترلرهای REST: Mapping و Binding

**هدف یادگیری:** از تطبیق URL تا پر شدن آرگومان متد Controller را به‌عنوان یک مسیر اجرا ببینید، نه به‌عنوان Annotationهای پراکنده.

**پیش‌نیاز:** فصل ۶ تا ۸. قرارداد HTTP در [java-backend](../java-backend/00-README.md) (فصل ۱۰ و ۱۴). داخل DispatcherServlet در فصل ۱۲ باز می‌شود.

**خروجی پایان فصل:** یک Endpoint با Path Variable، Query و Body می‌نویسید و می‌گویید هر آرگومان را کدام Argument Resolver پر کرده است.

---

## ۹.۱ `@RestController` یعنی دو قرارداد

```java
@RestController
@RequestMapping("/orders")
public class OrderController {
    private final OrderService orders;

    public OrderController(OrderService orders) {
        this.orders = orders;
    }

    @GetMapping("/{id}")
    ResponseEntity<OrderResponse> get(@PathVariable long id) {
        return ResponseEntity.ok(orders.find(id));
    }
}
```

`@RestController` برابر `@Controller` به‌علاوهٔ `@ResponseBody` روی همهٔ متدهاست. یعنی مقدار برگشتی View Name نیست؛ باید با HttpMessageConverter به بدنهٔ پاسخ تبدیل شود (فصل ۱۴).

Controller یک Singleton است. فیلد قابل تغییر روی آن بین Requestها مشترک می‌شود و Race می‌سازد. وضعیت درخواست را در فیلد Controller ذخیره نکنید.

---

## ۹.۲ مسیر تطبیق Mapping

هنگام Startup، `RequestMappingHandlerMapping` متدهای Handler را می‌خواند و الگوها را ثبت می‌کند. هنگام Request:

```text
method + path
  → الگوهای ثبت‌شده (خاص‌تر بر عام غلبه می‌کند)
  → شرایط consumes / produces / headers / params
  → HandlerMethod انتخاب‌شده
  → اگر هیچ‌کدام جور نشد: 404
  → اگر الگو جور شد ولی متد HTTP نه: 405
  → اگر Media Type جور نشد: 415 یا 406
```

`@GetMapping("/orders")` و `@GetMapping("/orders/{id}")` با هم تعارض ندارند. دو متد با یک method و یک الگو تعارض Startup می‌دهند. این خطا را در refresh می‌بینید، نه در اولین مشتری.

ترتیب ثبت «هر کس زودتر Bean شد» معیار انتخاب الگو نیست. معیار، مشخص‌بودن الگو و شرط‌هاست.

---

## ۹.۳ Binding آرگومان‌ها

بعد از انتخاب متد، `HandlerMethodArgumentResolver`ها به ترتیب پرسیده می‌شوند. اولین Resolver که از آن آرگومان پشتیبانی کند مقدار را می‌سازد.

| Annotation | منبع | شکست معمول |
|------------|------|------------|
| `@PathVariable` | بخش مسیر | تبدیل `abc` به `long` → ۴۰۰ |
| `@RequestParam` | Query String | نبود پارامتر اجباری → ۴۰۰ |
| `@RequestHeader` | Header | همین منطق |
| `@RequestBody` | بدنهٔ خام، یک‌بار | JSON نامعتبر → ۴۰۰؛ بدنهٔ خالی اگر اجباری باشد → ۴۰۰ |
| بدون Annotation روی شیء ساده | Query/Form به فیلدها | نوع ناسازگار → ۴۰۰ |
| `Principal` / `Authentication` | SecurityContext | اگر امنیت نباشد null یا ۴۰۱؛ [spring-security](../spring-security/00-README.md) |

بدنه فقط یک‌بار خوانده می‌شود. دو پارامتر `@RequestBody` در یک متد معنی عملی ندارند. برای فرم و JSON همزمان، طراحی را عوض کنید.

تبدیل رشته به نوع با `Converter` و `WebDataBinder` انجام می‌شود، قبل از Validation فصل ۱۰. اگر تبدیل شکست بخورد، به Constraint نمی‌رسید.

---

## ۹.۴ مقدار برگشتی

```java
@PostMapping
ResponseEntity<OrderResponse> create(@RequestBody CreateOrderRequest body) {
    var created = orders.create(body);
    URI location = URI.create("/orders/" + created.id());
    return ResponseEntity.created(location).body(created);
}
```

`ResponseEntity` Status، Header و بدنه را با هم می‌دهد. برگرداندن خود DTO یعنی ۲۰۰ و بدنه. `void` با `@ResponseStatus(NO_CONTENT)` برای ۲۰۴ مناسب است.

استثنایی که از Service بالا بیاید هنوز به MessageConverter موفقیت نرسیده. آن مسیر مال `@ControllerAdvice` است (فصل ۱۰) و مدل کلی Exception در [java-backend](../java-backend/00-README.md) (فصل ۸).

نام متد هیچ نقشی در URL ندارد. فقط Annotation مسیر را می‌سازد.

---

## ۹.۵ دام‌های Binding

1. **`@RequestParam` روی بدنهٔ JSON.** Query خالی است و پارامتر اجباری ۴۰۰ می‌دهد، در حالی که کلاینت JSON درست فرستاده.
2. **نام جاوا در برابر نام JSON.** Jackson پیش‌فرض نام فیلد را می‌خواهد. `orderId` با `order_id` جور نمی‌شود مگر `@JsonProperty` یا استراتژی نام‌گذاری.
3. **نوع تاریخ بدون فرمت.** `LocalDate` با ISO-8601 استاندارد Boot/Jackson خوانده می‌شود. رشتهٔ شمسی یا قالب محلی بدون Converter شکست تبدیل است.
4. **Controller چاق.** Binding را در Controller بگذارید و قاعدهٔ دامنه را در Service. Controller نباید Entity را مستقیم به JSON بدهد اگر چرخهٔ Lazy هنوز باز است ([java-persistence](../java-persistence/00-README.md)).

---

## ۹.۶ چک‌لیست

- [ ] ۴۰۴، ۴۰۵ و ۴۱۵ را به مرحلهٔ Mapping جدا می‌کنم.
- [ ] می‌دانم هر آرگومان را یک Resolver پر می‌کند.
- [ ] وضعیت درخواست را در فیلد Singleton نگه نمی‌دارم.
- [ ] بدنه را فقط یک‌بار و با `@RequestBody` می‌خوانم.

---

## ۹.۷ جمع‌بندی

Mapping در Startup ثبت و در Request انتخاب می‌شود. Binding بعد از انتخاب متد است. فصل بعد روی همان آرگومان‌های Bound، Validation و شکل یکدست خطا را می‌گذارد.

---

[← قبلی](08-bean-lifecycle-construct-to-destroy.md) | [فهرست](00-README.md) | [بعدی →](10-validation-and-controlleradvice.md)
