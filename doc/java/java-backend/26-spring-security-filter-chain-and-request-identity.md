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

# ۲۶. Spring Security Filter Chain و هویت Request

**هدف یادگیری:** مسیر هویت یک Request را از SecurityFilterChain تا `SecurityContext` ببینید؛ Authentication را از Authorization جدا کنید.

**پیش‌نیاز:** فصل‌های ۱۱ و ۱۴. عمق → [spring-security](../spring-security/00-README.md).

**خروجی پایان فصل:** می‌گویید ۴۰۱ و ۴۰۳ کی رخ می‌دهد و Context روی کدام Thread است.

---

## ۲۶.۱ جای امنیت در مسیر

```text
HTTP Request
  → SecurityFilterChain (قبل از Controller)
  → Authentication (کیست؟)
  → ذخیره در SecurityContextHolder
  → Authorization (اجازه؟)
  → ادامه یا 401/403
```

---

## ۲۶.۲ Authentication در برابر Authorization

| | سؤال | شکست رایج |
|--|------|------------|
| Authentication | کیستی ثابت شد؟ | ۴۰۱ Unauthorized |
| Authorization | اجازهٔ این عمل؟ | ۴۰۳ Forbidden |

بدون Authentication موفق، معمولاً به Authorization نقش‌دار نمی‌رسید.

---

## ۲۶.۳ SecurityContext Lifecycle

```text
Filter هویت را می‌سازد
  → SecurityContextHolder (پیش‌فرض ThreadLocal)
  → Controller/Service با Principal کار می‌کند
  → پاک‌سازی در پایان Request (حیاتی برای Pool)
```

نشت Context بین درخواست‌ها = باگ امنیتی جدی.

---

## ۲۶.۴ Session در برابر Token

- Session: سرور State نگه می‌دارد؛ Cookie پیوند
- JWT/OAuth2 Resource Server: اعتبار Token در هر Request؛ State کمتر روی سرور API

انتخاب، چرخهٔ Logout و Revocation را عوض می‌کند — جزئیات در مجموعهٔ security.

---

## ۲۶.۵ جمع‌بندی

امنیت یک Filter Chain است نه یک Annotation تنها. فصل بعد الگوهای مرزی Idempotency و Outbox.

---

[← قبلی](25-testing-unit-to-e2e-and-testcontext.md) | [فهرست](00-README.md) | [بعدی →](27-idempotency-retry-and-outbox.md)
