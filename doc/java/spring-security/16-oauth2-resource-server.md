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

# ۱۶. OAuth2 Resource Server (سرور منبع) در Spring

**هدف یادگیری:** سه نقش OAuth2 را جدا کنید و ببینید Spring Boot چطور Bearer را در SecurityFilterChain به `Authentication` تبدیل می‌کند، بدون آنکه خودِ سرویس صادرکننده باشد.

**پیش‌نیاز:** Claim و اعتبارسنجی در [فصل ۱۵](15-jwt-issue-validate-and-claims.md). تفاوت ۴۰۱ و ۴۰۳ در [فصل ۵](05-401-vs-403-and-error-contract.md).

**خروجی پایان فصل:** API سفارش را به‌عنوان Resource Server با `issuer-uri` توصیف می‌کنید و می‌گویید چرا `orders.read` به `SCOPE_orders.read` تبدیل می‌شود و صورتحساب را باز نمی‌کند.

---

## ۱۶.۱ این فرآیند توکن صادر نمی‌کند

Authorization Server کاربر را احراز می‌کند و Access Token می‌دهد. Keycloak یا Entra یا سرویس هویت جدا معمولاً این نقش است. Client توکن را می‌گیرد و API را صدا می‌زند. SPA یا موبایل یا سرویس دیگر. Resource Server توکن را می‌پذیرد یا رد می‌کند و API را اجرا می‌کند. همین برنامهٔ Spring Boot اغلب فقط همین نقش سوم است. رمز ۴۲ را نمی‌بیند و نباید کلید خصوصی صدور را داشته باشد. اعتمادش به صادرکننده و کلیدهای عمومی JWKS است. اگر صدور و API در یک فرآیند باشند، نشت یک Secret هر دو را خراب می‌کند. این Starter توکن صادر نمی‌کند و صفحهٔ رضایت هم نیست. توکن مات به‌جای JWT با Introspection از صادرکننده سنجیده می‌شود. چرخهٔ فیلتر همان است و به‌جای `JwtDecoder` یک بازبینی صدا می‌شود. این فصل روی JWT است.

درخواست `GET /api/orders` با `Authorization: Bearer` اول `SecurityContextHolderFilter` را می‌بیند و در STATELESS چیزی از Session نیست. `BearerTokenAuthenticationFilter` پیش از Basic می‌نشیند. `JwtDecoder` امضا را از JWKS می‌گیرد و `iss` و زمان و، اگر پیکربندی شده باشد، `aud` را می‌سنجد. مبدل Claim را به `GrantedAuthority` تبدیل می‌کند و قفسهٔ همین درخواست پر می‌شود. بعد `AuthorizationFilter` و کنترلر و پاک شدن Context. توکن خراب را خود فیلتر به Entry Point می‌دهد. ۴۰۱ با `WWW-Authenticate: Bearer`. توکن سالم که قانون URL را رد کند ۴۰۳ است. موجودی در ۴۰۱ دست نمی‌خورد.

`issuer-uri` متادیتا را می‌گیرد، JWKS را پیدا می‌کند، و `iss` را به همان مقدار قفل می‌کند. فقط `jwk-set-uri` بدون قفل صادرکننده یعنی هر توکنی که با آن کلیدها امضا شده ممکن است قبول شود، حتی اگر برای دنیای دیگری صادر شده باشد. کش نکردن JWKS به صادرکننده روی هر سفارش می‌کوبد. کش ابدی بعد از چرخش کلید توکن جدید را رد می‌کند یا توکن قدیمی را زنده نگه می‌دارد. هر دو سر افراط است.

## ۱۶.۲ مخاطب را خودتان به Decoder اضافه می‌کنید

CSRF این زنجیره خاموش است چون هویت در Cookie نشست نیست. اگر همان فرآیند صفحهٔ فرم هم سرو می‌کند، زنجیرهٔ دوم با `securityMatcher` جدا بسازید. `oauth2ResourceServer` با `jwt` پیش‌فرض، Decoder بوت را می‌آورد. Decoder پیش‌فرض همهٔ `aud`ها را مردود نمی‌کند مگر Validator اضافه شود. `JwtValidators.createDefaultWithIssuer` را با بررسی مخاطب `orders-api` ترکیب کنید. بدون این قدم، توکن معتبر سرویس همسایه به API سفارش هم می‌رسد و ممکن است چای را کم کند.

مبدل پیش‌فرض `scope` یا `scp` را با پیشوند `SCOPE_` به اختیار تبدیل می‌کند. `hasAuthority("SCOPE_orders.read")` جور می‌شود. `hasRole` این رشته را نقش حساب نمی‌داند. اگر صادرکننده نقش را در `roles` می‌فرستد، مبدل را عوض کنید. Scopeهای پیش‌فرض را نگه دارید و برای هر نقش `ROLE_` را یک‌بار همین‌جا بچسبانید، نه هم این‌جا و هم در `hasRole`. Principal پیش‌فرض خود `Jwt` است و `getName()` از `sub` می‌آید. کنترلر شناسه را از Context بگیرد، نه از فیلد JSON. `UserDetailsService` روی هر درخواست لازم نیست. اگر قفل بودن حساب باید همان لحظه اثر کند، عمر توکن را کوتاه کنید یا بعد از Decode یک بررسی سبک بگذارید. بار کردن کامل ORM داخل فیلتر، تأخیر را به هر فراخوانی اضافه می‌کند.

`permitAll` روی `/api/**` پیش از قانون Scope، اولین تطبیق را برنده می‌کند و Scope هرگز دیده نمی‌شود. قبول توکن از Query String آن را وارد لاگ و تاریخچه می‌کند. فقط هدر. تست با `@WithMockUser` Decoder تولید را اجرا نمی‌کند. اگر تولید `aud` را چک می‌کند و تست نه، سبزِ دروغین است.

## ۱۶.۳ Scope صورتحساب توکن سفارش را رد می‌کند، ولی مخاطب لایهٔ دیگری است

سرویس صورتحساب `issuer-uri` درست دارد و قانون URL می‌گوید `SCOPE_billing.read`. توکن با `scope=orders.read` و `aud=orders-api` اگر امضایش درست باشد از Decoder و مبدل به‌خاطر Scope رد نمی‌شود. احراز موفق است و `AuthorizationFilter` رد می‌کند. وضعیت باید ۴۰۳ باشد. چای یا ردیف صورتحساب نوشته نمی‌شود. اگر `aud` را هنوز چک نمی‌کنید، حتی با Scope درستِ صورتحساب، توکن سفارش نباید وارد آن سرویس شود. مخاطب هنوز باز است. این لایه را با آزمون جدا ثابت کنید، نه با امید به اینکه صادرکننده «معمولاً» مخاطب درست می‌گذارد.

## ۱۶.۴ جمع‌بندی

Resource Server در زنجیره فقط Bearer را می‌سنجد، اختیار می‌سازد، و Context همان درخواست را پر می‌کند. صدور و Refresh و رضایت کاربر کار Authorization Server است. `issuer-uri` صادرکننده را قفل می‌کند و مخاطب را باید خودتان به Validator اضافه کنید.

جای این فیلتر در مسیر [java-backend](../java-backend/00-README.md) و ثبت Starter در [spring-boot](../spring-boot/00-README.md) است. فصل بعد وقتی این فیلتر آماده کافی نیست، فیلتر سفارشی را کجا بگذارید تا ۴۰۱ گم نشود.

---

[← قبلی](15-jwt-issue-validate-and-claims.md) | [فهرست](00-README.md) | [بعدی →](17-custom-filters-and-chain-position.md)
