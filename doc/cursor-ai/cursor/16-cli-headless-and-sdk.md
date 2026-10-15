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

# ۱۶. CLI، Headless و SDK

**هدف یادگیری:** Agent را از ترمینال و Pipelineها اجرا کنید و مسیر برنامه‌نویسی روی Cursor SDK را بشناسید.

**پیش‌نیاز:** [فصل ۶](06-agent-mode-and-prompting.md) و [فصل ۱۵](15-cloud-agents-automations-mobile.md)

**خروجی پایان فصل:** یک جلسهٔ تعاملی CLI و یک فرمان غیرتعاملی ساده را اجرا کنید.

---

## ۱۶.۱ Cursor CLI چیست؟

CLI اجازه می‌دهد همان Agent را در Terminal به‌صورت تعاملی یا Print/Headless برای اسکریپت و CI صدا بزنید.

منبع: [CLI overview](https://cursor.com/docs/cli/overview.md).

### نصب

```bash
# macOS / Linux / WSL
curl https://cursor.com/install -fsS | bash

# Windows PowerShell
irm 'https://cursor.com/install?win32=true' | iex
```

سپس:

```bash
agent
```

## ۱۶.۲ حالت تعاملی

```bash
agent
agent "refactor the auth module to use JWT tokens"
```

Modeها مشابه Editor:

| Mode | نحوهٔ ورود تقریبی |
|------|-------------------|
| Agent | پیش‌فرض |
| Plan | `--plan` / `--mode=plan` / `/plan` |
| Ask | `--mode=ask` / `/ask` |

## ۱۶.۳ حالت غیرتعاملی (Print/Headless)

برای اسکریپت و CI:

```bash
agent -p "find and fix performance issues" --model "gpt-5"
agent -p "review these changes for security issues" --output-format text
```

در CI مراقب مجوزها، Secretها و Branch باشید. مستند: [Headless](https://cursor.com/docs/cli/headless.md)، [GitHub Actions](https://cursor.com/docs/cli/github-actions.md).

## ۱۶.۴ Sessions و ادامهٔ کار

```bash
agent ls
agent resume
agent --continue
agent --resume="chat-id-here"
```

برای کارهای چندمرحله‌ای مفید است تا Context از دست نرود.

## ۱۶.۵ Handoff به Cloud

در CLI می‌توانید با پیشوند `&` کار را به Cloud Agent بفرستید و بعداً در وب/موبایل دنبال کنید:

```bash
& refactor the auth module and add comprehensive tests
```

## ۱۶.۶ Sandbox و Sudo

- `/sandbox` یا `--sandbox enabled|disabled` برای کنترل اجرای فرمان و شبکه
- برای فرمان‌های نیازمند `sudo`، CLI می‌تواند پسورد را امن بگیرد بدون اینکه مدل آن را ببیند

این‌ها برای ایمنی اتوماسیون حیاتی‌اند.

## ۱۶.۷ SDK (نمای کلی)

اگر می‌خواهید Agent را داخل محصول/اسکریپت خودتان برنامه‌نویسی کنید:

- TypeScript: `@cursor/sdk` — [TS SDK](https://cursor.com/docs/sdk/typescript.md)
- Python: `cursor-sdk` / `cursor_sdk` — [Python SDK](https://cursor.com/docs/sdk/python.md)

موارد کاربرد:

- بات داخلی تیم
- Pipeline سفارشی
- مهاجرت از API قدیمی Agents
- ابزارهایی که Local یا Cloud Runtime را انتخاب می‌کنند

برای پیاده‌سازی دقیق، Skill `/sdk` و مستند SDK را منبع حقیقت بگیرید؛ API در حال تکامل است.

## ۱۶.۸ الگوی CI محافظه‌کار

1. فقط روی Branchهای مشخص اجرا شود
2. مدل و بودجه سقف داشته باشد
3. خروجی به PR Comment یا Artifact برود
4. Merge خودکار بدون Review انسانی برای مسیرهای حساس نباشد
5. Secrets از GitHub Actions Secrets بیاید نه از Prompt

## ۱۶.۹ اشتباهات رایج

- اجرای Headless روی Production Credentials بدون Sandbox
- انتظار UI Diff ادیتور در خروجی خام CI
- فراموش کردن اینکه Rules ریپو باید در Checkout موجود باشند
- قاطی کردن احراز هویت CLI با حساب اشتباه

## ۱۶.۱۰ جمع‌بندی و گام بعد

CLI و SDK، Cursor را از IDE به Platform اتوماسیون تبدیل می‌کنند. از تعاملی شروع کنید؛ Headless را فقط با Guardrail به CI ببرید.

**قبلی:** [Cloud Agents](15-cloud-agents-automations-mobile.md)  
**بعدی:** [Subagents و Multi-Agent](17-subagents-and-multi-agent.md)
