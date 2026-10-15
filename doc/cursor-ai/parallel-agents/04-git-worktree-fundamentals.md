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

# ۴. مبانی Git Worktree

**هدف یادگیری:** ساختار Worktree را بفهمید و فرمان‌های اصلی را بدون ترس اجرا کنید.

**پیش‌نیاز:** [فصل ۳](03-clone-vs-worktree-vs-branch.md)؛ بلد بودن `git status`، `git branch`، `git switch`

**خروجی پایان فصل:** یک Worktree بسازید، لیست کنید و حذف کنید.

---

## ۴.۱ Worktree چیست؟

یک Repository می‌تواند چند Working Tree داشته باشد:

- **Main Worktree:** همان پوشه‌ای که با `git clone` یا `git init` ساخته‌اید
- **Linked Worktree:** پوشه‌های اضافه‌ای که با `git worktree add` به همان Repo وصل می‌شوند

هر Linked Worktree:

- Checkout جدا دارد (معمولاً Branch جدا)
- Index و فایل‌های Untracked خودش را دارد
- از Objectها، Remoteها و Refهای مشترک استفاده می‌کند

## ۴.۲ مدل ذهنی مسیرها

فرض کنید Repo اصلی اینجاست:

```text
D:\dev\myapp          ← main worktree (مثلاً روی main)
```

Worktreeهای پیشنهادی را **کنار** آن بگذارید، نه داخلش:

```text
D:\dev\myapp                 ← اصلی
D:\dev\myapp-feat-billing    ← worktree
D:\dev\myapp-fix-copy        ← worktree
```

یا در یک پوشهٔ والد مشترک:

```text
D:\dev\worktrees\myapp-feat-billing
D:\dev\worktrees\myapp-fix-copy
```

داخل Repo اصلی گذاشتن Worktree معمولاً دردسر Ignore و ابزارها را زیاد می‌کند.

## ۴.۳ فرمان‌های اصلی

از داخل Main Worktree (یا هر Worktree معتبر):

### ساخت Branch جدید + Worktree

```bash
git worktree add ../myapp-feat-billing -b feat/billing
```

این کار:

1. Branch جدید `feat/billing` را می‌سازد (از HEAD فعلی)
2. پوشهٔ `../myapp-feat-billing` را Checkout می‌کند

### Worktree روی Branch موجود

```bash
git worktree add ../myapp-fix-copy fix/copy
```

اگر `fix/copy` از قبل Checkout جای دیگری باشد، Git خطا می‌دهد — این ویژگی است، نه باگ.

### Worktree دورریختنی (Detached HEAD)

```bash
git worktree add --detach ../myapp-experiment
```

برای آزمایش کوتاه بدون Branch دائمی.

### فهرست

```bash
git worktree list
```

نمونه خروجی:

```text
D:/dev/myapp                  abc1234 [main]
D:/dev/myapp-feat-billing     def5678 [feat/billing]
D:/dev/myapp-fix-copy         9012abcd [fix/copy]
```

### حذف

```bash
git worktree remove ../myapp-fix-copy
```

اگر تغییرات Commit‌نشده مانع شوند:

```bash
git worktree remove --force ../myapp-fix-copy
```

با احتیاط؛ `--force` کار Commit‌نشده را دور می‌ریزد.

### پاکسازی ثبت‌های مرده

اگر پوشه را دستی حذف کرده‌اید:

```bash
git worktree prune
```

## ۴.۴ چیزهایی که مشترک‌اند و چیزهایی که نیستند

| مشترک بین Worktreeها | جدا در هر Worktree |
|----------------------|---------------------|
| Object Database | فایل‌های Checkout‌شده |
| Remoteها (`origin`) | Index |
| بیشتر Refها | فایل‌های Untracked |
| Hooks در `.git/hooks` (معمولاً) | `node_modules` / venv (باید جدا نصب شوند) |
| Config سطح Repo | Processهای در حال اجرا |

نکتهٔ عملی: بعد از `worktree add` معمولاً باید Dependencies را **در همان پوشهٔ جدید** نصب کنید. جزئیات در [فصل ۱۱](11-worktrees-json-and-setup.md).

## ۴.۵ محدودیت‌های مهم

1. **یک Branch در یک Worktree:** نمی‌توانید `main` را هم‌زمان دو جا Checkout کنید.
2. **Submodule:** پشتیبانی Worktree برای Superproject دارای Submodule کامل و بدون دردسر نیست؛ در پروژه‌های Submodule-heavy با احتیاط پیش بروید.
3. **حذف ناامن پوشه:** فقط `rm -rf` روی Worktree بدون `worktree remove` / `prune` متادیتا را کثیف می‌گذارد.
4. **مسیرهای شبکه و همگام‌سازی ابری:** Worktree روی پوشه‌های Syncشونده (بعضی Setupهای OneDrive و مشابه) می‌تواند قفل و Corruption بسازد؛ مسیر محلی پایدار ترجیح دارد.

## ۴.۶ حداقل گردش تأیید یادگیری

```bash
# 1) وضعیت فعلی
git status
git branch --show-current

# 2) Worktree آزمایشی
git worktree add ../myapp-learn-wt -b practice/worktree-demo

# 3) ورود و یک تغییر بی‌خطر
cd ../myapp-learn-wt
echo "# worktree demo" >> WORKTREE_DEMO.md
git add WORKTREE_DEMO.md
git commit -m "practice: demonstrate worktree isolation"

# 4) برگشت به اصلی — فایل دمو آنجا نیست
cd ../myapp
git worktree list
ls WORKTREE_DEMO.md   # باید نباشد / خطا

# 5) پاکسازی
git worktree remove ../myapp-learn-wt
git branch -D practice/worktree-demo
```

اگر این پنج قدم را بدون غافلگیری طی کردید، مدل ذهنی‌تان درست است.

## ۴.۷ جمع‌بندی

Worktree = چند Checkout، یک Repo. Branch جدا، پوشه جدا، Object مشترک. فرمان‌های کلیدی: `add`، `list`، `remove`، `prune`.

**قبلی:** [Clone در برابر Worktree](03-clone-vs-worktree-vs-branch.md) · **بعدی:** [قانون یک Agent یک Checkout](05-one-agent-one-checkout-rule.md)
