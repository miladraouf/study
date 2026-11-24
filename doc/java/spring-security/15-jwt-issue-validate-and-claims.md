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

# ۱۵. JWT: صدور، اعتبارسنجی و Claims

**هدف یادگیری:** چرخهٔ JWT از Issue تا Validate را ببینید؛ نقش Claims و امضا را بدانید.

**پیش‌نیاز:** فصل‌های ۴ و ۸.

**خروجی پایان فصل:** می‌گویید کدام بخش JWT امضا می‌شود و انقضا کجا چک می‌شود.

---

## ۱۵.۱ ساختار

```text
Header.Payload.Signature
```

Payload شامل Claims است (`sub`, `exp`, `roles`, …). امضا یکپارچگی را تضمین می‌کند نه محرمانگی (مگر JWE).

---

## ۱۵.۲ چرخه

```text
Issuer توکن می‌سازد و امضا می‌کند
  → Client در Authorization: Bearer می‌فرستد
  → Resource Server امضا و exp و issuer را چک می‌کند
  → SecurityContext از Claims پر می‌شود
```

لغو قبل از exp نیاز به Blocklist/نسخه‌کوتاه/ introspection دارد — JWT به‌تنهایی Logout فوری سخت است.

---

## ۱۵.۳ جمع‌بندی

JWT حمل Claims امضاشده است. فصل بعد ادغام OAuth2 Resource Server.

---

[← قبلی](14-cors-browser-api-boundary.md) | [فهرست](00-README.md) | [بعدی →](16-oauth2-resource-server.md)
