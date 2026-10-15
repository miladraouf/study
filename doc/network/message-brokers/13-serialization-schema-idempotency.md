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

# ۱۳. Serialization، Schema و Idempotency

**هدف یادگیری:** قرارداد باینری/متنی پیام و پردازش امنِ تکراری را طراحی کنید.

**پیش‌نیاز:** [فصل ۱۲ — ترتیب، Partition و مقیاس مصرف](12-ordering-partitions-consumer-groups.md)، [فصل ۴ — آناتومی پیام](04-message-anatomy.md)

**خروجی پایان فصل:** بتوانید بگویید پیام چطور Serialize می‌شود، چطور نسخه می‌خورد، و چطور دوبار اعمال نمی‌شود.

**قبلی:** [ترتیب، Partition و مقیاس مصرف](12-ordering-partitions-consumer-groups.md) | **بعدی:** [مقیاس، Competing Consumers و Backpressure](14-scaling-backpressure.md)

---

## ۱۳.۱ Serialization یعنی چه؟

Serialization تبدیل ساختار درون‌حافظه به بایت‌های قابل حمل است؛ Deserialization برعکس آن.

| فرمت | مزیت | هزینه |
|------|------|-------|
| JSON | خوانا، همه‌جا پشتیبانی | حجیم‌تر؛ Typing سست اگر بی‌انضباط باشید |
| Avro | فشرده، Schema قوی، رایج با Kafka | ابزار و Registry لازم |
| Protobuf | فشرده، قرارداد واضح | تولید کد و مدیریت نسخه |
| MessagePack | باینری سبک شبیه JSON | اکوسیستم کوچک‌تر از JSON |

برای شروع داخلی کوچک، JSON خوب است. برای جریان‌های پرترافیک و چندتیمی، Schema رسمی ارزشش را دارد.

## ۱۳.۲ Schema به‌عنوان قرارداد

Schema می‌گوید پیام چه فیلدهایی دارد و چه معنی.

قواعد تکامل امن (کلی):

- فیلد جدید **اختیاری** اضافه کنید؛
- فیلد قدیمی را ناگهانی حذف/Rename نکنید؛
- معنی فیلد موجود را عوض نکنید؛
- `schemaVersion` یا سازگاری Forward/Backward را صریح کنید.

با Schema Registry (مثلاً در اکوسیستم Kafka) می‌توان سازگاری را هنگام Publish اعمال کرد.

## ۱۳.۳ سازگاری Forward و Backward

| نوع | معنی |
|-----|------|
| Backward compatible | Consumer جدید می‌تواند دادهٔ قدیمی را بخواند |
| Forward compatible | Consumer قدیمی می‌تواند دادهٔ جدید را (تا حدی) تحمل کند |
| Full | هر دو جهت |

بدون این فکر، Deploy مستقل سرویس‌ها می‌شکند.

## ۱۳.۴ Idempotency چیست؟

عملیات Idempotent یعنی **چندبار اجرا همان اثر یک‌بار اجرا را دارد**.

مثال‌ها:

- `SET status=PAID` برای همان سفارش؛
- Insert با Unique Constraint روی `eventId`؛
- «اگر این `paymentId` قبلاً شارژ شده، دوباره شارژ نکن».

ضدمثال:

- `balance = balance - 10` بدون کلید یکتا → با Duplicate موجودی دوبار کم می‌شود.

## ۱۳.۵ الگوهای پیاده‌سازی Idempotency

| الگو | ایده |
|------|------|
| Idempotency Key ذخیره شود | جدول `processed_events(event_id PRIMARY KEY)` |
| Natural unique key | Unique روی `(order_id, event_type, version)` |
| Upsert | درج یا به‌روزرسانی امن |
| Conditional update | فقط اگر وضعیت فعلی اجازه دهد |

شبه‌کد مفهومی:

```text
if alreadyProcessed(eventId):
  ACK and return
else:
  apply(effect) in same transaction as markProcessed(eventId)
  ACK
```

اگر `markProcessed` و اثر جانبی در یک Transaction اتمیک نباشند، باز هم سوراخ دارید.

## ۱۳.۶ اثرهای بیرونی (ایمیل، SMS، درگاه)

سیستم‌های بیرونی همیشه Idempotent نیستند. راهکارها:

- کلید Idempotency را به Provider بدهید اگر پشتیبانی می‌کند؛
- وضعیت `send_status` را قبل از فراخوانی ذخیره کنید؛
- حداقل «حداکثر یک اثر موفق ثبت‌شده» را هدف بگیرید؛ Duplicate نادر را بپذیرید یا دستی جبران کنید.

## ۱۳.۷ Content-Type و قرارداد تیمی

حداقل توافق تیم:

- `contentType` مشخص؛
- نام `eventType` پایدار؛
- نسخه؛
- مثال طلایی در مستند؛
- تست Contract بین Producer و Consumer.

پیام بدون قرارداد، RPC ناشناس است.

## ۱۳.۸ جمع‌بندی

- Serialization انتخاب فنی است؛ Schema انتخاب سازمانی.
- تکامل Schema را قبل از شکستن Production طراحی کنید.
- At-least-once بدون Idempotency یعنی باگ تأخیری.
- اثر بیرونی سخت‌ترین بخش Exactly-once کسب‌وکاری است.

**بعدی:** [فصل ۱۴ — مقیاس، Competing Consumers و Backpressure](14-scaling-backpressure.md)
