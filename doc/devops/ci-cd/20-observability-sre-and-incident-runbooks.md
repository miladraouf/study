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

# ۲۰. Observability، SRE و Runbook حادثه

Pipeline و Production دو سیستم‌اند که به هم وصل‌اند. این فصل می‌گوید بعد از Deploy چه می‌بینید، و وقتی خراب شد CI/CD چه نقشی در پاسخ دارد.

**هدف یادگیری:** متریک‌های تحویل (DORA) را به متریک‌های سرویس (SLI/SLO) وصل کنید؛ Runbook Rollback و شکست CI را بنویسید؛ Alert را به Deploy ربط دهید.

**پیش‌نیاز:** [فصل ۳ — DORA](03-sdlc-manual-delivery-and-why-automation.md)، [فصل ۱۶ — Rollback](16-deployment-strategies-blue-green-canary-rollback.md)

**خروجی پایان فصل:** یک Runbook یک‌صفحه‌ای «Prod 5xx بعد از Deploy» و چند SLI پیشنهادی برای خود Pipeline دارید.

**قبلی:** [فصل ۱۹ — عملکرد و Monorepo](19-performance-cost-concurrency-and-monorepos.md) | **بعدی:** [فصل ۲۱ — معماری Platform](21-platform-architecture-policy-as-code.md)

---

## ۲۰.۱ سه لایهٔ مشاهده

| لایه | سؤال | ابزار نمونه |
|------|------|-------------|
| Pipeline | Run موفق شد؟ چقدر طول کشید؟ چرا صف؟ | UI Actions/GitLab، متریک Runner |
| Release | کدام نسخه الان زنده است؟ | Tag، Digest در Cluster، داشبورد Deploy |
| Runtime | کاربر رنج می‌برد؟ | Log، Metric، Trace، Error tracker |

بدون لایهٔ سوم، Canary و SLO معنا ندارند. بدون لایهٔ دوم، Rollback نمی‌دانید به چه چیزی برگردید.

هر Deploy باید یک Annotation روی داشبورد متریک بگذارد: «Deploy `app@sha256:…` at 12:04». وگرنه تشخیص «آیا این Spike از Release بود؟» حدس است.

---

## ۲۰.۲ SLI/SLO برای سرویس و برای CI

سرویس: Latency p95، Availability، نرخ خطا.

CI به‌عنوان محصول داخلی:

| SLI Pipeline | چرا |
|--------------|-----|
| درصد موفقیت `main` (غیرflake) | سلامت Trunk |
| زمان تا اولین نتیجهٔ PR | تجربهٔ Developer |
| زمان Queue p95 | ظرفیت Runner |
| flake rate | اعتماد |

SLO نمونه: «۹۵٪ PRها در ۱۰ دقیقه Check واحد را تمام کنند.» اگر نشکنید، سرمایه‌گذاری Cache/Runner توجیه دارد.

---

## ۲۰.۳ Alert بعد از Deploy

Alert باید به **نسخه** و **مالک** وصل باشد:

- Error rate > آستانه برای ۱۰ دقیقه بعد از Deploy → صفحهٔ On-call سرویس؛
- نه Alert روی هر Warning Lint.

Burn rate SLO بهتر از Threshold ثابت خام است؛ جزئیات SRE کتاب جدا می‌خواهد. حداقل عملی: مقایسهٔ پنجرهٔ ۲۰ دقیقهٔ قبل و بعد Deploy روی 5xx.

اگر Deployment پیوسته دارید، Auto-rollback روی متریک فقط وقتی متریک پایدار و Canary درصددار دارید — فصل ۱۶.

---

## ۲۰.۴ Runbook: Prod خراب بعد از انتشار

عنوان: Increase in 5xx after deploy

1. تأیید: داشبورد + کدام Digest زنده است؟
2. آیا Deploy در ۳۰ دقیقهٔ اخیر بوده؟ اگر بله، مالک Release در کانال.
3. **Mitigate:** Rollback به Digest قبلی (فرمان از پیش نوشته). موازی: Flag را خاموش کن اگر فیچر Flag دارد.
4. تأیید Recovery روی SLI.
5. ممنوع: Fix روی سرور با SSH به‌عنوان مسیر اول.
6. بعد از ثبات: Postmortem کوتاه، SHA خراب، چرا Test نگرفت، آیا Gate جدید لازم است.

Runbook در Wiki دور از Git می‌میرد. بهتر: `docs/runbooks/prod-rollback.md` در همان Repo ops یا کنار اسکریپت Deploy.

---

## ۲۰.۵ Runbook: `main` قرمز

1. اعلام در کانال مهندسی؛
2. آخرین Merge را شناسایی (`git log`)؛
3. Revert یا Fix-forward طبق [فصل ۱۵](15-debugging-failures-and-common-mistakes.md)؛
4. Deploy را متوقف کن تا `main` سبز شود (Concurrency CD را ببند).

---

## ۲۰.۶ لاگ Pipeline و Retention

لاگ Job ممکن است Secret نشت‌شده یا دادهٔ مشتری در Fixture داشته باشد. Retention و دسترسی را مثل سیستم داخلی محدود کنید. Debug طولانی را بعد از حادثه پاک یا Mask کنید.

Trace ساخت (Provenance) را برای Audit نگه دارید — [فصل ۱۷](17-security-supply-chain-oidc-and-secrets.md).

---

## ۲۰.۷ Chaos و تمرین

Rollback تست‌نشده وجود ندارد. در Staging:

- یک Deploy بد عمدی (تصویر با `/health` خراب)؛
- اجرای Runbook؛ زمان را اندازه بگیرید.

GameDay کوچک بهتر از سند کامل بدون تمرین است.

---

## ۲۰.۸ ارتباط On-call با CD

Continuous Deployment بدون On-call صادقانه نیست. اگر نیمه‌شب Merge به Prod می‌رود، کسی باید بیدار شود یا Deploy به پنجره محدود شود (فصل ۱۲).

---

**جمع‌بندی:** مشاهده یعنی بستن حلقه از Git SHA تا درد کاربر. Annotation روی Deploy، SLI برای CI و سرویس، Runbook Rollback، و تمرین. بدون این‌ها استراتژی Canary تئاتر است.

**قبلی:** [فصل ۱۹ — عملکرد و Monorepo](19-performance-cost-concurrency-and-monorepos.md) | **بعدی:** [فصل ۲۱ — معماری Platform](21-platform-architecture-policy-as-code.md)
