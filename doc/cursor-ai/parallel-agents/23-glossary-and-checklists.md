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

# ۲۳. واژه‌نامه، چک‌لیست و مرجع فشرده

**هدف یادگیری:** یک صفحهٔ مرجع سریع برای تصمیم‌های روزانه داشته باشید.

**پیش‌نیاز:** کل مسیر؛ یا به‌عنوان Cheat Sheet بعد از فصل‌های ۳، ۸، ۹، ۱۳

**خروجی پایان فصل:** چک‌لیست شروع/پایان موازی‌کاری را کنار دستتان داشته باشید.

---

## ۲۳.۱ واژه‌نامه فشرده

| اصطلاح | معنی در این دوره |
|--------|------------------|
| Working Tree | فایل‌های Checkout‌شده روی دیسک |
| Worktree | یک Working Tree اضافه‌ی متصل به همان Repo |
| Main Checkout | پوشهٔ اصلی Repo که معمولاً Integrator آنجاست |
| Isolation | جدا کردن منبع نوشتنی تا Agentها روی هم ننویسند |
| Scope / Ownership | قرارداد مسیرهای مجاز و ممنوع |
| Parallel Writer | Agentی که هم‌زمان با دیگری فایل می‌نویسد |
| Subagent | Agent کمکی با Context جدا؛ لزوماً Checkout جدا ندارد |
| Best-of-N | چند راه‌حل رقیب برای یک Task در Worktreeهای جدا |
| Fan-out / Fan-in | پخش کار موازی و جمع‌کردن مرتب نتایج |
| Integrator | نقش ادغام به `main` |
| Hot File | فایلی که موازی‌کردن Write روی آن خطرناک است |
| Runtime Isolation | جداسازی پورت، DB، Process، Compose |
| Apply Worktree | آوردن تغییرات Worktree به Checkout اصلی (Cursor) |
| Cloud Agent | Agent روی محیط/VM جدا از لپ‌تاپ |

## ۲۳.۲ حکم یک‌خطی (TL;DR)

**برای چند Agent نویسنده روی یک پروژه: Git Worktree + Branch جدا + Scope جدا. چند Clone فقط برای استقلال کامل محیط/Config. چند Chat روی یک Root ممنوع.**

## ۲۳.۳ ماتریس انتخاب ۳۰ ثانیه‌ای

| نیاز | ابزار |
|------|--------|
| دو فیچر موازی محلی | `git worktree` یا `/worktree` |
| مقایسهٔ چند مدل/رویکرد | `/best-of-n` |
| فقط تحقیق/نقد | Subagent |
| Job طولانی سنگین | Cloud Agent |
| استقلال کامل Repo | Clone دوم |
| تعویض کوتاه زمینه | Branch switch / stash (نه موازی) |

## ۲۳.۴ فرمان‌های Git ضروری

```bash
git fetch origin
git worktree add ../worktrees/proj-feat-x -b feat/x
git worktree list
git worktree remove ../worktrees/proj-feat-x
git worktree prune
```

## ۲۳.۵ فرمان‌های Cursor ضروری

```text
/worktree <task>
/apply-worktree
/delete-worktree
/best-of-n modelA,modelB <task>
Open Agents Window
```

## ۲۳.۶ قالب Prompt موازی

```text
هدف: ...
Branch/Worktree: همین checkout را ترک نکن
Allowed paths:
- ...
Forbidden paths:
- ...
Runtime: پورت ... / بدون migration روی DB مشترک
معیار پذیرش:
- ...
خروجی پایان: خلاصه Diff + تست‌ها + ریسک‌ها
```

## ۲۳.۷ چک‌لیست شروع جلسهٔ موازی

- [ ] کارها Partition شده‌اند و Hot Files سریالی‌اند
- [ ] برای هر Writer یک Worktree/Branch هست
- [ ] Setup وابستگی انجام شده (`worktrees.json` یا دستی)
- [ ] پورت/DB/Compose در صورت نیاز جداست
- [ ] Prompt دارای Allowed/Forbidden است
- [ ] ترتیب احتمالی Merge را می‌دانم

## ۲۳.۸ چک‌لیست پایان جلسه

- [ ] Diff هر Worktree Review شد
- [ ] مسیر خروج انتخاب شد: PR / Apply / Delete
- [ ] Conflict معنایی با تست Integration چک شد
- [ ] Worktreeهای تمام‌شده remove شدند
- [ ] Branchهای مرده پاک یا Issue شدند
- [ ] Secret در تاریخچه نشت نکرده

## ۲۳.۹ پیوند به دورهٔ مرتبط

- [راهنمای Cursor](../cursor/00-README.md)
- [Subagents و Multi-Agent در Cursor](../cursor/17-subagents-and-multi-agent.md)
- [Cloud Agents در Cursor](../cursor/15-cloud-agents-automations-mobile.md)
- مستندات رسمی: [Worktrees](https://cursor.com/docs/configuration/worktrees) · [Agents Window](https://cursor.com/docs/agent/agents-window) · [git-worktree](https://git-scm.com/docs/git-worktree)

## ۲۳.۱۰ جمع‌بندی مسیر

از مدل ذهنی تداخل شروع کردید، Isolation لایه‌ای را شناختید، فهمیدید چرا Worktree از چند Clone بهتر است، قانون یک Writer یک Checkout را گذاشتید، جریان دستی و Cursor را ساختید، Runtime و امنیت و Cleanup را افزودید، و با الگوهای Orchestration و Labs به سطح Expert رسیدید.

اگر فقط یک عادت ببرید:

> قبل از روشن کردن Agent دوم بپرسید: Checkout جدا دارد؟ Branch جدا دارد؟ Scope جدا دارد؟

**قبلی:** [آزمایشگاه](22-hands-on-labs.md) · **فهرست:** [00-README](00-README.md)
