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

# ۸. آماده‌سازی Cloud Environment برای موفقیت موبایلی

**هدف یادگیری:** طوری Environment بسازید که Agent از موبایل واقعاً کار را تمام کند، نه فقط کد حدس بزند.

**پیش‌نیاز:** [فصل ۳](03-prerequisites-plan-privacy-git.md)، آشنایی با مفاهیم فصل ۱۵ راهنمای Cursor

**خروجی پایان فصل:** بدانید بدون چه چیزهایی موبایل «کار می‌کند اما بی‌فایده» می‌شود.

---

## ۸.۱ چرا Environment برای موبایل حیاتی‌تر است؟

روی دسکتاپ اگر Agent گیر کند، خودتان Terminal را باز می‌کنید. روی موبایل آن مسیر فرعی را ندارید. پس Agent باید بتواند:

- وابستگی‌ها را نصب کند؛
- تست/lint را اجرا کند؛
- در صورت نیاز به سرویس‌های لازم برسد؛
- نتیجه را به‌صورت PR/Artifact برگرداند.

## ۸.۲ حداقل پیکربندی مفید

از داشبورد Cloud Agents:

1. Repo(ها) را انتخاب کنید.
2. دستورهای Install / Start / Test را تعریف کنید (Snapshot، Dockerfile، یا `.cursor/environment.json` طبق مستند روز).
3. Secrets را اضافه کنید (ترجیحاً Runtime Secret برای کلیدهای حساس).
4. یک Run آزمایشی از وب بزنید و Verify کنید.
5. تازه از موبایل استفادهٔ روزمره را شروع کنید.

منبع: [Cloud agent setup](https://cursor.com/docs/cloud-agent/setup).

## ۸.۳ Secrets را در Prompt ننویسید

اشتباه رایج موبایلی: عجله و چسباندن Token داخل چت گوشی.

درست:

- Secret در Dashboard؛
- در Prompt فقط نام منطقی نیاز («از `DATABASE_URL` استفاده کن»)؛
- بعد از افزودن Secret، Agent جدید شروع کنید (Runهای قبلی معمولاً Secret جدید را نمی‌گیرند).

## ۸.۴ شبکه و وابستگی‌های خصوصی

اگر Package Registry یا API داخلی فقط از شبکهٔ شرکت در دسترس است:

- Allowlist / Private Network (Tailscale، Cloudflare Tunnel و مشابه)؛
- یا Self-Hosted Machines؛
- یا همان کار را با Remote Control روی PC شرکت انجام دهید.

بدون این‌ها، از خانه فقط «Clone عمومی و حدس کد» می‌گیرید.

## ۸.۵ معیار آمادگی موبایل

Environment وقتی برای موبایل Ready است که:

- [ ] یک Agent آزمایشی بدون دخالت دستی دسکتاپ تست را اجرا کند
- [ ] PR با توضیح قابل‌فهم بسازد
- [ ] Secret حساس در Transcript لو نرود
- [ ] زمان Setup برای شما قابل تحمل باشد (اولین Runها کندترند؛ طبیعی است)

## ۸.۶ جمع‌بندی

موبایل کیفیت UX را می‌آورد؛ Environment کیفیت نتیجه را. اول VM را مهندس کنید، بعد گوشی را جیب‌تان بگذارید.

**قبلی:** [Review و Merge](07-review-followup-and-merge.md)  
**بعدی:** [Remote Control](09-remote-control-local-machine.md)
