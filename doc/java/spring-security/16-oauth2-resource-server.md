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

**هدف یادگیری:** سه نقش OAuth2 را جدا کنید و ببینید Spring Boot چطور Bearer Token (توکن حامل) را در SecurityFilterChain به `Authentication` تبدیل می‌کند، بدون آنکه خودِ سرویس صادرکننده باشد.

**پیش‌نیاز:** Claim و اعتبارسنجی در [فصل ۱۵](15-jwt-issue-validate-and-claims.md). تفاوت ۴۰۱ و ۴۰۳ در [فصل ۵](05-401-vs-403-and-error-contract.md).

**خروجی پایان فصل:** یک API را به‌عنوان Resource Server با `issuer-uri` توصیف می‌کنید و می‌گویید Scope چطور Authority می‌شود.

---

## ۱۶.۱ سه نقش، سه اعتماد

| نقش | کار | در برنامهٔ شما معمولاً |
|-----|-----|-------------------------|
| Authorization Server | احراز کاربر و صدور Access Token | Keycloak، Entra، یا سرویس هویت جدا |
| Client | گرفتن توکن و صدا زدن API | SPA، موبایل، یا سرویس دیگر |
| Resource Server | پذیرش یا رد توکن و اجرای API | همین Spring Boot |

Resource Server رمز کاربر را نمی‌بیند و نباید کلید خصوصی صدور را داشته باشد. اعتمادش به Issuer (صادرکننده) و کلیدهای عمومی JWKS است. اگر هر دو نقش را در یک فرایند قاطی کنید، نشت یک Secret هم صدور را خراب می‌کند هم API را.

توکن مات (opaque) به‌جای JWT با Introspection (پرس‌وجو از صادرکننده) اعتبارسنجی می‌شود. چرخهٔ Filter همان است؛ فقط به‌جای `JwtDecoder` یک سرویس بازبینی صدا می‌شود. این فصل روی JWT تمرکز دارد.

---

## ۱۶.۲ چرخه داخل Chain

وابستگی: `spring-boot-starter-oauth2-resource-server`.

```text
GET /api/orders
  Authorization: Bearer eyJ...
  → SecurityContextHolderFilter (در STATELESS چیزی از Session نیست)
  → BearerTokenAuthenticationFilter
  → JwtDecoder: امضا از JWKS، iss، زمان، aud اگر پیکربندی شده باشد
  → JwtAuthenticationConverter: Claimها به GrantedAuthority
  → SecurityContextHolder
  → AuthorizationFilter (authenticated یا SCOPE)
  → Controller
  → پاک شدن Context
```

`BearerTokenAuthenticationFilter` قبل از Basic می‌نشیند (فصل ۳). توکن خراب را خودش به Entry Point می‌دهد و نتیجه ۴۰۱ با `WWW-Authenticate: Bearer` است. توکن سالم که قانون URL را رد کند ۴۰۳ است.

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          issuer-uri: https://auth.example.com/realms/shop
```

`issuer-uri` آدرس متادیتا را می‌گیرد، JWKS را پیدا می‌کند، و `iss` را به همان مقدار قفل می‌کند. فقط `jwk-set-uri` بدون قفل Issuer یعنی هر توکنی که با آن کلیدها امضا شده ممکن است قبول شود، حتی اگر برای دنیا دیگری صادر شده باشد.

---

## ۱۶.۳ پیکربندی Chain

```java
@Bean
SecurityFilterChain api(HttpSecurity http) throws Exception {
    http
        .csrf(csrf -> csrf.disable())
        .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
        .authorizeHttpRequests(auth -> auth
            .requestMatchers(HttpMethod.GET, "/actuator/health").permitAll()
            .requestMatchers("/api/**").authenticated()
            .anyRequest().denyAll())
        .oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()));
    return http.build();
}
```

CSRF اینجا خاموش است چون هویت در Cookie نشست نیست (فصل ۱۳). اگر همان فرایند صفحهٔ فرم هم سرو می‌کند، Chain دوم با `securityMatcher` جدا بسازید؛ این خاموشی را سراسری نکنید (فصل ۶).

Audience را صریح کنید. Decoder پیش‌فرض Boot همهٔ `aud`ها را برای شما مردود نمی‌کند مگر Validator اضافه شود. یک `JwtDecoder` بسازید که `JwtValidators.createDefaultWithIssuer(...)` را با بررسی `aud` ترکیب کند و فقط مخاطب `orders-api` را بپذیرد. بدون این قدم، توکن معتبرِ سرویس همسایه به API شما هم می‌رسد.

---

## ۱۶.۴ از Claim تا Authority

مبدل پیش‌فرض، Claim به نام `scope` یا `scp` را با پیشوند `SCOPE_` به Authority تبدیل می‌کند. `hasAuthority("SCOPE_orders.read")` با همان جور درمی‌آید. `hasRole` این رشته را Role حساب نمی‌کند.

اگر صادرکننده نقش را در `roles` می‌فرستد، مبدل را عوض کنید:

```java
JwtGrantedAuthoritiesConverter scopes = new JwtGrantedAuthoritiesConverter();
JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
converter.setJwtGrantedAuthoritiesConverter(jwt -> {
    Collection<GrantedAuthority> authorities = new ArrayList<>(scopes.convert(jwt));
    List<String> roles = jwt.getClaimAsStringList("roles");
    if (roles != null) {
        roles.forEach(role -> authorities.add(
            new SimpleGrantedAuthority("ROLE_" + role)));
    }
    return authorities;
});
```

بعد `http.oauth2ResourceServer(o -> o.jwt(j -> j.jwtAuthenticationConverter(converter)))`. پیشوند را یک‌بار این‌جا بگذارید، نه هم این‌جا و هم در `hasRole`.

Principal پیش‌فرض خودِ `Jwt` است و `getName()` از `sub` می‌آید. Controller شناسه را از Context بگیرد، نه از فیلد JSON بدنه.

`UserDetailsService` روی هر Request لازم نیست. اگر باید قفل‌بودن حساب همان لحظه اثر کند، یا عمر توکن را کوتاه کنید، یا بعد از Decode یک بررسی سبک وضعیت انجام دهید. بار کردن کامل ORM داخل Filter، تأخیر و وابستگی را به هر فراخوانی اضافه می‌کند.

---

## ۱۶.۵ دام‌های رایج

- استفاده از Resource Server به‌جای سرور ورود مرورگر، بدون Client و بدون صفحهٔ رضایت. این Starter توکن صادر نمی‌کند.
- `permitAll` روی `/api/**` قبل از قانون Scope؛ اولین Match برنده است (فصل ۱۱).
- قبول توکن از Query String. توکن وارد لاگ دسترسی و تاریخچهٔ مرورگر می‌شود. فقط Header.
- کش نکردن JWKS و کوبیدن به Issuer روی هر Request، یا برعکس کش ابدی بعد از چرخش کلید.
- تست با `@WithMockUser` و فراموشی اینکه Decoder در تولید `aud` را چک می‌کند ولی تست نه (فصل ۲۰).

---

## ۱۶.۶ آزمایش فکری

سرویس صورتحساب `issuer-uri` درست دارد. توکنی با `scope=orders.read` و `aud=orders-api` می‌رسد. قانون URL می‌گوید `SCOPE_billing.read`.

1. Decoder رد می‌کند یا Converter؟
2. Status چیست؟
3. اگر `aud` را هنوز چک نمی‌کنید، کدام لایه هنوز باز است؟

پاسخ نمونه: ۱ هیچ‌کدام به‌خاطر Scope؛ امضا اگر درست باشد Authentication موفق است و AuthorizationFilter رد می‌کند. ۲ باید ۴۰۳ باشد. ۳ مخاطب هنوز باز است؛ توکن سفارش نباید وارد صورتحساب شود حتی اگر کسی Scope را هم درست بگذارد.

---

## ۱۶.۷ جمع‌بندی

Resource Server در Chain فقط Bearer را می‌سنجد، Authority می‌سازد، و Context همان Request را پر می‌کند. صدور، Refresh، و رضایت کاربر کار Authorization Server است.

جای این فیلتر در مسیر [java-backend](../java-backend/00-README.md) و ثبت Starter در [spring-boot](../spring-boot/00-README.md) است. فصل بعد وقتی این فیلتر آماده کافی نیست، Filter سفارشی را کجا بگذارید.

---

[← قبلی](15-jwt-issue-validate-and-claims.md) | [فهرست](00-README.md) | [بعدی →](17-custom-filters-and-chain-position.md)
