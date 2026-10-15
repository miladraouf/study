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

# ۱۱. Undo: `restore`، `reset`، `revert`، `clean`

این فصل **بحرانی** است. تقریباً همهٔ فاجعه‌های محلی Git از انتخاب اشتباه بین «برگرداندن فایل»، «جابه‌جا کردن Branch» و «ساخت Commit خنثی‌ساز» می‌آید. قبل از هر فرمان بپرسید: آیا تغییر هنوز Commit نشده؟ آیا فقط محلی است؟ آیا Push شده؟

**پیش‌نیاز:** [فصل ۱۰ — Rebase](10-rebase-interactive-and-vs-merge.md)

**خروجی پایان فصل:** برای هر سناریو ابزار درست را انتخاب کنید؛ جدول `--soft`/`--mixed`/`--hard` را حفظ باشید؛ روی تاریخچهٔ منتشرشده `revert` را بر `reset --hard`+Force ترجیح دهید.

---

**قبلی:** [۱۰ — Rebase](10-rebase-interactive-and-vs-merge.md) | **بعدی:** [۱۲ — Stash](12-stash-and-temporary-work.md)

## ۱. درخت تصمیم سریع

```text
تغییر Uncommitted؟
├─ فقط Working Tree → git restore <file>
├─ Stage شده → git restore --staged <file>
└─ فایل Untracked اضافه → git clean (با -n اول)

تغییر Committed ولی Push نشده؟
├─ آخری را اصلاح محتوا/پیام → amend (فصل ۵) یا reset نرم
├─ چند Commit را جابه‌جا کن ولی کار را نگه دار → reset --soft/--mixed
└─ همه‌چیز این Commitها دور ریخته شود → reset --hard (خطرناک)

تغییر Push شده / مشترک؟
└─ git revert <commit>   ← تاریخچه را بازنویسی نکن
```

## ۲. `git restore` — بازگردانی فایل (بازنویسی تاریخچه نیست)

```bash
git restore file.txt
git restore --staged file.txt
git restore --source=HEAD~1 file.txt
git restore --worktree --staged file.txt
```

| Option | اثر روی Index | اثر روی Working Tree | تاریخچه؟ |
|--------|---------------|----------------------|----------|
| (پیش‌فرض روی مسیر) | خیر | برگرداندن از Index | خیر |
| `--staged` | Unstage؛ محتوا از `HEAD` به Index | معمولاً WT دست نمی‌خورد | خیر |
| `--worktree` | خیر | صریح روی WT | خیر |
| `--source=<tree>` | بسته به ترکیب | گرفتن نسخه از Commit/Tree دیگر | خیر |

```bash
# Unstage بدون از دست دادن ویرایش‌ها
git restore --staged README.md

# دور ریختن ویرایش‌های فایل tracked نسبت به Index
git restore README.md
```

> `restore` جایگزین امن‌تر بخش «فایلی»ی `checkout --` است. Commitها را پاک نمی‌کند.

## ۳. `git reset` — جابه‌جایی `HEAD` / Branch

`reset` Pointerِ Branch فعلی را حرکت می‌دهد و بسته به Mode، Index و Working Tree را هم هم‌تراز می‌کند.

```bash
git reset --soft HEAD~1
git reset --mixed HEAD~1
git reset HEAD~1              # همان mixed
git reset --hard HEAD~1
git reset --hard origin/main
```

### جدول حیاتی: چه چیزی جابه‌جا می‌شود؟

| Mode | `HEAD` / Branch | Index (Staging) | Working Tree | چه از دست می‌رود؟ |
|------|-----------------|-----------------|--------------|---------------------|
| `--soft` | به هدف می‌رود | دست‌نخورده می‌ماند (تغییرات قبلی هنوز Stage) | دست‌نخورده | فقط «جایگاه» Commit؛ محتوا در Stage است |
| `--mixed` (پیش‌فرض) | به هدف می‌رود | با هدف هم‌تراز می‌شود (Unstage) | دست‌نخورده | Staging؛ ویرایش فایل‌ها می‌مانند |
| `--hard` | به هدف می‌رود | با هدف هم‌تراز | **با هدف هم‌تراز — ویرایش‌ها پاک** | تغییرات Uncommitted و Commitهای جلوتر از هدف از دید Branch |

```text
فرض: C1──C2──C3←HEAD و reset به C1

--soft:  Branch→C1 ؛ Index و WT همان وضعیت C3 (انگار تغییرات C2+C3 Stageاند)
--mixed: Branch→C1 ؛ Index=C1 ؛ WT هنوز محتوای C3
--hard:  Branch→C1 ؛ Index=C1 ؛ WT=C1  ← کار بعد از C1 رفته
```

| وضعیت | `--hard` مجاز؟ |
|-------|----------------|
| فقط محلی، مطمئن از دور ریختن | با احتیاط بله |
| Push شده / دیگران وابسته | **خیر** — از `revert` استفاده کنید |
| شک دارید چیزی Uncommitted مهم است | اول `status` و Stash/Commit پشتیبان |

`--hard` تاریخچهٔ Branch را جابه‌جا می‌کند؛ اگر قبلاً Push کرده باشید برای هم‌تراز کردن Remote معمولاً Force لازم می‌شود — یعنی **بازنویسی تاریخچهٔ Remote**.

## ۴. `git revert` — خنثی‌سازی امن برای منتشرشده

```bash
git revert abc1234
git revert HEAD
git revert -m 1 <merge_commit>
```

`revert` یک **Commit جدید** می‌سازد که اثر Commit هدف را برعکس می‌کند. Hashهای قبلی سر جایشان می‌مانند؛ نیازی به Force نیست.

| مقایسه | `reset` | `revert` |
|--------|---------|----------|
| تاریخچه | Pointer عقب می‌رود (بازنویسی نسبی) | Commit جدید اضافه می‌شود |
| بعد از Push | خطرناک بدون هماهنگی | مناسب پیش‌فرض |
| چند Commit | `reset` به عقب | می‌توان چندبار `revert` یا بازه (با احتیاط) |

برای Merge Commit معمولاً `-m 1` می‌گوید کدام Parent خط اصلی است — قبل از اجرا `git show` را ببینید.

## ۵. `git clean` — حذف Untracked

```bash
git clean -n
git clean -fd
git clean -fdx
```

| Option | معنی |
|--------|------|
| `-n` / `--dry-run` | فقط نشان بده چه پاک می‌شود — **همیشه اول این** |
| `-f` | اجبار (معمولاً لازم) |
| `-d` | پوشه‌های Untracked هم |
| `-x` | نادیده گرفتن ignore؛ حتی فایل‌های ignoreشده (مثلاً Build) |
| `-X` | فقط فایل‌های ignoreشده |

`clean` به `reflog` برای فایل‌های Untracked کمکی نمی‌کند — حذف واقعی از دیسک است. هرگز بدون `-n` روی پروژهٔ واقعی عادت نکنید.

## ۶. مثال‌های سناریو

**الف) سهواً `git add .` کردم**

```bash
git restore --staged .
```

**ب) آخرین Commit را هنوز Push نکرده‌ام و می‌خواهم دوباره Commit کنم**

```bash
git reset --soft HEAD~1
# اصلاح، دوباره add/commit
```

**ج) می‌خواهم WT را عین آخرین Commit کنم و WIP را دور بریزم**

```bash
git reset --hard HEAD
```

**د) Commit بد روی `main` که Push شده**

```bash
git revert <bad-commit>
git push
```

## ۷. اشتباهات رایج

1. **`reset --hard` به‌جای `restore` برای یک فایل** — ممکن است خیلی بیشتر از یک فایل را پاک کند اگر هدف Commit اشتباه باشد.
2. **`reset --hard` بعد از Push و سپس `--force`** — بازنویسی Remote و از‌دست‌رفتن کار دیگران.
3. **`clean -fdx` بدون `-n`** — حذف Artifactها، `.env`های Untracked، و کارهای محلی.
4. **فرض اینکه `revert` همان `reset` است** — یکی اضافه می‌کند، یکی Pointer را عقب می‌برد.
5. **فراموش `status` قبل از Undo** — نمی‌دانید چه Committed و چه Untracked است.

## ۸. چک‌لیست پایان فصل

- [ ] درخت تصمیم Uncommitted / محلی / Push‌شده را بلدم.
- [ ] جدول soft / mixed / hard را از حفظ توضیح می‌دهم.
- [ ] برای فایل‌ها `restore` را به `checkout`/`reset` اشتباه ترجیح می‌دهم.
- [ ] روی مشترک `revert` می‌زنم نه Force-reset.
- [ ] قبل از `clean` حتماً `-n` می‌زنم.

---

**قبلی:** [۱۰ — Rebase](10-rebase-interactive-and-vs-merge.md) | **بعدی:** [۱۲ — Stash](12-stash-and-temporary-work.md)
