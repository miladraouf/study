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

**خروجی پایان فصل:** برای شناسهٔ درخواست، احراز هویت، مدت Handler، و بدنهٔ JSON سفارش ۴۲ لایهٔ درست را انتخاب می‌کنید و می‌گویید عدد کوچک‌تر `@Order` کجا می‌ایستد.

---

## ۱۳.۱ دو زنجیره تو در تو هستند و ۴۰۴ فقط از فیلتر می‌گذرد

سوکت وارد تامکت می‌شود. Filter A `doFilter` را صدا می‌زند و داخلش Filter B، مثلاً امنیت. بعد `DispatcherServlet` می‌آید. `preHandle`، کنترلر، `postHandle`، نوشتن پاسخ، و `afterCompletion`.

سپس برگشت به Filter B و بعد A. پایان درخواست روی همان نخ است. Filter مشخصات Servlet است و MVC را نمی‌شناسد. درخواست استاتیک یا خطا که به کنترلر نرسد هم از Filter رد می‌شود.

Interceptor فقط وقتی است که HandlerMapping زنجیره ساخته باشد. برای ۴۰۴ بدون Handler، `preHandle` رهگیرهای مخصوص Handler اجرا نمی‌شود. Filterها چرا. شناسهٔ همبستگی اگر فقط در رهگیر باشد، روی ۴۰۴ گم می‌شود و لاگ فصل ۱۱ سفارش ناموفق را بی‌شناسه می‌گذارد.

`OncePerRequestFilter` از اجرای دوباره در dispatch داخلی، مثل `/error`، جلوگیری می‌کند. شناسه را از `X-Request-Id` بگیرید یا بسازید، روی پاسخ بنویسید، در MDC بگذارید، `chain.doFilter` را صدا بزنید، و در `finally` MDC را بردارید. اگر `chain.doFilter` را صدا نزنید، Servlet و کنترلر اجرا نمی‌شوند و شما مسئول نوشتن پاسخ هستید. موجودی دست نمی‌خورد، به شرطی که خودتان جای دیگری کم نکنید.

ترتیب با `@Order` روی کلاس یا `FilterRegistrationBean.setOrder` است. عدد کوچک‌تر بیرونی‌تر است. زودتر ورود را می‌بیند و دیرتر خروج را. امنیت معمولاً خودش را با `SecurityFilterChain` مرتب می‌کند.

فیلتر شما اگر بیرون آن باشد، Authentication هنوز برقرار نیست و `SecurityContext` خالی است. اگر داخل آن باشد باید جایش را نسبت به فیلترهای امنیت صریح تعیین کنید، نه با حدس. وگرنه ۴۲ را ناشناس می‌خوانید در حالی که دو فیلتر بعد Principal نشسته است.

## ۱۳.۲ رهگیر متد را می‌بیند و فیلتر فقط درخواست را

ثبت رهگیر از `WebMvcConfigurer.addInterceptors` است و می‌تواند به `/orders/**` محدود شود. `preHandle` اگر `false` برگرداند، کنترلر اجرا نمی‌شود و `postHandle` هم نه. ولی `afterCompletion` برای رهگیرهایی که `preHandle` آن‌ها true بوده صدا زده می‌شود. منبعی که در `preHandle` گرفته‌اید باید در `afterCompletion` آزاد شود، نه فقط در `postHandle`. وگرنه قطع مسیر، منبع را روی نخ استخر جا می‌گذارد.

Interceptor به `HandlerMethod` دسترسی دارد. Filter فقط `HttpServletRequest` را می‌بیند مگر خودتان Attribute بگذارید. «این متد چه Annotationای دارد» کار رهگیر یا AOP است، نه Filter. اندازه‌گیری فقط Handlerهای MVC مال رهگیر است.

احراز هویت استاندارد مال فیلتر امنیت است، نه یک فیلتر خانگی که زنجیره را از نو بسازد. اعتبار بدنهٔ JSON مال کنترلر و `@Valid` است، بعد از MessageConverter. تراکنش پایگاه مال سرویس و `@Transactional` است. فشرده‌سازی بایت‌های پاسخ مال Filter است، چون روی جریان است نه روی شیء جاوا.

بدنهٔ درخواست در Filter اگر خوانده شود، برای Jackson تمام شده است مگر `ContentCachingRequestWrapper` یا بسته‌بندی مجدد Stream. لاگ بدنه در Filter بدون پوشش، کنترلر را با بدنهٔ خالی تنها می‌گذارد. ۴۲ چهارصد می‌گیرد در حالی که JSON درست فرستاده بود. `@Order` روی `@RestControllerAdvice` ربطی به `@Order` فیلتر ندارد. دو فهرست جدا هستند.

## ۱۳.۳ خروج، استثنا را فقط اگر کسی قورت نداده باشد بالا می‌آورد

استثنا در کنترلر را `afterCompletion` به‌صورت آرگومان می‌بیند. سپس فیلترهای بیرونی در راه برگشت می‌توانند آن را بگیرند، اگر جایی قورت داده نشده باشد. Advice داخل Servlet است. فیلتر بیرونی پاسخ را بعد از Advice می‌بیند اگر Advice پاسخ را نوشته و استثنا را مصرف کرده باشد.

اگر فیلتر بیرونی Status را پیش از `chain.doFilter` روی ۴۰۱ بگذارد و زنجیره را قطع کند، نه Advice اجرا می‌شود و نه کنترلر. این رفتار مطلوب امنیت است. چای کم نمی‌شود و بدنهٔ خطای امنیتی همان است که فیلتر نوشته، نه ProblemDetail کنترلر.

## ۱۳.۴ جمع‌بندی

هر درخواست از فیلتر بیرونی به Servlet و بعد رهگیر می‌رود و همان مسیر را برمی‌گردد. شناسه و امنیت و فشرده‌سازی فیلترند. مدت متد و Annotation رهگیرند. بدنه را بدون پوشش در فیلتر مصرف نکنید و امنیت را خانگی از نو نسازید.

فصل بعد همان‌جایی که بدنهٔ چای و فنجان از بایت به شیء تبدیل می‌شود، مذاکرهٔ محتوا و MessageConverter را باز می‌کند.

---

[← قبلی](12-dispatcherservlet-and-handler-chain.md) | [فهرست](00-README.md) | [بعدی →](14-content-negotiation-and-messageconverters.md)
