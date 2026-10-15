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

# دستهٔ امنیت و رمزنگاری

مفاهیم و ابزارهای کاربردی برای محافظت از داده و انتقال امن.

بازگشت به [فهرست کل](../00-README.md).

| مجموعه | خلاصه |
|--------|--------|
| [cryptography](cryptography/00-README.md) | Hash، رمز متقارن/نامتقارن، TLS و محدودیت‌ها |
| [base64](base64/00-README.md) | Encoding (نه رمزنگاری) و کاربردهای روزمره |

## ترتیب پیشنهادی داخل دسته

1. `base64` اگر فقط Encoding را اشتباه با Encryption قاطی می‌کنید
2. `cryptography` برای مسیر کامل کاربردی
3. مکمل شبکه: فصل‌های TLS در [communication-protocols](../network/communication-protocols/00-README.md)
