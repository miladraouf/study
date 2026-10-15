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

# ۱۰. تضمین تحویل و ACK

**هدف یادگیری:** سه سطح Delivery Guarantee را بفهمید و نقش ACK را در هرکدام ببینید.

**پیش‌نیاز:** [فصل ۹ — اشتباهات رایج مبتدی](09-common-beginner-mistakes.md)

**خروجی پایان فصل:** بتوانید برای یک سناریو بگویید At-most، At-least یا تلاش برای Exactly-once کدام معامله را می‌خرید.

**قبلی:** [اشتباهات رایج مبتدی](09-common-beginner-mistakes.md) | **بعدی:** [Persistence، Retry و DLQ](11-persistence-retries-dlq.md)

---

## ۱۰.۱ سه وعدهٔ معروف

| Guarantee | معنی عملی | ریسک اصلی |
|-----------|-----------|-----------|
| At-most-once | حداکثر یک‌بار تحویل/پردازش | ممکن است پیام از دست برود |
| At-least-once | حداقل یک‌بار | ممکن است Duplicate بیاید |
| Exactly-once | دقیقاً یک‌بار اثر | سخت‌ترین و پرهزینه‌ترین |

در سیستم‌های واقعی، «Exactly-once کسب‌وکاری» اغلب با **At-least-once + Idempotency** ساخته می‌شود، نه با یک تیک جادویی.

## ۱۰.۲ ACK چیست؟

ACK (Acknowledgement) سیگنال Consumer به Broker است:

> این تحویل را پذیرفتم / پردازش کردم (بسته به قرارداد شما).

بدون ACK درست، Broker نمی‌داند پیام را تمام‌شده بداند یا دوباره بدهد.

| سیگنال | معنی تقریبی |
|--------|-------------|
| ACK | موفق؛ دیگر لازم نیست دوباره بدهی |
| NACK / Reject + requeue | ناموفق؛ دوباره بده (با احتیاط) |
| Reject + DLQ | ناموفق دائمی/مشکوک؛ بفرست برای بررسی |

## ۱۰.۳ At-most-once چطور ساخته می‌شود؟

الگوی ساده و خطرناک:

1. Broker پیام را می‌دهد؛
2. بلافاصله حذف/Commit می‌شود؛
3. اگر Consumer بعد از دریافت و قبل از اتمام بمیرد → کار از دست می‌رود.

کاربرد: متریک‌های تقریبی، Logهای غیربحرانی، جایی که از دست رفتن بهتر از Duplicate است.

## ۱۰.۴ At-least-once چطور ساخته می‌شود؟

الگوی رایج و توصیه‌شدهٔ پیش‌فرض برای کارهای مهم:

1. پیام تحویل می‌شود ولی تا ACK موفق در پرواز می‌ماند؛
2. Consumer کار را انجام می‌دهد؛
3. سپس ACK/Commit؛
4. اگر بین ۲ و ۳ Crash شود → پیام دوباره می‌آید.

نتیجه: **ممکن است دوبار پردازش شود.** پس اثر جانبی باید بی‌خطرِ تکرار باشد (Idempotent).

## ۱۰.۵ Exactly-once: لایه‌ها را جدا کنید

«Exactly-once» می‌تواند چند معنی داشته باشد:

| لایه | مثال |
|------|------|
| Transport / Protocol | قابلیت‌های تراکنشی بعضی پلتفرم‌ها (مثلاً Kafka transactions) |
| Consumer اثر جانبی | یک‌بار شارژ کارت، یک‌بار درج ردیف با Unique Key |
| End-to-end کسب‌وکار | از Publish تا همهٔ اثرها دقیقاً یک‌بار |

حتی با تراکنش Broker، اگر ایمیل SMTP بیرونی را دوبار بفرستید، از نظر کاربر Duplicate است. پس:

> Exactly-once واقعی = طراحی کل مسیر اثر، نه فقط تنظیم Broker.

## ۱۰.۶ Publisher side: فقط Consumer مهم نیست

از سمت Producer هم گم‌شدن ممکن است:

| تکنیک | کمک می‌کند به |
|-------|----------------|
| Publisher Confirms (RabbitMQ) | فهمیدن اینکه Broker پیام را پذیرفته |
| `acks=all` (Kafka) | Replicaها نوشتار را تأیید کرده‌اند |
| Retry روی خطای شبکه | کاهش از دست رفتن موقت |
| Outbox | هم‌ترازی با Commit دیتابیس |

جزئیات Outbox در [فصل ۱۵](15-transactions-outbox-saga.md).

## ۱۰.۷ جدول تصمیم سریع

| نیاز کسب‌وکار | پیشنهاد |
|---------------|---------|
| شمارش تقریبی کلیک | At-most-once قابل قبول است |
| کم‌کردن موجودی، ثبت پرداخت | At-least-once + Idempotency |
| «تحت هیچ شرایطی ایمیل تکراری نرود» | Idempotency Key + ذخیرهٔ وضعیت ارسال |
| Pipeline داخلی با Kafka EOS | بررسی Transaction + Idempotent producer؛ باز هم اثر بیرونی را جدا فکر کنید |

## ۱۰.۸ اشتباه مفهومی رایج

«اگر پیام Duplicate آمد، سیستم خراب است.»

خیر — در At-least-once Duplicate **حالت طبیعی شکست** است. سیستم خراب وقتی است که Duplicate را پیش‌بینی نکرده باشید.

## ۱۰.۹ جمع‌بندی

- سه Guarantee معامله دارند: از دست رفتن در برابر تکرار در برابر پیچیدگی.
- ACK زمان‌بندی‌اش مهم‌تر از اسمش است.
- برای کارهای جدی: At-least-once را بپذیرید و Idempotency بسازید.
- Exactly-once را به‌عنوان ویژگی end-to-end طراحی کنید، نه شعار محصول.

**بعدی:** [فصل ۱۱ — Persistence، Retry و DLQ](11-persistence-retries-dlq.md)
