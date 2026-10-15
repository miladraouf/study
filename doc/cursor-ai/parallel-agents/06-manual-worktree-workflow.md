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

# ۶. گردش کار دستی با Worktree

**هدف یادگیری:** بدون تکیه به UI خاص Cursor، دو کار موازی را با فرمان Git مدیریت کنید.

**پیش‌نیاز:** [فصل ۵](05-one-agent-one-checkout-rule.md)

**خروجی پایان فصل:** اسکریپت ذهنی «ساخت → کار → Commit → PR → حذف» را برای دو Worktree اجرا کنید.

---

## ۶.۱ کی گردش دستی لازم است؟

- IDE غیراز Cursor دارید (VS Code، JetBrains، Vim)
- می‌خواهید دقیقاً بفهمید زیر پوست `/worktree` چه رخ می‌دهد
- اتوماسیون یا CI قرار است Worktree بسازد
- Cursor در دسترس نیست ولی Git هست

حتی کاربران Cursor بهتر است یک‌بار دستی تمرین کنند.

## ۶.۲ آماده‌سازی پایه

در Repo اصلی:

```bash
git status                 # باید تمیز یا حداقل آگاهانه باشد
git fetch origin
git switch main
git pull --ff-only
```

اگر کار ناتمام روی Main دارید، یا Commit کنید یا همان را در Worktree فعلی نگه دارید؛ Main را وسط آشوب رها نکنید.

ساختار پیشنهادی پوشه:

```bash
mkdir -p ../worktrees
```

## ۶.۳ سناریوی نمونه: دو کار موازی

کار A: فاکتور PDF در Billing  
کار B: اصلاح متن صفحهٔ Settings

```bash
git worktree add ../worktrees/myapp-feat-invoice-pdf -b feat/invoice-pdf
git worktree add ../worktrees/myapp-fix-settings-copy -b fix/settings-copy
git worktree list
```

## ۶.۴ نصب وابستگی در هر Worktree

هر پوشه معمولاً نیاز به نصب جدا دارد:

```bash
cd ../worktrees/myapp-feat-invoice-pdf
npm ci          # یا pnpm install / uv sync / mvn -q -DskipTests ...

cd ../worktrees/myapp-fix-settings-copy
npm ci
```

`.env` را در صورت نیاز کپی کنید — Symlink کور به `node_modules` اصلی توصیه نمی‌شود (در Cursor Docs هم هشدار مشابه آمده است).

## ۶.۵ باز کردن Agent روی هر پوشه

اکنون دو پنجره:

1. IDE/Cursor روی `myapp-feat-invoice-pdf` با Prompt محدود به Billing
2. IDE/Cursor روی `myapp-fix-settings-copy` با Prompt محدود به Settings

نمونه Prompt A:

```text
هدف: تولید PDF فاکتور برای Billing
محدوده: فقط src/features/billing/** و تست‌های متناظر
Branch فعلی را ترک نکن. Commit نکن مگر بگویم.
در پایان خلاصه Diff و تست‌های اجراشده را بده.
```

نمونه Prompt B:

```text
هدف: اصلاح متن‌های مبهم صفحه Settings
محدوده: فقط src/features/settings/** و فایل‌های i18n مرتبط
API یا Billing را لمس نکن.
```

## ۶.۶ پایان کار و انتشار

در هر Worktree جدا:

```bash
git status
git add -A
git commit -m "feat(billing): add invoice PDF export"
git push -u origin HEAD
# سپس PR بسازید (gh pr create یا UI)
```

ترتیب Merge پیشنهادی: اول تغییر کم‌ریسک‌تر/مستقل‌تر (معمولاً Copy)، بعد فیچر بزرگ‌تر. جزئیات در [فصل ۱۳](13-review-apply-merge-and-pr.md) و [فصل ۱۸](18-reintegration-and-conflict-strategy.md).

## ۶.۷ جمع‌کردن میز کار

بعد از Merge شدن PR:

```bash
cd /path/to/myapp
git switch main
git pull --ff-only

git worktree remove ../worktrees/myapp-feat-invoice-pdf
git worktree remove ../worktrees/myapp-fix-settings-copy

git branch -d feat/invoice-pdf
git branch -d fix/settings-copy
# اگر روی Remote مانده:
git push origin --delete feat/invoice-pdf
git push origin --delete fix/settings-copy
```

## ۶.۸ الگوی روز اضطراری (Hotfix)

وسط فیچر بزرگ، باگ Production:

```bash
git worktree add ../worktrees/myapp-hotfix-login -b hotfix/login-npe origin/main
```

Hotfix را انجام دهید، PR بزنید، Worktree را حذف کنید؛ فیچر اصلی دست‌نخورده می‌ماند. این همان سناریویی است که Stash اغلب خرابش می‌کند.

## ۶.۹ اسکریپت کمکی اختیاری (PowerShell)

```powershell
param(
  [Parameter(Mandatory = $true)][string]$Name,
  [Parameter(Mandatory = $true)][string]$Branch
)
$root = Resolve-Path .
$parent = Split-Path $root -Parent
$wt = Join-Path $parent "worktrees\$Name"
git fetch origin
git worktree add $wt -b $Branch
Write-Host "Worktree ready: $wt"
```

ذخیره به‌صورت `new-wt.ps1` و اجرا:

```powershell
.\new-wt.ps1 -Name myapp-feat-invoice-pdf -Branch feat/invoice-pdf
```

## ۶.۱۰ جمع‌بندی

دستی بودن جریان یعنی کنترل کامل: Fetch تمیز → Worktreeها → نصب → Agent جدا → Commit/PR جدا → Remove. وقتی این را بلد باشید، قابلیت‌های Cursor فقط شتاب‌دهنده‌اند.

**قبلی:** [قانون یک Agent یک Checkout](05-one-agent-one-checkout-rule.md) · **بعدی:** [باز کردن Worktreeها در IDE](07-open-worktrees-in-ide.md)
