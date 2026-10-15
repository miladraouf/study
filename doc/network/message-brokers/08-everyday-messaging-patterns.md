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

# ۸. الگوهای Messaging روزمره

**هدف یادگیری:** الگوهای کاربردی را بشناسید و برای سناریوی واقعی یکی را انتخاب کنید.

**پیش‌نیاز:** [فصل ۶](06-rabbitmq-basics.md) و [فصل ۷](07-kafka-basics.md)

**خروجی پایان فصل:** بتوانید برای «ایمیل»، «گزارش‌گیری» و «پرداخت» الگوی مناسب پیشنهاد دهید.

**قبلی:** [Kafka از صفر](07-kafka-basics.md) | **بعدی:** [اشتباهات رایج مبتدی](09-common-beginner-mistakes.md)

---

## ۸.۱ Fire-and-Forget (بفرست و برو)

Producer پیام را می‌فرستد و منتظر نتیجهٔ کسب‌وکاری Consumer نمی‌ماند.

```text
API → publish(OrderCreated) → ادامهٔ Response به کاربر
```

مناسب:

- اعلان‌ها، ایندکس جستجو، Audit؛
- وقتی تأخیر کاربر نباید به کارهای جانبی قفل شود.

ریسک: اگر Publish را بدون Confirm/Retry رها کنید، ممکن است رویداد از دست برود. حداقل Publisher Confirm / acks را بشناسید.

## ۸.۲ Competing Consumers (کارگران رقیب)

چند Worker از یک صف/یک Group می‌خوانند تا Throughput بالا برود.

```text
jobs queue → Worker A
          → Worker B
          → Worker C
```

مناسب: پردازش فایل، تبدیل ویدیو، تولید گزارش سنگین.

نکته: کار باید تا حد ممکن مستقل و Idempotent باشد.

## ۸.۳ Fan-out / Pub/Sub

یک رویداد، چند اثر مستقل.

```text
PaymentCompleted
  → Notification
  → Loyalty
  → Analytics
```

مناسب: رویدادهای دامنه با علاقه‌مندان متعدد.

## ۸.۴ Request/Reply روی Messaging

گاهی می‌خواهید از صف استفاده کنید ولی پاسخ هم بگیرید:

```text
Client → request queue (با reply-to + correlationId)
Worker → پردازش
Worker → reply queue / مستقیم به reply-to
Client → با correlationId پاسخ را جور می‌کند
```

مناسب: وقتی می‌خواهید Load را بافر کنید ولی هنوز الگوی درخواست/پاسخ دارید.

هشدار: پیچیده‌تر از HTTP است؛ Timeout، Correlation و مالکیت Reply Queue را درست طراحی کنید. برای خیلی از APIهای کاربر، HTTP ساده‌تر می‌ماند.

## ۸.۵ Claim Check (رسید به‌جای محموله)

به‌جای گذاشتن فایل ۱۰۰ مگابایتی در پیام:

1. فایل را در Object Storage بگذارید؛
2. در پیام فقط `uri` / `blobId` بفرستید؛
3. Consumer محتوا را جداگانه بکشد.

مناسب: رسانه، Export بزرگ، پیوست‌ها.

## ۸.۶ Priority و Delay (با احتیاط)

- **Priority Queue:** کار VIP زودتر — پشتیبانی همه‌جا یکسان نیست و می‌تواند Starvation بسازد.
- **Delayed Message:** «۱۰ دقیقه بعد یادآوری بفرست» — با TTL+DLX، Scheduler، یا قابلیت محصول.

اگر منطق زمان‌بندی پیچیده است، گاهی یک Scheduler جدا تمیزتر از Hack روی Broker است.

## ۸.۷ Pipes and Filters

پیام از چند مرحلهٔ متوالی رد می‌شود:

```text
Upload → Antivirus queue → Transcode queue → Publish queue
```

هر مرحله یک مسئولیت. شکست در یک مرحله نباید کل Pipeline را مبهم کند — DLQ و وضعیت صریح داشته باشید.

## ۸.۸ جدول انتخاب سریع

| سناریو | الگوی پیشنهادی |
|--------|----------------|
| ارسال ایمیل بعد از ثبت‌نام | Fire-and-Forget + صف کار |
| ۱۰ هزار Thumbnail | Competing Consumers |
| سفارش ایجاد شد → چند سرویس | Fan-out / Pub/Sub |
| RPC با بافر | Request/Reply (فقط اگر لازم) |
| ویدیو بزرگ | Claim Check |
| ضدویروس سپس فشرده‌سازی | Pipes and Filters |

## ۸.۹ ضدالگوهای مرتبط با الگوها

| ضدالگو | مشکل |
|--------|------|
| همه چیز Request/Reply روی صف | پیچیدگی بی‌دلیل؛ Latency بد |
| یک Fan-out غول برای منطق وابستهٔ تراکنشی | Consistency سخت؛ Saga/Orchestration لازم است |
| پیام‌های چندمگابایتی | فشار حافظه و شبکه روی Broker |
| یک Queue برای همه نوع کار | Head-of-line blocking؛ اولویت‌ها قاطی |

## ۸.۱۰ جمع‌بندی

- بیشتر نیازهای روزمره با Fire-and-Forget، Competing Consumers و Fan-out پوشش داده می‌شوند.
- Request/Reply ممکن است اما هزینه دارد.
- محمولهٔ بزرگ را با Claim Check جدا کنید.
- الگو را از روی «شکل داده و نیاز کسب‌وکار» انتخاب کنید، نه از روی مد ابزار.

**بعدی:** [فصل ۹ — اشتباهات رایج مبتدی](09-common-beginner-mistakes.md)
