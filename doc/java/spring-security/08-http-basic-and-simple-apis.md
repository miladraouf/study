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

# ۸. HTTP Basic و API ساده

**هدف یادگیری:** چرخهٔ `Authorization: Basic` را از Header تا `UserDetailsService` و پاسخ ۴۰۱ با `WWW-Authenticate` دنبال کنید، و Basic را طوری ببندید که Session ناخواسته نسازد.

**پیش‌نیاز:** Chain پایه در [فصل ۶](06-basic-securityfilterchain-config.md) و تفاوت ۴۰۱ و ۴۰۳ در [فصل ۵](05-401-vs-403-and-error-contract.md). شکل Header در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** یک Chain مخصوص `/api/**` با Basic و `STATELESS` می‌نویسید و می‌دانید چرا مرورگر جای مناسبی برای Basic ماندگار نیست.

---

## ۸.۱ Credential (گواهی) کجای Request است؟

HTTP Basic نام کاربری و رمز را در هر Request می‌فرستد. مقدار Header یک scheme و یک بخش Base64 است، نه رمزنگاری.

```text
Authorization: Basic base64(username:password)
```

Base64 فقط قالب انتقال است. هر کسی که Header را ببیند، نام و رمز را برمی‌گرداند. Basic فقط روی TLS (کانال رمز‌شده) معنی دارد. بدون HTTPS، این روش را روشن نکنید.

`BasicAuthenticationFilter` اگر scheme برابر `Basic` باشد Header را می‌خواند، یک `UsernamePasswordAuthenticationToken` احراز‌نشده می‌سازد و به `AuthenticationManager` می‌دهد. بقیهٔ مسیر همان `DaoAuthenticationProvider` است: کاربر از Store، تطبیق رمز با `PasswordEncoder`، سپس `Authentication` احراز‌شده داخل `SecurityContext`.

اگر Header نباشد، این فیلتر کاری نمی‌کند و Request با هویت خالی یا Anonymous ادامه می‌یابد تا Authorization تصمیم بگیرد. اگر Header باشد و رمز غلط باشد، فیلتر همان‌جا `AuthenticationEntryPoint` را صدا می‌زند و زنجیره به Controller نمی‌رسد.

---

## ۸.۲ پاسخ ۴۰۱ قرارداد کلاینت است

ورود ناموفق Basic باید این شکل را داشته باشد:

```http
HTTP/1.1 401
WWW-Authenticate: Basic realm="api"
```

`realm` محدودهٔ حفاظتی را به کلاینت معرفی می‌کند. کلاینت HTTP درست، با دیدن این Header می‌فهمد باید Credential بفرستد. بدنه را کوتاه و بدون جزئیات Provider نگه دارید (فصل ۵). نقش ناکافی بعد از رمز درست، ۴۰۳ است و این Header را ندارد؛ کلاینت نباید رمز را دور بیندازد.

```java
@Bean
@Order(1)
SecurityFilterChain api(HttpSecurity http) throws Exception {
    http.securityMatcher("/api/**")
        .authorizeHttpRequests(auth -> auth.anyRequest().authenticated())
        .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
        .csrf(csrf -> csrf.disable())
        .httpBasic(Customizer.withDefaults());
    return http.build();
}
```

`httpBasic` Entry Point پیش‌فرض را همان پاسخ Basic قرار می‌دهد. اگر فرم هم روی همین Chain باشد، Entry Point فرم برنده می‌شود و `curl` به‌جای ۴۰۱ ریدایرکت HTML می‌گیرد. Matcher جدا این قاطی شدن را قطع می‌کند.

---

## ۸.۳ چرا STATELESS بخشی از همین تصمیم است؟

موفقیت Basic می‌تواند Session بسازد، چون سیاست پیش‌فرض وب `IF_REQUIRED` است. آن‌وقت Request بعدی بدون Header هم «واردشده» است تا وقتی Cookie زنده است. برای API این غافلگیری است: کلاینت فکر می‌کند هر تماس مستقل است، سرور یک نشست پنهان دارد.

`SessionCreationPolicy.STATELESS` یعنی امنیت Session تازه نسازد و Context را در Session ننویسد. در **طول همان Request** هنوز Holder پر است و Authorization و Controller کاربر را می‌بینند. Request بعدی باید دوباره Header بیاورد و رمز دوباره بررسی می‌شود.

نتیجهٔ عملی: بار `UserDetailsService` و `matches` روی هر تماس است. برای ترافیک بالا یا موبایل، Basic انتخاب ضعیف‌تری از توکن کوتاه‌عمر است (فصل ۱۵). برای اسکریپت داخلی، health check محافظت‌شده، یا سادگی آزمایش، Basic قابل دفاع است به شرط TLS و Stateless.

CSRF را روی این Chain خاموش کنید چون Cookie نشستی برای جعل وجود ندارد و کلاینت غیرمرورگر توکن CSRF ندارد. این خاموشی مخصوص همین Matcher است، نه Chain فرم.

---

## ۸.۴ مرورگر Basic را قورت می‌دهد

اگر انسان از مرورگر به URL محافظت‌شده با Basic برود، دیالوگ بومی مرورگر Credential را تا پایان فرآیند نگه می‌دارد. خروج تمیز، پاک کردن Cookie برنامه، و تفکیک نقش‌ها در این حالت ضعیف است. Basic ابزار API و ابزار خط فرمان است.

```bash
curl -u ada:secret -s -o /dev/null -w "%{http_code}" https://api.example.com/api/orders
```

کلاینت برنامه‌ای باید Header را خودش بسازد و رمز را در مخزن اسرار سیستم نگه دارد، نه در کد منبع. چرخش رمز یعنی عوض کردن Secret و به‌روزرسانی Store کاربر سرویس. حساب انسانی و حساب ماشین را در `UserDetailsService` یکی نکنید اگر سیاست قفل و انقضا فرق دارد (فصل ۹).

---

## ۸.۵ کنار OAuth2 و فرم

| نیاز | انتخاب |
|------|--------|
| صفحهٔ وب با Cookie | فرم، فصل ۷ |
| دو سرویس داخلی با رمز ثابت و TLS | Basic به‌اضافهٔ STATELESS |
| کاربر نهایی موبایل یا SPA | توکن امضاشده، فصل ۱۵ و ۱۶ |
| «موقتاً Basic تا بعداً JWT» روی همان Chain مرورگر | Chain را از اول جدا کنید |

روشن کردن همزمان `httpBasic` و `formLogin` روی یک Chain ممکن است، چون هر فیلتر فقط Header یا مسیر خودش را برمی‌دارد. قرارداد خطا ولی یکی است. اگر هر دو را لازم دارید، دو `@Order` با Matcher روشن‌تر از یک Chain همه‌کاره است.

`RequestCache` را برای Chain توکنی خاموش کنید تا URL اول Session نسازد. با STATELESS این کش بی‌مصرف است و گاهی تنها دلیل ساخته شدن Session می‌شود.

---

## ۸.۶ دام‌های رایج

- Basic بدون TLS پشت یک بارگذار که TLS را تمام می‌کند و ترافیک داخلی را باز می‌فرستد، در حالی که لاگ پروکسی Header را ذخیره می‌کند.
- Stateless نکردن و تعجب از عبور درخواست دوم بدون رمز.
- برگرداندن ۴۰۳ برای رمز غلط، چون یک `@ControllerAdvice` همهٔ استثناها را قورت داده است.
- لاگ کردن مقدار `Authorization`. این همان رمز است.
- حساب مشترک `admin/admin` برای همهٔ محیط‌ها. محیط را با Secret جدا و Encoder فصل ۱۰ جدا کنید.

---

## ۸.۷ آزمایش فکری

سه تماس به `GET /api/orders` با Chain این فصل:

1. بدون Header.
2. Basic با رمز درست.
3. بدون Header، بلافاصله بعد از مورد ۲، از همان کلاینت، در حالی که STATELESS فراموش شده و Cookie برگشته است.

کدام‌ها ۴۰۱ می‌گیرند اگر پیکربندی را درست کرده باشید، و کدام اگر STATELESS جا مانده باشد؟

پاسخ نمونه: با پیکربندی درست، ۱ و هر تماس بدون Header برابر ۴۰۱ است و ۲ مجاز است. اگر STATELESS جا مانده باشد، ۳ ممکن است ۲۰۰ شود چون Session از موفقیت ۲ مانده است. تست را با MockMvc و بدون استفادهٔ مجدد از Cookie بنویسید تا این تفاوت دیده شود (فصل ۲۰).

---

## ۸.۸ جمع‌بندی

Basic یعنی Credential در هر Request، بررسی دوبارهٔ رمز، و ۴۰۱ همراه `WWW-Authenticate`. `STATELESS` و خاموشی CSRF روی همان Chain جلوی نشست پنهان را می‌گیرد. مرورگر و کاربر نهایی مسیر فرم یا توکن دارند.

جای Header در قرارداد HTTP در [java-backend](../java-backend/00-README.md) است و تست این Chain با MockMvc در [spring-boot](../spring-boot/00-README.md) به همان DispatcherServlet می‌رسد. فصل بعد منبعی را می‌سازد که نام کاربری را به `UserDetails` تبدیل می‌کند.

---

[← قبلی](07-form-login-logout-and-session.md) | [فهرست](00-README.md) | [بعدی →](09-userdetailsservice-and-user-store.md)
