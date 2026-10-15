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

# ۲۱. مرجع فشرده، واژه‌نامه، میان‌برها و چک‌لیست‌ها

**هدف یادگیری:** مراجعهٔ سریع بدون بازخوانی همهٔ فصل‌ها.

**پیش‌نیاز:** هیچ؛ اما برای فهم عمیق به فصل‌های لینک‌شده بروید.

**خروجی پایان فصل:** یک صفحهٔ مرجع عملی روی میز کارتان.

---

## ۲۱.۱ جدول انتخاب ابزار/Mode

| نیاز | ابزار |
|------|-------|
| تکمیل حین تایپ | Tab |
| ویرایش موضعی | Inline Edit (`Ctrl/Cmd+K`) |
| فهم بدون تغییر | Ask |
| طراحی قبل از کد | Plan |
| پیاده‌سازی چندفایلی | Agent |
| باگ با نیاز به Evidence | Debug |
| کار طولانی بدون لپ‌تاپ | Cloud Agent |
| CI/اسکریپت | CLI Headless |
| استاندارد پایدار | Rules |
| گردش‌کار تخصصی | Skills |
| اتصال سیستم بیرونی | MCP |
| Guardrail اجرایی | Hooks |

## ۲۱.۲ میان‌برهای کلیدی

| عمل | Win/Linux | Mac |
|-----|-----------|-----|
| Agent / Sidepanel | `Ctrl+I` یا `Ctrl+L` | `Cmd+I` یا `Cmd+L` |
| Inline Edit | `Ctrl+K` | `Cmd+K` |
| Mode Menu | `Ctrl+.` | `Cmd+.` |
| چرخش Mode | `Shift+Tab` | `Shift+Tab` |
| تعویض مدل | `Ctrl+/` | `Cmd+/` |
| قبول Tab | `Tab` | `Tab` |
| Command Palette | `Ctrl+Shift+P` | `Cmd+Shift+P` |

## ۲۱.۳ قالب Prompt آماده‌کپی

```text
هدف:
زمینه/مسیرها:
محدودیت‌ها (انجام نده / فقط این فایل‌ها):
معیار پذیرش:
روش تأیید (تست/دستی):
خروجی نهایی: خلاصه Diff + ریسک‌ها
```

## ۲۱.۴ مسیرهای پیکربندی مهم

| مسیر | نقش |
|------|-----|
| `.cursor/rules/*.mdc` | Project Rules |
| `AGENTS.md` | راهنمای Agent بین‌ابزاری |
| `.cursor/mcp.json` | MCP پروژه |
| `~/.cursor/mcp.json` | MCP سراسری |
| `.cursor/skills/**/SKILL.md` | Skills پروژه |
| `.cursor/hooks.json` | Hooks |
| `.cursor/agents/` | Subagents سفارشی |
| `.cursorignore` | Ignore اختصاصی Cursor |

## ۲۱.۵ واژه‌نامه فشرده

| اصطلاح | معنی |
|--------|------|
| Agent | دستیار ابزاردار که خودش حلقهٔ کار را جلو می‌برد |
| Ask Mode | حالت فقط‌خواندنی برای توضیح و اکتشاف |
| Plan Mode | طراحی و تأیید طرح قبل از پیاده‌سازی |
| Debug Mode | تمرکز روی شواهد Runtime برای باگ سخت |
| Tab | تکمیل خودکار پیش‌بینانه |
| Inline Edit | ویرایش دستوری روی Selection |
| Context | اطلاعات دیده‌شده توسط مدل |
| Indexing | ساخت نمایه از کدبیس برای بازیابی بهتر |
| Checkpoint | اسنپ‌شات محلی برای Undo تغییرات Agent |
| Diff | تفاوت قبل/بعد فایل |
| Rules | دستورالعمل‌های پایدار رفتار |
| Skills | بسته‌های گردش‌کار/دانش تخصصی |
| Hooks | قلاب‌های چرخهٔ عمر برای کنترل/اتوماسیون |
| MCP | پروتکل اتصال به ابزار و دادهٔ بیرونی |
| Cloud Agent | Agent روی VM ابری |
| Automation | اجرای رویدادمحور/زمان‌بندی‌شدهٔ Cloud Agent |
| Bugbot | Review خودکار PR |
| Subagent | Agent تخصصی با Context جدا |
| Max Mode | حالت سنگین‌تر/پرهزینه‌تر برای کارهای سخت |
| Privacy Mode | تنظیمات حریم داده |
| Run Mode | سیاست تأیید اجرای Tool/Shell |
| Headless | اجرای غیرتعاملی CLI |
| SDK | کتابخانه برای ساخت روی قابلیت‌های Cursor |

## ۲۱.۶ چک‌لیست شروع روز

- [ ] روی Branch درست هستم
- [ ] Privacy/مدل پیش‌فرض درست است
- [ ] MCPهای غیرلازم خاموش‌اند
- [ ] برای وظیفهٔ اول Chat تازه باز کردم

## ۲۱.۷ چک‌لیست قبل از Accept Diff

- [ ] فایل غیرمنتظره نیست
- [ ] Auth/Payment/Migration دوباره خوانده شد
- [ ] تست مرتبط پاس است
- [ ] Secret جدید نیست
- [ ] Scope همان Issue است

## ۲۱.۸ چک‌لیست قبل از PR

- [ ] Commitها اتمی و با پیام معنادارند
- [ ] توضیح PR کامل است
- [ ] CI محلی/دور بررسی شد
- [ ] Bugbot/Review انسانی برنامه‌ریزی شد

## ۲۱.۹ چک‌لیست امنیتی ۳۰ ثانیه‌ای

- [ ] `.env` Ignore است
- [ ] توکن در Prompt نیست
- [ ] Run Mode قفل بی‌خردانه نیست/بیش‌ازحد باز نیست
- [ ] Cloud Secrets حداقل‌اند

## ۲۱.۱۰ لینک‌های رسمی منتخب

- [Docs home / llms.txt](https://cursor.com/llms.txt)
- [Agent overview](https://cursor.com/docs/agent/overview.md)
- [Agent help](https://cursor.com/help/ai-features/agent.md)
- [Rules](https://cursor.com/docs/rules.md)
- [Skills](https://cursor.com/docs/skills.md)
- [MCP](https://cursor.com/docs/mcp.md)
- [Cloud Agents](https://cursor.com/docs/cloud-agent.md)
- [CLI](https://cursor.com/docs/cli/overview.md)
- [Bugbot](https://cursor.com/docs/bugbot.md)
- [Models & pricing](https://cursor.com/docs/models-and-pricing.md)
- [Keyboard shortcuts](https://cursor.com/help/customization/keyboard-shortcuts.md)

## ۲۱.۱۱ مسیر بازگشت به نقشه

بازگشت به فهرست کامل: [00-README.md](00-README.md)

اگر تازه‌کارید: از [فصل ۱](01-what-is-cursor-and-ai-coding.md)  
اگر می‌خواهید امروز کار کنید: [فصل ۲](02-installation-migration-and-first-project.md) → [فصل ۶](06-agent-mode-and-prompting.md) → [فصل ۱۰](10-rules-and-project-conventions.md)

**قبلی:** [آزمایشگاه‌ها](20-hands-on-labs-and-expert-projects.md)
