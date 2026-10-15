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

# ۲۱. آزمایش‌های دست‌به‌کیبورد

**هدف یادگیری:** مفاهیم فصل‌ها را روی Broker واقعی مشاهده کنید، نه فقط روی کاغذ.

**پیش‌نیاز:** Docker نصب باشد؛ فصل‌های [۶](06-rabbitmq-basics.md) و [۷](07-kafka-basics.md) خوانده شده باشد.

**خروجی پایان فصل:** حداقل ۳ آزمایش را اجرا و نتیجه را یادداشت کرده باشید.

**قبلی:** [داخلی‌ها: Replication و Storage](20-broker-internals-replication-storage.md) | **بعدی:** [واژه‌نامه و چک‌لیست‌ها](22-glossary-and-checklists.md)

---

## ۲۱.۱ نکات ایمنی

- فقط روی ماشین محلی یا محیط آزمایشی خودتان کار کنید؛
- پورت‌ها را به اینترنت باز نکنید؛
- رمزهای نمونه را در Production استفاده نکنید.

## ۲۱.۲ آزمایش A — RabbitMQ: صف کار و Competing Consumers

### هدف

ببینید چند Worker چگونه پیام‌های یک صف را بین خود تقسیم می‌کنند.

### راه‌اندازی سریع

```bash
docker run -d --name rabbit-lab -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

UI: `http://localhost:15672` (پیش‌فرض مهمان فقط برای Lab محلی؛ بعداً cred را عوض کنید یا از تصویر امن‌تر استفاده کنید).

### مراحل مفهومی

1. یک Queue به نام `jobs` بسازید (Durable).
2. با یک Publisher چند پیام شماره‌دار بفرستید (`job-1` … `job-20`).
3. یک Consumer با Manual ACK و prefetch=1 روشن کنید؛ ببینید پیام‌ها یکی‌یکی می‌آیند.
4. Consumer دوم را اضافه کنید؛ توزیع بین دو Worker را مشاهده کنید.
5. یک Consumer را وسط کار بکشید (قبل از ACK)؛ ببینید پیام Unacked برمی‌گردد.

### چه چیزی باید یاد بگیرید؟

Competing Consumers ≠ Pub/Sub. یک پیام به یک Worker می‌رسد.

## ۲۱.۳ آزمایش B — RabbitMQ: Fanout

1. Exchange نوع `fanout` به نام `order.events` بسازید.
2. دو Queue بسازید و هر دو را Bind کنید.
3. یک پیام Publish کنید.
4. تأیید کنید هر دو Queue همان پیام را دارند.

### چه چیزی باید یاد بگیرید؟

Fan-out برای رویداد با چند علاقه‌مند.

## ۲۱.۴ آزمایش C — Kafka: Partition و Consumer Group

### راه‌اندازی

از Docker Compose رسمی/نمونهٔ محلی Kafka استفاده کنید یا یک توزیع تک‌نودی Lab. مهم این است که `kafka-topics` و Console Consumer/Producer داشته باشید.

### مراحل مفهومی

1. Topic `orders` با مثلاً ۳ Partition بسازید.
2. پیام‌ها را با Keyهای `order-A` و `order-B` بفرستید.
3. ببینید پیام‌های یک Key در یک Partition می‌مانند.
4. یک Consumer Group با ۲ عضو بالا بیاورید؛ Assignment را ببینید.
5. Group دوم با نام دیگر همان Topic را از اول بخواند → Replay/Fan-out منطقی.

### چه چیزی باید یاد بگیرید؟

Partition مرز ترتیب و مقیاس است؛ Group دوم تاریخچه را مستقل مصرف می‌کند.

## ۲۱.۵ آزمایش D — Retry و DLQ (مفهومی روی هر ابزار)

1. Consumer را طوری بنویسید که روی پیام خاص همیشه Exception بدهد.
2. بدون سقف Retry بگذارید و ببینید صف/Partition چطور آسیب می‌بیند.
3. سقف Retry + ارسال به DLQ اضافه کنید.
4. آلارم دستی: «اگر DLQ > 0 یعنی باید نگاه کنم».

### چه چیزی باید یاد بگیرید؟

Poison Message را باید ایزوله کرد.

## ۲۱.۶ آزمایش E — Dual Write در برابر Outbox (بدون Broker خاص)

حتی با یک DB محلی:

1. در یک اسکریپت: Commit سفارش، سپس با احتمال ۵۰٪ قبل از Publish کرش شبیه‌سازی کنید.
2. تکرار کنید تا «سفارش بدون رویداد» ببینید.
3. همان را با جدول Outbox در یک Transaction بازنویسی کنید و Poller جدا بگذارید.
4. تفاوت شکست را مقایسه کنید.

### چه چیزی باید یاد بگیرید؟

مشکل Dual Write واقعی است؛ Outbox مسئله را جابه‌جا و قابل‌کنترل می‌کند.

## ۲۱.۷ برگهٔ ثبت نتایج

برای هر آزمایش بنویسید:

| مورد | یادداشت شما |
|------|-------------|
| هدف | |
| آنچه دیدم | |
| آنچه خلاف انتظارم بود | |
| تنظیمات اثرگذار | |
| سؤال بعدی | |

## ۲۱.۸ مسیر پیشنهادی اگر وقت کم دارید

1. A (صف کار)  
2. B یا C (Fan-out / Group)  
3. D (DLQ)  
4. E اگر Backend می‌نویسید (Outbox)

## ۲۱.۹ جمع‌بندی

- دیدن Unacked و Requeue از خواندن ده مقاله قوی‌تر است.
- Kafka و RabbitMQ را حداقل یک‌بار هر دو لمس کنید تا مدل ذهنی قفل نشود.
- شکست را عمداً تزریق کنید؛ قابلیت اطمینان در مسیر خوشحال دیده نمی‌شود.

**بعدی:** [فصل ۲۲ — واژه‌نامه و چک‌لیست‌ها](22-glossary-and-checklists.md)
