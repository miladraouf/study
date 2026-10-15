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

# Cursor روی موبایل؛ کار از خانه و بیرون شرکت — از صفر تا Expert

پاسخ کوتاه به سؤال اصلی:

> **بله، می‌توانید از موبایل کار را پیش ببرید** — اما نه با «باز کردن IDE کامل Cursor روی گوشی»، بلکه با **هدایت Agent**، **Review Diff/PR**، و در صورت نیاز **Remote Control** روی کامپیوتر روشنِ شرکت/خانه.

این مجموعه دقیقاً همان مسیر را آموزش می‌دهد: از خانه، تاکسی، یا بیرون شرکت، با گوشی یک کار را شروع کنید، پیگیری کنید، اصلاح کنید، و در صورت آمادگی Merge کنید — بدون اینکه لپ‌تاپ جلوی‌تان باشد.

> موبایل Cursor یک IDE ویرایشی نیست. یک **کنترل از راه دور برای Agentها** است. انتظار ویرایش خط‌به‌خط و Terminal دستی روی گوشی نداشته باشید؛ انتظار «شروع کار، هدایت، بازبینی، و ادامه روی دسکتاپ» داشته باشید.

## ۱. موضوع در یک نگاه

سه مسیر رسمی وجود دارد:

| مسیر | دستگاه | کامپیوتر شرکت لازم است؟ | مناسب برای |
|------|--------|--------------------------|------------|
| **Web / PWA** روی [cursor.com/agents](https://cursor.com/agents) | هر گوشی (Android و iOS) | خیر (برای Cloud Agent) | شروع و پیگیری کار از هر جا |
| **Cursor for iOS** (اپ بومی) | iPhone / iPad | خیر (برای Cloud Agent) | همان جریان + نوتیفیکیشن و Live Activities |
| **Remote Control** | موبایل + Cursor دسکتاپ روشن | **بله** — باید بیدار و آنلاین بماند | وقتی کار به فایل/ابزار محلی شرکت وابسته است |

جریان ذهنی روزمره:

```text
کار را طوری تعریف کنید که Agent بتواند در Cloud یا روی ماشین روشن شما اجرا کند
  → Repo و Environment از قبل آماده باشد
  → از موبایل Agent را شروع یا ادامه دهید
  → Diff / PR را Review کنید
  → Follow-up بفرستید یا Merge کنید
  → در صورت نیاز روی دسکتاپ همان Session را باز کنید
```

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- امکان‌پذیری واقعی کار با Cursor از موبایل؛
- تفاوت IDE دسکتاپ با اپ/وب موبایل؛
- مسیر Web/PWA برای Android و iOS؛
- اپ بومی Cursor for iOS؛
- Cloud Agents از موبایل؛
- Remote Control برای هدایت Agent روی کامپیوتر روشن؛
- سناریوی «از خانه / بیرون شرکت» و محدودیت‌های شرکتی؛
- امنیت، Privacy Mode، Secrets، و سیاست سازمانی؛
- عیب‌یابی، چک‌لیست و آزمایش دست‌به‌کیبورد.

عمداً خارج از دامنه (جز ارجاع):

- آموزش کامل Agent Mode و Prompting از صفر — به [راهنمای Cursor](../cursor/00-README.md) رجوع کنید؛
- جزئیات عمیق Environment و Automations — [فصل ۱۵ راهنمای Cursor](../cursor/15-cloud-agents-automations-mobile.md)؛
- دور زدن VPN، فایروال، یا سیاست امنیتی شرکت؛
- نصب IDE کامل ویرایشی روی موبایل (محصول رسمی نیست).

## ۳. پیش‌نیازها

- حساب Cursor روی پلن پولی که Cloud Agents را شامل شود (Free معمولاً فقط ورود می‌کند، شروع Agent نه)؛
- Repo روی GitHub / GitLab / Bitbucket / Azure DevOps متصل به حساب Cursor؛
- برای Remote Control: Cursor دسکتاپ نسخهٔ ۳.۹.۸ یا جدیدتر، Agents Window، و کامپیوتر بیدار/آنلاین؛
- برای iOS native: iOS / iPadOS ۲۶ یا جدیدتر؛
- آگاهی از سیاست امنیتی شرکت دربارهٔ خروج کد به Cloud.

## ۴. نقشهٔ فصل‌ها

### سطح اول: Foundations (مبانی)

1. [مدل ذهنی: موبایل چه هست و چه نیست](01-mental-model-mobile-is-not-ide.md)
2. [سه مسیر رسمی و جدول انتخاب](02-three-paths-web-ios-remote.md)
3. [پیش‌نیازها، پلن، Privacy و اتصال Git](03-prerequisites-plan-privacy-git.md)

خروجی این سطح: بدانید از موبایل چه انتظاری واقع‌بینانه است و کدام مسیر به سناریوی شما می‌خورد.

### سطح دوم: Daily Use (استفادهٔ روزمره)

4. [مسیر Web و PWA روی هر گوشی (از جمله Android)](04-web-and-pwa-any-phone.md)
5. [اپ بومی Cursor for iOS](05-cursor-for-ios-app.md)
6. [جریان‌های روزمره از خانه و بیرون شرکت](06-everyday-workflows-home-and-away.md)
7. [Review Diff، Follow-up و Merge از موبایل](07-review-followup-and-merge.md)

خروجی این سطح: بتوانید بدون لپ‌تاپ یک Agent را شروع/ادامه دهید و نتیجه را بازبینی کنید.

### سطح سوم: Intermediate (میانی)

8. [آماده‌سازی Cloud Environment برای موفقیت موبایلی](08-cloud-environment-for-mobile-success.md)
9. [Remote Control: هدایت کامپیوتر روشن از گوشی](09-remote-control-local-machine.md)
10. [جابه‌جایی کار بین دسکتاپ، وب و موبایل](10-handoff-across-devices.md)
11. [اشتباهات رایج و عیب‌یابی](11-common-mistakes-and-troubleshooting.md)

خروجی این سطح: Environment درست بسازید، Remote Control را راه‌اندازی کنید، و مشکلات رایج را تشخیص دهید.

### سطح چهارم: Advanced / Expert (پیشرفته)

12. [امنیت، سیاست شرکت و مرز اعتماد](12-security-company-policy-trust.md)
13. [شبکهٔ خصوصی، Self-Hosted و محدودیت‌های سازمانی](13-private-network-self-hosted-enterprise.md)
14. [انتخاب مسیر درست برای هر سناریو (تصمیم‌گیری Expert)](14-scenario-decision-playbook.md)

خروجی این سطح: برای تیم/شرکت مسیر امن و عملی انتخاب کنید، نه فقط «چیزی که کار می‌کند».

### سطح پنجم: Practice and Reference

15. [آزمایشگاه‌های عملی](15-hands-on-labs.md)
16. [واژه‌نامه، چک‌لیست و مرجع فشرده](16-glossary-and-checklists.md)

## ۵. ترتیب پیشنهادی مطالعه

- اگر فقط می‌خواهید امروز از خانه کار کنید: فصل‌های ۱ → ۲ → ۳ → ۴ (یا ۵) → ۶.
- اگر کامپیوتر شرکت باید فایل محلی را لمس کند: بعد از مبانی، فصل ۹ و ۱۰.
- اگر در تیم/اینترپرایز هستید: فصل‌های ۱۲ و ۱۳ را قبل از استفادهٔ جدی بخوانید.
- برای تثبیت: فصل ۱۵ را اجرا کنید؛ فصل ۱۶ را به‌عنوان مرجع کنار دست بگذارید.

## ۶. منابع رسمی

- [Cursor for iOS (docs)](https://cursor.com/docs/cloud-agent/mobile)
- [Cursor for iOS (help)](https://cursor.com/help/ai-features/mobile-app)
- [Cloud Agents](https://cursor.com/docs/cloud-agent)
- [cursor.com/agents](https://cursor.com/agents)
- [cursor.com/mobile](https://cursor.com/mobile)
- [امنیت و شبکهٔ Cloud Agents](https://cursor.com/docs/cloud-agent/security-network)

## ۷. ارتباط با مجموعه‌های دیگر

- مبانی Agent و Prompting: [doc/cursor](../cursor/00-README.md)
- خلاصهٔ Cloud/Mobile داخل راهنمای Cursor: [فصل ۱۵](../cursor/15-cloud-agents-automations-mobile.md)
- موازی‌کاری چند Agent: [doc/parallel-agents](../parallel-agents/00-README.md)
