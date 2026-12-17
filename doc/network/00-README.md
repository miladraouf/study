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

# دستهٔ شبکه و ارتباط

از مدل سخت‌افزار و Packet تا پروتکل‌های کاربردی، Message Broker و SSH.

بازگشت به [فهرست کل](../00-README.md).

| مجموعه | خلاصه |
|--------|--------|
| [computers-networks](computers-networks/00-README.md) | CPU/RAM، شبکه، اینترنت و فرمان‌های روزمره |
| [communication-protocols](communication-protocols/00-README.md) | TCP/UDP، HTTP، TLS، gRPC و انتخاب پروتکل |
| [grpc](grpc/00-README.md) | gRPC از عادت REST تا قرارداد، مهلت و لبه |
| [message-brokers](message-brokers/00-README.md) | Queue، Pub/Sub، Kafka، RabbitMQ و EDA |
| [ssh](ssh/00-README.md) | دسترسی امن، Tunnel و عملیات SSH |

## ترتیب پیشنهادی داخل دسته

1. `computers-networks` اگر مبانی ماشین/شبکه ضعیف است
2. `communication-protocols` برای لایهٔ Application
3. `grpc` اگر فقط REST بلد هستید و تماس داخلی را می‌خواهید عمیق ببینید
4. `message-brokers` وقتی ارتباط Async نیاز است
5. `ssh` برای دسترسی عملیاتی به سرور
