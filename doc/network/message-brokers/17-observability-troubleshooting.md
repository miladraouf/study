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

# ۱۷. Observability و عیب‌یابی

**هدف یادگیری:** سیگنال‌های درست را بشناسید و مشکلات رایج Messaging را روشمند جدا کنید.

**پیش‌نیاز:** [فصل ۱۶ — امنیت و سخت‌سازی](16-security-and-hardening.md)

**خروجی پایان فصل:** برای «صف پر شده» و «پیام تکراری» یک مسیر تشخیص داشته باشید.

**قبلی:** [امنیت و سخت‌سازی دفاعی](16-security-and-hardening.md) | **بعدی:** [چارچوب تصمیم: کدام Broker؟](18-choosing-broker-decision-framework.md)

---

## ۱۷.۱ سه ستون مشاهده‌پذیری

| ستون | در Messaging |
|------|----------------|
| Metrics | نرخ Publish/Consume، Lag، Depth، خطای Consumer، DLQ size |
| Logs | `messageId`، `correlationId`، `eventType`، دلیل Retry |
| Traces | ادامهٔ Trace از HTTP لبه تا Publish و Consume |

بدون Correlation، سیستم Async تبدیل به جعبهٔ سیاه می‌شود.

## ۱۷.۲ متریک‌های طلایی

| متریک | چه می‌گوید |
|-------|------------|
| Publish rate | ورودی چقدر است |
| Consume rate | خروجی چقدر است |
| Queue depth / Consumer lag | کار انباشته |
| Oldest message age | تازگی SLA |
| ACK / error / retry rate | سلامت پردازش |
| DLQ depth | کار نیازمند انسان/باگ |
| Rebalance count (Kafka) | پایداری Group |
| Disk / network Broker | سلامت زیرساخت |

قانون شهودی: اگر Publish > Consume برای مدت طولانی، یا مقیاس کم است یا گیر کرده‌اید.

## ۱۷.۳ آلارم‌های پیشنهادی

- Lag / Depth بالای آستانه برای N دقیقه؛
- DLQ > 0؛
- مصرف صفر در حالی که Depth > 0 (Consumer مرده)؛
- رشد سریع Retry؛
- پر شدن دیسک Broker؛
- خطای Auth ناگهانی (ممکن است Credential چرخیده).

## ۱۷.۴ جدول عیب‌یابی سریع

| نشانه | فرضیه‌های اول | اقدام |
|-------|----------------|--------|
| Depth بالا، Consume پایین | Worker کم/کند، DB قفل، Prefetch بد | مقیاس، پروفایل، وابستگی پایین‌دست |
| Depth بالا، Consume صفر | Crash، Autoscale، قطع مجوز، گیر Rebalance | سلامت Pod/Process، لاگ استارت |
| Duplicate اثر | At-least-once بدون Idempotency | کلید یکتا، Inbox |
| پیام گم | At-most-once، Publish بدون Confirm، Retention کوتاه | Confirms، Outbox، بررسی Retention |
| یک Partition عقب | Poison / کندی per-key | DLQ، جداسازی کار کند |
| Latency بالا ولی Lag کم | پردازش خود کند است نه صف | بهینه‌سازی Handler |
| همه چیز کند | دیسک Broker، شبکه، GC | متریک زیرساخت |

## ۱۷.۵ Poison Message را چطور ببینید؟

علائم:

- یک Offset/پیام خاص مدام خطا؛
- Retry rate بالا روی همان `messageId`؛
- Lag فقط در یک Partition/صف.

اقدام: به DLQ بفرستید، نمونه را Sanitize‌شده در تیکت بگذارید، Fix کنید، Replay کنید.

## ۱۷.۶ Debugging توزیع‌شده

چک‌لیست ردگیری یک درخواست کاربر:

1. `correlationId` را از Gateway بردارید؛
2. Publish مربوط را در Log پیدا کنید؛
3. Consume را در سرویس هدف پیدا کنید؛
4. اثر DB / فراخوانی بیرونی را ببینید؛
5. ACK/Commit را تأیید کنید؛
6. اگر نیست: Outbox، DLQ، یا خطا را جستجو کنید.

## ۱۷.۷ داشبورد حداقل Viable

یک صفحه با:

- Lag/Depth per queue/topic؛
- نرخ خطا و DLQ؛
- تعداد Consumer فعال؛
- p99 زمان پردازش؛
- سلامت Broker (دیسک، CPU، لینک Replica).

زیادی متریک بدون آلارم قابل‌عمل، نویز است.

## ۱۷.۸ جمع‌بندی

- Lag و DLQ دو سیگنال زندگی یا مرگ‌اند.
- هر پیام باید قابل ردگیری با Id و Correlation باشد.
- Duplicate و Loss را با فرضیه و شواهد جدا کنید، نه با حدس.
- Observability بخشی از طراحی Messaging است، نه افزونهٔ بعدی.

**بعدی:** [فصل ۱۸ — چارچوب تصمیم: کدام Broker؟](18-choosing-broker-decision-framework.md)
