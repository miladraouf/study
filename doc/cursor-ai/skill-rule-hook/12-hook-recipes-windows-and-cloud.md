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

# ۱۲. دستورهای عملی Hook، Windows و Cloud

**هدف یادگیری:** چند Recipe آماده بسازید و محدودیت‌های Windows و Cloud Agents را رعایت کنید.

**پیش‌نیاز:** [فصل ۱۱](11-command-prompt-matchers-and-io.md)

**خروجی پایان فصل:** حداقل یک Hook واقعی روی سیستم خود تست‌شده داشته باشید.

---

## ۱۲.۱ Recipe: Format بعد از Edit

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

اسکریپت می‌تواند مسیر فایل ویرایش‌شده را از JSON stdin بخواند و `prettier`/`ruff` را فقط روی همان فایل اجرا کند. از Format کل ریپو در هر Edit بپرهیزید مگر آگاهانه.

## ۱۲.۲ Recipe: Audit لاگ

```bash
#!/bin/bash
json_input=$(cat)
timestamp=$(date '+%Y-%m-%d %H:%M:%S')
mkdir -p .cursor/hooks-logs
echo "[$timestamp] $json_input" >> .cursor/hooks-logs/agent-audit.log
exit 0
```

این Hook را به چند Event وصل کنید تا ردپای عملیات بماند. لاگ را Commit نکنید (در `.gitignore`).

## ۱۲.۳ Recipe: بلاک force push

منطق داخل `beforeShellExecution`: اگر فرمان شامل `push --force` یا `push -f` به `main`/`master` بود → `deny`.

ترجیحاً فیلتر دقیق در اسکریپت؛ Matcher اولیه می‌تواند `git\\s+push` باشد.

## ۱۲.۴ Recipe: Follow-up روی `stop`

با TypeScript/Node یا Bun می‌توانید روی `status: error` یک `followup_message` برگردانید تا Agent خودش را اصلاح کند. `loop_limit` را محدود کنید تا حلقهٔ بی‌نهایت نسازید.

## ۱۲.۵ Windows: واقعیت عملی

روی Windows:

- Bash همیشه در دسترس نیست مگر Git Bash/WSL.
- گزینه‌های پایدارتر برای تیم مختلط:
  - اسکریپت **Node**: `"command": "node .cursor/hooks/approve-network.js"`
  - یا PowerShell: `"command": "powershell -NoProfile -ExecutionPolicy Bypass -File .cursor/hooks/approve-network.ps1"`
- Shebangهای `#!/bin/bash` در cmd خالص اجرا نمی‌شوند.

نمونهٔ اسکلت Node:

```javascript
const fs = require("fs");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const command = input.command || "";

if (/curl|wget|\bnc\b/.test(command)) {
  process.stdout.write(
    JSON.stringify({
      permission: "ask",
      user_message: "Network command — please review.",
      agent_message: "Hook flagged a possible network call.",
    })
  );
} else {
  process.stdout.write(JSON.stringify({ permission: "allow" }));
}
```

برای ریپوی چندسیستمی، Node معمولاً قابل‌حمل‌تر از Bash alone است.

## ۱۲.۶ Cloud Agents

پشتیبانی می‌شوند (نمونه): `beforeShellExecution`، `afterFileEdit`، `preToolUse`، `postToolUse`، `stop`، …

معمولاً پشتیبانی نمی‌شوند / محدودیت:

- `sessionStart` / `sessionEnd` در Cloud IDE-session معنا ندارند یا به تعویق می‌افتند
- MCP hooks در برخی حالات Cloud محدودند
- Tab hooks و `workspaceOpen` مربوط به IDE محلی‌اند
- **Prompt hooks** در Cloud در دسترس نیستند — فقط Command
- User hooks از `~/.cursor/` روی VM ابری نیستند

پس سیاست تیمی که باید روی Cloud هم اعمال شود را در **Project** `hooks.json` بگذارید و Command-based نگه دارید.

Cloud گاهی در مراحل اولیهٔ Read-only هوک اجرا نمی‌کند؛ بعد از Writable شدن فعال می‌شود.

## ۱۲.۷ عیب‌یابی سریع

| علامت | کار |
|-------|-----|
| اصلاً اجرا نمی‌شود | مسیر نسبی، Restart، Matcher را موقتاً حذف کنید |
| همیشه fail-open | Exit غیر۰/۲؛ یا JSON نامعتبر روی stdout |
| کندی Agent | Matcher تنگ‌تر، Timeout کمتر، کار سنگین را از مسیر داغ بردارید |
| روی Cloud نیست | User-level یا Prompt-type بوده |

خروجی را فقط JSON روی stdout بگذارید؛ لاگ Debug را به stderr یا فایل بفرستید تا JSON خراب نشود.

## ۱۲.۸ چک‌لیست نهایی Hook

- [ ] محل Project/User و سبک مسیر درست
- [ ] باریک‌ترین Event
- [ ] Matcher ساده یا فیلتر داخل اسکریپت
- [ ] فقط فیلدهای مجاز همان Event
- [ ] Executable / runtime روی PATH
- [ ] تست با Trigger واقعی
- [ ] برای امنیت: `failClosed` در صورت نیاز
- [ ] برای Cloud: Command + داخل ریپو

## ۱۲.۹ تمرین

یک Hook Node برای `beforeShellExecution` بنویسید که `git push --force` را deny کند و پیام واضح به Agent بدهد. روی یک فرمان آزمایشی تست کنید.

## ۱۲.۱۰ جمع‌بندی و گام بعد

Hook لایهٔ اجبار است؛ روی Windows و Cloud قابل‌حمل و Command-based طراحی کنید. فصل بعد سه لایه را در معماری تیم ترکیب می‌کند.

**قبلی:** [Matcher و I/O](11-command-prompt-matchers-and-io.md)  
**بعدی:** [ترکیب Rule + Skill + Hook](13-composing-rules-skills-hooks.md)
