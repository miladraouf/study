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

# ۱۶. OAuth2 Resource Server در Spring

**هدف یادگیری:** نقش Resource Server را در برابر Authorization Server بفهمید؛ چرخهٔ اعتبارسنجی Bearer Token در Boot را ببینید.

**پیش‌نیاز:** فصل ۱۵.

**خروجی پایان فصل:** `spring-boot-starter-oauth2-resource-server` را در مدل ذهنی به Filter JWT وصل می‌کنید.

---

## ۱۶.۱ نقش‌ها

| نقش | کار |
|-----|-----|
| Authorization Server | صدور توکن |
| Resource Server | محافظت API با اعتبارسنجی توکن |
| Client | گرفتن توکن و صدا زدن API |

اپلیکیشن بک‌اند شما اغلب Resource Server است.

---

## ۱۶.۲ چرخه در Spring

```text
Bearer Token در Header
  → BearerTokenAuthenticationFilter
  → JwtDecoder (JWK Set از Issuer)
  → تبدیل Claims به Authorities
  → SecurityContext
```

Issuer URI و Audience باید درست تنظیم شوند وگرنه توکن معتبر بیگانه پذیرفته می‌شود.

---

## ۱۶.۳ جمع‌بندی

Resource Server توکن را می‌سازد نه — فقط اعتماد و اعتبارسنجی می‌کند. فصل بعد Filter سفارشی.

---

[← قبلی](15-jwt-issue-validate-and-claims.md) | [فهرست](00-README.md) | [بعدی →](17-custom-filters-and-chain-position.md)
