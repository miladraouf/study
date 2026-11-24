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

# ۱۷. Filter سفارشی و جای درست در Chain

**هدف یادگیری:** یک Filter (فیلتر) هویتی را داخل SecurityFilterChain درج کنید، نه کنار آن. بدانید نسبت به `ExceptionTranslationFilter` و `AuthorizationFilter` کجا ۴۰۱ ساخته می‌شود و کجا دیر است.

**پیش‌نیاز:** ترتیب Chain در [فصل ۳](03-securityfilterchain-from-request-view.md)، نوشتن Context در [فصل ۴](04-securitycontext-and-holder.md)، و Bean در [فصل ۶](06-basic-securityfilterchain-config.md). فیلتر Servlet معمولی در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک API Key یا توکن داخلی می‌گویید `addFilterBefore` نسبت به کدام کلاس باشد و چرا `@Component` تنها کافی نیست.

---

## ۱۷.۱ داخل Chain، نه فیلتر تنها

`@Component` از نوع `OncePerRequestFilter` در زنجیرهٔ Servlet ثبت می‌شود. ترتیبش نسبت به `DelegatingFilterProxy` تضمین نیست و ممکن است وقتی اجرا شود که `SecurityContext` هنوز خالی است یا قبلاً پاک شده. فیلتری که هویت می‌سازد باید با `addFilterBefore`، `addFilterAfter` یا `addFilterAt` به یک SecurityFilterChain مشخص سنجاق شود.

| هدف فیلتر | جای مناسب | چرا |
|-----------|-----------|-----|
| ساخت Authentication | کنار Basic یا قبل از `AuthorizationFilter`، بعد از بارگذاری Context | بقیهٔ زنجیره باید هویت را ببینند |
| رد کردن خیلی زود یک مسیر سمی | نزدیک ابتدای همان Chain | قبل از کار سنگین |
| خواندن هویت برای لاگ | بعد از فیلترهای Authentication | وگرنه همیشه anonymous است |
| تصمیم Role | نگذارید؛ `AuthorizationFilter` همین کار را می‌کند | دو موتور مجوز یعنی دو باگ |

اگر Chainهای جدا برای `/api/**` و وب دارید، فیلتر را فقط به Chain مربوط اضافه کنید. اضافه کردن سراسری یعنی صفحهٔ فرم هم منتظر API Key بماند.

---

## ۱۷.۲ استثنا کجا ترجمه می‌شود؟

`ExceptionTranslationFilter` فقط استثناهای فیلترهای **بعد از خودش** را به ۴۰۱ و ۴۰۳ تبدیل می‌کند (فصل ۵). `BearerTokenAuthenticationFilter` قبل از آن است و Entry Point را خودش صدا می‌زند.

پس دو الگوی درست دارید:

1. فیلتر، شکست را خودش به ۴۰۱ می‌نویسد و زنجیره را ادامه نمی‌دهد.
2. فیلتر را بعد از `ExceptionTranslationFilter` و قبل از `AuthorizationFilter` می‌گذارید و `AuthenticationException` پرتاب می‌کنید تا ترجمهٔ استاندارد انجام شود.

الگوی غلط: پرتاب استثنا قبل از `ExceptionTranslationFilter` و انتظار ۴۰۱ تمیز. نتیجه اغلب ۵۰۰ و Stack Trace است.

```java
public final class ApiKeyAuthenticationFilter extends OncePerRequestFilter {
    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String presented = request.getHeader("X-Api-Key");
        if (presented == null) {
            chain.doFilter(request, response);
            return;
        }
        if (!constantTimeEquals(presented, expected)) {
            response.setStatus(HttpStatus.UNAUTHORIZED.value());
            return;
        }
        var auth = UsernamePasswordAuthenticationToken.authenticated(
            "billing-job", null, List.of(new SimpleGrantedAuthority("ROLE_JOB")));
        var context = SecurityContextHolder.createEmptyContext();
        context.setAuthentication(auth);
        SecurityContextHolder.setContext(context);
        chain.doFilter(request, response);
    }
}
```

مقایسهٔ کلید باید زمان‌ثابت باشد. نبودن Header یعنی «این فیلتر مسئول نیست» تا Basic یا Bearer هنوز شانس داشته باشند. کلید غلط یعنی قطع. بعد از نوشتن Context، `chain.doFilter` اجباری است وگرنه به Controller نمی‌رسید.

ثبت:

```java
http.addFilterBefore(apiKeyFilter, UsernamePasswordAuthenticationFilter.class);
```

این جا قبل از ترجمهٔ استثنا است؛ به همین خاطر نمونه، Status را خودش می‌نویسد. اگر می‌خواهید Entry Point مشترک داشته باشید، موقعیت را به قبل از `AuthorizationFilter` ببرید و به‌جای نوشتن Response، استثنای احراز هویت پرتاب کنید.

---

## ۱۷.۳ OncePerRequest و بدنه

از `OncePerRequestFilter` استفاده کنید تا dispatch ناهمگام، فیلتر را دوباره روی همان Request اجرا نکند و دو بار هویت نسازد. `GenericFilterBean` این محافظت را ندارد.

بدنهٔ JSON را این‌جا نخوانید. Stream یک‌بار مصرف است و Controller بعداً خالی می‌بیند. اگر واقعاً لازم است، Wrapper کش‌کننده باید از قبل در زنجیره باشد و مال امنیت روزمره نیست.

در `shouldNotFilter` مسیر سلامت را رد کنید تا وابستگی خارجیِ فیلتر، Liveness را گروگان نگیرد. کار شبکه‌ای سنگین (استعلام همزمان به یک سرویس دیگر روی هر Request) Chain را شکننده می‌کند؛ نتیجه را با زمان کوتاه و شکست مشخص ۴۰۱ تمام کنید، نه با Thread معلق.

اگر خودتان `setContext` می‌کنید، به پاک‌سازی پایان Request اعتماد کنید فقط وقتی `SecurityContextHolderFilter` هنوز در Chain است. آن را برندارید. در تستی که فیلتر را تنها صدا می‌زنید، `clearContext` در `finally` مال شماست (فصل ۴).

---

## ۱۷.۴ چه چیز را فیلتر نکنید

| نیاز | جای بهتر |
|------|----------|
| Role و Scope | `authorizeHttpRequests` یا `@PreAuthorize` |
| JWT استاندارد | `oauth2ResourceServer` (فصل ۱۶) |
| CORS | `CorsFilter` خودِ Chain (فصل ۱۴) |
| شناسهٔ رهگیری لاگ | فیلتر معمولی Servlet، بدون دست زدن به Authentication |
| قفل کسب‌وکار روی یک رکورد | Service، بعد از هویت |

فیلتر سفارشی برای شکلی از Credential است که فریم‌ورک نمی‌شناسد. بازنویسی JWT با پارس دستی، بررسی `aud` و چرخش کلید را از شما می‌گیرد و معمولاً از BearerTokenAuthenticationFilter ضعیف‌تر است.

---

## ۱۷.۵ دام‌های رایج

- `addFilterAfter(..., AuthorizationFilter.class)` برای ساخت هویت. مجوز قبلاً رد شده است.
- ادامه دادن زنجیره بعد از کلید غلط، به امید اینکه Authorization خودش بفهمد. هویت جعلی اگر اشتباهی authenticated شود، `permitAll` بعدی خطرناک است؛ روی شکست اصلاً `doFilter` نکنید.
- لاگ کردن مقدار `X-Api-Key` یا Bearer.
- یک فیلتر که هم کلید را چک می‌کند، هم Role را از Header دوم `X-Role` می‌خواند. Role از سمت Client ادعا است.
- فراموش کردن `securityMatcher` و اجرا شدن فیلتر API روی `/login`.

---

## ۱۷.۶ آزمایش فکری

فیلتر API Key با `@Order(1)` به‌صورت Servlet Filter ثبت شده و داخل `HttpSecurity` نیست. لاگ نشان می‌دهد اول این فیلتر اجرا می‌شود و `SecurityContext` خالی است. بعد امنیت Basic کاربر را می‌گذارد.

1. چرا خالی است؟
2. انتقال به `addFilterBefore` نسبت به Basic چه را عوض می‌کند؟
3. اگر کلید غلط باشد و شما فقط یک Attribute روی Request بگذارید، AuthorizationFilter چه می‌بیند؟

پاسخ نمونه: ۱ هنوز وارد SecurityFilterChain نشده‌اید؛ ۲ کنار بقیهٔ سازندگان هویت و قبل از مجوز اجرا می‌شود و Context را آن‌ها می‌بینند؛ ۳ هیچ هویتی نمی‌بیند مگر خودتان Authentication بسازید. Attribute سفارشی برای `@PreAuthorize` غریبه است.

---

## ۱۷.۷ جمع‌بندی

فیلتر هویتی عضو همان SecurityFilterChain است، بعد از آماده‌شدن Holder و قبل از تصمیم نهایی مجوز، با شکست صریح و بدون خواندن بدنه. JWT و Role را دوباره اختراع نکنید.

مسیر کلی Filter تا Controller در [java-backend](../java-backend/00-README.md) و تفاوت فیلتر Servlet با Bean امنیت در [spring-boot](../spring-boot/00-README.md) است. فصل بعد حالت Session را سخت‌تر می‌کند: تثبیت نشست و نشست هم‌زمان.

---

[← قبلی](16-oauth2-resource-server.md) | [فهرست](00-README.md) | [بعدی →](18-session-fixation-concurrency-and-state.md)
