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

# ۱۱. Persistence، Retry و DLQ

**هدف یادگیری:** شکست‌های موقت و دائمی را از هم جدا کنید و مسیر Retry / Dead Letter طراحی کنید.

**پیش‌نیاز:** [فصل ۱۰ — تضمین تحویل و ACK](10-delivery-guarantees.md)

**خروجی پایان فصل:** بتوانید برای یک صف کار، سیاست Retry و DLQ بنویسید.

**قبلی:** [تضمین تحویل و ACK](10-delivery-guarantees.md) | **بعدی:** [ترتیب، Partition و مقیاس مصرف](12-ordering-partitions-consumer-groups.md)

---

## ۱۱.۱ Persistence یعنی چه؟

Persistence (دوام) می‌گوید اگر Broker یا نود Restart شد، پیام‌ها کجا می‌مانند.

| سطح | رفتار تقریبی |
|------|----------------|
| فقط حافظه | سریع‌تر؛ با Crash بیشتر در خطر |
| دیسک / Replica | کندتر یا پیچیده‌تر؛ مقاوم‌تر |

در عمل باید مشخص کنید:

- آیا تعریف Queue/Topic بعد از Restart می‌ماند؟
- آیا خود پیام‌ها می‌مانند؟
- آیا Replication بین نودها دارید؟

دوام ۱۰۰٪ بدون هزینه وجود ندارد: Latency، دیسک، و پیچیدگی Cluster.

## ۱۱.۲ شکست موقت در برابر شکست دائمی

| نوع | مثال | واکنش |
|-----|------|--------|
| Transient (موقت) | Timeout شبکه، DB لحظه‌ای down، Rate limit | Retry با Backoff |
| Permanent (دائمی) | JSON نامعتبر، فیلد اجباری نیست، منطق کسب‌وکار رد قطعی | بعد از N تلاش → DLQ |
| Unknown | گاهی موقت گاهی نه | محدودیت تلاش + مشاهده |

اگر همه چیز را بی‌نهایت Requeue کنید، Poison Message صف را مسموم می‌کند.

## ۱۱.۳ سیاست Retry عملی

عناصر یک سیاست خوب:

1. **حداکثر تلاش** (مثلاً ۳، ۵، ۱۰)؛
2. **Backoff** (مثلاً ۱s، ۵s، ۳۰s — ترجیحاً Exponential + Jitter)؛
3. **جدا کردن صف Retry** یا تأخیردار از صف اصلی (اختیاری ولی تمیز)؛
4. **ثبت دلیل شکست** در Header/Log؛
5. **آلارم** وقتی نرخ Retry بالا می‌رود.

```text
Main Queue
  → fail → Retry Queue (delay)
  → fail again → …
  → exceeded → DLQ
```

## ۱۱.۴ Dead Letter Queue (DLQ)

DLQ جایی است برای پیام‌هایی که:

- بیش از حد شکست خورده‌اند؛
- منقضی شده‌اند؛
- یا صراحتاً Reject شده‌اند بدون Requeue.

DLQ سطل زباله نیست؛ **صف بررسی** است:

- آلارم روی عمق DLQ؛
- ابزار Replay پس از Fix؛
- مالک مشخص (کدام تیم باید نگاه کند).

اگر DLQ را بدون مانیتور بگذارید، فقط گم‌شدن را عقب انداخته‌اید.

## ۱۱.۵ در RabbitMQ (ایده)

- Queue می‌تواند Dead Letter Exchange (`x-dead-letter-exchange`) داشته باشد؛
- دلایل رایج: `rejected`، `expired`، `maxlen`؛
- می‌توان Headerهایی مثل تعداد مرگ را برای شمارش Retry استفاده کرد (با طراحی دقیق).

## ۱۱.۶ در Kafka (ایده)

Kafka DLQ داخلی واحد مثل Rabbit ندارد؛ الگوی رایج اپلیکیشنی است:

- Topic اصلی: `orders`؛
- Topic دوباره: `orders.retry` (اختیاری)؛
- Topic مرده: `orders.dlq`؛
- Consumer خطا را می‌نویسد و Offset را جلو می‌برد تا Partition گیر نکند.

اگر روی یک پیام خراب Forever خطا بدهید و Commit نکنید، Lag همان Partition می‌چسبد.

## ۱۱.۷ Idempotency و Retry هم‌خانه‌اند

هر Retry یعنی احتمال اجرای دوباره. پس قبل از Retry قوی:

- کلید یکتا برای عملیات (`Idempotency-Key` / `eventId`)؛
- ذخیرهٔ «این eventId را دیده‌ام»؛
- عملیات Upsert به‌جای Insert کور.

## ۱۱.۸ نمونهٔ سیاست آمادهٔ ذهنی

برای صف `send-email`:

- حداکثر ۵ تلاش؛
- Backoff: 10s، 30s، 2m، 10m، 30m؛
- خطای ۵xx/Timeout → Retry؛
- آدرس ایمیل نامعتبر → فوراً DLQ؛
- آلارم اگر DLQ > 0 برای ۱۵ دقیقه؛
- Replay دستی فقط با تأیید.

## ۱۱.۹ جمع‌بندی

- Persistence معاملهٔ دوام در برابر هزینه است.
- Retry برای Transient؛ DLQ برای Permanent/خسته‌کننده.
- بدون سقف تلاش، Poison Message سیستم را می‌خورد.
- DLQ بدون آلارم و مالک، تئاتر قابلیت اطمینان است.

**بعدی:** [فصل ۱۲ — ترتیب، Partition و مقیاس مصرف](12-ordering-partitions-consumer-groups.md)
