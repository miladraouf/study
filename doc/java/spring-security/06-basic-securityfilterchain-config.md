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

# ۶. پیکربندی پایه با SecurityFilterChain (زنجیرهٔ فیلتر امنیتی)

**هدف یادگیری:** یک Bean از نوع `SecurityFilterChain` بنویسید که در شروع برنامه ساخته شود، برای هر Request (درخواست) یک‌بار انتخاب شود، و قانون پیش‌فرض را «بسته مگر اینکه باز کرده باشید» نگه دارد.

**پیش‌نیاز:** ترتیب Filter (فیلتر) در [فصل ۳](03-securityfilterchain-from-request-view.md) و قرارداد ۴۰۱/۴۰۳ در [فصل ۵](05-401-vs-403-and-error-contract.md). ثبت Filter نسبت به MVC در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک API کوچک، مسیر عمومی و مسیر محافظت‌شده را در یک Chain جدا می‌کنید و توضیح می‌دهید چرا `anyRequest()` باید آخرین قانون باشد.

---

## ۶.۱ پیکربندی یعنی ساخت Chain، نه Annotation روی Controller

در Spring Security 6 (همراه Spring Boot 3) کلاس `WebSecurityConfigurerAdapter` حذف شده است. نقطهٔ رسمی پیکربندی یک `@Bean` است که `HttpSecurity` را پر می‌کند و `http.build()` را برمی‌گرداند. Starter با دیدن این Bean، زنجیرهٔ پیش‌فرض تولیدشده را کنار می‌گذارد و مالک امنیت خودتان می‌شوید: هر مسیری که باز نگذارید، بسته است.

```java
@Configuration
@EnableWebSecurity
public class SecurityConfig {

    @Bean
    SecurityFilterChain appChain(HttpSecurity http) throws Exception {
        http.authorizeHttpRequests(auth -> auth
                .requestMatchers("/public/**", "/error").permitAll()
                .anyRequest().authenticated())
            .formLogin(Customizer.withDefaults());
        return http.build();
    }
}
```

`@EnableWebSecurity` در Boot اغلب از Auto-configuration (پیکربندی خودکار) می‌آید. نوشتن صریح آن در کلاس پیکربندی، قصد را برای خوانندهٔ بعدی روشن می‌کند. جزئیات Authorize روی URL در [فصل ۱۱](11-url-authorization-roles-authorities.md) است؛ اینجا فقط اسکلت Chain را می‌بندیم.

---

## ۶.۲ چرخه: یک‌بار در Startup، انتخاب در هر Request

دو زمان را قاطی نکنید.

| زمان | چه اتفاقی می‌افتد |
|------|-------------------|
| Startup (راه‌اندازی) | `HttpSecurity` فیلترهای لازم را جمع می‌کند، `SecurityFilterChain` ساخته می‌شود و داخل `FilterChainProxy` ثبت می‌گردد |
| هر Request | Proxy اولین Chain را که `securityMatcher` بپذیرد انتخاب می‌کند و همان فهرست Filter را اجرا می‌کند |

Bean برای هر تماس HTTP از نو ساخته نمی‌شود. تغییر قانون یعنی استقرار دوباره، مگر پیکربندی را از منبع خارجی در Startup خوانده باشید. انتخاب Chain در زمان Request ارزان است: مقایسهٔ Matcher، سپس اجرای Filterها تا Authorization (مجوزدهی) و بعد DispatcherServlet.

اگر هیچ `securityMatcher` نگذارید، این Chain همهٔ مسیرها را مال خود می‌داند. با دو Bean، `@Order` کوچک‌تر زودتر دیده می‌شود و اولین Match برنده است. این همان قاعدهٔ [فصل ۳](03-securityfilterchain-from-request-view.md) است؛ اینجا آن را به‌صورت پیکربندی روزمره به کار می‌بریم.

---

## ۶.۳ قانون URL: اولین تطبیق، آخرین خط `anyRequest`

`authorizeHttpRequests` فهرست قانون است، نه «همه با هم». اولین `requestMatchers` که به مسیر بخورد تصمیم را می‌گیرد و بقیه بررسی نمی‌شوند.

```java
http.authorizeHttpRequests(auth -> auth
    .requestMatchers("/actuator/health").permitAll()
    .requestMatchers(HttpMethod.GET, "/api/catalog/**").permitAll()
    .requestMatchers("/api/admin/**").hasRole("ADMIN")
    .anyRequest().authenticated());
```

`permitAll()` یعنی از نظر Authorization عبور کن؛ هنوز Filterهای قبلی (Header امن، CORS، CSRF اگر روشن باشد) اجرا شده‌اند. `authenticated()` یعنی هویت Anonymous (ناشناس) کافی نیست. `hasRole("ADMIN")` به‌دنبال Authority (اختیار) با مقدار `ROLE_ADMIN` می‌گردد؛ پیشوند را خودِ عبارت اضافه می‌کند (فصل ۲ و ۱۱).

`/error` را عمداً باز بگذارید. اگر خطا بعد از رد دسترسی به صفحهٔ خطا برود و آن صفحه خودش محافظت شده باشد، حلقهٔ ریدایرکت می‌سازید. مسیر سلامت را فقط وقتی عمومی کنید که قرارداد عملیات این را خواسته باشد.

---

## ۶.۴ چه چیزی با `withDefaults` روشن می‌شود؟

`Customizer.withDefaults()` یعنی «همین قابلیت را با تنظیم کارخانه بیاور، بعداً جزئیات را عوض می‌کنم». برای شروع، سه انتخاب روزمره دارید:

| فراخوانی | چرخهٔ هویتی که اضافه می‌شود | مناسب |
|----------|------------------------------|--------|
| `formLogin` | فرم و Session (نشست) سمت سرور | مرورگر |
| `httpBasic` | Header (سرآیند) `Authorization: Basic` در هر Request | API ساده، فصل ۸ |
| `oauth2ResourceServer` | Bearer و اعتبارسنجی JWT | API بدون Session، فصل ۱۶ |

روشن کردن فرم، CSRF (توکن ضد جعل) را برای متدهای ناامن لازم می‌کند. خاموش کردنش «برای اینکه Postman راحت شود» روی برنامهٔ Cookie‌دار، حفاظت مرورگر را برمی‌دارد (فصل ۱۳). اگر Chain فقط توکن Stateless (بدون نشست) است، CSRF و ساخت Session را با هم و عمدی تنظیم کنید، نه یکی را فراموش‌شده رها کنید.

تعریف این Bean رمز عبور پیش‌فرض Boot را هم کنار می‌گذارد. تا [فصل ۹](09-userdetailsservice-and-user-store.md) و [فصل ۱۰](10-password-encoder-lifecycle.md) یک `UserDetailsService` و `PasswordEncoder` ندارید، لاگین واقعی جایی برای خواندن کاربر ندارد.

---

## ۶.۵ دو Chain وقتی قرارداد پاسخ فرق دارد

مرورگر ۴۰۱ را به‌صورت ریدایرکت به `/login` می‌فهمد؛ `curl` همان ریدایرکت را خطا می‌بیند. جدا کردن Matcher این دو قرارداد را نجات می‌دهد.

```java
@Bean
@Order(1)
SecurityFilterChain api(HttpSecurity http) throws Exception {
    http.securityMatcher("/api/**")
        .authorizeHttpRequests(auth -> auth.anyRequest().authenticated())
        .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
        .httpBasic(Customizer.withDefaults());
    return http.build();
}
```

Chain دوم بدون Matcher، بقیهٔ سایت را با فرم می‌گیرد و `@Order` بزرگ‌تر دارد. `securityMatcher` می‌گوید «این Chain مسئول است یا نه». `requestMatchers` داخل `authorizeHttpRequests` می‌گوید «اجازه چیست». جابه‌جا نوشتنشان یعنی یا Actuator بی‌حفاظ می‌ماند یا قانونی که انتظار دارید هرگز انتخاب نمی‌شود.

`web.ignoring()` مسیر را از کل `FilterChainProxy` بیرون می‌برد، از جمله Headerهای امن. برای فایل استاتیک عمومی `permitAll` داخل Chain کافی است و Headerها سر جایشان می‌مانند.

---

## ۶.۶ دام‌های رایج

- گذاشتن `.anyRequest().permitAll()` بالاتر از قانون Admin. چون اولین تطبیق برنده است، نقش Admin هرگز ارزیابی نمی‌شود.
- فراموش کردن این‌که با تعریف Chain، پیش‌فرض Boot (کاربر `user` و رمز تصادفی لاگ) حذف می‌شود و باید Store خودتان را بدهید.
- باز کردن `/actuator/**` کنار باز کردن فقط health. بقیهٔ Endpoint (نقطهٔ پایانی) عملیاتی دادهٔ محیط را لو می‌دهند.
- کپی کردن `csrf.disable()` از نمونهٔ API به Chain فرم. POST مرورگر بدون توکن جعل می‌شود.
- انتظار اعمال قانون تازه بدون Restart. Chain در Startup بسته شده است.

---

## ۶.۷ آزمایش فکری

یک Chain دارید: `GET /api/catalog/**` برابر `permitAll`، `/api/admin/**` برابر `hasRole("ADMIN")`، و `anyRequest().authenticated()`. این چهار تماس را طبقه‌بندی کنید.

1. `GET /api/catalog/items` بدون Cookie.
2. `POST /api/catalog/items` بدون هویت.
3. `GET /api/admin/users` با کاربر `ROLE_USER`.
4. `GET /actuator/env` وقتی فقط health را باز کرده‌اید و Actuator زیر Matcher این Chain است.

پاسخ نمونه: ۱ مجاز است. ۲ به `anyRequest` می‌خورد و هویت می‌خواهد. ۳ هویت هست و نقش کافی نیست (۴۰۳). ۴ اگر Matcher جدا ندارد، authenticated است و باز نیست. ترتیب قانون را با یک درخواست واقعی در MockMvc ثابت کنید (فصل ۲۰).

---

## ۶.۸ جمع‌بندی

`SecurityFilterChain` در Startup از روی `HttpSecurity` ساخته می‌شود و در هر Request فقط انتخاب و اجرا می‌گردد. اولین قانون URL برنده است و `anyRequest` خط آخر است. فرم، Basic و Resource Server سه چرخهٔ هویت‌اند که روی همین اسکلت می‌نشینند.

جای این Chain در مسیر Socket تا Response در [java-backend](../java-backend/00-README.md) است و نسبت Filter به DispatcherServlet در [spring-boot](../spring-boot/00-README.md). فصل بعد چرخهٔ فرم، Logout و Session را روی همین Bean باز می‌کند.

---

[← قبلی](05-401-vs-403-and-error-contract.md) | [فهرست](00-README.md) | [بعدی →](07-form-login-logout-and-session.md)
