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

# ۱۸. امنیت، Privacy Mode و قابلیت‌های Enterprise

**هدف یادگیری:** ریسک‌های امنیتی کار با Agent را بشناسید و کنترل‌های فردی/سازمانی را اعمال کنید.

**پیش‌نیاز:** [فصل ۳](03-context-indexing-and-privacy.md)، [فصل ۱۲](12-mcp-servers-and-external-tools.md)، [فصل ۱۵](15-cloud-agents-automations-mobile.md)

**خروجی پایان فصل:** یک چک‌لیست امنیتی شخصی و تیمی برای استفاده از Cursor داشته باشید.

---

## ۱۸.۱ مدل تهدید ساده برای AI IDE

تهدیدهای واقعی‌تر از «مدل کد بد می‌نویسد»:

1. نشت Secret از طریق Prompt، لاگ، MCP یا PR
2. اجرای فرمان مخرب/مخرب‌نما در Terminal
3. MCP یا Plugin نامطمئن با دسترسی وسیع
4. تغییر خطرناک در Auth/Payment بدون Review
5. Automation ابری با Secret بیش‌ازحد
6. حساب به‌سرقت‌رفته با دسترسی به ریپوها

## ۱۸.۲ Privacy Mode

قبل از کد حساس:

- Privacy Mode را طبق سیاست تیم تنظیم کنید
- بدانید داده به کجا می‌رود و آموزش مدل چگونه است (طبق مستند روز)
- برای Cloud Agents هم مستند شبکه‌ای را بخوانید

منابع: [Privacy](https://cursor.com/help/security-and-privacy/privacy.md)، [Compliance](https://cursor.com/help/security-and-privacy/compliance.md).

## ۱۸.۳ Run Modes و تأیید ابزار

Agent برای Shell و MCP از سیاست تأیید پیروی می‌کند (مثلاً تأیید دستی، Allowlist، Auto-review). در شروع کار حرفه‌ای:

- حالت محافظه‌کار انتخاب کنید
- فرمان‌های مخرب (`rm -rf`، Drop DB، Force push) را در Hooks/قواعد مسدود یا پرمخاطره علامت بزنید
- به‌تدریج Allowlist بسازید نه اینکه از روز اول همه‌چیز را باز کنید

مستند مرتبط: [Agent security / run modes](https://cursor.com/docs/agent/security/run-modes.md).

## ۱۸.۴ مدیریت Secret

باید:

- `.env` در Ignore باشد
- از `${env:NAME}` در MCP استفاده شود
- Secret Cloud در Environment داشبورد باشد
- Keyها حداقل Scope داشته باشند

نباید:

- توکن در Rules یا Skill
- پیست کردن Production dump در Chat
- Commit کردن خروجی Debug شامل PII

## ۱۸.۵ کنترل‌های Enterprise (نمای قابلیت‌ها)

بسته به قرارداد، سازمان ممکن است داشته باشد:

- SSO / SAML / SCIM
- Dashboard تیمی و Analytics
- MCP Allowlist و Network controls
- سیاست مدل و Integration
- Audit / Compliance monitoring
- Private connectivity / Hardening
- Service Accounts و Billing Groups
- کنترل‌های LLM Safety

نقطهٔ ورود: [Enterprise docs](https://cursor.com/docs/enterprise.md) و داشبورد تیم.

## ۱۸.۶ سیاست پیشنهادی تیم کوچک

حتی بدون Enterprise کامل:

1. Project Rules امنیتی مشترک
2. `.cursorignore` سخت برای Secret
3. Bugbot روی ریپوهای اصلی
4. PR اجباری؛ بدون Push مستقیم به main
5. MCPهای تأییدشدهٔ محدود
6. Spend Limit
7. آموزش کوتاه «چه چیز را به Agent نگو»

## ۱۸.۷ پاسخ به رخداد حساب

اگر شک به Compromise دارید:

- Sessionها را قطع و رمز/SSO را بچرخانید
- توکن‌های MCP و Git را Rotate کنید
- PRها و Commitهای اخیر مشکوک را Audit کنید
- طبق [Account compromised help](https://cursor.com/help/security-and-privacy/account-compromised.md) پیش بروید

## ۱۸.۸ چک‌لیست امنیتی سریع

- [ ] Privacy مطابق سیاست است
- [ ] Secret در Git/Chat نیست
- [ ] Run Mode مناسب است
- [ ] MCPها شناخته‌شده و حداقل‌مجوزند
- [ ] Hooks/Rules جلوی اقدام‌های مخرب را می‌گیرند
- [ ] Cloud Environment فقط Secret لازم را دارد
- [ ] Review انسانی برای مسیرهای حساس اجباری است

## ۱۸.۹ جمع‌بندی و گام بعد

امنیت در Cursor یعنی کنترل Context، Tool، Secret و Review — نه خاموش کردن AI. با Guardrail، سرعت و ایمنی هم‌زمان ممکن است.

**قبلی:** [Subagents](17-subagents-and-multi-agent.md)  
**بعدی:** [عیب‌یابی و Anti-Patternها](19-troubleshooting-performance-anti-patterns.md)
