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

# راهنمای جامع Spring Security؛ از هویت Request تا سطح Expert

این مجموعه عمق تخصصی **امنیت در بک‌اند Spring** است: Authentication (احراز هویت)، Authorization (مجوزدهی)، SecurityFilterChain و مدل‌های Session/JWT/OAuth2. ستون فقرات در [java-backend](../java-backend/00-README.md) چرخه را خلاصه می‌کند؛ اینجا مسیر هویت یک Request را تا `SecurityContext` باز می‌کنیم.

> امنیت در Spring یک «Annotation جادویی» نیست. یک **زنجیرهٔ Filter** است که قبل از Controller اجرا می‌شود، هویت را در `SecurityContext` می‌گذارد، و بعد Authorization تصمیم می‌گیرد اجازه هست یا نه.

## ۱. موضوع در یک نگاه

مسیر هویت یک Request:

```text
HTTP Request
  → SecurityFilterChain (چند Filter به‌ترتیب)
  → Authentication (کیست؟)
  → SecurityContextHolder
  → Authorization (اجازه دارد؟)
  → ادامه به DispatcherServlet / رد با 401/403
```

سه پرسش قبل از هر تصمیم Security:

- **Authentication کجا انجام می‌شود و نتیجه کجا ذخیره می‌شود؟**
- **Authorization روی URL است، روی متد، یا هر دو؟**
- **State کجاست: Session سمت سرور، Token سمت کلاینت، یا هر دو؟**

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- واژگان: Principal، Credential، Authority، Role؛
- SecurityFilterChain و ترتیب Filterها؛
- فرم لاگین، HTTP Basic، Token-based؛
- `UserDetailsService`، Password Encoder؛
- Method Security و Expressionها؛
- CSRF، CORS در مرز API؛
- JWT و OAuth2 Resource Server در حد عملی بک‌اند؛
- تست امنیت و دام‌های Production؛
- آزمایشگاه، واژه‌نامه و چک‌لیست.

عمداً خارج (ارجاع):

- رمزنگاری ریاضی عمیق → [cryptography](../../security/cryptography/00-README.md)؛
- جزئیات MVC و Bootstrap → [spring-boot](../spring-boot/00-README.md)؛
- طراحی کامل IdP سازمانی / Keycloak از صفر به‌عنوان محصول؛
- Exploit، Bypass، یا دور زدن کنترل دسترسی.

پیش‌فرض مخاطب: Spring Boot Web روزمره + فهم HTTP Cookie/Header.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations

1. [Authentication در برابر Authorization](01-authentication-vs-authorization.md)
2. [Principal، Authority و مدل ذهنی هویت](02-principal-authority-and-identity-model.md)
3. [SecurityFilterChain از دید Request](03-securityfilterchain-from-request-view.md)
4. [SecurityContext و SecurityContextHolder](04-securitycontext-and-holder.md)
5. [۴۰۱ در برابر ۴۰۳ و قرارداد خطا](05-401-vs-403-and-error-contract.md)

خروجی این سطح: تفاوت کیستی و مجوز را دقیق می‌گویید و می‌دانید Context روی کدام Thread است.

### سطح دوم: Daily Use

6. [پیکربندی پایه با `SecurityFilterChain` Bean](06-basic-securityfilterchain-config.md)
7. [فرم لاگین، Logout و Session](07-form-login-logout-and-session.md)
8. [HTTP Basic و API ساده](08-http-basic-and-simple-apis.md)
9. [`UserDetailsService` و ذخیرهٔ کاربر](09-userdetailsservice-and-user-store.md)
10. [Password Encoder و چرخهٔ رمز](10-password-encoder-lifecycle.md)
11. [مجوز URL و Role/Authority روزمره](11-url-authorization-roles-authorities.md)

خروجی این سطح: یک API را با Session یا Basic قفل می‌کنید و کاربر را از Store بارگذاری می‌کنید.

### سطح سوم: Intermediate

12. [Method Security و `@PreAuthorize`](12-method-security-and-preauthorize.md)
13. [CSRF: کی لازم است و چرخهٔ Token](13-csrf-when-and-token-lifecycle.md)
14. [CORS در مرز مرورگر و API](14-cors-browser-api-boundary.md)
15. [JWT: صدور، اعتبارسنجی و Claims](15-jwt-issue-validate-and-claims.md)
16. [OAuth2 Resource Server در Spring](16-oauth2-resource-server.md)
17. [Filter سفارشی و جای درست در Chain](17-custom-filters-and-chain-position.md)

خروجی این سطح: بین Session و JWT انتخاب می‌کنید، CSRF/CORS را درست می‌گذارید، و Filter سفارشی را در جای امن درج می‌کنید.

### سطح چهارم: Advanced و Expert

18. [Session Fixation، Concurrent Session و State](18-session-fixation-concurrency-and-state.md)
19. [امنیت در Microservice و انتشار هویت](19-security-in-microservices-identity-propagation.md)
20. [تست امنیت: MockMvc و `@WithMockUser`](20-testing-security-mockmvc-withmockuser.md)
21. [دام‌های Production و سخت‌سازی](21-production-pitfalls-and-hardening.md)
22. [آزمایشگاه عملی و پروژه‌های Expert](22-hands-on-labs-and-expert-projects.md)
23. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](23-reference-glossary-and-checklists.md)

خروجی این سطح: هویت را بین سرویس‌ها طراحی می‌کنید، تست امنیتی می‌نویسید، و پیکربندی Production را سخت می‌کنید.

## ۴. نحوهٔ استفاده

1. مفاهیم پایه مبهم است: ۱ تا ۵.
2. قفل کردن API روزمره: ۶ تا ۱۱.
3. JWT/OAuth2 و Method Security: ۱۲ تا ۱۷.
4. همراهی با ستون فقرات: فصل ۲۶ در [java-backend](../java-backend/00-README.md).

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا |
|--------|-----|
| ستون فقرات بک‌اند | [java-backend](../java-backend/00-README.md) |
| Filter در MVC | [spring-boot](../spring-boot/00-README.md) |
| رمزنگاری کاربردی | [cryptography](../../security/cryptography/00-README.md) |
| Microservices | [microservices](../../architecture/microservices/00-README.md) |

## ۶. محیط پیشنهادی

- JDK 17 یا ۲۱+
- Spring Boot 3.x با `spring-boot-starter-security`
- برای JWT: `spring-boot-starter-oauth2-resource-server` یا کتابخانهٔ JWT هم‌تراز نسخه
- ابزار تست: MockMvc + Security Test
