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

# ۱۱. مجوز URL و Role (نقش) / Authority (اختیار) روزمره

**هدف یادگیری:** قانون دسترسی را روی مسیر و متد HTTP بنویسید، تفاوت `hasRole` و `hasAuthority` را روی رشتهٔ واقعی `GrantedAuthority` نشان دهید، و ترتیب تطبیق را طوری بچینید که قانون خاص قبل از قانون عام باشد.

**پیش‌نیاز:** مدل اختیار در [فصل ۲](02-principal-authority-and-identity-model.md) و اسکلت `authorizeHttpRequests` در [فصل ۶](06-basic-securityfilterchain-config.md). نگاشت مسیر در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک API، خواندن عمومی، نوشتن کاربر، و مسیر مدیریت را با متد HTTP جدا می‌کنید و می‌توانید بگویید چرا یک کاربر «نقش دارد» ولی هنوز ۴۰۳ می‌گیرد.

---

## ۱۱.۱ AuthorizationFilter بعد از هویت تصمیم می‌گیرد

تا این فصل، Chain هویت را در `SecurityContext` گذاشته است. `AuthorizationFilter` برای همان Request یک `AuthorizationManager` را صدا می‌زند. اگر تصمیم رد باشد، `AccessDeniedException` بالا می‌آید و `ExceptionTranslationFilter` آن را به ۴۰۳ تبدیل می‌کند. اگر هویت هنوز Anonymous باشد و قانون `authenticated` بخواهد، همان مسیر به ۴۰۱ و Entry Point می‌رود (فصل ۵).

قانون URL مرز درشت است: این مسیر برای چه جمعی است. مالکیت یک فاکتور خاص قانون URL نیست؛ یا Method Security است (فصل ۱۲) یا قاعدهٔ دامنه. URL را شلوغ نکنید با شناسه‌هایی که فقط «وجود رکورد» را چک می‌کنند و مالک را نه.

```java
http.authorizeHttpRequests(auth -> auth
    .requestMatchers("/error", "/login").permitAll()
    .requestMatchers(HttpMethod.GET, "/api/catalog/**").permitAll()
    .requestMatchers(HttpMethod.POST, "/api/orders/**").hasAuthority("invoice:create")
    .requestMatchers("/api/admin/**").hasRole("ADMIN")
    .anyRequest().authenticated());
```

---

## ۱۱.۲ اولین Matcher برنده است

فهرست از بالا به پایین است. قانون عمومی اگر بالا بنشیند، قانون خاص هرگز دیده نمی‌شود.

```text
درست:  GET کاتالوگ باز  →  POST سفارش با اختیار  →  admin با نقش  →  هر چیز دیگر واردشده
غلط:   anyRequest().permitAll()  و بعد hasRole  (خط دوم مرده است)
غلط:   /api/** authenticated  و بعد GET /api/catalog permitAll  (کاتالوگ دیگر عمومی نیست)
```

الگو `**` چند بخش مسیر را می‌گیرد و `*` یک بخش را. `/api/orders` با `/api/orders/` یکی نیست مگر Matcher را طوری بنویسید که هر دو را بپوشاند. انتهای مسیر را با آزمون همان رشته‌ای که کلاینت می‌فرستد ثابت کنید، نه با حدس.

`requestMatchers` در Boot 3 هم مسیر Servlet را می‌فهمد و هم، وقتی MVC روی classpath است، الگوی سازگار با نگاشت Controller را. جدا کردن متد HTTP مهم است: باز بودن GET دلیل باز بودن POST روی همان الگو نیست. DELETE مدیریتی را با GET گزارش یکی ننویسید.

---

## ۱۱.۳ Role و Authority روی رشتهٔ واقعی

| عبارت در Chain | به‌دنبال این Authority می‌گردد |
|----------------|--------------------------------|
| `hasRole("ADMIN")` | `ROLE_ADMIN` |
| `hasAnyRole("ADMIN", "AUDITOR")` | یکی از `ROLE_ADMIN` یا `ROLE_AUDITOR` |
| `hasAuthority("invoice:create")` | دقیقاً `invoice:create` |
| `hasAuthority("ROLE_ADMIN")` | دقیقاً `ROLE_ADMIN`، بدون پیشوند اضافه |

`hasRole` پیشوند را خودش اضافه می‌کند. اگر Store با `.authorities("ADMIN")` ساخته شده باشد، `hasRole("ADMIN")` رد می‌کند چون رشته `ROLE_ADMIN` نیست. اگر Store با `.roles("ADMIN")` ساخته شده، `hasAuthority("ADMIN")` رد می‌کند چون رشته واقعی `ROLE_ADMIN` است.

Scope توکن را با Role حساب قاطی نکنید. `SCOPE_orders.read` را با `hasAuthority` بررسی کنید. `hasRole("SCOPE_orders.read")` به‌دنبال `ROLE_SCOPE_orders.read` می‌گردد و همیشه رد است. نگاشت Claim به Authority در فصل ۱۵ و ۱۶ است؛ قانون URL باید همان رشته‌ای را بخواهد که Converter واقعاً می‌سازد.

`permitAll` یعنی این قانون Authorization را رد نمی‌کند، حتی برای Anonymous. `authenticated` Anonymous را رد می‌کند. `denyAll` برای قفل موقت یک مسیر خطرناک مفید است. `anonymous` یعنی فقط هویت ناشناس؛ کاربر واردشده را رد می‌کند و کمتر در API لازم می‌شود.

---

## ۱۱.۴ Dispatcher و مسیرهایی که فراموش می‌شوند

Servlet بعضی مسیرها را با DispatcherType متفاوت دوباره وارد Chain می‌کند، از جمله ERROR و FORWARD. اگر فقط REQUEST را مجاز کنید و ERROR را فراموش کنید، صفحهٔ خطا ۴۰۱ می‌شود و کلاینت دلیل اصلی را نمی‌بیند. باز کردن صریح `/error` ساده‌ترین قرارداد است.

مسیرهای استاتیک، `favicon.ico`، و پیش‌نمایش OpenAPI را عمدی بنویسید. سکوت یعنی افتادن در `anyRequest`. Actuator را به Chain یا Matcher جدا ببرید و فقط health عمومی باشد؛ `env` و `heapdump` هویت عملیاتی می‌خواهند.

```java
http.securityMatcher("/api/**")
    .authorizeHttpRequests(auth -> auth
        .requestMatchers(HttpMethod.GET, "/api/catalog/**").permitAll()
        .anyRequest().authenticated());
```

این‌جا `securityMatcher` انتخاب Chain است. داخل آن، GET کاتالوگ باز است و بقیهٔ `/api/**` هویت می‌خواهد. یک `permitAll` روی کل `/api/**` در Chain دیگر، اگر `@Order` زودتر داشته باشد، این قوانین را بی‌اثر می‌کند. وقتی ۴۰۳ «منطقی نیست»، اول بپرسید کدام Chain انتخاب شده، بعد کدام خط Matcher.

---

## ۱۱.۵ قانون URL چه چیزی را عمداً نمی‌بیند؟

هویت مسیر را می‌بیند، بدنهٔ JSON را نه. این درخواست‌ها از نظر URL یکی هستند و از نظر دامنه نه:

- `POST /api/orders` برای شعبهٔ خود کاربر.
- `POST /api/orders` با `branchId` شعبهٔ دیگران.
- `GET /api/orders/18` وقتی سفارش ۱۸ مال این Principal نیست.

قانون URL حداکثر می‌گوید «این متد برای نقش سفارش‌ساز است». تطبیق `branchId` با Principal یا داخل متد با `@PreAuthorize` است یا در سرویس دامنه، جایی که موجودیت بار شده است. تکرار `hasRole` داخل `if` در Controller، در حالی که URL همان را گفته، دو منبع حقیقت می‌سازد که یکی عقب می‌ماند.

Expressionهای اسپِل روی URL (`access` با `WebExpressionAuthorizationManager`) ممکن‌اند ولی خواندنشان سخت است. نقش و اختیار ساده را با `hasRole` و `hasAuthority` نگه دارید و مقایسه با آرگومان را به فصل ۱۲ ببرید.

---

## ۱۱.۶ دام‌های رایج

- ذخیرهٔ `ADMIN` در پایگاه و انتظار از `hasRole("ADMIN")` بدون پیشوند در Converter.
- قانون `authenticated` روی `/api/**` بالاتر از استثنای GET عمومی.
- اعتماد به پنهان بودن دکمه در رابط کاربری. URL اگر باز باشد، کلاینت دیگر همان را صدا می‌زند.
- `requestMatchers("/**").hasRole("USER")` قبل از `/login` و حلقهٔ ورود.
- فرض اینکه ۴۰۳ یعنی «نقش در دیتابیس نیست». ممکن است Chain اشتباه، CSRF، یا پیشوند اختیار باشد (فصل ۵ و ۱۳).

---

## ۱۱.۷ آزمایش فکری

کاربر Authorityهای `ROLE_USER` و `invoice:create` را دارد. قوانین همان نمونهٔ بخش ۱۱.۱ است. نتیجهٔ هر خط را بگویید.

1. `GET /api/catalog/items`
2. `POST /api/orders`
3. `GET /api/admin/reports`
4. `DELETE /api/catalog/items/3`

پاسخ نمونه: ۱ بدون ورود هم مجاز است. ۲ مجاز است چون اختیار دقیق را دارد. ۳ رد است چون `ROLE_ADMIN` نیست (۴۰۳). ۴ به `anyRequest` می‌خورد؛ اگر وارد شده باشد مجاز است و این یعنی حذف کاتالوگ را فراموش کرده‌اید صریحاً ببندید. خط ۴ را با `denyAll` یا نقش جدا اصلاح کنید و آزمون MockMvc بنویسید.

---

## ۱۱.۸ جمع‌بندی

مجوز URL اولین تطبیق در `AuthorizationFilter` است. `hasRole` پیشوند `ROLE_` می‌خواهد و `hasAuthority` رشتهٔ دقیق. GET عمومی را قبل از قانون عام بنویسید و مالکیت رکورد را به لایهٔ نزدیک دامنه بسپارید.

نقشهٔ مسیرها نسبت به Controller در [spring-boot](../spring-boot/00-README.md) است و جای این تصمیم در چرخهٔ Request در [java-backend](../java-backend/00-README.md). فصل بعد همان اختیار را روی خود متد، بعد از عبور URL، اعمال می‌کند.

---

[← قبلی](10-password-encoder-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](12-method-security-and-preauthorize.md)
