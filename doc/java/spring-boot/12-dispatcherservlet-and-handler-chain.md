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

# ۱۲. DispatcherServlet و زنجیرهٔ Handler

**هدف یادگیری:** متد `doDispatch` را به‌صورت ماشین حالت Request ببینید: پیدا کردن Handler، اجرای Interceptor، صدا زدن Adapter، و پردازش مقدار برگشتی.

**پیش‌نیاز:** فصل ۹ و ۱۰. خلاصهٔ همین مسیر در [java-backend](../java-backend/00-README.md) (فصل ۱۴). لایهٔ سوکت و Servlet قبل از این نقطه در همان مجموعه (فصل ۲ و ۱۱) است.

**خروجی پایان فصل:** روی کاغذ از ورود به `DispatcherServlet.service` تا نوشتن بدنهٔ پاسخ را با نام مؤلفه‌ها رسم می‌کنید.

---

## ۱۲.۱ Servlet تنها درِ ورود MVC

Boot یک `DispatcherServlet` ثبت می‌کند که معمولاً روی `/` نگاشت شده است. هر Request که Filterها رد کنند به `service` و بعد `doDispatch` می‌رسد. Controller شما مستقیماً از Tomcat صدا زده نمی‌شود.

```text
HttpServletRequest
  → DispatcherServlet.doDispatch
      ۱. HandlerMapping.getHandler        → HandlerExecutionChain
      ۲. HandlerAdapter برای آن Handler
      ۳. Interceptor.preHandle (به ترتیب)
      ۴. HandlerAdapter.handle             → Controller شما
      ۵. Interceptor.postHandle
      ۶. پردازش Return Value               → MessageConverter یا View
      ۷. Interceptor.afterCompletion (معکوس)
  → پاسخ متعهدشده روی همان Response
```

اگر مرحلهٔ ۱ هیچ Handlerی برنگرداند، Exception مخصوص NoHandler است و در نهایت ۴۰۴. هنوز Adapter و Controller اجرا نشده‌اند.

---

## ۱۲.۲ HandlerMapping و HandlerAdapter

Mapping تصمیم می‌گیرد «کدام شیء مسئول است». Adapter تصمیم می‌گیرد «چطور آن شیء را صدا بزنیم». این جدایی باعث می‌شود هم `@RequestMapping` پشتیبانی شود و هم Handlerهای قدیمی‌تر.

برای REST امروز تقریباً همیشه:

- Mapping: `RequestMappingHandlerMapping` که در Startup متدها را ایندکس کرده.
- Adapter: `RequestMappingHandlerAdapter` که Argument Resolver و Return Value Handler دارد.

زنجیرهٔ برگشتی `HandlerExecutionChain` است: خود Handler به‌علاوهٔ Interceptorهای منطبق. Interceptor سراسری `/**` روی همین زنجیره سوار می‌شود، نه به‌عنوان Filter.

اگر دو Mapping بتوانند یک Request را ادعا کنند و اولویت مشخص نباشد، Startup یا درخواست با استثنای ابهام می‌شکند. آن را با خاص‌تر کردن الگو حل کنید نه با ترتیب `@Bean`.

---

## ۱۲.۳ داخل Adapter

`RequestMappingHandlerAdapter.handle` تقریباً این کارها را می‌کند:

1. Argument Resolverها را تا پر شدن امضای متد اجرا می‌کند (فصل ۹).
2. Validator را اگر `@Valid` باشد صدا می‌زند (فصل ۱۰).
3. متد Controller را با Reflection (آماده در Startup) فراخوانی می‌کند.
4. مقدار برگشتی را به `HandlerMethodReturnValueHandler` می‌سپارد.

برای `@ResponseBody`، هندلر بدنه در نهایت `HttpMessageConverter.write` را صدا می‌زند. اگر بدنه نوشته شود، Response متعهد شده است. بعد از Commit، عوض کردن Status در Advice دیر است. استثنا را قبل از نوشتن بدنه پرتاب کنید.

`postHandle` بعد از متد Controller و قبل از رندر View است. برای `@ResponseBody` در بسیاری نسخه‌ها بدنه همین حوالی نوشته می‌شود؛ به `postHandle` برای تغییر JSON تکیه نکنید. تغییر Header را در `preHandle` یا قبل از بازگشت Controller انجام دهید.

---

## ۱۲.۴ استثنا کجا گرفته می‌شود

`doDispatch` استثنای متد را می‌گیرد و به `HandlerExceptionResolver`ها می‌دهد. `ExceptionHandlerExceptionResolver` همان `@ControllerAdvice` را اجرا می‌کند. اگر یک Resolver پاسخ را کامل بنویسد، Resolverهای بعدی اجرا نمی‌شوند.

اگر هیچ Resolverی استثنا را برندارد، خطا به Servlet Container برمی‌گردد و صفحه یا JSON خطای پیش‌فرض سرور ساخته می‌شود. Boot معمولاً `BasicErrorController` و `/error` را هم ثبت می‌کند. اگر هم Advice و هم BasicErrorController پاسخ بسازند، یعنی Advice استثنا را کامل مصرف نکرده یا نوع استثنا بیرون از آن مانده است.

Filter اگر استثنا را قورت دهد، این Resolverها اصلاً اجرا نمی‌شوند.

---

## ۱۲.۵ کد مشاهدهٔ زنجیره

برای یادگیری، یک Interceptor موقت (فصل ۱۳ جزئیات ترتیب است):

```java
@Component
public class TraceInterceptor implements HandlerInterceptor {
    @Override
    public boolean preHandle(HttpServletRequest req, HttpServletResponse res, Object handler) {
        if (handler instanceof HandlerMethod method) {
            LoggerFactory.getLogger(getClass()).info("handler {}.{}",
                    method.getBeanType().getSimpleName(),
                    method.getMethod().getName());
        }
        return true;
    }
}
```

ثبت آن باید از طریق `WebMvcConfigurer.addInterceptors` باشد تا داخل Chain همین Servlet قرار گیرد. `@Component` تنها کافی نیست مگر خودتان آن را به رجیستری بدهید.

`DispatcherServlet` را جایگزین نکنید. اگر نیاز به درِ ورود دیگری دارید، Filter بنویسید. عوض کردن Servlet یعنی کنار گذاشتن کل این ماشین.

---

## ۱۲.۶ چک‌لیست

- [ ] Mapping، Adapter و Controller را سه مرحلهٔ جدا می‌دانم.
- [ ] می‌دانم ۴۰۴ قبل از اجرای متد رخ می‌دهد.
- [ ] Advice را Resolver داخل `doDispatch` می‌دانم نه Filter.
- [ ] بعد از Commit پاسخ، Status را غیرقابل‌اعتماد می‌دانم.

---

## ۱۲.۷ جمع‌بندی

DispatcherServlet هماهنگ‌کننده است. خودش قاعدهٔ دامنه ندارد. فصل بعد Filter را که بیرون این Servlet است با Interceptor که درون Chain است مقایسه می‌کند.

---

[← قبلی](11-logging-and-actuator-basics.md) | [فهرست](00-README.md) | [بعدی →](13-filters-interceptors-and-order.md)
