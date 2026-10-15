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

# راهنمای جامع Cursor؛ از صفر تا سطح Expert

این مجموعه، Cursor (ویرایشگر کد مبتنی بر AI) را از مفاهیم پایه و نصب تا Agent Mode (حالت عامل)، Rules (قواعد پروژه)، MCP، Cloud Agents، CLI و استقرار سازمانی آموزش می‌دهد. هر فصل یک سند مستقل است؛ بااین‌حال، ترتیب پیشنهادی فصل‌ها یک مسیر یادگیری پیوسته می‌سازد.

> Cursor فقط یک Chat در کنار کد نیست. Cursor یک IDE است که Indexing (شاخص‌گذاری کد)، Tab Completion (تکمیل خودکار)، Inline Edit، Agent با Tool Calling، Rules، Skills، Hooks، MCP و Cloud Agents را در یک جریان کاری واحد یکپارچه کرده است.

## ۱. Cursor در یک نگاه

در یک جلسهٔ معمولی:

1. پوشهٔ پروژه را باز می‌کنید؛ Cursor شروع به Indexing می‌کند.
2. با Tab یا Inline Edit (`Ctrl+K`) ویرایش‌های محلی می‌گیرید.
3. با Agent (`Ctrl+I`) یک وظیفهٔ چندفایلی را توصیف می‌کنید.
4. Agent با جستجو، خواندن فایل، ویرایش، Terminal و در صورت نیاز Browser کار را جلو می‌برد.
5. تغییرات را در Diff (تفاوت) بررسی می‌کنید؛ در صورت نیاز Checkpoint (نقطهٔ بازگشت) را Restore می‌کنید.
6. Rules، Skills و MCP رفتار و دسترسی Agent را پایدار و قابل‌تکرار می‌کنند.

سه پرسش اصلی در کار با Cursor عبارت‌اند از:

- آیا Context (بافت) کافی و درست به مدل رسیده است؟
- آیا Mode و Model مناسب وظیفه انتخاب شده‌اند؟
- آیا تغییرات قبل از Commit/PR بررسی و محدود شده‌اند؟

پاسخ حرفه‌ای به هر سه پرسش ضروری است. داشتن اشتراک Pro به‌تنهایی کیفیت خروجی را تضمین نمی‌کند.

## ۲. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [Cursor چیست و مدل ذهنی AI Coding](01-what-is-cursor-and-ai-coding.md)
2. [نصب، مهاجرت از VS Code/JetBrains و اولین پروژه](02-installation-migration-and-first-project.md)
3. [Context، Indexing، Privacy و مرزهای اعتماد](03-context-indexing-and-privacy.md)
4. [رابط کاربری، Modeها و میان‌برهای کلیدی](04-ui-modes-and-keyboard-map.md)

خروجی این سطح: درک تفاوت Editor و Agent، نقش Context، مسیر نصب، و انتخاب Mode مناسب بدون سردرگمی.

### سطح دوم: Daily Use (استفادهٔ روزمره)

5. [Tab، Inline Edit و Chat پایه](05-tab-inline-edit-and-chat.md)
6. [Agent Mode و هنر Prompting](06-agent-mode-and-prompting.md)
7. [Ask، Plan و Debug Mode](07-ask-plan-debug-modes.md)
8. [بررسی Diff، Checkpoint و بازگشت تغییرات](08-review-checkpoints-and-undo.md)
9. [مدل‌ها، Pricing و مدیریت Usage](09-models-pricing-and-usage.md)

خروجی این سطح: انجام وظایف روزمره با Mode درست، Prompt مشخص، بررسی Diff و کنترل هزینهٔ مدل.

### سطح سوم: Intermediate Customization (سفارشی‌سازی میانی)

10. [Rules، AGENTS.md و قراردادهای پروژه](10-rules-and-project-conventions.md)
11. [Context پیشرفته: @ Mentions، Docs و Ignore](11-context-mentions-docs-and-ignore.md)
12. [MCP؛ اتصال به ابزارها و داده‌های بیرونی](12-mcp-servers-and-external-tools.md)
13. [Skills، Hooks و Plugins](13-skills-hooks-and-plugins.md)
14. [Git، Pull Request و Bugbot](14-git-pr-and-bugbot.md)

خروجی این سطح: پایدارسازی رفتار Agent با Rules/Skills، اتصال MCP امن، و ورود تغییرات به جریان Git/PR.

### سطح چهارم: Advanced and Expert (پیشرفته و تخصصی)

15. [Cloud Agents، Automations و Mobile](15-cloud-agents-automations-mobile.md)
16. [CLI، Headless و SDK](16-cli-headless-and-sdk.md)
17. [Subagents و Multi-Agent Workflow](17-subagents-and-multi-agent.md)
18. [امنیت، Privacy Mode و قابلیت‌های Enterprise](18-security-privacy-and-enterprise.md)
19. [عیب‌یابی، Performance و Anti-Patternها](19-troubleshooting-performance-anti-patterns.md)

خروجی این سطح: اجرای کار ابری و خودکار، اتوماسیون با CLI/SDK، طراحی Multi-Agent، و کنترل ریسک امنیتی/عملیاتی.

### سطح پنجم: Practice and Reference (تمرین و مرجع)

20. [آزمایشگاه‌های عملی و پروژه‌های سطح Expert](20-hands-on-labs-and-expert-projects.md)
21. [مرجع فشرده، واژه‌نامه، میان‌برها و چک‌لیست‌ها](21-reference-glossary-and-checklists.md)

فصل ۲۰ مسیر اجرای آموخته‌هاست. فصل ۲۱ برای مراجعهٔ سریع طراحی شده و جای مطالعهٔ مفهومی فصل‌های قبل را نمی‌گیرد.

## ۳. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۲۱ را به‌ترتیب بخوانید. پس از هر دو یا سه فصل، آزمایش متناظر فصل ۲۰ را اجرا کنید. خروجی Agent را بدون بررسی Diff قبول نکنید.

### مسیر Developer روزمره

`01 → 02 → 04 → 05 → 06 → 07 → 08 → 10 → 14 → 21`

سپس برای MCP و Cloud، فصل‌های ۱۲ و ۱۵ را اضافه کنید.

### مسیر Team Lead / Platform

`01 → 03 → 09 → 10 → 12 → 13 → 14 → 15 → 18 → 20`

تمرکز روی Rules تیمی، MCP Allowlist، Bugbot، Automations و کنترل هزینه/امنیت.

### مسیر Automation و CI

`06 → 10 → 13 → 15 → 16 → 17 → 18 → 20`

تمرکز روی CLI Headless، Hooks، Cloud Automations و SDK.

### مسیر عیب‌یابی سریع

ابتدا فصل ۱۹ و چک‌لیست فصل ۲۱ را ببینید؛ سپس بر اساس نشانه:

- Agent اشتباه یا ناقص عمل می‌کند: فصل‌های ۶، ۷، ۱۰ و ۱۱؛
- Context زیاد یا کم است: فصل‌های ۳ و ۱۱؛
- MCP کار نمی‌کند: فصل ۱۲؛
- هزینه بالا است: فصل ۹؛
- مشکل Privacy/سازمانی: فصل ۱۸؛
- Cloud Agent ناموفق است: فصل ۱۵.

## ۴. دامنهٔ مجموعه

**داخل دامنه:**

- Desktop Cursor، Agent Modes، Tab، Inline Edit
- Rules، Skills، Hooks، Plugins، MCP
- Cloud Agents، Automations، Bugbot
- CLI، Headless، نمای کلی SDK
- امنیت، Privacy، مبانی Enterprise
- جریان Git/PR و عیب‌یابی عملی

**عمداً خارج از دامنه (یا فقط اشاره):**

- آموزش کامل زبان برنامه‌نویسی یا Framework خاص
- جزئیات حقوقی قرارداد Enterprise و قیمت‌گذاری لحظه‌ای (باید از داشبورد رسمی خوانده شود)
- پیاده‌سازی کامل MCP Server از صفر (مفاهیم و پیکربندی پوشش داده می‌شود)

قیمت‌ها، نام مدل‌ها و UI ممکن است تغییر کنند؛ در موارد حساس، [مستندات رسمی Cursor](https://cursor.com/docs) و Dashboard را منبع حقیقت بدانید.

## ۵. اصولی که در تمام فصل‌ها ثابت‌اند

- Context درست مهم‌تر از Prompt طولانی و مبهم است.
- Mode را با هدف عوض کنید: Ask برای فهم، Plan برای طراحی، Agent برای اجرا، Debug برای شواهد Runtime.
- هر تغییر Agent را مثل کد همکار بررسی کنید؛ نه مثل خروجی جادویی.
- Secrets را در Chat، Rules یا `mcp.json` هاردکد نکنید؛ از Environment Variable استفاده کنید.
- Checkpoint جایگزین Git نیست؛ برای تاریخچهٔ پایدار Commit بزنید.
- Rules کوتاه، مشخص و نسخه‌شده بهتر از یک فایل عظیم و متناقض‌اند.
- MCP قدرت می‌دهد و سطح حمله را هم بالا می‌برد؛ منبع و مجوز را بررسی کنید.
- Privacy Mode و سیاست سازمانی را قبل از کار روی کد حساس فعال/تأیید کنید.

## ۶. معیار رسیدن به سطح Expert

پس از پایان این مجموعه، فرد باید بتواند:

- تفاوت Tab، Inline Edit، Ask، Plan، Agent و Debug را با مثال توضیح دهد؛
- Context را با @ Mention، Rules، Ignore و Indexing مدیریت کند؛
- Prompt قابل‌اجرا با معیار پذیرش و محدودیت بنویسد؛
- Rules و Skills پروژه را طوری طراحی کند که تیم یکدست کار کند؛
- MCP را امن پیکربندی و عیب‌یابی کند؛
- Cloud Agent یا Automation را برای یک جریان واقعی راه‌اندازی کند؛
- با CLI در حالت تعاملی و Headless کار کند؛
- Diff، Checkpoint، Git و Bugbot را در یک Review Loop ترکیب کند؛
- ریسک امنیتی Agent (دستور خطرناک، نشت Secret، MCP نامطمئن) را کاهش دهد؛
- هزینهٔ مدل را با انتخاب Model/Mode و محدودهٔ وظیفه کنترل کند.

Expert بودن یعنی طراحی جریان کاری قابل‌تکرار، نه فقط «چت کردن با AI».

## ۷. قرارداد نگارشی مجموعه

- اصطلاح انگلیسی در نخستین کاربرد با توضیح فارسی آمده است.
- بلوک فرمان‌ها و مسیر فایل‌ها چپ‌به‌راست است.
- میان‌برها برای Windows/Linux با `Ctrl` و برای Mac با `Cmd` آمده‌اند؛ در متن اصلی معمولاً فرم Windows ذکر می‌شود.
- عبارت «در نسخهٔ پشتیبانی‌شده» یعنی UI یا نام قابلیت ممکن است تغییر کند؛ Settings و Docs رسمی را چک کنید.

## ۸. نقطهٔ شروع

اگر تازه با Cursor آشنا می‌شوید، از [فصل ۱](01-what-is-cursor-and-ai-coding.md) آغاز کنید.

اگر همین امروز باید کار را شروع کنید: [فصل ۲](02-installation-migration-and-first-project.md) → [فصل ۴](04-ui-modes-and-keyboard-map.md) → [فصل ۶](06-agent-mode-and-prompting.md)؛ سپس برای پایدارسازی رفتار، [فصل ۱۰](10-rules-and-project-conventions.md) را بخوانید.

اگر هدف کار از موبایل / خانه / بیرون شرکت است، علاوه بر [فصل ۱۵](15-cloud-agents-automations-mobile.md) مجموعهٔ تخصصی [cursor-mobile](../cursor-mobile/00-README.md) را بخوانید.
