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

# ۳. SecurityFilterChain (زنجیرهٔ فیلتر امنیتی) از دید Request

**هدف یادگیری:** ببینید یک Request قبل از DispatcherServlet از کدام در وارد امنیت می‌شود، چطور یک Chain (زنجیره) انتخاب می‌شود، و فیلترهای مؤثر روزمره به چه ترتیبی هویت را می‌سازند یا رد می‌کنند.

**پیش‌نیاز:** [فصل ۱](01-authentication-vs-authorization.md) و [فصل ۲](02-principal-authority-and-identity-model.md). مدل Filter در Servlet از [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** مسیر `DelegatingFilterProxy` تا `AuthorizationFilter` را روی کاغذ می‌کشید و می‌گویید چرا فقط یک SecurityFilterChain برای هر Request انتخاب می‌شود.

---

## ۳.۱ سه لایهٔ نام که اغلب یکی فرض می‌شوند

| نام | کجا زندگی می‌کند | کار |
|-----|------------------|-----|
| `DelegatingFilterProxy` | Servlet Container، نام `springSecurityFilterChain` | پل از دنیای Servlet به Bean اسپرینگ |
| `FilterChainProxy` | Bean همان نام | انتخاب Chain و رد کردن URL مشکوک در `HttpFirewall` |
| `SecurityFilterChain` | یک یا چند Bean | فهرست مرتب Filter برای یک الگوی URL |

Container فقط یک Filter اسپرینگ را می‌شناسد. `FilterChainProxy` اولین Chainی را برمی‌دارد که `securityMatcher` آن با Request جور است و بقیه را نادیده می‌گیرد. اگر هیچ Chain جور نشود، Request بدون فیلتر امنیتی شما به Servlet بعدی می‌رود. این با «رد شدن» فرق دارد؛ یعنی اصلاً قفلی در کار نبوده.

`StrictHttpFirewall` قبل از Chain، درخواست‌های بدشکل (کاراکتر غیرمجاز در مسیر، و امثال آن) را قطع می‌کند. این هنوز Authentication نیست؛ بهداشت HTTP است.

---

## ۳.۲ ترتیب مؤثر برای API و فرم روزمره

همهٔ فیلترهای ممکن همیشه نصب نیستند. `HttpSecurity` فقط آنچه را پیکربندی کرده‌اید اضافه می‌کند. برای یک برنامهٔ Boot 3 با فرم، Basic، CSRF و قانون URL، مسیر ذهنی این است:

```text
SecurityContextHolderFilter     بارگذاری / پاک‌سازی Context
HeaderWriterFilter              هدرهای امن پاسخ
CorsFilter                      پاسخ مرورگر و Preflight
CsrfFilter                      توکن روی متدهای ناامن
LogoutFilter                    اگر مسیر Logout باشد
UsernamePasswordAuthenticationFilter
BasicAuthenticationFilter
RequestCacheAwareFilter
AnonymousAuthenticationFilter   اگر هنوز هویتی نیست
ExceptionTranslationFilter      ترجمهٔ استثناهای بعدی
AuthorizationFilter             اجازهٔ URL
        ↓
بقیهٔ Filterهای Servlet و DispatcherServlet
```

فیلتر بالا زودتر اجرا می‌شود. `BearerTokenAuthenticationFilter` وقتی OAuth2 Resource Server روشن باشد، قبل از Basic در همین منطقهٔ Authentication می‌نشیند (فصل ۱۶).

نکتهٔ ظریف: `ExceptionTranslationFilter` زنجیرهٔ **بعد از خودش** را در `try/catch` می‌گذارد. پس `AccessDeniedException` از `AuthorizationFilter` را می‌بیند. فیلترهای Authentication که **قبل** از آن هستند معمولاً شکست را خودشان به Handler می‌دهند، نه با پرتاب استثنا به عقب. اگر Filter سفارشی را جای غلط بگذارید، ۴۰۱ ترجمه نمی‌شود (فصل ۱۷).

---

## ۳.۳ یک Request نمونه، قدم‌به‌قدم

`POST /api/orders` با Session و CSRF، کاربر قبلاً وارد شده:

1. `FilterChainProxy` Chain مربوط به `/api/**` را انتخاب می‌کند.
2. `SecurityContextHolderFilter` هویت ذخیره‌شده در Session را روی Thread می‌گذارد.
3. `CsrfFilter` توکن را با مخزن مقایسه می‌کند. شکست یعنی همین‌جا قطع، بدون Controller.
4. فیلترهای لاگین مسیر را مال خودشان نمی‌دانند و رد می‌کنند.
5. Anonymous چیزی نمی‌گذارد چون Authentication از قبل هست.
6. `AuthorizationFilter` قانون `authenticated()` یا Role را می‌سنجد.
7. با اجازه، DispatcherServlet و Controller اجرا می‌شوند.
8. در بازگشت، Context از Thread پاک می‌شود تا Thread Pool هویت را به Request بعدی قرض ندهد.

اگر همان URL را Chain دیگری با `securityMatcher("/admin/**")` هم داشته باشد، برای این مسیر انتخاب نمی‌شود. ترتیب `@Order` بین Beanها یعنی «اولین Match برنده است»، نه «همه اجرا می‌شوند».

---

## ۳.۴ دو Chain، دو سیاست

```java
@Bean
@Order(1)
SecurityFilterChain api(HttpSecurity http) throws Exception {
    http.securityMatcher("/api/**")
        .csrf(csrf -> csrf.disable())
        .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
        .authorizeHttpRequests(auth -> auth.anyRequest().authenticated())
        .httpBasic(Customizer.withDefaults());
    return http.build();
}

@Bean
@Order(2)
SecurityFilterChain web(HttpSecurity http) throws Exception {
    http.authorizeHttpRequests(auth -> auth.anyRequest().authenticated())
        .formLogin(Customizer.withDefaults());
    return http.build();
}
```

Chain اول باید مشخص‌تر باشد و `@Order` کوچک‌تر (زودتر) بگیرد. Chain دوم بدون `securityMatcher` بقیهٔ مسیرها را می‌گیرد. اگر فقط Chain اول را بنویسید، `/` و Actuator از امنیت اسپرینگ رد نمی‌شوند.

تفاوت `securityMatcher` و `requestMatchers` داخل `authorizeHttpRequests`: اولی می‌گوید «این Chain مسئول است یا نه». دومی می‌گوید «داخل این Chain اجازه چیست». قاطی کردنشان یعنی یا همه‌چیز باز می‌ماند یا قانونی که فکر می‌کنید فعال است هرگز دیده نمی‌شود.

---

## ۳.۵ نسبت به MVC

Security Filter قبل از DispatcherServlet است، به شرطی که `DelegatingFilterProxy` در زنجیرهٔ Servlet ثبت شده باشد. Starter این کار را می‌کند. یک `OncePerRequestFilter` معمولی که خودتان `@Component` کنید بیرون از این نظم است؛ ممکن است قبل یا بعد از امنیت اجرا شود و به Context خالی نگاه کند. فیلتر هویتی باید **داخل** SecurityFilterChain درج شود (فصل ۱۷).

مقایسه با چرخهٔ کامل Socket تا Response در [java-backend](../java-backend/00-README.md) است: امنیت یکی از ایستگاه‌های همان مسیر است، لایهٔ جدا از HTTP نیست.

---

## ۳.۶ دام‌های رایج

- تصور اینکه `@Order` روی Chain مثل ترتیب `requestMatchers` است. یکی انتخاب Chain است، دیگری ترتیب قانون داخل Authorization.
- لاگ انداختن فقط در Controller و نتیجه‌گیری اینکه «امنیت صدا نشده». شکست‌های ۴۰۱ و ۴۰۳ اغلب قبل از MVC تمام می‌شوند.
- غیرفعال کردن Firewall برای اینکه یک URL عجیب کار کند، بدون فهمیدن کدام کاراکتر رد شده.
- انتظار اجرای هر دو Chain برای یک Request. اولین Match تمام است.

---

## ۳.۷ آزمایش فکری

دو Chain دارید: `@Order(1)` با `securityMatcher("/api/**")` و سیاست Stateless؛ `@Order(2)` با فرم و Session. این‌ها می‌رسند: `GET /api/orders`، `GET /login`، `POST /api/orders`.

بگویید هر کدام کدام Chain را می‌بیند و آیا CSRF پیش‌فرض Chain دوم به سومی می‌رسد یا نه.

پاسخ نمونه: اولی و سومی Chain اول را می‌بینند و CSRF آن Chain (اینجا خاموش) ملاک است. `/login` Chain دوم است و CSRF فرم روشن است. خاموش بودن CSRF در API به‌معنی خاموش بودن در صفحات فرم نیست.

---

## ۳.۸ جمع‌بندی

Request از یک Proxy وارد می‌شود، دقیقاً یک SecurityFilterChain انتخاب می‌شود، و فیلترها به‌ترتیب Context را پر می‌کنند و سپس اجازه می‌دهند. بقیهٔ کتاب همین زنجیره را جزء‌به‌جزء پیکربندی می‌کند.

جایگاه این Proxy میان فیلترهای وب در [spring-boot](../spring-boot/00-README.md) و نسبت به لایه‌های بک‌اند در [java-backend](../java-backend/00-README.md) است.

---

[← قبلی](02-principal-authority-and-identity-model.md) | [فهرست](00-README.md) | [بعدی →](04-securitycontext-and-holder.md)
