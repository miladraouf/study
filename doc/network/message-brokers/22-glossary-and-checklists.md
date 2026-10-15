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

# ۲۲. واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** یک مرجع فشرده برای مرور سریع و کار روزانه داشته باشید.

**پیش‌نیاز:** بهتر است مسیر اصلی فصل‌ها را یک‌بار خوانده باشید.

**خروجی پایان فصل:** بتوانید با واژه‌نامه حرف بزنید و قبل از Release چک‌لیست را تیک بزنید.

**قبلی:** [آزمایش‌های دست‌به‌کیبورد](21-hands-on-labs.md) | **بعدی:** [فهرست مجموعه](00-README.md)

---

## ۲۲.۱ واژه‌نامه فشرده

| واژه | معنی کوتاه |
|------|------------|
| Message Broker | واسطهٔ حمل و تحویل پیام بین سرویس‌ها |
| Producer / Publisher | فرستندهٔ پیام |
| Consumer / Subscriber | گیرنده و پردازش‌کننده |
| Queue | صف کار؛ معمولاً هر پیام یک پردازش‌کننده |
| Topic | کانال موضوعی / جریان رویداد |
| Exchange | (RabbitMQ) نقطهٔ مسیریابی ورود پیام |
| Binding | قانون اتصال Exchange به Queue |
| Partition | (Kafka) برش موازی Topic؛ واحد ترتیب |
| Offset | موقعیت خواندن در Partition |
| Consumer Group | گروهی که Partitionها را بین خود تقسیم می‌کنند |
| ACK / NACK | تأیید / رد پردازش |
| At-most-once | حداکثر یک‌بار؛ ریسک از دست رفتن |
| At-least-once | حداقل یک‌بار؛ ریسک Duplicate |
| Exactly-once | اثر دقیقاً یک‌بار (معمولاً end-to-end سخت) |
| Idempotency | بی‌اثر بودن تکرار اجرا |
| DLQ | صف پیام‌های شکست‌خورده برای بررسی |
| Persistence | دوام پیام/تعریف بعد از Restart |
| Retention | مدت یا حجم نگه‌داری در Log |
| Backpressure | فشار معکوس برای کند کردن بالادست |
| Lag / Depth | میزان عقب‌ماندن مصرف یا عمق صف |
| Outbox | انتشار قابل‌اعتماد پس از Commit در DB |
| Inbox | ثبت مصرف یکتا برای جلوگیری از تکرار اثر |
| Saga | فرایند چندمرحله‌ای با جبران |
| Pub/Sub | انتشار برای چند مشترک |
| Point-to-Point | تحویل کار به یک مصرف‌کننده |
| Routing Key | کلید مسیریابی در AMQP |
| Schema Registry | مخزن و اعمال قرارداد Schema |
| Competing Consumers | چند Worker روی یک صف/Group |
| Rebalance | توزیع مجدد Partition بین اعضای Group |
| Correlation Id | شناسهٔ ردگیری زنجیرهٔ درخواست/پیام‌ها |
| Poison Message | پیامی که مکرر شکست می‌خورد |
| Event-Driven | معماری مبتنی بر واکنش به رویداد |
| Claim Check | نگه داشتن محمولهٔ بزرگ بیرون از پیام |

## ۲۲.۲ چک‌لیست طراحی پیام

- [ ] Command است یا Event؟
- [ ] `eventId` / `messageId` یکتا دارد؟
- [ ] `type` پایدار و نسخه‌دار است؟
- [ ] `correlationId` از لبه عبور می‌کند؟
- [ ] Payload حداقل و بدون راز خام است؟
- [ ] کلید Ordering/Partition مشخص است؟
- [ ] اندازهٔ پیام معقول است یا Claim Check؟

## ۲۲.۳ چک‌لیست قابلیت اطمینان

- [ ] استراتژی ACK روشن است
- [ ] Consumer Idempotent است
- [ ] سقف Retry + Backoff دارید
- [ ] DLQ + آلارم + مالک دارید
- [ ] Dual Write با Outbox/هم‌ارز حل شده
- [ ] Publisher Confirm / acks مناسب است
- [ ] Retention با نیاز Replay جور است

## ۲۲.۴ چک‌لیست عملیات و مقیاس

- [ ] متریک Lag/Depth روی داشبورد است
- [ ] آلارم Consumer مرده (Depth>0 و Consume=0)
- [ ] Prefetch / تعداد Partition سنجیده شده
- [ ] صف‌های Critical از Bulk جدا شده‌اند
- [ ] طرح Autoscale روی سیگنال درست است
- [ ] Runbook «صف پر شد» نوشته شده
- [ ] تست کشتن Consumer و نود انجام شده

## ۲۲.۵ چک‌لیست امنیت دفاعی

- [ ] شبکه خصوصی / فایروال
- [ ] TLS
- [ ] بدون کاربر پیش‌فرض
- [ ] ACL حداقل امتیاز
- [ ] UI مدیریت قفل
- [ ] اسرار خارج از Git
- [ ] دسترسی محدود به DLQ و Topicهای حساس

## ۲۲.۶ چک‌لیست انتخاب ابزار (یک صفحه‌ای)

1. صف کار یا Event Log؟
2. Replay؟ چند Consumer مستقل؟
3. خودمیزبان یا Managed؟
4. مهارت تیم؟
5. Throughput و Latency هدف؟
6. هزینهٔ عملیات قابل تحمل است؟

اگر ۱–۲ شما را به Log می‌برد → Kafka خانواده.  
اگر صف کار و Routing → RabbitMQ/SQS.  
اگر فقط Cloud ساده → SNS/SQS یا معادل.

## ۲۲.۷ مسیر مرور ۹۰ دقیقه‌ای

1. [فصل ۱](01-mental-model-sync-vs-async.md) + [۳](03-point-to-point-vs-pubsub.md) (۲۰ دقیقه)
2. [۶](06-rabbitmq-basics.md) + [۷](07-kafka-basics.md) (۳۰ دقیقه)
3. [۱۰](10-delivery-guarantees.md) + [۱۱](11-persistence-retries-dlq.md) + [۱۵](15-transactions-outbox-saga.md) (۳۰ دقیقه)
4. این چک‌لیست‌ها (۱۰ دقیقه)

## ۲۲.۸ جمع‌بندی مجموعه

Message Broker ابزار جداسازی و بافر است، نه جادوی Consistency. وقتی Sync و Async را درست جدا کنید، قرارداد پیام را جدی بگیرید، At-least-once را با Idempotency بپذیرید، و Lag/DLQ را ببینید — وارد سطح حرفه‌ای Messaging شده‌اید.

**بازگشت به فهرست:** [00-README.md](00-README.md)
