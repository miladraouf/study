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

# ۱۵. Transaction، Outbox و Saga

**هدف یادگیری:** مشکل دوگانگی Commit بین دیتابیس و Broker را بشناسید و الگوهای Outbox و Saga را درست جای دهید.

**پیش‌نیاز:** [فصل ۱۴ — مقیاس و Backpressure](14-scaling-backpressure.md)، [فصل ۱۰](10-delivery-guarantees.md)

**خروجی پایان فصل:** بتوانید بگویید چرا «DB Commit + Publish» خام خطرناک است و Outbox چه چیزی را درست می‌کند.

**قبلی:** [مقیاس، Competing Consumers و Backpressure](14-scaling-backpressure.md) | **بعدی:** [امنیت و سخت‌سازی دفاعی](16-security-and-hardening.md)

---

## ۱۵.۱ مسئلهٔ دو نوشتن (Dual Write)

کد خام رایج:

```text
1) BEGIN TX
2) INSERT order …
3) COMMIT
4) publish(OrderCreated)
```

شکست‌های کلاسیک:

- Commit موفق، Publish شکست → سیستم سفارش دارد ولی کسی خبر ندارد؛
- Publish موفق، قبل از Commit Crash (اگر جابه‌جا نوشته باشید) → رویداد دروغین.

دو سیستم جدا (DB و Broker) یک Transaction مشترک ساده ندارند — مگر الگوهای خاص.

## ۱۵.۲ Transactional Outbox

ایده:

1. در همان Transaction دیتابیس، هم تغییر دامنه و هم ردیف Outbox را بنویسید؛
2. یک Publisher جدا ردیف‌های Outbox را بخواند و به Broker بفرستد؛
3. پس از Confirm، ردیف را Mark کند.

```text
[Order table + Outbox table]  -- یک TX
        ↓
   Outbox poller / CDC
        ↓
     Broker
```

مزیت: دیگر «سفارش بدون رویداد» به‌خاطر قطع بین Commit و Publish ندارید (با پیاده‌سازی درست).

هنوز Duplicate ممکن است → Consumer باید Idempotent باشد.

## ۱۵.۳ CDC به‌جای Poller

Change Data Capture (مثلاً Debezium) تغییرات DB را می‌گیرد و به Kafka می‌فرستد. Outbox جدول می‌تواند همچنان مفید باشد تا رویداد دامنهٔ تمیز از تغییرات خام جدول جدا شود.

## ۱۵.۴ Inbox سمت Consumer

قرینهٔ Outbox:

- پیام ورودی را در جدول Inbox با `eventId` یکتا ثبت کنید؛
- اثر دامنه را در همان Transaction اعمال کنید؛
- Duplicateها را نادیده بگیرید.

Outbox + Inbox ترکیب رایجی برای مسیر قابل‌اعتماد است.

## ۱۵.۵ Saga چیست؟

وقتی یک فرایند چند سرویس را درگیر می‌کند و 2PC توزیع‌شده نمی‌خواهید، از **Saga** استفاده می‌کنید: زنجیره‌ای از مراحل محلی + جبران (Compensation) در صورت شکست.

مثال سفارش:

```text
CreateOrder → ReserveInventory → ChargePayment → ConfirmOrder
     ↓ fail later
CancelOrder / ReleaseInventory / RefundPayment
```

دو سبک رایج:

| سبک | ایده |
|-----|------|
| Choreography | هر سرویس به رویدادها گوش می‌دهد و مرحلهٔ بعد را پیش می‌برد |
| Orchestration | یک هماهنگ‌کننده مراحل را فرمان می‌دهد |

Choreography ساده‌تر شروع می‌شود ولی برای فرایند پیچیده ممکن است درهم شود. Orchestrator ردگیری را روشن‌تر می‌کند.

## ۱۵.۶ Saga و Messaging

Broker برای Saga طبیعی است چون مراحل Async‌اند. ولی:

- Timeout مرحله لازم است؛
- Idempotency برای فرمان‌ها حیاتی است؛
- Compensation همیشه متقارن و خودکار نیست (گاهی مداخلهٔ انسانی)؛
- وضعیت Saga را ذخیره کنید تا بعد از Restart گم نشود.

## ۱۵.۷ Kafka Transactions (اشارهٔ سطح بالا)

Kafka می‌تواند Produce چند Topic و Commit Offset را در یک Transaction اتمیک‌تر کند (Exactly-once semantics داخل اکوسیستم Kafka). این:

- Dual Write با DB بیرونی را جادویی حل نمی‌کند؛
- برای پردازش جریان داخل Kafka بسیار مفید است؛
- باز هم اثر SMS/HTTP بیرونی را Exactly-once نمی‌کند.

## ۱۵.۸ کی کدام؟

| مسئله | ابزار |
|-------|--------|
| DB و Publish از یک سرویس | Outbox (+ Idempotent consumer) |
| Duplicate مصرف | Inbox / Idempotency key |
| فرایند چندسرویسی بلند | Saga |
| پردازش داخل Kafka | Transactions / EOS مناسب |

## ۱۵.۹ جمع‌بندی

- Dual Write خام منبع باگ‌های «گاهی رویداد نیست» است.
- Outbox هم‌ترازی تغییر دامنه و قصد Publish را درست می‌کند.
- Saga برای فرایندهای چندمرحله‌ای با جبران است، نه برای هر CRUD کوچک.
- هیچ الگو Transaction توزیع‌شدهٔ رایگان نمی‌دهد؛ صراحت شکست را طراحی می‌کند.

**بعدی:** [فصل ۱۶ — امنیت و سخت‌سازی دفاعی](16-security-and-hardening.md)
