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

# ۲۰. Observability و عملیات روزمره

**هدف یادگیری:** بدانید بعد از Deploy چه چیزی را باید ببینید، چه هشداری مفید است، و عملیات سالم چه شکلی دارد.

**پیش‌نیاز:** [فصل ۱۶](16-cloud-architecture-patterns.md) و [فصل ۱۸](18-reliability-ha-backup-dr.md)

**خروجی پایان فصل:** برای یک API سه سیگنال طلایی و چند Alert مفید تعریف کنید.

---

## ۲۰.۱ Observability یعنی چه؟

توانایی پرسیدن سؤال‌های جدید از سیستم در حال اجرا، نه فقط دیدن چند Graph از پیش‌تعریف‌شده.

سه ستون کلاسیک:

| ستون | سؤال |
|------|------|
| Metrics | حالا سلامت عددی چیست؟ (CPU، Latency، Error Rate) |
| Logs | دقیقاً چه اتفاقی افتاد؟ |
| Traces | یک درخواست بین سرویس‌ها کجا کند/خراب شد؟ |

در Cloud علاوه بر این‌ها: Audit Log تغییرات زیرساخت و IAM حیاتی است.

## ۲۰.۲ چهار سیگنال طلایی (الهام از SRE)

برای سرویس کاربر‌رو:

1. **Latency** — چقدر طول می‌کشد؟
2. **Traffic** — چقدر تقاضا هست؟
3. **Errors** — چند درصد شکست؟
4. **Saturation** — چقدر به سقف منابع نزدیکیم؟ (CPU، Connection، Queue Depth)

اگر فقط یکی را می‌توانید شروع کنید: **Error Rate + Latency p95**.

## ۲۰.۳ Alert خوب در برابر نویز

Alert باید:

- اقدام‌پذیر باشد؛
- به درد کاربر بخورد (Symptom-based بهتر از «CPU بالاست» تنها)؛
- Owner داشته باشد؛
- در ساعت ۳ صبح ارزش بیدار کردن داشته باشد یا به کانال روزانه برود.

ضد الگو: ۲۰۰ Alert که همه Mute شده‌اند.

## ۲۰.۴ عملیات روزمره Cloud

چک‌لیست Ops سالم:

- داشبورد سرویس‌های حیاتی؛
- On-call چرخشی با Runbook؛
- تغییر زیرساخت از طریق کد/PR تا حد ممکن؛
- پنجرهٔ Maintenance مشخص؛
- پیگیری Ticket حادثه با Postmortem بدون سرزنش؛
- مدیریت Patch و Certificate؛
- ظرفیت‌بینی قبل از کمپین بازاریابی.

## ۲۰.۵ Incident با حداقل ساختار

1. Detect
2. Triage (شدت)
3. Mitigate (اول آتش را خاموش کن)
4. Communicate (وضعیت به ذی‌نفعان)
5. Recover
6. Learn (چه کنترلی جلوی تکرار را می‌گیرد؟)

در Cloud ابزار Rollback، Scale Out اضطراری و Failover باید از قبل تمرین شده باشند؛ وسط بحران کشف نشوند.

## ۲۰.۶ ارتباط Observability با هزینه و امنیت

- لاگ بیش از حد گران است؛ نمونه‌گیری و Retention هوشمند؛
- متریک‌های IAM و Config Change بخشی از امنیت‌اند؛
- صورتحساب ناگهانی خودش یک سیگنال Incident است (ماینینگ یا Misconfig).

## ۲۰.۷ حداقل Viable Observability برای شروع

برای یک API کوچک:

- Health endpoint؛
- متریک Latency و 5xx؛
- لاگ ساخت‌یافته با Request Id؛
- هشدار روی Error Rate؛
- هشدار روی Budget؛
- Audit Log حساب Cloud روشن.

بعداً Tracing توزیع‌شده را وقتی بیش از یک سرویس شد اضافه کنید.

---

**قبلی:** [۱۹. FinOps](19-cost-finops-and-optimization.md) · **بعدی:** [۲۱. IaC و Landing Zone](21-iac-landing-zone-well-architected.md)
