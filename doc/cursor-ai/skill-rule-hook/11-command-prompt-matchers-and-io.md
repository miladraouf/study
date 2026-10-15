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

# ۱۱. Command در برابر Prompt، Matcher و JSON I/O

**هدف یادگیری:** نوع Hook، فیلتر Matcher و فیلدهای ورودی/خروجی هر Event را درست بنویسید.

**پیش‌نیاز:** [فصل ۱۰](10-writing-hooks-events-and-hooks-json.md)

**خروجی پایان فصل:** یک Command Hook با JSON معتبر و Matcher ساده تحویل دهید.

---

## ۱۱.۱ Command Hook در برابر Prompt Hook

| | Command | Prompt |
|--|---------|--------|
| اجرا | اسکریپت/باینری | ارزیابی با مدل سریع |
| قطعیت | بالا | تقریبی |
| مناسب | Audit، Block قطعی، Format | سیاست زبانی سبک |
| Cloud | پشتیبانی می‌شود | در Cloud معمولاً در دسترس نیست |

پیش‌فرض: Command. برای Compliance قابل‌حسابرسی، Command را ترجیح دهید.

نمونهٔ Prompt:

```json
{
  "version": 1,
  "hooks": {
    "beforeShellExecution": [
      {
        "type": "prompt",
        "prompt": "Does this command look safe? Only allow read-only operations. Input: $ARGUMENTS",
        "timeout": 10
      }
    ]
  }
}
```

خروجی مفهومی Prompt: ساختاری شبیه `{ ok: boolean, reason?: string }`.

## ۱۱.۲ Exit Code در Command Hook

| کد | معنی |
|----|------|
| `0` | موفق؛ JSON خروجی را اعمال کن |
| `2` | Block (معادل deny) |
| سایر غیرصفر | شکست Hook؛ به‌صورت پیش‌فرض fail-open (عمل ادامه می‌یابد) مگر `failClosed: true` |

برای Gateهای امنیتی مهم، `failClosed: true` را جدی بگیرید.

## ۱۱.۳ Matchers

Matcherها Regex به سبک JavaScript هستند — نه POSIX `[[:space:]]`.

| Event | روی چه چیزی Match می‌شود |
|-------|---------------------------|
| `preToolUse` / `postToolUse` / `postToolUseFailure` | نوع Tool مثل `Shell`، `Read`، `Write`، `Task` یا `MCP: ...` |
| `subagentStart` / `subagentStop` | نوع Subagent مثل `generalPurpose`، `explore` |
| `beforeShellExecution` / `afterShellExecution` | رشتهٔ کامل فرمان Shell |
| `beforeReadFile` | مثلاً `Read` یا `TabRead` |
| `afterFileEdit` | مثلاً `Write` یا `TabWrite` |
| `beforeSubmitPrompt` | مقدار `UserPromptSubmit` |

توصیه: اول بدون Matcher کار را سبز کنید؛ بعد Matcher ساده اضافه کنید. اگر Regex پیچیده است، فیلتر را داخل اسکریپت بگذارید.

```json
{
  "command": ".cursor/hooks/approve-network.sh",
  "matcher": "curl|wget|nc ",
  "failClosed": true
}
```

## ۱۱.۴ Cheat Sheet خروجی بر اساس Event

فقط فیلدهای پشتیبانی‌شده همان Event را برگردانید:

| Event | فیلدهای خروجی مهم |
|-------|-------------------|
| `preToolUse` | `permission`، `user_message`، `agent_message`، `updated_input` |
| `postToolUse` | `additional_context` (برای MCP گاهی `updated_mcp_tool_output`) |
| `subagentStart` | `permission`، `user_message` |
| `subagentStop` | `followup_message` |
| `beforeShellExecution` / `beforeMCPExecution` | `permission`، `user_message`، `agent_message` |
| `stop` | غالباً `followup_message` |

مقادیر رایج `permission`: `"allow"` | `"ask"` | `"deny"`.

## ۱۱.۵ نمونهٔ کامل: Gate شبکه

`hooks.json` (پروژه):

```json
{
  "version": 1,
  "hooks": {
    "beforeShellExecution": [
      {
        "command": ".cursor/hooks/approve-network.sh",
        "matcher": "curl|wget|nc ",
        "failClosed": true
      }
    ]
  }
}
```

`.cursor/hooks/approve-network.sh`:

```bash
#!/bin/bash
input=$(cat)
command=$(echo "$input" | jq -r '.command // empty')

if [[ "$command" =~ curl|wget|nc ]]; then
  echo '{
    "permission": "ask",
    "user_message": "This command may make a network request. Please review it.",
    "agent_message": "A hook flagged this shell command as a possible network call."
  }'
  exit 0
fi

echo '{ "permission": "allow" }'
exit 0
```

پیش‌نیاز: `jq` روی PATH. قبل از اتمام کار، `command -v jq` را چک کنید.

## ۱۱.۶ وابستگی‌های محیط

قبل از اتمام Hook بررسی کنید:

- Shebang درست است
- اسکریپت Executable است
- `python`/`node`/`jq` واقعاً در محیطی که Cursor هوک را Spawn می‌کند وجود دارد

فرض نکنید چون روی Terminal تعاملی شما هست، در Hook هم هست.

## ۱۱.۷ تمرین

همان Gate را طوری تغییر دهید که `rm -rf` را با `permission: "deny"` و پیام فارسی برای کاربر مسدود کند. Exit code را `0` با JSON deny نگه دارید (یا از exit `2` استفاده کنید و تفاوت را تست کنید).

## ۱۱.۸ جمع‌بندی و گام بعد

JSON درست + Exit Code درست + Matcher محتاط = Hook قابل‌اعتماد. فصل بعد دستورهای عملی، Windows و Cloud است.

**قبلی:** [رویدادها و hooks.json](10-writing-hooks-events-and-hooks-json.md)  
**بعدی:** [Recipes، Windows و Cloud](12-hook-recipes-windows-and-cloud.md)
