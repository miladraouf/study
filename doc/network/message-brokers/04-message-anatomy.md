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

# ۴. آناتومی یک Message

**هدف یادگیری:** بفهمید یک پیام فقط «JSON در صف» نیست و چه فراداده‌ای برای عملیات واقعی لازم است.

**پیش‌نیاز:** [فصل ۳ — Point-to-Point در برابر Pub/Sub](03-point-to-point-vs-pubsub.md)

**خروجی پایان فصل:** بتوانید برای یک رویداد دامنه، Envelope حداقلی طراحی کنید.

**قبلی:** [Point-to-Point در برابر Pub/Sub](03-point-to-point-vs-pubsub.md) | **بعدی:** [نقشهٔ دنیای Brokerها](05-broker-landscape.md)

---

## ۴.۱ دو لایهٔ پیام

تقریباً همیشه پیام دو لایه دارد:

1. **Payload / Body (بدنه):** دادهٔ کسب‌وکار — مثلاً شناسهٔ سفارش و مبلغ.
2. **Headers / Properties / Metadata (فراداده):** اطلاعات حمل و پردازش — مثلاً نوع رویداد، Correlation Id، زمان.

```text
┌─────────────────────────────────────┐
│ Headers / Metadata                  │
│  type, id, time, correlationId, …   │
├─────────────────────────────────────┤
│ Body / Payload                      │
│  { "orderId": "…", "total": 120 }   │
└─────────────────────────────────────┘
```

Broker بعضی Metadata را خودش می‌فهمد (اولویت، TTL، routing key). بعضی را فقط برنامهٔ شما می‌فهمد.

## ۴.۲ فیلدهای پیشنهادی Envelope

برای سیستم‌های واقعی، این مجموعه حداقلی خیلی مفید است:

| فیلد | چرا لازم است |
|------|----------------|
| `messageId` / `eventId` | شناسایی یکتا؛ Idempotency و Audit |
| `type` / `eventType` | مثلاً `order.created`؛ برای مسیریابی منطقی در Consumer |
| `timestamp` | زمان رخداد (ترجیحاً UTC) |
| `source` / `producer` | کدام سرویس فرستاده |
| `correlationId` | اتصال درخواست کاربر یا Saga به چند پیام |
| `causationId` | پیام قبلی که باعث این پیام شد |
| `schemaVersion` / `version` | سازگاری تکامل قرارداد |
| `contentType` | مثلاً `application/json` یا `application/avro` |

مثال مفهومی:

```json
{
  "eventId": "8f3c2a1e-…",
  "eventType": "order.created",
  "occurredAt": "2026-10-13T14:22:01Z",
  "source": "order-service",
  "correlationId": "req-9a12",
  "schemaVersion": 3,
  "data": {
    "orderId": "ORD-10042",
    "customerId": "CUS-77",
    "totalAmount": 120000,
    "currency": "IRR"
  }
}
```

## ۴.۳ Headers حمل در برابر دادهٔ دامنه

| نوع | مثال | نکته |
|-----|------|------|
| Metadata حمل | `priority`، `ttl`، `reply-to`، routing key | اغلب در لایهٔ Broker/Protocol |
| Metadata مشاهده‌پذیری | `traceparent`، `correlationId` | برای Log و Distributed Tracing |
| دادهٔ دامنه | `orderId`، `status` | داخل Payload |

اشتباه رایج: گذاشتن همه چیز فقط داخل Body و بعد ناچار شدن به Deserialize کامل فقط برای Routing یا Filtering.

## ۴.۴ اندازه و شکل Payload

قواعد عملی:

- پیام را **کوچک و متمرکز** نگه دارید؛ لینک به جزئیات بزرگ (فایل، تصویر) بدهید نه خود باینری غول‌پیکر.
- بین **Event Notification** («سفارش X تغییر کرد؛ جزئیات را بگیر») و **Event-Carried State Transfer** (خود دادهٔ لازم داخل پیام) انتخاب آگاهانه کنید.
- داده‌های حساس (رمز، شماره کارت کامل) را در پیام نگذارید؛ یا رمزنگاری در سطح فیلد + کنترل دسترسی سخت.

## ۴.۵ ترتیب، کلید پارتیشن، و Routing Key

بسته به محصول:

- در Kafka اغلب `key` تعیین می‌کند پیام به کدام Partition برود → روی Ordering اثر دارد.
- در RabbitMQ، `routing key` با Binding تصمیم می‌گیرد پیام به کدام Queue برود.

پس «کلید» فقط برچسب تزئینی نیست؛ بخشی از طراحی تحویل است. جزئیات در فصل‌های RabbitMQ و Kafka.

## ۴.۶ TTL، Priority، Expiration

| مفهوم | معنی |
|-------|------|
| TTL / Expiration | بعد از مدت مشخص پیام منقضی می‌شود |
| Priority | بعضی پیام‌ها زودتر مصرف شوند (همهٔ Brokerها خوب پشتیبانی نمی‌کنند) |
| Delay / Scheduled | پیام بعداً قابل مصرف شود (گاهی با پلاگین یا صف جدا) |

برای اعلان لحظه‌ای ممکن است TTL کوتاه بخواهید؛ برای دستور مالی معمولاً نه.

## ۴.۷ قرارداد پایدار؛ نه «هر بار یک JSON جدید»

پیام یک API است — فقط async. پس:

- نام فیلدها را بی‌دلیل نشکنید؛
- `schemaVersion` داشته باشید؛
- Consumer باید نسخه‌های قدیمی معقول را تحمل کند (یا Dual-Publish موقت).

جزئیات Schema و Serialization در [فصل ۱۳](13-serialization-schema-idempotency.md).

## ۴.۸ چک‌لیست طراحی یک پیام جدید

1. این Command است یا Event؟
2. `type` و `eventId` واضح‌اند؟
3. `correlationId` برای پیگیری end-to-end هست؟
4. Payload حداقل دادهٔ لازم را دارد، نه کل دیتابیس؟
5. دادهٔ حساس حذف یا محافظت شده؟
6. نسخهٔ Schema مشخص است؟
7. کلید مسیریابی/پارتیشن با نیاز Ordering هم‌خوان است؟

## ۴.۹ جمع‌بندی

- پیام = Metadata + Payload.
- Envelope خوب عملیات، Audit و Idempotency را ممکن می‌کند.
- اندازه و حساسیت داده را جدی بگیرید.
- قرارداد پیام را مثل API نسخه بزنید.

**بعدی:** [فصل ۵ — نقشهٔ دنیای Brokerها](05-broker-landscape.md)
