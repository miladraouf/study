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

# ۱۲. MCP؛ اتصال به ابزارها و داده‌های بیرونی

**هدف یادگیری:** MCP را مفهومی بفهمید، امن پیکربندی کنید و عیب‌یابی کنید.

**پیش‌نیاز:** [فصل ۳](03-context-indexing-and-privacy.md) و [فصل ۱۱](11-context-mentions-docs-and-ignore.md)

**خروجی پایان فصل:** حداقل یک MCP مفید (مثلاً Docs یا Issue Tracker) را با Secret از طریق env به پروژه وصل کنید.

---

## ۱۲.۱ MCP چیست؟

Model Context Protocol یا MCP پروتکلی است برای اتصال Agent به ابزارها و منابع بیرونی: دیتابیس، GitHub، Slack، Sentry، Figma، مرورگر تخصصی و غیره.

به‌جای توضیح تکراری وضعیت سیستم‌ها، Agent می‌تواند Tool واقعی صدا بزند.

منبع: [MCP docs](https://cursor.com/docs/mcp.md).

## ۱۲.۲ Transportها

| Transport | اجرا | ورودی پیکربندی |
|-----------|------|----------------|
| `stdio` | فرایند محلی که Cursor مدیریت می‌کند | `command` + `args` |
| `SSE` | سرور محلی/ریموت | URL |
| `Streamable HTTP` | سرور محلی/ریموت | URL |

قابلیت‌های پروتکل که Cursor پشتیبانی می‌کند شامل Tools، Prompts، Resources، Roots، Elicitation و Apps (UI تعاملی) است.

## ۱۲.۳ محل پیکربندی

- **پروژه:** `.cursor/mcp.json` (قابل Commit؛ بدون Secret خام)
- **سراسری کاربر:** `~/.cursor/mcp.json` یا `%USERPROFILE%\.cursor\mcp.json`
- **UI:** بخش Customize / MCP و Marketplace

## ۱۲.۴ نمونهٔ پیکربندی

### stdio (Node)

```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "mcp-server"],
      "env": {
        "API_KEY": "${env:API_KEY}"
      }
    }
  }
}
```

### ریموت HTTP

```json
{
  "mcpServers": {
    "server-name": {
      "url": "https://api.example.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:MY_SERVICE_TOKEN}"
      }
    }
  }
}
```

### OAuth ایستا (خلاصه)

برای سرویس‌هایی که Client ID ثابت می‌خواهند، بلوک `auth` با `CLIENT_ID` / `CLIENT_SECRET` / `scopes` پشتیبانی می‌شود. Redirectهای ثابت Cursor را در مستند رسمی ببینید.

## ۱۲.۵ متغیرهای درونی Config

قابل استفاده در فیلدهایی مثل `command`، `args`، `env`، `url`، `headers`:

- `${env:NAME}`
- `${userHome}`
- `${workspaceFolder}`
- `${workspaceFolderBasename}`
- `${pathSeparator}` / `${/}`

`envFile` برای سرورهای stdio در دسترس است.

## ۱۲.۶ استفاده در Chat

- ابزارهای فعال در Available Tools دیده می‌شوند
- Agent در صورت نیاز خودش Tool را صدا می‌زند؛ می‌توانید نام ابزار را هم بگویید
- به‌صورت پیش‌فرض ممکن است تأیید کاربر لازم باشد
- Run Mode روی رفتار تأیید اثر دارد

برای Cloud Agents، MCP از مسیر داشبورد/تنظیمات Cloud هم مدیریت می‌شود.

## ۱۲.۷ امنیت MCP

قبل از نصب:

1. منبع را بشناسید (Marketplace رسمی، Vendor معتبر، کد قابل Audit)
2. ببینید به چه داده/APIای دسترسی دارد
3. API Key را با حداقل Scope بسازید
4. Secret را در Git نگذارید
5. سرورهای حساس را ترجیحاً stdio محلی نگه دارید
6. در Enterprise، Allowlist و Network Mode را رعایت کنید

یادتان باشد: MCP می‌تواند معادل «دست Agent روی سیستم‌های واقعی» باشد.

## ۱۲.۸ عیب‌یابی

1. Output Panel → `MCP Logs`
2. سرور را در Customize خاموش/روشن کنید
3. فرمان را دستی در Terminal تست کنید
4. env و مسیرها را با interpolation چک کنید
5. برای npm: گاهی حذف و نصب مجدد نسخهٔ تازه لازم است

خرابی یک سرور معمولاً بقیه را نمی‌خواباند.

## ۱۲.۹ چه MCPهایی اول ارزش دارند؟

اولویت عملی برای اکثر تیم‌ها:

- Issue Tracker (Linear/Jira/GitHub)
- Observability (Sentry و مشابه)
- Docs/Context کتابخانه
- Browser/ابزار UI در صورت کار فرانت

همه چیز را یک‌جا نصب نکنید؛ هر Tool اضافه، تصمیم‌گیری Agent را شلوغ‌تر می‌کند.

## ۱۲.۱۰ جمع‌بندی و گام بعد

MCP قدرت بیرونی Agent است. با Config تمیز، Secret بیرونی، و نصب حداقلی شروع کنید؛ بعداً گسترش دهید.

**قبلی:** [Context پیشرفته](11-context-mentions-docs-and-ignore.md)  
**بعدی:** [Skills، Hooks و Plugins](13-skills-hooks-and-plugins.md)
