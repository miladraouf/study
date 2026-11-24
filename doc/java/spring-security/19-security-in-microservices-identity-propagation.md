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

# ۱۹. امنیت در Microservice و انتشار هویت

**هدف یادگیری:** چرخهٔ انتشار هویت بین سرویس‌ها را ببینید؛ Trust مرز را طراحی کنید.

**پیش‌نیاز:** فصل ۱۶. معماری → [microservices](../../architecture/microservices/00-README.md).

**خروجی پایان فصل:** بین ارسال JWT کاربر، Token مبادله‌ای سرویس، و mTLS تمایز می‌گذارید.

---

## ۱۹.۱ الگوهای رایج

```text
Client → Gateway (اعتبارسنجی)
  → سرویس A با Token/User context
  → سرویس B
```

گزینه‌ها: عبور همان JWT، Token تعویض‌شده (Token exchange)، هویت سرویس جدا (client credentials)، mTLS بین سرویس‌ها.

---

## ۱۹.۲ خطرها

- قبول کور Headerهای کاربر از شبکه داخلی بدون احراز
- Secret مشترک بلندمدت در همهٔ سرویس‌ها
- گم شدن Correlation/Trace هنگام انتشار

---

## ۱۹.۳ جمع‌بندی

در توزیع‌شدگی، هر hop یک مرز اعتماد است. فصل بعد تست امنیت.

---

[← قبلی](18-session-fixation-concurrency-and-state.md) | [فهرست](00-README.md) | [بعدی →](20-testing-security-mockmvc-withmockuser.md)
