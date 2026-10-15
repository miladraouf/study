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

# ۷. باز کردن Worktreeها در IDE

**هدف یادگیری:** چند Checkout را در Editor طوری باز کنید که Context، Terminal و Agentها قاطی نشوند.

**پیش‌نیاز:** [فصل ۶](06-manual-worktree-workflow.md)

**خروجی پایان فصل:** دو پنجرهٔ IDE روی دو Worktree داشته باشید و بدانید Multi-root چه وقت خطرناک است.

---

## ۷.۱ اصل ساده

هر Writer موازی = یک Window (پنجره) روی یک Root Folder.  
از باز کردن چند Worktree به‌عنوان Folderهای هم‌سطح در **یک** Window برای Agentهای نویسنده خودداری کنید مگر عمداً Integrator باشید.

دلیل: بسیاری از Agentها و ابزارهای IDE «Workspace Root» را مبنای Edit می‌گیرند. چند Root در یک Window مرز را تار می‌کند.

## ۷.۲ Cursor / VS Code

### روش توصیه‌شده: Window جدا

1. Worktree را بسازید
2. `File → New Window`
3. `Open Folder` روی مسیر Worktree
4. Chat/Agent را فقط در همان Window اجرا کنید

نشانه‌های سالم:

- Title Bar مسیر/نام Worktree را نشان می‌دهد
- Terminal با `pwd` داخل همان Worktree است
- `git branch` همان Branch مأموریت است

### روش جایگزین: از Terminal

```bash
cursor ../worktrees/myapp-feat-invoice-pdf
# یا
code ../worktrees/myapp-feat-invoice-pdf
```

### Multi-root Workspace؟

`Add Folder to Workspace` برای مقایسهٔ دستی فایل‌ها گاهی مفید است. برای دو Agent نویسنده معمولاً مضر است: Mentionها، Search و Terminal به‌راحتی Root اشتباه را هدف می‌گیرند.

## ۷.۳ JetBrains (IntelliJ / WebStorm)

- `File → Open` روی پوشهٔ Worktree به‌صورت Project جدا
- یا Open در New Window
- Project SDK / Maven / Gradle را در هر Window جدا Sync کنید؛ فرض نکنید Cache یکی به دیگری می‌رسد

Attachment کردن دو محتوا در یک Project برای Parallel Agents توصیه نمی‌شود.

## ۷.۴ چه چیزهایی بین Windowها مشترک می‌مانند؟

| معمولاً جدا | ممکن است مشترک بماند |
|-------------|----------------------|
| فایل‌های باز | پورت‌های localhost |
| Terminal Session | Docker Engine روی همان ماشین |
| Index گاهی جدا | Global Git Config کاربر |
| Chat/Agent History (per window/workspace) | Credential Manager OS |
| `node_modules` هر پوشه | دیتابیس محلی اگر URL یکی باشد |

پس باز کردن دو IDE به‌تنهایی Runtime را ایزوله نمی‌کند. [فصل ۱۴](14-runtime-isolation-ports-dbs-env.md) را ببینید.

## ۷.۵ چیدمان مانیتور (پیشنهادی)

- مانیتور ۱: Repo اصلی / Integrator / PR Review
- مانیتور ۲: Agent A
- مانیتور ۳ یا Split: Agent B

اگر یک مانیتور دارید: به‌جای دو IDE هم‌زمان سنگین، یکی را Agent بگذارید کار کند و دیگری را بعداً Review کنید — یا از Agents Window استفاده کنید ([فصل ۸](08-cursor-worktree-and-agents-window.md)).

## ۷.۶ دام: باز کردن Main به‌جای Worktree

علائم:

- فکر می‌کنید روی `feat/x` هستید ولی Title Bar مسیر `myapp` اصلی را می‌گوید
- تغییرات Agent A در Branch اشتباه ظاهر می‌شود
- `git worktree list` نشان می‌دهد Branch در مسیر دیگری Checkout است و Git Switch خطا می‌دهد

عادت دفاعی در شروع هر Chat:

```bash
pwd
git branch --show-current
git rev-parse --show-toplevel
```

این سه خط را از Agent هم بخواهید در ابتدای کار چاپ کند.

## ۷.۷ آیا چند Clone در چند IDE هنوز معنا دارد؟

بله، در استثناهای فصل ۳. ولی اگر فقط به خاطر «دو IDE» Clone می‌کنید، همان دو IDE را روی دو Worktree باز کنید و هزینهٔ دیسک/همگام‌سازی را نپردازید.

## ۷.۸ جمع‌بندی

IDE جدا مفید است وقتی Root جدا باشد. Window جدا روی Worktree جدا = الگوی امن. Multi-root برای نویسنده‌های موازی پیش‌فرض خوبی نیست.

**قبلی:** [گردش کار دستی](06-manual-worktree-workflow.md) · **بعدی:** [Cursor Worktree و Agents Window](08-cursor-worktree-and-agents-window.md)
