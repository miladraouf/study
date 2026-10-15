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

# دستهٔ معماری و سیستم‌های توزیع‌شده

طراحی سرویس‌ها و ارتباط آن‌ها با ظرفیت سخت‌افزار و مقیاس.

بازگشت به [فهرست کل](../00-README.md).

| مجموعه | خلاصه |
|--------|--------|
| [microservices](microservices/00-README.md) | مرز سرویس، ارتباط، داده، تاب‌آوری و عملیات |
| [backend-capacity](backend-capacity/00-README.md) | RPS/QPS، سایز CPU/RAM و Capacity Planning |

## ترتیب پیشنهادی داخل دسته

1. پیش‌نیاز مفید: [communication-protocols](../network/communication-protocols/00-README.md) و در صورت نیاز [message-brokers](../network/message-brokers/00-README.md)
2. `microservices` برای مدل تجزیه و قراردادها
3. `backend-capacity` برای تبدیل تصمیم معماری به منابع ماشین
