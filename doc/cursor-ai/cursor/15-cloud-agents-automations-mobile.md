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

# ۱۵. Cloud Agents، Automations و Mobile

**هدف یادگیری:** کارهایی که نیاز به حضور پای لپ‌تاپ ندارند را به Cloud Agent و Automation بسپارید.

**پیش‌نیاز:** [فصل ۶](06-agent-mode-and-prompting.md) و [فصل ۱۴](14-git-pr-and-bugbot.md)

**خروجی پایان فصل:** بدانید چطور یک وظیفه را در Cloud اجرا کنید، محدودیت Move to Cloud چیست، و Automation چه وقت مناسب است.

---

## ۱۵.۱ Cloud Agent چیست؟

Cloud Agents همان منطق Agent را در VM ابری ایزوله اجرا می‌کنند؛ نه روی ماشین محلی شما. می‌توانند بیلد بگیرند، تست کنند، UI را با Desktop/Browser واقعی تمرین کنند، و PR بسازند.

قبلاً با نام Background Agents هم شناخته می‌شدند.

منابع: [Cloud Agents help](https://cursor.com/help/ai-features/cloud-agents.md)، [Cloud Agent docs](https://cursor.com/docs/cloud-agent.md).

معمولاً روی پلن‌های پولی در دسترس‌اند.

## ۱۵.۲ چه کارهایی برای Cloud مناسب‌اند؟

مناسب:

- فیچر متوسط با تست و PR
- اصلاح CI شکست‌خورده
- کارهای طولانی که نمی‌خواهید لپ‌تاپ درگیر باشد
- چندریپویی (frontend + backend) در یک Environment

نامناسب:

- نیاز فوری به فایل Uncommitted محلی
- وابستگی به ابزار فقط‌محلی که در VM نیست
- تغییرات یک‌خطی که Review محلی سریع‌تر است

## ۱۵.۳ راه‌اندازی Environment

از داشبورد Cloud Agents:

1. اتصال GitHub / GitLab / Azure DevOps / Bitbucket Cloud
2. انتخاب یک یا چند ریپو
3. Secrets و متغیرهای محیطی
4. در صورت نیاز Dockerfile / تنظیمات شبکه
5. Verify setup

جزئیات: [Cloud Agent setup](https://cursor.com/docs/cloud-agent/setup.md).

## ۱۵.۴ شروع یک وظیفهٔ ابری

راه‌های رایج:

- در Cursor: انتخاب **Cloud** زیر ورودی Agent
- وب: [cursor.com/agents](https://cursor.com/agents)
- Slack: `@Cursor`
- GitHub/Bitbucket: کامنت `@cursor`
- Linear: `@Cursor`
- API: Cloud Agent API
- CLI: پیام با پیشوند `&` برای handoff

## ۱۵.۵ نکتهٔ حیاتی: Move to Cloud

«Move to Cloud» معمولاً:

- تاریخچهٔ مکالمه را منتقل می‌کند
- از وضعیت تمیز Git روی ریموت شروع می‌کند
- **تغییرات Uncommitted محلی را Snapshot نمی‌کند**

پس قبل از انتقال، Commit یا Stash کنید اگر به آن تغییرات نیاز دارید.

## ۱۵.۶ قابلیت‌های مهم Cloud

- تست با Browser/Desktop داخل VM
- پیوست Screenshot/Video/Log به PR
- پشتیبانی MCP (HTTP/stdio + OAuth در صورت پیکربندی)
- اجرای Hooks ریپو (`.cursor/hooks.json`)
- تلاش برای Fix کردن شکست GitHub Actions روی PRهای خودش (در پلن‌های تیمی؛ قابل خاموش‌کردن)

## ۱۵.۷ Automations

Automations یعنی اجرای Cloud Agent روی زمان‌بندی یا رویداد:

- Cron / Schedule
- رویداد GitHub
- Slack / Linear / PagerDuty
- Webhook

راه‌اندازی: [cursor.com/automations](https://cursor.com/automations)  
مستند: [Automations](https://cursor.com/docs/cloud-agent/automations.md)

مثال‌های خوب:

- هر شب گزارش تست‌های Flaky
- با باز شدن Issue با برچسب `good-first-agent` یک Draft PR بساز
- با Alert مشخص، Runbook اولیه را اجرا کن (با مراقبت امنیتی)

## ۱۵.۸ Mobile

اپ موبایل برای پیگیری و گفتگو با Cloud Agents مفید است؛ انتظار IDE کامل ویرایشی نداشته باشید. برای «هل دادن کار» و Review سبک مناسب است.

مسیرهای رسمی فعلی:

- **Web / PWA:** [cursor.com/agents](https://cursor.com/agents) روی هر گوشی (مسیر اصلی Android با Install App در Chrome)
- **Cursor for iOS:** اپ بومی برای شروع/هدایت Agent، Review/Merge PR، Voice و Live Activities
- **Remote Control:** هدایت Agent روی کامپیوتر روشن از گوشی (`/remote-control` در Agents Window؛ PC باید بیدار بماند)

آموزش کامل Zero→Expert برای کار از خانه/بیرون شرکت:

→ [doc/cursor-mobile](../cursor-mobile/00-README.md)

## ۱۵.۹ هزینه و Privacy

- هزینه معمولاً بر اساس مدل و Token/API Pricing است
- Privacy Mode با Cloud Agents سازگار است؛ جزئیات شبکه‌ای را در مستند امنیتی بخوانید
- Secrets را فقط در Environment Scoped قرار دهید، نه در Prompt

## ۱۵.۱۰ جمع‌بندی و گام بعد

Cloud Agent کار را از لپ‌تاپ جدا می‌کند؛ Automation آن را به رویداد وصل می‌کند. موفقیت به Environment درست، Secret درست، و وظیفهٔ خوش‌تعریف وابسته است.

**قبلی:** [Git و Bugbot](14-git-pr-and-bugbot.md)  
**بعدی:** [CLI، Headless و SDK](16-cli-headless-and-sdk.md)
