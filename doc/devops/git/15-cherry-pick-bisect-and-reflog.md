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

# ۱۵. cherry-pick، bisect و reflog

**هدف یادگیری:** بتوانید یک یا چند Commit را انتخابی روی Branch دیگر بیاورید، با جستجوی دودویی باگ را در تاریخچه پیدا کنید، و با Reflog (گزارش Refها) Commit یا Branch گم‌شده را بازیابی کنید.

**پیش‌نیاز:** [فصل ۱۴ — `.gitignore`، Attributes و LFS](14-gitignore-attributes-and-lfs.md)؛ تسلط نسبی روی Branch، Merge Conflict و Undo پایه (فصل ۱۱).

**خروجی پایان فصل:** یک `cherry-pick` با Optionهای `-x` / `-n` انجام می‌دهید؛ یک جلسهٔ `bisect` را کامل می‌کنید؛ با `reflog` و `HEAD@{n}` یک وضعیت قبلی را بازیابی می‌کنید.

**قبلی:** [۱۴ — `.gitignore`، Attributes و Git LFS](14-gitignore-attributes-and-lfs.md) · **بعدی:** [۱۶ — Worktree، Submodule و Subtree](16-worktree-submodule-and-subtree.md)

---

## ۱۵.۱ سه ابزار نجات — نقشهٔ ذهنی

| ابزار | سؤال | اثر روی تاریخچه |
|-------|------|-----------------|
| `cherry-pick` | همین یک (یا چند) Commit را اینجا هم می‌خواهم | Commit جدید با همان Patch می‌سازد |
| `bisect` | کدام Commit باگ را وارد کرد؟ | تاریخچه را عوض نمی‌کند؛ فقط Checkout می‌کند |
| `reflog` | HEAD/Branch قبلاً کجا بود؟ | فقط می‌خواند؛ بازیابی با `reset`/`checkout` جداست |

---

## ۱۵.۲ `git cherry-pick` — انتخاب Commit

`cherry-pick` تغییرات یک Commit را به‌صورت Patch روی `HEAD` فعلی اعمال و معمولاً Commit جدید می‌سازد. Hash جدید است؛ محتوای درخت می‌تواند معادل باشد.

### پایه

```bash
git switch main
git cherry-pick abcdef1
git cherry-pick abcdef1 1234567
```

### بازه (Range)

```bash
# معمولاً: بعد از A تا B را می‌گیرد (A شامل نمی‌شود)
git cherry-pick A..B

# شامل A تا B
git cherry-pick A^..B
```

برای چند Commit پشت‌سرهم از Branch دیگر:

```bash
git cherry-pick feature~3..feature
```

### Optionهای مهم

| Option | معنی |
|--------|------|
| `-x` | در پیام Commit خط `cherry picked from commit ...` اضافه می‌کند — برای ردیابی در تیم عالی است |
| `-n` / `--no-commit` | تغییرات را اعمال می‌کند اما Commit نمی‌سازد؛ در Index/Working Tree می‌ماند |
| `-e` / `--edit` | ویرایش پیام قبل از Commit |
| `-m <parent-number>` | برای Merge Commit؛ مشخص می‌کند کدام Parent مبنای اصلی Diff است (معمولاً `-m 1`) |
| `--continue` | بعد از حل Conflict ادامه بده |
| `--abort` | کل عملیات cherry-pick را لغو کن |
| `--skip` | این Commit را رد کن و برو بعدی |
| `-s` / `--signoff` | خط Signed-off-by اضافه می‌کند |
| `--ff` | اگر ممکن باشد Fast-forward کند به‌جای Commit جدید |

```bash
git cherry-pick -x abcdef1
git cherry-pick -n abcdef1   # بعداً خودتان commit کنید
```

### Conflict در میانهٔ کار

```bash
git status
# فایل‌ها را ویرایش و stage کنید
git add path/to/conflicted.go
git cherry-pick --continue
# یا
git cherry-pick --abort
```

### Merge Commit و `-m`

Merge Commit بیش از یک Parent دارد. بدون `-m`، Git نمی‌داند Diff نسبت به کدام Parent گرفته شود:

```bash
git cherry-pick -m 1 <merge_commit_sha>
```

`-m 1` معمولاً یعنی «نسبت به اولین Parent» (Branchای که Merge داخلش انجام شده). این کار پیشرفته است؛ اگر فقط یک Fix از Branch ویژگی می‌خواهید، همان Commit غیرMerge را cherry-pick کنید.

> Cherry-pick تاریخچهٔ موازی می‌سازد: دو Commit با پیام شبیه ولی Hash متفاوت. روی Branch مشترک طولانی‌مدت، تکراری شدن Fixها و Conflictهای بعدی محتمل است. برای آوردن کل Branch، Merge یا Rebase معمولاً تمیزتر است.

---

## ۱۵.۳ `git bisect` — یافتن Commit خراب

Bisect جستجوی دودویی روی تاریخچه است: یک نقطهٔ Bad (خراب) و یک نقطهٔ Good (سالم) می‌دهید؛ Git وسط را Checkout می‌کند؛ شما تست می‌کنید و می‌گویید good یا bad تا Commit مقصر پیدا شود.

### جریان دستی

```bash
git bisect start
git bisect bad                # وضعیت فعلی خراب است (یا: git bisect bad HEAD)
git bisect good v1.2.0        # آخرین نسخهٔ سالم شناخته‌شده
# یا: git bisect good abcdef1

# Git یک Commit میانی checkout می‌کند → تست کنید
git bisect good               # اگر این Commit سالم بود
# یا
git bisect bad                # اگر خراب بود

# تکرار تا اعلام commit مقصر
git bisect reset              # بازگشت به Branch قبلی
```

شروع فشرده:

```bash
git bisect start HEAD v1.2.0
# معادل: bad=HEAD ، good=v1.2.0
```

| فرمان | معنی |
|-------|------|
| `git bisect start` | شروع جلسه |
| `git bisect bad [<rev>]` | علامت خراب |
| `git bisect good [<rev>]` | علامت سالم |
| `git bisect skip` | این Commit قابل‌تست نیست (Build نمی‌شود و غیره) |
| `git bisect reset` | پایان و بازگشت |
| `git bisect log` | دفتر جلسه |
| `git bisect replay` | بازپخش از فایل log |

در طول Bisect معمولاً در Detached HEAD هستید؛ بعد از `reset` به Branch برمی‌گردید.

### `git bisect run` — اتوماسیون کوتاه

اگر یک Script با Exit Code استاندارد دارید (`0` = good، غیرصفر = bad؛ کدهای خاص برای skip طبق مستندات):

```bash
git bisect start HEAD v1.2.0
git bisect run ./scripts/test-regression.sh
git bisect reset
```

مثال ساده با تست واحد:

```bash
git bisect run npm test -- --run tests/login.spec.ts
```

شرط موفقیت: Script باید **قطعی** و بدون وابستگی به حالت کثیف Working Tree باشد.

---

## ۱۵.۴ `git reflog` — حافظهٔ حرکات محلی

هر بار که `HEAD` جابه‌جا می‌شود (Commit، Checkout، Reset، Rebase، …) معمولاً یک ورودی در Reflog ثبت می‌شود. Reflog **محلی** است و با `clone` به ماشین دیگر منتقل نمی‌شود.

```bash
git reflog
git reflog show
git reflog show HEAD
git reflog show main
git reflog show --date=iso
```

خروجی نمونهٔ مفهومی:

```text
abcdef1 HEAD@{0}: commit: Fix timeout
9876543 HEAD@{1}: checkout: moving from feature to main
1234567 HEAD@{2}: reset: moving to HEAD~1
```

| Option / شکل | معنی |
|--------------|------|
| `git reflog` | پیش‌فرض: Reflog مربوط به `HEAD` |
| `show <ref>` | Reflog همان Ref |
| `--date=relative` / `iso` | نمایش تاریخ |
| `expire` | پاک‌سازی ورودی‌های قدیمی طبق سیاست |
| `delete` | حذف یک ورودی خاص |

### انقضا (Expire) و نگهداری

```bash
git reflog expire --expire=90.days --expire-unreachable=30.days --all
git gc
```

به‌صورت پیش‌فرض ورودی‌های reachable معمولاً حدود ۹۰ روز و unreachable حدود ۳۰ روز نگه داشته می‌شوند (بسته به Config). بعد از Expire و `gc`، بازیابی سخت‌تر یا ناممکن می‌شود.

Configهای مرتبط:

```bash
git config --get gc.reflogExpire
git config --get gc.reflogExpireUnreachable
```

---

## ۱۵.۵ Relative Refها — `HEAD@{1}` و دوستان

| عبارت | معنی تقریبی |
|-------|-------------|
| `HEAD@{1}` | موقعیت قبلی `HEAD` در Reflog |
| `HEAD@{5}` | پنج حرکت قبل در Reflog |
| `HEAD@{yesterday}` | وضعیت تقریبی `HEAD` دیروز (وابسته به تاریخ Reflog) |
| `HEAD@{2.hours.ago}` | حدود دو ساعت پیش |
| `main@{yesterday}` | جایی که `main` دیروز اشاره می‌کرد |
| `main@{upstream}` | Upstream تنظیم‌شده برای `main` |
| `abcdef1^` / `abcdef1~3` | Parentها (نسبی نسبت به گراف Commit، نه Reflog) |

تفاوت مهم: `HEAD~1` یعنی Parent اول Commit فعلی در گراف؛ `HEAD@{1}` یعنی ورودی قبلی Reflog — ممکن است بعد از Checkout بین Branchها کاملاً چیز دیگری باشد.

```bash
git show HEAD@{1}
git switch -c recover main@{yesterday}
git reset --hard HEAD@{2}
```

---

## ۱۵.۶ بازیابی Commit گم‌شده با Reflog

سناریوی کلاسیک: `git reset --hard` اشتباه، یا حذف Branch درحالی‌که Commitها فقط آنجا بودند.

```bash
git reflog
# پیدا کردن Hash قبل از حادثه، مثلاً HEAD@{3} یا abcdef1
git switch -c rescue abcdef1
# یا بازگردانی Branch فعلی (مخرب روی Working Tree):
git reset --hard HEAD@{3}
```

اگر فقط یک Commit را می‌خواهید روی Branch فعلی بیاورید:

```bash
git cherry-pick abcdef1
```

اگر Reflog هم Expire شده باشد، گاهی `git fsck --lost-found` Commitهای آویزان را نشان می‌دهد (فصل ۱۸) — امید آخر، نه جریان عادی.

---

## ۱۵.۷ اشتباهات رایج

1. **Cherry-pick کردن کل سری بلند به‌جای Merge** — تاریخچه پر از Commit تکراری می‌شود.
2. **فراموش کردن `-x` در تیم** — ردیابی منشأ Fix سخت می‌شود.
3. **Cherry-pick Merge Commit بدون `-m`** — خطا یا Diff اشتباه.
4. **رها کردن Bisect بدون `git bisect reset`** — در Detached HEAD می‌مانید و گیج می‌شوید.
5. **تکیه به Reflog به‌عنوان Backup Remote** — Reflog فقط محلی است.
6. **`reset --hard` به `HEAD@{n}` بدون خواندن دقیق log** — ممکن است کار جدیدتر را از بین ببرید؛ اول Branch نجات بسازید.
7. **اشتباه گرفتن `HEAD~1` با `HEAD@{1}`** — معانی کاملاً متفاوت.

---

## ۱۵.۸ چک‌لیست پایان فصل

- [ ] یک Commit را با `cherry-pick -x` می‌آورم و Conflict را با `--continue` / `--abort` مدیریت می‌کنم.
- [ ] فرق `-n` و Commit خودکار را توضیح می‌دهم.
- [ ] یک جلسهٔ `bisect start/bad/good/reset` را روی Repo آزمایشی تمام می‌کنم.
- [ ] ایدهٔ `bisect run` را می‌فهمم.
- [ ] با `git reflog` و `HEAD@{n}` یک Commit «گم‌شده» را با Branch نجات بازیابی می‌کنم.
- [ ] `HEAD~1` را از `HEAD@{1}` تفکیک می‌کنم.

---

**قبلی:** [۱۴ — `.gitignore`، Attributes و Git LFS](14-gitignore-attributes-and-lfs.md) · **بعدی:** [۱۶ — Worktree، Submodule و Subtree](16-worktree-submodule-and-subtree.md)
