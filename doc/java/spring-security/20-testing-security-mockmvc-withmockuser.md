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

# ۲۰. تست امنیت: MockMvc و WithMockUser

**هدف یادگیری:** با MockMvc و `@WithMockUser` چرخهٔ Authorization را بدون UI تست کنید.

**پیش‌نیاز:** فصل‌های ۱۱–۱۲. تست عمومی → [java-backend فصل ۲۵](../java-backend/25-testing-unit-to-e2e-and-testcontext.md).

**خروجی پایان فصل:** تست ۴۰۱ بدون کاربر و ۴۰۳ بدون Role و ۲۰۰ با Role درست می‌نویسید.

---

## ۲۰.۱ الگو

```java
@mockMvc.perform(get("/admin")).andExpect(status().isUnauthorized());

@WithMockUser(roles = "USER")
// expect 403 on /admin

@WithMockUser(roles = "ADMIN")
// expect 200
```

`@WithMockUser` SecurityContext تست را پر می‌کند؛ JWT واقعی را جایگزین کامل نمی‌کند — برای Jwt جداگانه `jwt()` RequestPostProcessor دارید.

---

## ۲۰.۲ جمع‌بندی

تست امنیت قرارداد Status را قفل می‌کند. فصل بعد سخت‌سازی Production.

---

[← قبلی](19-security-in-microservices-identity-propagation.md) | [فهرست](00-README.md) | [بعدی →](21-production-pitfalls-and-hardening.md)
