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

# ۲۰. تست امنیت: MockMvc و `@WithMockUser`

**هدف یادگیری:** SecurityFilterChain را بدون مرورگر تمرین کنید. تفاوت Context مصنوعی، کاربر واقعی از `UserDetailsService`، و JWT آزمایشی را بدانید تا تست سبز، تولید را دروغین امن نکند.

**پیش‌نیاز:** قانون URL در [فصل ۱۱](11-url-authorization-roles-authorities.md)، متد در [فصل ۱۲](12-method-security-and-preauthorize.md)، و قرارداد Status در [فصل ۵](05-401-vs-403-and-error-contract.md). لایهٔ تست در [java-backend](../java-backend/25-testing-unit-to-e2e-and-testcontext.md).

**خروجی پایان فصل:** برای `GET /api/orders` سه تست می‌نویسید: بدون هویت ۴۰۱، با اختیار کم ۴۰۳، با Scope درست ۲۰۰، و می‌دانید `@WithMockUser(roles = "USER")` چرا این قرارداد را ثابت نمی‌کند.

---

## ۲۰.۱ اگر پیکربندی تولید وارد نشود، سبز بودن دربارهٔ زنجیره حرف نمی‌زند

`@WebMvcTest` فقط لایهٔ وب را می‌سازد. اگر `SecurityConfig` را `@Import` نکنید، یا امنیت خاموش است یا پیکربندی پیش‌فرض دیگری است. تست ۲۰۰ آن‌گاه دربارهٔ تولید حرف نمی‌زند. `spring-security-test` پس‌پردازنده‌های `user` و `httpBasic` و `csrf` و `jwt` را می‌آورد. MockMvc از همان `DelegatingFilterProxy` رد می‌شود و `AuthorizationFilter` واقعاً اجرا می‌شود. صدای مستقیم متد کنترلر زنجیره و اغلب `@PreAuthorize` را دور می‌زند. `spring.security.enabled=false` در تست سراسری همه را از زنجیره کور می‌کند. بعد از هر تستی که قفسه را دستی پر می‌کنید، Context را پاک کنید تا ترتیب تست‌ها به هم دروغ نگوید.

`@WithMockUser` یک Authentication تستی می‌گذارد و `UserDetailsService` و رمز را صدا نمی‌زند. برای قانون نقش مناسب است، برای چرخهٔ رمز نه. `roles = "ADMIN"` خودش `ROLE_ADMIN` می‌سازد. اگر تولید با `hasAuthority("invoice:approve")` قفل شده، نقش ADMIN تست را سبز می‌کند بدون آنکه آن اختیار وجود داشته باشد. همان رشتهٔ تولید را در `authorities` بگذارید. مهمان روی مسیر محافظت‌شده معمولاً ۴۰۱ است نه ۴۰۳. `@WithAnonymousUser` ناشناس صریح است. `@WithUserDetails("ada")` مخزن زمینه را صدا می‌زند و Bean مخزن باید در Context تست باشد. این یکی بارگذاری کاربر را می‌سنجد، نه امضای JWT را. Annotation بدون شنوندهٔ اسپرینگ، روی تست واحدی که MockMvc ندارد، Service را وارد Context نمی‌کند.

## ۲۰.۲ توکن تست و Basic هر کدام بخش دیگری از چرخه را می‌پوشانند

POST روی زنجیره‌ای که CSRF روشن است، بدون توکن ۴۰۳ می‌گیرد و شما فکر می‌کنید نقش خراب است. `with(csrf())` توکن تست را می‌گذارد. آن ۴۰۳ را به‌نام نقش نام‌گذاری نکنید. `httpBasic("ada", "secret")` فیلتر واقعی را لمس می‌کند و اگر کاربر در Context باشد `DaoAuthenticationProvider` هم اجرا می‌شود. رمز غلط باید ۴۰۱ باشد. `jwt()` با `subject("42")` و Claim برابر `orders.read` امضا و `issuer-uri` واقعی را دور می‌زند و مبدل و مجوز را تست می‌کند. یک تست جدا باید Decoder را با توکن منقضی یا `aud` غلط تغذیه کند، وگرنه فصل ۱۶ بدون آزمون می‌ماند. `@WithMockUser` به‌تنهایی وجود `oauth2ResourceServer` را ثابت نمی‌کند. رمز تست محلی باشد و اگر کلاس رمزگذار را می‌سنجید، روشن‌بودنش در نام تست معلوم باشد نه در گیت به‌عنوان رمز محصول.

`@PreAuthorize` فقط اگر `@EnableMethodSecurity` وارد Context شده باشد و صدا از بیرون Bean بیاید فعال است. `@WebMvcTest` که کنترلر را از بیرون صدا بزند پروکسی را می‌بیند. `orderService.cancel()` روی کلاس واقعی بدون Spring، Annotation را اجرا نمی‌کند و ۲۰۰ دروغین می‌دهد. برای مالکیت، کاربر ada و شناسهٔ آرگومان را یک‌بار مجاز و یک‌بار رد جفت کنید. اگر فقط مسیر شاد باشد، عبارت `or` می‌تواند همیشه true بماند و تست نفهمد.

## ۲۰.۳ چه چیزی هنوز محیط واقعی می‌خواهد

ترتیب چند زنجیره و `securityMatcher` را با URL هر زنجیره در MockMvc می‌سنجید. چرخش JWKS و شبکهٔ صادرکننده تست یکپارچهٔ کم‌تعداد با سرور کلید آزمایشی می‌خواهد. پرچم Secure پشت پروکسی محیط نزدیک تولید می‌خواهد. تثبیت نشست مقایسهٔ `Set-Cookie` قبل و بعد ورود است. نشت رمز در لاگ بازبینی لاگ همان تست یکپارچه است. این تست‌ها را `@Disabled` نکنید تا فعلاً سبز بماند. همان سه Status رگرسیون `permitAll` تصادفی را می‌گیرد.

تولید `hasAuthority("SCOPE_orders.read")` دارد و تست با `@WithMockUser(roles = "USER")` روی `@WebMvcTest` بدون Import پیکربندی، ۲۰۰ گرفته است. دو دلیل آن را بی‌اعتبار می‌کند. زنجیرهٔ تولید لود نشده و اختیار تست از جنس نقش است نه Scope. جایگزین، Import پیکربندی واقعی است به‌علاوهٔ `jwt()` با Claim برابر `orders.read`، و یک مورد بدون آن Claim که ۴۰۳ باشد. برای توکن منقضی یک آزمون Decoder یا فیلتر جدا انتظار ۴۰۱ دارد، جدا از کاربر مصنوعی.

## ۲۰.۴ جمع‌بندی

MockMvc همان SecurityFilterChain را لمس می‌کند اگر پیکربندی تولید را وارد کنید. `@WithMockUser` مجوز را مصنوعی می‌سازد. `httpBasic` و `jwt()` بخش دیگری از چرخه را می‌پوشانند. سه Status را برای هر مسیر حساس سفارش قفل کنید.

جای این تست در هرم [java-backend](../java-backend/00-README.md) است و بالا آمدن MVC در [spring-boot](../spring-boot/00-README.md). فصل بعد همین شکاف‌ها را روی محیط واقعی جمع می‌کند.

---

[← قبلی](19-security-in-microservices-identity-propagation.md) | [فهرست](00-README.md) | [بعدی →](21-production-pitfalls-and-hardening.md)
