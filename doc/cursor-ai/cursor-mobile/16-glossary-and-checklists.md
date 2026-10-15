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

# ۱۶. واژه‌نامه، چک‌لیست و مرجع فشرده

**هدف یادگیری:** مراجعهٔ سریع بدون بازخوانی همهٔ فصل‌ها.

**پیش‌نیاز:** هیچ برای مراجعه؛ برای فهم عمیق فصل‌های قبل.

**خروجی پایان فصل:** چک‌لیست جیبی برای قبل از ترک میز و قبل از Merge از موبایل.

---

## ۱۶.۱ واژه‌نامه فشرده

| واژه | معنی عملی |
|------|-----------|
| Cloud Agent | Agent روی VM ابری؛ لپ‌تاپ شما لازم نیست روشن باشد |
| Remote Control | هدایت Agent محلی از موبایل؛ Tool روی PC شما اجرا می‌شود |
| PWA | نصب وب‌اپ روی Home Screen (مسیر اصلی Android) |
| Agents Window | پنجرهٔ دسکتاپ مخصوص Agentها؛ Remote Control اینجاست |
| Move to Cloud | انتقال Session محلی به Cloud؛ Uncommitted معمولاً نمی‌آید |
| Follow-up | پیام بعدی به همان Agent |
| Live Activities | ویجت وضعیت Agent روی Lock Screen آیفون |
| Runtime Secret | Secretای که در خروجی‌ها Redact می‌شود |
| Self-Hosted Machine | اجرای Tool روی سخت‌افزار تحت کنترل شما/تیم |
| Privacy Mode (Legacy) | حالتی که Cloud Agents را معمولاً بلاک می‌کند |

## ۱۶.۲ چک‌لیست قبل از ترک میز شرکت

- [ ] اگر کار باید با PC پیش برود: `/remote-control` زدم و Keep awake روشن است
- [ ] اگر کار می‌تواند ابری شود: Move to Cloud یا از اول Cloud زدم
- [ ] تغییرات مهم Commit شده‌اند
- [ ] Repo در موبایل دیده می‌شود
- [ ] سیاست IT برای روشن ماندن دستگاه رعایت شده

## ۱۶.۳ چک‌لیست شروع کار از خانه با گوشی

- [ ] مسیر درست انتخاب شده (Cloud در برابر Remote Control)
- [ ] Prompt محدوده و معیار Done دارد
- [ ] Secret در چت نیست
- [ ] بعد از شروع، قفل گوشی مانع Cloud نیست (برای Remote Control مانع PC خوابیده است)

## ۱۶.۴ چک‌لیست Review/Merge موبایلی

- [ ] فایل غیرمنتظره نیست
- [ ] Auth/پرداخت/Migration را دقیق دیدم یا به دسکتاپ موکول کردم
- [ ] Checks را دیدم
- [ ] Follow-up لازم را دادم
- [ ] اگر شک دارم Merge نمی‌کنم

## ۱۶.۵ لینک‌های رسمی

- [Cursor for iOS docs](https://cursor.com/docs/cloud-agent/mobile)
- [Mobile app help](https://cursor.com/help/ai-features/mobile-app)
- [Cloud Agents](https://cursor.com/docs/cloud-agent)
- [Agents web](https://cursor.com/agents)
- [Mobile marketing page](https://cursor.com/mobile)
- [Security & network](https://cursor.com/docs/cloud-agent/security-network)

## ۱۶.۶ نقشهٔ برگشت به فصل‌ها

- مدل ذهنی → [۱](01-mental-model-mobile-is-not-ide.md)
- انتخاب مسیر → [۲](02-three-paths-web-ios-remote.md) و [۱۴](14-scenario-decision-playbook.md)
- Android/PWA → [۴](04-web-and-pwa-any-phone.md)
- iOS → [۵](05-cursor-for-ios-app.md)
- Remote Control → [۹](09-remote-control-local-machine.md)
- عیب‌یابی → [۱۱](11-common-mistakes-and-troubleshooting.md)
- امنیت سازمانی → [۱۲](12-security-company-policy-trust.md) و [۱۳](13-private-network-self-hosted-enterprise.md)

---

**قبلی:** [آزمایشگاه‌ها](15-hands-on-labs.md)  
**بازگشت به فهرست:** [00-README](00-README.md)
