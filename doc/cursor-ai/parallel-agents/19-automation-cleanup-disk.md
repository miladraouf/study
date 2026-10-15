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

# ۱۹. اتوماسیون، Cleanup و مدیریت دیسک

**هدف یادگیری:** Worktreeها را طوری بچرخانید که دیسک و توجه شما تمام نشود.

**پیش‌نیاز:** [فصل ۱۸](18-reintegration-and-conflict-strategy.md)

**خروجی پایان فصل:** سیاست «حداکثر N Worktree زنده» و فرمان‌های Cleanup خودتان را داشته باشید.

---

## ۱۹.۱ هزینهٔ پنهان موازی‌کاری

هر Worktree زنده می‌تواند داشته باشد:

- کپی Working Tree
- `node_modules` / venv / build
- Container/Volume مرتبط
- Branch Remote فراموش‌شده

۵ Agent موازی روی مونوریپو بدون Cleanup = پر شدن دیسک در چند روز.

## ۱۹.۲ سیاست پیشنهادی تیم

```text
حداکثر ۳ Worktree زنده per Developer (بدون شمارش main)
هر Worktree باید Owner و تاریخ انقضا داشته باشد
پس از Merge همان روز remove شود
بازنده‌های Best-of-N حداکثر ۲۴ ساعت بمانند
```

## ۱۹.۳ فرمان‌های بهداشت Git

```bash
git worktree list
git worktree prune
git fetch --prune
git branch -vv | findstr /i gone
# حذف Branchهای Mergeشدهٔ محلی — با دقت و مطابق سیاست تیم
```

حذف Worktree:

```bash
git worktree remove PATH
# در صورت نیاز
git worktree remove --force PATH
```

## ۱۹.۴ Cleanup در Cursor

تنظیمات ماشین‌محور (از جمله در نسخه‌های جدید) می‌توانند Worktreeهای قدیمی را بر اساس سقف تعداد پاک کنند. پیام عملی برای شما:

- کار مهم را Commit/Push کنید
- به پوشهٔ Worktree به‌عنوان آرشیو تکیه نکنید
- اگر Worktree دستی می‌سازید، از سقف و Cleanup باخبر باشید

خروجی Setup را در Output → `Worktrees Setup` ببینید؛ برای Cleanup هم به تنظیمات `cursor.worktreeMaxCount` و فاصلهٔ زمانی مرتبط توجه کنید.

## ۱۹.۵ اتوماسیون ساخت

حداقل یک Script:

```powershell
# new-agent-wt.ps1
param($Slug)
$branch = "feat/$Slug"
$path = Join-Path .. "worktrees/myapp-$Slug"
git fetch origin
git worktree add $path -b $branch origin/main
Set-Location $path
pnpm install
Write-Host "Ready: $path [$branch]"
```

و یک Script حذف:

```powershell
param($Slug)
$path = Join-Path .. "worktrees/myapp-$Slug"
git worktree remove $path
git branch -d "feat/$Slug"
```

## ۱۹.۶ اندازه‌گیری دیسک

روی Windows PowerShell تقریبی:

```powershell
Get-ChildItem ..\worktrees -Directory | ForEach-Object {
  $size = (Get-ChildItem $_.FullName -Recurse -ErrorAction SilentlyContinue |
    Measure-Object -Property Length -Sum).Sum
  [PSCustomObject]@{ Name = $_.Name; GB = [math]::Round($size/1GB, 2) }
}
```

اگر یک Worktree متروک ۲۰GB گرفته، سیاست‌تان ضعف دارد.

## ۱۹.۷ Cache مشترک در برابر State مشترک

| اشتراک مفید | اشتراک خطرناک |
|-------------|----------------|
| pnpm store / nuget cache | `node_modules` از طریق Symlink |
| Docker Imageهای Base | Volume دیتابیس با نام ثابت |
| دانلود Toolchain | فایل `.env` Production |

## ۱۹.۸ جمع‌بندی

موازی‌کاری بدون Cleanup بدهی عملیاتی می‌سازد. سقف تعداد، Script ساخت/حذف، prune منظم، و آگاهی از Cleanup خودکار Cursor جلوی انباشت را می‌گیرند.

**قبلی:** [یکپارچه‌سازی](18-reintegration-and-conflict-strategy.md) · **بعدی:** [امنیت و Secretها](20-security-secrets-and-hooks.md)
