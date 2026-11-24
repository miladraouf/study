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

**هدف یادگیری:** SecurityFilterChain را بدون مرورگر تمرین کنید. تفاوت «Context مصنوعی»، «کاربر واقعی از `UserDetailsService`»، و «JWT آزمایشی» را بدانید تا تست سبز، تولید را دروغین امن نکند.

**پیش‌نیاز:** قانون URL در [فصل ۱۱](11-url-authorization-roles-authorities.md)، متد در [فصل ۱۲](12-method-security-and-preauthorize.md)، و قرارداد Status در [فصل ۵](05-401-vs-403-and-error-contract.md). لایهٔ تست در [java-backend](../java-backend/25-testing-unit-to-e2e-and-testcontext.md).

**خروجی پایان فصل:** سه تست می‌نویسید: بدون هویت ۴۰۱، با نقش کم ۴۰۳، با نقش درست ۲۰۰، و می‌دانید CSRF و JWT کجا اضافه می‌شوند.

---

## ۲۰.۱ چه چیزی را واقعاً بالا می‌آورید

`@WebMvcTest` فقط لایهٔ وب را می‌سازد. اگر کلاس `SecurityFilterChain` را `@Import` نکنید، یا امنیت خاموش است یا پیکربندی پیش‌فرض دیگری است. تست سبز آنگاه دربارهٔ تولید حرف نمی‌زند.

```java
@WebMvcTest(OrderController.class)
@Import(SecurityConfig.class)
class OrderSecurityTest {
    @Autowired MockMvc mockMvc;
}
```

وابستگی `spring-security-test` پست‌پردازنده‌های `user`، `httpBasic`، `csrf` و `jwt` را می‌آورد. MockMvc از همان `DelegatingFilterProxy` رد می‌شود؛ پس `AuthorizationFilter` واقعاً اجرا می‌شود. این با تست واحدی که متد Controller را مستقیم صدا می‌زند فرق دارد؛ صدای مستقیم، Chain و اغلب `@PreAuthorize` را دور می‌زند.

بعد از هر تستی که Holder را دستی پر می‌کنید، Context را پاک کنید تا ترتیب تست‌ها به هم دروغ نگویند (فصل ۴).

---

## ۲۰.۲ `@WithMockUser` یعنی Authentication آماده

این Annotation یک `Authentication` تستی در Holder می‌گذارد و `UserDetailsService` و رمز را صدا نمی‌زند. برای قانون Role مناسب است، برای چرخهٔ رمز نه.

```java
@Test
void anonymousIs401() throws Exception {
    mockMvc.perform(get("/api/orders"))
        .andExpect(status().isUnauthorized());
}

@Test
@WithMockUser(roles = "USER")
void userIs403OnAdmin() throws Exception {
    mockMvc.perform(get("/admin/reports"))
        .andExpect(status().isForbidden());
}

@Test
@WithMockUser(username = "ada", roles = "ADMIN")
void adminIsOk() throws Exception {
    mockMvc.perform(get("/admin/reports"))
        .andExpect(status().isOk());
}
```

`roles = "ADMIN"` خودش `ROLE_ADMIN` می‌سازد. اگر تولید با `hasAuthority("invoice:approve")` قفل شده، نقش ADMIN تست را سبز می‌کند بدون اینکه آن Authority وجود داشته باشد. همان رشتهٔ تولید را بگذارید: `authorities = "invoice:approve"`.

`@WithAnonymousUser` کاربر ناشناس صریح است. `@WithUserDetails("ada")` برخلاف Mock، `UserDetailsService` زمینه را صدا می‌زند؛ برای این باید Bean مخزن در Context تست باشد. این یکی چرخهٔ بارگذاری کاربر را می‌سنجد، نه امضای JWT را.

---

## ۲۰.۳ CSRF، Basic و JWT در Request

تست POST روی Chainی که CSRF روشن است بدون توکن ۴۰۳ می‌گیرد و شما فکر می‌کنید Role خراب است. توکن تست را با پست‌پردازنده بگذارید:

```java
mockMvc.perform(post("/orders").with(csrf()).contentType(MediaType.APPLICATION_JSON).content("{}"))
    .andExpect(status().isUnauthorized());
```

Basic واقعیِ فیلتر، نه کاربر مصنوعی:

```java
mockMvc.perform(get("/api/orders").with(httpBasic("ada", "secret")))
    .andExpect(status().isOk());
```

این مسیر `DaoAuthenticationProvider` را هم لمس می‌کند، به شرطی که کاربر در Context باشد. رمز غلط باید ۴۰۱ باشد.

برای Resource Server:

```java
mockMvc.perform(get("/api/orders").with(jwt().jwt(token -> token
        .subject("42")
        .claim("scope", "orders.read"))))
    .andExpect(status().isOk());
```

`jwt()` امضا و `issuer-uri` واقعی را دور می‌زند و Converter و Authorization را تست می‌کند. یک تست جدا باید Decoder را با توکن منقضی یا `aud` غلط تغذیه کند، وگرنه فصل ۱۶ بدون آزمون می‌ماند. `@WithMockUser` به‌تنهایی وجود `oauth2ResourceServer` را ثابت نمی‌کند.

---

## ۲۰.۴ Method Security در تست

`@PreAuthorize` فقط اگر `@EnableMethodSecurity` در Context ایمپورت‌شده باشد و صدا از بیرون Bean بیاید فعال است. `@WebMvcTest` که Controller را از بیرون صدا بزند این پروکسی را می‌بیند. تستی که `orderService.cancel()` را روی کلاس واقعیِ بدون Spring صدا بزند، Annotation را اصلاً اجرا نمی‌کند و ۲۰۰ دروغین می‌دهد.

برای مالکیت رکورد، کاربر `ada` و شناسهٔ آرگومان را جفت کنید. یک مورد اجازه و یک مورد رد. اگر فقط مسیر شاد را بنویسید، قانون `or #id == ...` می‌تواند همیشه true بماند و تست نفهمد.

---

## ۲۰.۵ چه چیزی را MockMvc جایگزین نمی‌کند

| موضوع | تست مناسب‌تر |
|--------|----------------|
| ترتیب چند Chain و `securityMatcher` | MockMvc با URLهای هر Chain |
| چرخش JWKS و شبکهٔ Issuer | تست یکپارچه با سرور کلید آزمایشی، کم‌تعداد |
| Cookie پرچم Secure پشت پروکسی | محیط نزدیک تولید |
| Session fixation (تغییر شناسه) | مقایسهٔ `Set-Cookie` قبل و بعد لاگین |
| نشت رمز در لاگ | بازبینی لاگ تست یکپارچه |

تست امنیت را `@Disabled` نکنید تا «فعلاً سبز بماند». همان سه Status، رگرسیون `permitAll` تصادفی را می‌گیرد؛ این شایع‌ترین شکست پیکربندی است (فصل ۱۱ و ۲۱).

---

## ۲۰.۶ دام‌های رایج

- `spring.security.enabled=false` در `src/test` به‌صورت سراسری. همهٔ تست‌ها از Chain کور می‌شوند.
- انتظار ۴۰۳ برای کاربر مهمان. مهمان روی مسیر محافظت‌شده معمولاً ۴۰۱ است (فصل ۵).
- فراموش کردن `csrf()` و نام‌گذاری اشتباه تست به‌نام Role.
- `@WithMockUser` روی متد تستی که اصلاً MockMvc ندارد و بعد تعجب از اینکه Service در تست واحد Context را نمی‌بیند. Annotation به شنوندهٔ اسپرینگ نیاز دارد.
- دادهٔ تست با رمز روشن در Git اگر همان کلاس را برای آزمایش رمزگذار استفاده می‌کنید. رمز تست محلی باشد و ضعیف‌بودنش در نام تست معلوم باشد.

---

## ۲۰.۷ آزمایش فکری

تولید `hasAuthority("SCOPE_orders.read")` دارد. تست با `@WithMockUser(roles = "USER")` روی `@WebMvcTest` بدون `@Import(SecurityConfig.class)` وضعیت ۲۰۰ گرفته است.

1. کدام دو دلیل این ۲۰۰ را بی‌اعتبار می‌کند؟
2. کدام دو ابزار را جایگزین می‌کنید؟
3. برای توکن منقضی چه Assertی اضافه است؟

پاسخ نمونه: ۱ Chain تولید اصلاً لود نشده و Authority تست از جنس Role است نه Scope؛ ۲ `@Import` پیکربندی واقعی به‌علاوهٔ `jwt()` با Claim برابر `orders.read`، و یک مورد بدون آن Claim که ۴۰۳ باشد؛ ۳ یک آزمون Decoder یا فیلتر که Bearer منقضی را ۴۰۱ انتظار دارد، جدا از Mock کاربر.

---

## ۲۰.۸ جمع‌بندی

MockMvc همان SecurityFilterChain را لمس می‌کند اگر پیکربندی تولید را وارد کنید. `@WithMockUser` مجوز را مصنوعی می‌سازد؛ `httpBasic` و `jwt()` هر کدام بخش دیگری از چرخه را می‌پوشانند. سه Status را برای هر مسیر حساس قفل کنید.

جای این تست در هرم [java-backend](../java-backend/00-README.md) است و بالا آمدن MVC در [spring-boot](../spring-boot/00-README.md). فصل بعد همین شکاف‌ها را روی محیط واقعی جمع می‌کند.

---

[← قبلی](19-security-in-microservices-identity-propagation.md) | [فهرست](00-README.md) | [بعدی →](21-production-pitfalls-and-hardening.md)
