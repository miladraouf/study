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

# ۹. اشتباهات رایج مبتدی

**هدف یادگیری:** دام‌هایی را بشناسید که قبل از Production بیشتر سیستم‌های نوپا را می‌شکنند.

**پیش‌نیاز:** [فصل ۸ — الگوهای Messaging روزمره](08-everyday-messaging-patterns.md)

**خروجی پایان فصل:** یک چک‌لیست «قبل از رفتن روی ترافیک واقعی» داشته باشید.

**قبلی:** [الگوهای Messaging روزمره](08-everyday-messaging-patterns.md) | **بعدی:** [تضمین تحویل و ACK](10-delivery-guarantees.md)

---

## ۹.۱ فرض «Exactly-once خودش می‌آید»

بسیاری فکر می‌کنند اگر ACK بگذارند، هر اثر جانبی دقیقاً یک‌بار رخ می‌دهد.

واقعیت: در عمل غالباً **At-least-once** دارید؛ Duplicate ممکن است. باید Consumer را **Idempotent** طراحی کنید.

جزئیات: [فصل ۱۰](10-delivery-guarantees.md) و [فصل ۱۳](13-serialization-schema-idempotency.md).

## ۹.۲ Auto-Ack بدون درک ریسک

اگر پیام قبل از اتمام کار ACK شود و پروسه بمیرد، کار ناتمام می‌ماند و پیام هم برگشت نمی‌خورد.

قانون ساده: ACK را بعد از موفقیت معنادار بدهید — یا اثر را طوری ثبت کنید که Retry بی‌خطر باشد.

## ۹.۳ نادیده گرفتن Poison Message

پیامی که همیشه Crash می‌کند (دادهٔ خراب، باگ، Schema غلط) اگر Requeue ابدی شود، کل صف را قفل یا آلوده می‌کند.

راه‌حل: محدودیت Retry + DLQ + هشدار.

## ۹.۴ صف را مثل DB یا مثل HTTP ببینید

| اشتباه | واقعیت |
|--------|--------|
| «Broker منبع حقیقت کسب‌وکار است» | معمولاً DB دامنه منبع حقیقت است؛ Broker حمل رویداد/کار است |
| «به‌جای همهٔ APIها صف بگذار» | مسیرهای Sync کاربر اغلب HTTP می‌مانند |
| «اگر در صف است یعنی Commit شده» | Publish و Transaction دیتابیس دو دنیا هستند مگر Outbox |

## ۹.۵ بدون Correlation و Log ساختن سیستم توزیع‌شده

وقتی پیام از ۵ سرویس رد می‌شود، بدون `correlationId` / Trace، Debugging جهنم می‌شود.

حداقل:

- `correlationId` از لبهٔ ورود؛
- Log کردن `messageId` و `type`؛
- متریک Lag و نرخ خطا.

## ۹.۶ Ordering سراسری را بدیهی فرض کردن

«پیام‌ها به ترتیب ارسال مصرف می‌شوند» در مقیاس افقی تضمین عمومی نیست.

اگر ترتیب برای یک موجودیت مهم است، Key/Partition یا صف تک‌نخی برای همان موجودیت طراحی کنید — و هزینهٔ Throughput را بپذیرید.

## ۹.۷ یک Topic/Queue برای همه چیز

`everything` یا `main` به‌زودی:

- ACL و Schema را غیرممکن می‌کند؛
- مصرف‌کننده‌های نامرتبط را به هم قاطی می‌کند؛
- Retention و اولویت را خراب می‌کند.

نام‌گذاری بر اساس Bounded Context و نوع رویداد بهتر است: `order.events`، `billing.commands`.

## ۹.۸ Payload غول‌آسا و Schema بی‌نسخه

- فایل بزرگ داخل پیام؛
- هر روز فیلد را Rename کردن بدون Version؛
- Consumer قدیمی می‌شکند و کسی نمی‌فهمد چرا.

## ۹.۹ نبود Backpressure ذهنی

اگر Producer سریع‌تر از Consumer باشد، صف رشد می‌کند. حافظه، دیسک، و تأخیر بالا می‌رود.

نیاز دارید: مقیاس Worker، محدودیت Publish، هشدار روی Depth/Lag، و گاهی کاهش کار غیرضروری.

## ۹.۱۰ امنیت را «بعداً» گذاشتن

Broker باز روی شبکه، بدون TLS، با کاربر/پسورد پیش‌فرض، یعنی لولهٔ فرمان به قلب سیستم.

حداقل دفاعی را از روز اول بگذارید ([فصل ۱۶](16-security-and-hardening.md)).

## ۹.۱۱ چک‌لیست قبل از Production

1. استراتژی ACK و Retry روشن است؟
2. DLQ و آلارم برای Poison Message دارید؟
3. Consumerها Idempotent هستند؟
4. Publish از روی Transaction با Outbox/هم‌ارز فکر شده؟
5. Lag/Depth مانیتور می‌شود؟
6. Schema و Version دارید؟
7. AuthN/AuthZ و TLS فعال است؟
8. نام Queue/Topic معنادار و جداسازی‌شده است؟
9. تست شکست Consumer و Broker انجام شده؟
10. Runbook برای «صف پر شد» نوشته شده؟

## ۹.۱۲ جمع‌بندی

- Duplicate و شکست جزئی طبیعی‌اند؛ انکارشان خطرناک است.
- Auto-ack، Poison Message و Outbox سه‌گانه‌ای هستند که زود سیستم را لو می‌دهند.
- Observability و امنیت را به فاز ۲ نیندازید.
- صف جادو نیست؛ طراحی قرارداد و شکست است که سیستم را بالغ می‌کند.

**بعدی:** [فصل ۱۰ — تضمین تحویل و ACK](10-delivery-guarantees.md)
