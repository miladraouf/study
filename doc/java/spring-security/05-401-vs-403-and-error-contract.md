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

# ۵. ۴۰۱ در برابر ۴۰۳ و قرارداد خطا

**هدف یادگیری:** شکست Authentication و Authorization را به Status Code درست وصل کنید، نقطهٔ ترجمه در Chain را بشناسید، و یک قرارداد خطا برای API بنویسید که وجود کاربر را لو ندهد.

**پیش‌نیاز:** [فصل ۱](01-authentication-vs-authorization.md) و [فصل ۳](03-securityfilterchain-from-request-view.md). شکل کلی پاسخ خطا در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای «بدون توکن»، «توکن خراب»، «توکن معتبر بدون Scope» و «حساب قفل» Status درست را می‌گویید و Handler مربوط را نام می‌برید.

---

## ۵.۱ معنی HTTP، نه معنی لغت انگلیسی

| کد | نام رایج | در Spring Security یعنی | شیء اصلی |
|----|----------|-------------------------|----------|
| ۴۰۱ | Unauthorized | هویت قابل‌قبول نیست یا اصلاً کامل نیست | `AuthenticationException` |
| ۴۰۳ | Forbidden | هویت پذیرفته‌شده اجازهٔ این عمل را ندارد | `AccessDeniedException` |

کلمهٔ Unauthorized گمراه‌کننده است: ۴۰۱ یعنی «اثبات هویت را دوباره بفرست»، نه «مجوز نقش نداری». برای Bearer، پاسخ ۴۰۱ معمولاً Header به شکل `WWW-Authenticate: Bearer` دارد. برای Basic همان Header با scheme برابر `Basic` است. ۴۰۳ این دعوت به ورود مجدد را ندارد؛ Caller (فراخواننده) شناخته شده و عمل ممنوع است.

---

## ۵.۲ چه کسی Status را می‌نویسد؟

`ExceptionTranslationFilter` استثناهای **فیلترهای بعد از خودش** را می‌گیرد، به‌خصوص `AuthorizationFilter`:

- اگر Authentication نباشد، یا Anonymous باشد، و دسترسی رد شود: `AuthenticationEntryPoint` → معمولاً ۴۰۱.
- اگر کاربر کاملاً وارد شده باشد و دسترسی رد شود: `AccessDeniedHandler` → معمولاً ۴۰۳.

به همین خاطر کاربرِ نالوگین به صفحهٔ محافظت‌شده ۴۰۱ (یا ریدایرکت به لاگین) می‌بیند، نه ۴۰۳. ۴۰۳ مال کسی است که ثابت کرده کیست.

فیلتر فرم و Basic اغلب قبل از این Filter هستند و شکست رمز را با `AuthenticationFailureHandler` یا Entry Point خودشان به ۴۰۱ تبدیل می‌کنند. حساب قفل، رمز اشتباه، و کاربر نبودن، همه در این خانواده می‌مانند تا وقتی `hideUserNotFoundExceptions` روشن است (پیش‌فرض) Client نفهمد نام کاربری وجود دارد یا نه (فصل ۱۰).

```java
http.exceptionHandling(ex -> ex
    .authenticationEntryPoint((request, response, authException) -> {
        response.setStatus(HttpStatus.UNAUTHORIZED.value());
        response.setContentType("application/problem+json");
        response.getWriter().write("{\"title\":\"Unauthorized\",\"status\":401}");
    })
    .accessDeniedHandler((request, response, denied) -> {
        response.setStatus(HttpStatus.FORBIDDEN.value());
        response.setContentType("application/problem+json");
        response.getWriter().write("{\"title\":\"Forbidden\",\"status\":403}");
    })
);
```

برای مرورگر و `formLogin`، Entry Point پیش‌فرض ریدایرکت به `/login` است. برای API همان Chain را جدا کنید تا Client به‌جای HTML، ۴۰۱ ماشین‌خوان بگیرد (فصل ۶ و ۸).

---

## ۵.۳ جدول تصمیم برای API

| وضعیت Request | کد | چرا |
|---------------|-----|-----|
| بدون `Authorization` و مسیر محافظت‌شده | ۴۰۱ | هنوز هویت کامل نیست |
| Basic/Bearer نامعتبر یا امضا خراب | ۴۰۱ | Authentication شکست خورد |
| توکن منقضی | ۴۰۱ | Credential دیگر معتبر نیست |
| حساب غیرفعال هنگام بررسی رمز | ۴۰۱ | وضعیت حساب بخشی از احراز هویت است |
| JWT معتبر بدون Scope لازم | ۴۰۳ | کیستی قبول شد، عمل نه |
| کاربر Session با Role ناکافی | ۴۰۳ | همان |
| CSRF نامعتبر روی فرم | ۴۰۳ (پیش‌فرض اسپرینگ) | درخواست را مرورگرِ واردشده فرستاده ولی توکن CSRF نیست |
| مسیر `permitAll` | ۲۰۰ حتی بدون لاگین | Authorization عمداً باز است |

CSRF شکست‌خورده را با «رمز اشتباه» یکی ننویسید. کاربر ممکن است وارد شده باشد و فقط توکن صفحه کهنه باشد (فصل ۱۳).

---

## ۵.۴ بدنهٔ خطا چه بگوید؟

قرارداد پایدار برای Client:

- `status` همان کد HTTP باشد، نه همیشه ۲۰۰ با فیلد `success:false`.
- `title` ثابت و کوتاه باشد؛ جزئیات داخلی Provider را در `detail` عمومی نریزید.
- برای شکست لاگین یک جملهٔ ثابت: «نام کاربری یا رمز نادرست است». جدا کردن «کاربر نیست» و «رمز غلط» شمارش کاربران را ممکن می‌کند.
- شناسهٔ رهگیری لاگ (`traceId`) می‌تواند باشد تا پشتیبانی همان خطا را در سرور پیدا کند، بدون Stack Trace.

`AuthenticationException.getMessage()` را خام به اینترنت ندهید. بعضی پیام‌ها نام کلاس Provider یا جزئیات توکن دارند. پیام را خودتان نگاشت کنید.

صفحات خطا و `ProblemDetail` در لایهٔ وب [spring-boot](../spring-boot/00-README.md) ساخته می‌شوند؛ Security اگر خودش Response را commit کند، `@ControllerAdvice` دیگر اجرا نمی‌شود. یا Handler امنیتی بدنه را می‌نویسد، یا استثنا را طوری رد می‌کنید که MVC ببیند. یک جا مسئول باشد تا دو JSON روی هم نوشته نشود.

---

## ۵.۵ ریدایرکت در برابر ۴۰۱ خام

| کلاینت | ورود | شکست هویت | شکست مجوز |
|--------|------|-----------|-----------|
| مرورگر فرم | ریدایرکت ۳۰۲ به `/login` | همان با پارامتر خطا | صفحه یا وضعیت ۴۰۳ |
| API با Basic/Bearer | بدون ریدایرکت | ۴۰۱ + `WWW-Authenticate` | ۴۰۳ |
| SPA روی همان دامنه با Cookie | اغلب ۴۰۱ تا خودش صفحه را عوض کند | ۴۰۱ | ۴۰۳ |

اگر Chain فرم و Chain API یکی باشد، فراخوانی `curl` به `/api/**` ممکن است ۳۰۲ به HTML لاگین بگیرد. `securityMatcher` جدا این قرارداد را نجات می‌دهد.

`RequestCache` در وب، URL اول را نگه می‌دارد تا بعد از لاگین برگردید. در API Stateless این کش بی‌معنی است و گاهی Session ناخواسته می‌سازد. برای Chain توکنی آن را خاموش کنید.

---

## ۵.۶ دام‌های رایج

- برگرداندن ۴۰۳ برای توکن منقضی. Client فکر می‌کند نقش کم دارد و توکن را تازه نمی‌کند.
- برگرداندن ۴۰۱ برای Role ناکافی. Client بی‌دلیل رمز را دور می‌اندازد.
- Stack Trace و SQL داخل بدنه. این نشت اطلاعات است، نه «کمک به فرانت».
- یک `@ControllerAdvice` که همه چیز را ۴۰۰ می‌کند، از جمله `AccessDeniedException` اگر به MVC برسد.

---

## ۵.۷ آزمایش فکری

چهار پاسخ را طبقه‌بندی کنید:

1. `WWW-Authenticate: Basic` و بدنهٔ خالی.
2. ریدایرکت به `/login`.
3. ۴۰۳ با `title=Forbidden` برای کاربر لاگین‌شده.
4. ۴۰۳ برای POST بدون توکن CSRF.

کدام را در لاگ به‌عنوان «باگ مجوز نقش» جستجو می‌کنید و کدام را نه؟

پاسخ نمونه: فقط مورد ۳ کاندیدای Role/Authority است. ۱ و ۲ ورود است. ۴ چرخهٔ CSRF یا SameSite است، نه جدول نقش کاربر.

---

## ۵.۸ جمع‌بندی

۴۰۱ یعنی هویت Request قبول نشد. ۴۰۳ یعنی هویت هست و عمل نه. Entry Point و AccessDeniedHandler قرارداد را روی Chain می‌نویسند، قبل از آنکه Controller بیدار شود.

مسیر خطا تا Response در [java-backend](../java-backend/00-README.md) و نقطهٔ نشستن Handler نسبت به MVC در [spring-boot](../spring-boot/00-README.md) است.

---

[← قبلی](04-securitycontext-and-holder.md) | [فهرست](00-README.md) | [بعدی →](06-basic-securityfilterchain-config.md)
