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

# ۱۸. Session Fixation، Concurrent Session و State

**هدف یادگیری:** حمله‌های مبتنی بر Session Id و کنترل نشست هم‌زمان را بفهمید.

**پیش‌نیاز:** فصل ۷.

**خروجی پایان فصل:** می‌گویید بعد از لاگین چرا Session Id باید عوض شود.

---

## ۱۸.۱ Session Fixation

مهاجم Session Id از‌پیش‌دانسته به قربانی می‌دهد؛ بعد از لاگین همان Id معتبر می‌ماند مگر Migration.

چرخهٔ دفاع: لاگین موفق → تغییر Session Id → Invalidate قبلی.

---

## ۱۸.۲ Concurrent Session

محدود کردن تعداد نشست فعال per user: لاگین جدید قدیمی را بیرون می‌کند یا رد می‌شود. نیاز به Registry نشست دارد.

---

## ۱۸.۳ جمع‌بندی

State سمت سرور قدرت و مسئولیت می‌آورد. فصل بعد انتشار هویت در Microservice.

---

[← قبلی](17-custom-filters-and-chain-position.md) | [فهرست](00-README.md) | [بعدی →](19-security-in-microservices-identity-propagation.md)
