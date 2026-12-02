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

**خروجی پایان فصل:** از ورود `POST /orders` به `DispatcherServlet.service` تا نوشتن بدنهٔ پاسخ را با نام مؤلفه‌ها رسم می‌کنید و می‌گویید ۴۰۴ کجا متد را اصلاً صدا نمی‌زند.

---

## ۱۲.۱ تامکت کنترلر را مستقیم صدا نمی‌زند

Boot یک `DispatcherServlet` ثبت می‌کند که معمولاً روی `/` نگاشت شده است. درخواستی که فیلترها رد کنند به `service` و بعد `doDispatch` می‌رسد. `HttpServletRequest` سفارش ۴۲ اول به `HandlerMapping.getHandler` می‌رود و یک `HandlerExecutionChain` برمی‌گردد. بعد Adapter مناسب آن Handler انتخاب می‌شود.

`preHandle` رهگیرها به ترتیب اجرا می‌شود. سپس `HandlerAdapter.handle` کنترلر را صدا می‌زند. `postHandle` بعد از متد است. پردازش مقدار برگشتی یا MessageConverter است یا View. `afterCompletion` معکوس اجرا می‌شود. پاسخ روی همان Response متعهد می‌شود.

اگر مرحلهٔ اول هیچ Handlerی برنگرداند، استثنای NoHandler در نهایت ۴۰۴ است. Adapter و کنترلر اجرا نشده‌اند. موجودی چای دست نخورده است. این همان ۴۰۴ فصل ۹ است، این‌بار با نام متدی که داخل Servlet تصمیم می‌گیرد.

Mapping می‌گوید کدام شیء مسئول است. Adapter می‌گوید آن شیء چطور صدا زده شود. این جدایی هم `@RequestMapping` را نگه می‌دارد و هم Handler قدیمی‌تر را. برای REST امروز Mapping تقریباً همیشه `RequestMappingHandlerMapping` است که در Startup متدها را ایندکس کرده.

Adapter همان `RequestMappingHandlerAdapter` است که Resolver آرگومان و Handler مقدار برگشتی دارد. زنجیره خود Handler به‌علاوهٔ رهگیرهای منطبق است. رهگیر سراسری `/**` روی همین زنجیره سوار می‌شود، نه به‌عنوان Filter. اگر دو Mapping یک درخواست را ادعا کنند و اولویت مشخص نباشد، Startup یا خود درخواست با استثنای ابهام می‌شکند. الگو را خاص‌تر کنید. ترتیب `@Bean` معیار نیست.

## ۱۲.۲ داخل Adapter بدنه نوشته می‌شود و Status بعد از Commit دیر است

`handle` اول Resolverها را تا پر شدن امضا اجرا می‌کند. فصل ۹ همان پر شدن است. اگر `@Valid` باشد Validator صدا زده می‌شود و فصل ۱۰ گفت متد اجرا نمی‌شود. سپس متد کنترلر با Reflection آماده در Startup فراخوانی می‌شود.

مقدار برگشتی به `HandlerMethodReturnValueHandler` می‌رسد. برای `@ResponseBody` در نهایت `HttpMessageConverter.write` بدنه را می‌نویسد. اگر بدنه نوشته شود، Response متعهد شده است. عوض کردن Status در Advice بعد از Commit دیر است. استثنا را پیش از نوشتن بدنه پرتاب کنید، وگرنه کلاینت ۲۰۰ با JSON نصفه یا وضعیت قاطی می‌بیند.

`postHandle` بعد از متد و قبل از رندر View است. برای `@ResponseBody` در بسیاری نسخه‌ها بدنه همین حوالی نوشته می‌شود. به `postHandle` برای تغییر JSON تکیه نکنید. هدر را در `preHandle` یا پیش از بازگشت کنترلر عوض کنید.

`doDispatch` استثنای متد را به `HandlerExceptionResolver`ها می‌دهد. `ExceptionHandlerExceptionResolver` همان `@ControllerAdvice` را اجرا می‌کند. اگر یک Resolver پاسخ را کامل بنویسد، بعدی‌ها اجرا نمی‌شوند. اگر هیچ‌کدام برندارند، خطا به کانتینر برمی‌گردد و صفحه یا JSON پیش‌فرض سرور ساخته می‌شود.

Boot معمولاً `BasicErrorController` و `/error` را هم ثبت می‌کند. اگر هم Advice و هم این کنترلر پاسخ بسازند، Advice استثنا را کامل مصرف نکرده یا نوع بیرون از آن مانده است. فیلتر اگر استثنا را قورت دهد، این Resolverها اصلاً اجرا نمی‌شوند و ۴۲ به‌جای چهارصد اعتبارسنجی یک ۵۰۰ کانتینر می‌بیند.

## ۱۲.۳ مشاهدهٔ زنجیره رهگیر می‌خواهد نه Servlet عوض

برای دیدن نام متد، یک `HandlerInterceptor` موقت در `preHandle` اگر Handler از نوع `HandlerMethod` باشد نام کلاس و متد را لاگ می‌کند و `true` برمی‌گرداند. ثبتش باید از `WebMvcConfigurer.addInterceptors` باشد تا داخل زنجیرهٔ همین Servlet قرار گیرد. `@Component` تنها کافی نیست، مگر خودتان آن را به رجیستری بدهید. وگرنه لاگ خالی است و خیال می‌کنید `doDispatch` متد را صدا نزده، در حالی که فقط رهگیر سوار نشده است. فصل ۱۳ ترتیب را باز می‌کند.

`DispatcherServlet` را جایگزین نکنید. اگر درِ ورود دیگری می‌خواهید Filter بنویسید. عوض کردن Servlet یعنی کنار گذاشتن کل این ماشین، از تطبیق تا Advice. سفارش دیگر نه Resolver دارد نه تبدیل JSON.

## ۱۲.۴ جمع‌بندی

DispatcherServlet هماهنگ‌کننده است و قاعدهٔ دامنه ندارد. Mapping، Adapter، و کنترلر سه مرحله‌اند. ۴۰۴ پیش از متد است. Advice یک Resolver داخل `doDispatch` است، نه Filter. بعد از Commit، Status قابل اعتماد نیست.

فصل بعد Filter را که بیرون این Servlet است با Interceptor که درون زنجیره است مقایسه می‌کند، روی همان `POST` که ممکن است هنوز به متد نرسیده قطع شود.

---

[← قبلی](11-logging-and-actuator-basics.md) | [فهرست](00-README.md) | [بعدی →](13-filters-interceptors-and-order.md)
