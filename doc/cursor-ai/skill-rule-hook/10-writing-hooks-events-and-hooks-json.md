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

# ۱۰. نوشتن Hook: رویدادها و `hooks.json`

**هدف یادگیری:** Event درست را انتخاب کنید و یک `hooks.json` معتبر بنویسید.

**پیش‌نیاز:** [فصل ۳](03-decision-matrix-when-to-use-which.md)

**خروجی پایان فصل:** بدانید کدام Event برای هدف شماست و اسکلت پروژه/کاربر را بسازید.

---

## ۱۰.۱ Hook چه می‌کند؟

Process جداگانه‌ای است که روی مراحل Agent (و گاهی Tab/Workspace) قلاب می‌شود: مشاهده، مسدودسازی، تغییر ورودی، تزریق Context، یا Follow-up.

ارتباط: JSON روی stdin → منطق شما → JSON روی stdout.

## ۱۰.۲ محل فایل‌ها

**پروژه (پیشنهادی برای تیم):**

```json
{
  "version": 1,
  "hooks": {
    "afterFileEdit": [
      { "command": ".cursor/hooks/format.sh" }
    ]
  }
}
```

اسکریپت: `.cursor/hooks/format.sh` — اجرا از ریشهٔ پروژه.

**کاربر:**

```json
{
  "version": 1,
  "hooks": {
    "afterFileEdit": [
      { "command": "./hooks/format.sh" }
    ]
  }
}
```

در `~/.cursor/hooks.json` — اجرا از `~/.cursor/`.

## ۱۰.۳ فیلدهای تعریف Hook

| فیلد | معنی |
|------|------|
| `command` | فرمان/مسیر اسکریپت (نوع command) |
| `type` | `"command"` (پیش‌فرض) یا `"prompt"` |
| `prompt` | متن سیاست برای نوع prompt |
| `timeout` | ثانیه |
| `matcher` | Regex فیلتر (JS-style) |
| `failClosed` | اگر Hook خراب/Timeout شد، عمل را Block کن |
| `loop_limit` | محدودیت حلقهٔ Follow-up (مثلاً `stop`، `subagentStop`) |

## ۱۰.۴ دسته‌بندی Eventها

### Agent (Cmd+K / Agent Chat)

| Event | کاربرد رایج |
|-------|-------------|
| `sessionStart` / `sessionEnd` | آماده‌سازی / Audit نشست |
| `preToolUse` / `postToolUse` / `postToolUseFailure` | همهٔ Toolها |
| `subagentStart` / `subagentStop` | کنترل یا ادامهٔ Task/Subagent |
| `beforeShellExecution` / `afterShellExecution` | Gate یا Audit ترمینال |
| `beforeMCPExecution` / `afterMCPExecution` | Gate یا Audit MCP |
| `beforeReadFile` / `afterFileEdit` | کنترل خواندن / پس‌پردازش ویرایش |
| `beforeSubmitPrompt` | اعتبارسنجی Prompt قبل از ارسال |
| `preCompact` | مشاهدهٔ فشرده‌سازی Context |
| `stop` | پایان نسل Agent؛ Follow-up ممکن |
| `afterAgentResponse` / `afterAgentThought` | ردیابی خروجی/استدلال |

### Tab

- `beforeTabFileRead`، `afterTabFileEdit`

### App

- `workspaceOpen` — باز شدن Workspace؛ خارج از Session Agent

## ۱۰.۵ انتخابگر سریع Event

| هدف | Event |
|-----|--------|
| Block/Ask برای Shell | `beforeShellExecution` |
| Audit خروجی Shell | `afterShellExecution` |
| Format بعد از Edit | `afterFileEdit` |
| بازنویسی/Gate یک Tool خاص | `preToolUse` |
| Context اضافه بعد از Tool موفق | `postToolUse` |
| کنترل Subagent | `subagentStart` |
| حلقه بعد از Subagent | `subagentStop` |
| سیاست Prompt / Secret | `beforeSubmitPrompt` |
| محافظت MCP | `beforeMCPExecution` |

همیشه باریک‌ترین Event ممکن را بگیرید؛ `preToolUse` عمومی‌تر و پرهزینه‌تر از `beforeShellExecution` است اگر فقط Shell می‌خواهید.

## ۱۰.۶ ساخت سریع

1. `/create-hook` در Agent و توصیف هدف
2. یا دستی: `hooks.json` + اسکریپت
3. اسکریپت را Executable کنید (روی Unix: `chmod +x`)
4. رویداد واقعی را Trigger کنید
5. در Hooks settings / Hooks output کانال را برای Debug ببینید

Cursor معمولاً با Save، Config را Reload می‌کند؛ اگر نه، Restart.

## ۱۰.۷ حداقل اسکریپت سالم

```bash
#!/bin/bash
cat > /dev/null
exit 0
```

این Hook «هیچ کاری نمی‌کند» ولی ثابت می‌کند مسیر و بارگذاری درست است — نقطهٔ شروع خوب قبل از منطق پیچیده.

## ۱۰.۸ تمرین

برای پروژه یک `hooks.json` بنویسید که فقط `afterFileEdit` را به `.cursor/hooks/noop.sh` وصل کند. بارگذاری را تأیید کنید.

## ۱۰.۹ جمع‌بندی و گام بعد

Event درست نیمه‌راه موفقیت است. فصل بعد Matcher، Command/Prompt و JSON I/O را دقیق می‌کند.

**قبلی:** [Scripts و Migration](09-skills-scripts-assets-and-migration.md)  
**بعدی:** [Command، Prompt، Matcher و I/O](11-command-prompt-matchers-and-io.md)
