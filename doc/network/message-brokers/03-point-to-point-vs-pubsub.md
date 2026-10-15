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

# ۳. Point-to-Point در برابر Pub/Sub

**هدف یادگیری:** دو الگوی بنیادی تحویل پیام را بشناسید و برای هر سناریو یکی را انتخاب کنید.

**پیش‌نیاز:** [فصل ۲ — واژگان هسته](02-core-vocabulary.md)

**خروجی پایان فصل:** بتوانید بگویید یک کار «باید یک‌بار انجام شود» یا «باید به چند علاقه‌مند اعلام شود».

**قبلی:** [واژگان هسته](02-core-vocabulary.md) | **بعدی:** [آناتومی یک Message](04-message-anatomy.md)

---

## ۳.۱ Point-to-Point (نقطه به نقطه / صف کار)

در این الگو، پیام یک **کار** است که باید توسط **یک** Consumer پردازش شود.

```text
Producer → Queue → یکی از Workerها
                    (Worker A یا B یا C)
```

ویژگی‌ها:

- معمولاً Competing Consumers: چند Worker از یک صف می‌خوانند تا Throughput بالا برود؛
- هر پیام، پس از موفقیت، از صف خارج می‌شود (یا Mark می‌شود)؛
- مناسب Command و Job: «این تصویر را Resize کن»، «این فاکتور را بساز».

استعاره: باجهٔ بانک — یک مشتری را یک کارمند برمی‌دارد، نه همهٔ کارمندها.

## ۳.۲ Publish/Subscribe (انتشار / اشتراک)

در این الگو، پیام یک **خبر/رویداد** است که می‌تواند به **چند** Subscriber برسد.

```text
Publisher → Topic / Exchange
              ├── Subscriber: Notification
              ├── Subscriber: Analytics
              └── Subscriber: Audit
```

ویژگی‌ها:

- Publisher گیرندگان را یکی‌یکی صدا نمی‌زند؛
- اضافه کردن Subscriber جدید معمولاً بدون تغییر Publisher است؛
- مناسب Event: «سفارش ایجاد شد»، «کاربر ثبت‌نام کرد».

استعاره: کانال خبری — هر کسی که Subscribe کرده همان خبر را می‌شنود.

## ۳.۳ جدول مقایسه

| سؤال | Point-to-Point | Pub/Sub |
|------|----------------|---------|
| هدف پیام چیست؟ | انجام یک کار | اعلام یک واقعیت |
| چند بار باید اثر بگذارد؟ | معمولاً یک پردازش موفق | هر Subscriber اثر خودش را دارد |
| چند Consumer می‌خوانند؟ | رقابت برای همان پیام | هر کدام کپی منطقی خود را دارند |
| مثال | Resize تصویر، ارسال SMS خاص | `OrderCreated` برای چند سرویس |
| خطر رایج | دو Worker یک کار را دوبار نگیرند (با ACK درست) | Subscriber جدید تاریخچه را نبیند (بستگی به محصول) |

## ۳.۴ Competing Consumers ≠ Pub/Sub

اشتباه رایج مبتدی:

> «چند Consumer دارم، پس Pub/Sub است.»

نه لزوماً.

- اگر ۳ Worker از **یک صف کار** می‌خوانند و هر پیام فقط به یکی می‌رسد → Point-to-Point با Competing Consumers.
- اگر ۳ سرویس جدا هرکدام باید همان رویداد را ببینند → Pub/Sub (یا در Kafka چند Consumer Group).

در Kafka این تمایز با **Consumer Group** روشن می‌شود: داخل یک Group مثل صف رقابت است؛ بین Groupها مثل Pub/Sub. جزئیات در [فصل ۷](07-kafka-basics.md) و [فصل ۱۲](12-ordering-partitions-consumer-groups.md).

## ۳.۵ ترکیب در دنیای واقعی

سیستم‌های واقعی اغلب هر دو را دارند:

1. رویداد `OrderCreated` با Pub/Sub پخش می‌شود؛
2. سرویس `Invoice` از آن رویداد یک Job داخلی در صف خودش می‌سازد (Point-to-Point) تا PDF را با Workerها بسازد.

یعنی: **Event برای اطلاع‌رسانی دامنه**، **Queue برای اجرای کار سنگین**.

## ۳.۶ کی کدام را انتخاب کنیم؟

انتخاب کنید **Point-to-Point** اگر:

- کار باید دقیقاً یک‌بار (از نظر کسب‌وکار) انجام شود؛
- می‌خواهید با اضافه کردن Worker مقیاس بگیرید؛
- خروجی یک اثر جانبی مشخص است (ایمیل به این آدرس، پردازش این فایل).

انتخاب کنید **Pub/Sub** اگر:

- چند Bounded Context به یک تغییر علاقه دارند؛
- نمی‌خواهید Publisher از لیست گیرندگان خبر داشته باشد؛
- در حال ساختن Event-Driven هستید.

## ۳.۷ دام مفهومی: «همه باید بشنوند» در برابر «یکی باید انجام دهد»

| نیاز کسب‌وکار | الگوی درست |
|---------------|------------|
| موجودی باید کم شود (یک مسئول) | معمولاً Command / Point-to-Point یا Consumer مشخص |
| بعد از پرداخت، ایمیل + آنالیتیکس + امتیاز | Pub/Sub روی `PaymentCompleted` |
| ۱۰ هزار تصویر برای Thumbnail | صف کار + Competing Consumers |

اگر این دو را قاطی کنید، یا کار دوبار انجام می‌شود، یا بعضی سرویس‌ها خبر را از دست می‌دهند.

## ۳.۸ جمع‌بندی

- Point-to-Point = کار برای یک پردازش‌کننده.
- Pub/Sub = خبر برای چند علاقه‌مند.
- چند Worker روی یک صف هنوز Pub/Sub نیست.
- معماری خوب اغلب هر دو الگو را در جای درست ترکیب می‌کند.

**بعدی:** [فصل ۴ — آناتومی یک Message](04-message-anatomy.md)
