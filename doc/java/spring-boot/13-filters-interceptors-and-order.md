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

# ۱۳. Filter، Interceptor و ترتیب اجرا

**هدف یادگیری:** مرز Servlet Filter و HandlerInterceptor را روی یک Request واقعی مرتب کنید و پیش‌بینی کنید کدام لایه Status را زودتر متعهد می‌کند.

**پیش‌نیاز:** فصل ۱۲. چرخهٔ Servlet در [java-backend](../java-backend/00-README.md) (فصل ۱۱). زنجیرهٔ امنیت که خودش Filter است: [spring-security](../spring-security/00-README.md) (فصل ۳ و ۱۷).

**خروجی پایان فصل:** برای یک نیاز (احراز هویت، لاگ مدت، تغییر بدنه، چک مجوز متد) لایهٔ درست را انتخاب می‌کنید و ترتیب `Order` را توضیح می‌دهید.

---

## ۱۳.۱ دو زنجیرهٔ تو در تو

```text
ورود سوکت به Tomcat
  → Filter A.doFilter
      → Filter B.doFilter          (مثلاً Security)
          → DispatcherServlet
              → Interceptor.preHandle
              → Controller
              → Interceptor.postHandle
              → نوشتن پاسخ
              → Interceptor.afterCompletion
          → برگشت به Filter B
      → برگشت به Filter A
  → پایان درخواست روی Thread
```

Filter مشخصات Servlet است و MVC را نمی‌شناسد. حتی درخواست استاتیک یا خطا که به Controller نرسد از Filter رد می‌شود. Interceptor فقط وقتی است که HandlerMapping زنجیره ساخته باشد. برای ۴۰۴ بدون Handler، `preHandle` آن Interceptorهای مخصوص Handler اجرا نمی‌شود؛ Filterها چرا.

---

## ۱۳.۲ Filter را چطور ثبت کنید

```java
@Component
public class RequestIdFilter extends OncePerRequestFilter {
    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        String id = req.getHeader("X-Request-Id");
        if (id == null || id.isBlank()) {
            id = UUID.randomUUID().toString();
        }
        res.setHeader("X-Request-Id", id);
        MDC.put("requestId", id);
        try {
            chain.doFilter(req, res);
        } finally {
            MDC.remove("requestId");
        }
    }
}
```

`OncePerRequestFilter` از اجرای دوباره در dispatch داخلی (مثلاً `/error`) جلوگیری می‌کند. اگر `chain.doFilter` را صدا نزنید، Servlet و Controller اجرا نمی‌شوند و شما مسئول نوشتن پاسخ هستید.

ترتیب Filter با `@Order` روی کلاس یا `FilterRegistrationBean.setOrder` است. عدد کوچک‌تر بیرونی‌تر است و زودتر ورود را می‌بیند و دیرتر خروج را. Security معمولاً خودش را با `SecurityFilterChain` مرتب می‌کند؛ Filter شما اگر بیرون آن باشد، هنوز Authentication برقرار نشده و `SecurityContext` خالی است. اگر داخل آن باشد باید جایش را نسبت به فیلترهای امنیت صریح تعیین کنید، نه با حدس.

---

## ۱۳.۳ Interceptor

```java
@Configuration
public class WebConfig implements WebMvcConfigurer {
    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(new TimingInterceptor())
                .addPathPatterns("/orders/**");
    }
}
```

`preHandle` اگر `false` برگرداند، Controller اجرا نمی‌شود و `postHandle` هم نه؛ ولی `afterCompletion` برای Interceptorهایی که `preHandle` آن‌ها true بوده صدا زده می‌شود. این عدم تقارن را در آزاد کردن منبع رعایت کنید: منبعی که در `preHandle` گرفته‌اید باید در `afterCompletion` آزاد شود نه فقط در `postHandle`.

Interceptor به `HandlerMethod` دسترسی دارد. Filter فقط `HttpServletRequest` را می‌بیند مگر خودتان Attribute بگذارید. پس «این متد چه Annotationای دارد» کار Interceptor یا AOP است، نه Filter.

---

## ۱۳.۴ کدام کار در کدام لایه

| نیاز | لایه | چرا |
|------|------|-----|
| شناسهٔ همبستگی برای همهٔ درخواست‌ها از جمله ۴۰۴ | Filter | قبل از MVC و شامل خطا |
| احراز هویت استاندارد | Security Filter | [spring-security](../spring-security/00-README.md) |
| اندازه‌گیری فقط Handlerهای MVC | Interceptor | به متد دسترسی دارید |
| اعتبار بدنهٔ JSON | Controller + `@Valid` | بعد از MessageConverter |
| تراکنش پایگاه‌داده | Service + `@Transactional` | [java-persistence](../java-persistence/00-README.md) |
| پیچیدن بدنه برای فشرده‌سازی | Filter | روی بایت‌های Response |

بدنهٔ Request در Filter اگر خوانده شود، برای Jackson تمام شده است مگر `ContentCachingRequestWrapper` یا بسته‌بندی مجدد Stream. این اشتباه رایج «لاگ بدنه در Filter» است که بعداً Controller بدنهٔ خالی می‌بیند.

---

## ۱۳.۵ خطا و ترتیب خروج

استثنا در Controller: Interceptor.`afterCompletion` استثنا را به‌صورت آرگومان می‌بیند، سپس Filterهای بیرونی در راه برگشت `catch` می‌توانند آن را ببینند اگر جایی قورت داده نشده باشد. Advice داخل Servlet است؛ Filter بیرونی پاسخ را بعد از Advice می‌بیند اگر Advice پاسخ را نوشته و استثنا را مصرف کرده باشد.

اگر Filter بیرونی Status را قبل از `chain.doFilter` روی ۴۰۱ بگذارد و زنجیره را قطع کند، نه Advice اجرا می‌شود و نه Controller. این رفتار مطلوب امنیت است.

`@Order` روی `@RestControllerAdvice` ربطی به `@Order` فیلتر ندارد. دو فهرست جدا هستند.

---

## ۱۳.۶ چک‌لیست

- [ ] Filter را بیرون DispatcherServlet و Interceptor را درون Chain می‌دانم.
- [ ] `chain.doFilter` را فراموش نمی‌کنم مگر عمداً پاسخ را تمام کنم.
- [ ] MDC و هر منبع Thread-local را در `finally` آزاد می‌کنم.
- [ ] بدنه را در Filter بدون Wrapper مصرف نمی‌کنم.
- [ ] امنیت را با Filter خانگی از نو نمی‌سازم.

---

## ۱۳.۷ جمع‌بندی

هر Request از فیلترهای بیرونی به Servlet و بعد Interceptor می‌رود و همان مسیر را برمی‌گردد. فصل بعد، همان‌جایی که بدنه ساخته می‌شود، Content Negotiation و MessageConverter را باز می‌کند.

---

[← قبلی](12-dispatcherservlet-and-handler-chain.md) | [فهرست](00-README.md) | [بعدی →](14-content-negotiation-and-messageconverters.md)
