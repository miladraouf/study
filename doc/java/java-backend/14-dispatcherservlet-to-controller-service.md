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

# ۱۴. از DispatcherServlet تا Controller و Service

**هدف یادگیری:** مسیر اجرای داخل Spring MVC را از ورود به `DispatcherServlet` تا فراخوانی Service بکشید؛ نقش HandlerMapping، Interceptor و Argument Resolver را در چرخهٔ Request ببینید.

**پیش‌نیاز:** فصل‌های ۱۱–۱۳. عمق → [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک `@PostMapping` می‌گویید قبل از بدن متد چه لایه‌هایی اجرا شده‌اند.

---

## ۱۴.۱ جایگاه DispatcherServlet

بعد از Filter Chain، نوبت Servlet اصلی Spring است:

```text
Filters → DispatcherServlet.doDispatch
  → پیدا کردن Handler
  → Interceptor.preHandle
  → فراخوانی متد Controller
  → Interceptor.postHandle / afterCompletion
  → پردازش Return Value
```

---

## ۱۴.۲ Handler Mapping

از روی متد HTTP + Path (+ شرایط) یک HandlerMethod انتخاب می‌شود. اگر پیدا نشود → ۴۰۴. Ambiguous Mapping در Startup خطا می‌دهد نه در سکوت Runtime.

---

## ۱۴.۳ Argument Resolution

پارامترهای متد از کجا می‌آیند؟

| منبع | Annotation / نوع |
|------|------------------|
| Path | `@PathVariable` |
| Query | `@RequestParam` |
| Header | `@RequestHeader` |
| Body | `@RequestBody` + MessageConverter |
| Principal | تزریق کاربر احرازشده |

شکست Binding/Conversion → معمولاً ۴۰۰ قبل از ورود به منطق دامنه.

---

## ۱۴.۴ Controller نازک، Service ضخیم

الگوی سالم:

```java
@PostMapping
public OrderResponse create(@Valid @RequestBody CreateOrderRequest req) {
    return orderService.create(req);
}
```

Transaction و قواعد کسب‌وکار در Service؛ Controller فقط adaption HTTP است. Proxyی `@Transactional` روی فراخوانی بیرونی Service اثر دارد — خودفراخوانی داخل همان کلاس Proxy را دور می‌زند.

---

## ۱۴.۵ Interceptor در برابر Filter

| | Filter | Interceptor |
|--|--------|-------------|
| API | Servlet | Spring MVC |
| دسترسی به HandlerMethod | خیر (معمولاً) | بله |
| پوشش | کل زنجیرهٔ وب | فقط درخواست‌های عبور از DispatcherServlet |

امنیت کلاسیک در Filter است؛ دغدغه‌های MVC-aware گاهی Interceptor.

---

## ۱۴.۶ جمع‌بندی

`doDispatch` قلب مسیر اجراست. فصل بعد خروجی همین متد را تا JSON و Validation دنبال می‌کند.

---

[← قبلی](13-ioc-and-bean-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](15-validation-serialization-and-response.md)
