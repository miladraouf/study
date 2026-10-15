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

# ۱۶. Worktree، Submodule و Subtree

**هدف یادگیری:** بتوانید چند Branch را هم‌زمان در پوشه‌های جدا کار کنید، Repository تو در تو را با Submodule مدیریت کنید، جایگزین Subtree را بشناسید، و بدانید کدام ابزار برای کدام سناریو مناسب است.

**پیش‌نیاز:** [فصل ۱۵ — cherry-pick، bisect و reflog](15-cherry-pick-bisect-and-reflog.md)؛ آشنایی با Branch، Remote، Clone و Push.

**خروجی پایان فصل:** یک Worktree اضافه و حذف می‌کنید؛ Submodule را init/update می‌کنید؛ دام‌های Detached HEAD و Push فراموش‌شده را می‌شناسید؛ بین Worktree / Submodule / Subtree انتخاب آگاهانه دارید.

**قبلی:** [۱۵ — cherry-pick، bisect و reflog](15-cherry-pick-bisect-and-reflog.md) · **بعدی:** [۱۷ — Hook، CI و اتوماسیون](17-hooks-ci-and-automation.md)

---

## ۱۶.۱ چرا به Repoهای چندلایه یا چندپوشه‌ای نیاز داریم؟

| نیاز | ابزار معمول |
|------|-------------|
| هم‌زمان روی دو Branch بدون Stash مداوم | Worktree |
| وابستگی به Repo جدا با تاریخچهٔ مستقل | Submodule |
| ادغام تاریخچهٔ Repo دیگر داخل Repo خودتان | Subtree |
| فقط یک پوشهٔ مشترک ساده | Submodule یا Monorepo داخلی |

---

## ۱۶.۲ `git worktree` — Branchهای موازی در پوشه‌های جدا

به‌صورت پیش‌فرض یک Working Tree دارید. Worktree اجازه می‌دهد **همان Repository** را در مسیر دیگری با Branch دیگری Checkout کنید — بدون Clone دوباره و با اشتراک Object Database.

### افزودن Worktree

```bash
git worktree add ../myapp-hotfix hotfix/1.4.3
git worktree add -b feature/parallel ../myapp-feature main
git worktree add --detach ../myapp-tag v1.4.2
```

| Option | معنی |
|--------|------|
| `add <path> [<branch>]` | پوشهٔ جدید + Checkout Branch |
| `-b <new-branch>` | Branch جدید از Commit پایه بساز |
| `-B <branch>` | Branch را بساز یا Reset کن |
| `--detach` | Checkout روی Commit بدون Branch |
| `--lock` | قفل برای جلوگیری از حذف تصادفی |
| `-f` / `--force` | در صورت نیاز، Override |

### فهرست و نگهداری

```bash
git worktree list
git worktree list --porcelain
git worktree prune
git worktree prune -v
```

`prune` ورودی‌های Worktree را که پوشهٔ فیزیکی‌شان حذف شده پاک می‌کند.

### حذف

```bash
git worktree remove ../myapp-hotfix
git worktree remove --force ../myapp-hotfix
```

قبل از حذف، تغییرات Commit نشده را ذخیره یا Stash کنید. `--force` در شرایط خاص Working Tree کثیف را نادیده می‌گیرد.

### محدودیت‌های مهم

- **یک Branch فقط در یک Worktree** — نمی‌توانید `main` را هم‌زمان در دو پوشه Checkout کنید.
- همهٔ Worktreeها یک `.git` مشترک دارند (معمولاً در Repo اصلی؛ Worktreeهای فرعی فایل `.git` کوچک با اشاره به `gitdir` دارند).
- Hookها و Config سطح Repo مشترک است؛ فقط Working Tree جدا است.

### سناریوی عملی

```bash
# Repo اصلی روی feature
cd ~/projects/myapp

# Hotfix فوری روی نسخهٔ stable
git worktree add ../myapp-stable stable
cd ../myapp-stable
# Fix → commit → push
git push origin stable

cd ~/projects/myapp
git worktree remove ../myapp-stable
```

---

## ۱۶.۳ Submodule — Repo داخل Repo

Submodule یک **Commit مشخص** از Repository دیگر را در مسیر فرعی نگه می‌دارد. Parent فقط آن Commit را Record می‌کند؛ تاریخچهٔ کامل Submodule جدا است.

### افزودن Submodule

```bash
git submodule add https://github.com/org/lib.git vendor/lib
git submodule add -b main https://github.com/org/lib.git vendor/lib
```

فایل `.gitmodules` ساخته/به‌روز می‌شود:

```ini
[submodule "vendor/lib"]
    path = vendor/lib
    url = https://github.com/org/lib.git
    branch = main
```

سپس Commit کنید:

```bash
git add .gitmodules vendor/lib
git commit -m "Add lib as submodule at vendor/lib"
```

| Option | معنی |
|--------|------|
| `-b <branch>` | Branch پیش‌فرض برای `--remote` |
| `-f` / `--force` | اجبار در شرایط خاص |
| `--name <name>` | نام Submodule در `.gitmodules` |

### Clone و Init

```bash
git clone --recurse-submodules https://github.com/org/parent.git
# معادل:
git clone https://github.com/org/parent.git
cd parent
git submodule init
git submodule update
```

| Option | معنی |
|--------|------|
| `--recurse-submodules` | Clone + init + update Submoduleها |
| `--depth 1` | Shallow Clone (با Submodule ممکن است نیاز به `--shallow-submodules` باشد) |

### به‌روزرسانی Submodule

```bash
cd vendor/lib
git fetch
git switch main
git pull
cd ../..
git add vendor/lib
git commit -m "Bump lib submodule to latest main"
```

یا از ریشه:

```bash
git submodule update --remote vendor/lib
git add vendor/lib
git commit -m "Bump lib via submodule update --remote"
```

| فرمان | معنی |
|-------|------|
| `git submodule init` | ثبت URL از `.gitmodules` |
| `git submodule update` | Checkout Commit ثبت‌شده در Parent |
| `git submodule update --init --recursive` | ترکیب رایج |
| `git submodule update --remote` | دنبال کردن Branch Remote (طبق Config) |
| `git submodule foreach 'git pull origin main'` | فرمان روی همه |
| `git submodule status` | Commit فعلی vs ثبت‌شده در Parent |

### Push و Pull با Submodule

```bash
git pull --recurse-submodules
git push --recurse-submodules=check
```

`--recurse-submodules=check` قبل از Push بررسی می‌کند Submoduleهای Commitنشده Push نشده نمانده باشند.

### دام‌های رایج Submodule

1. **Detached HEAD داخل Submodule** — بعد از `submodule update` روی Commit ثابت هستید نه Branch. برای توسعه: `git switch main` داخل Submodule.
2. **Commit در Parent بدون Commit/Push در Submodule** — Parent به Commitی اشاره می‌کند که روی Remote Submodule نیست؛ Clone دیگران شکست می‌خورد.
3. **فراموش کردن `--recurse-submodules` در Clone/CI** — پوشهٔ Submodule خالی می‌ماند.
4. **دو نفر Submodule را به Commitهای مختلف Bump می‌کنند** — Conflict در فایل Gitlink (فقط Hash).
5. **حذف Submodule ناقص** — باید از `.gitmodules`، Index و `.git/modules` پاک شود؛ ابزار `git submodule deinit` کمک می‌کند.

```bash
git submodule deinit -f vendor/lib
git rm -f vendor/lib
rm -rf .git/modules/vendor/lib
git commit -m "Remove lib submodule"
```

---

## ۱۶.۴ Subtree — جایگزین با تاریخچهٔ ادغام‌شده

`git subtree` (یا `subtree merge`) محتوای Repo دیگر را **داخل** درخت Parent می‌آورد؛ Clone کننده فقط یک Repo می‌بیند — بدون `.gitmodules` اجباری.

### افزودن Remote و Subtree

```bash
git remote add lib-upstream https://github.com/org/lib.git
git fetch lib-upstream
git subtree add --prefix=vendor/lib lib-upstream main --squash
```

| Option | معنی |
|--------|------|
| `--prefix=<path>` | مسیر داخل Repo |
| `--squash` | یک Commit ادغام به‌جای کل تاریخچه |
| بدون `--squash` | تاریخچهٔ کامل Repo فرعی داخل Parent |

### همگام‌سازی بعدی

```bash
git subtree pull --prefix=vendor/lib lib-upstream main --squash
git subtree push --prefix=vendor/lib lib-upstream feature-from-parent
```

`subtree push` پیچیده است و گاهی نیاز به Split/Rebase دارد؛ برای Push به Upstream معمولاً مستندات دقیق Git را ببینید.

### مقایسهٔ Submodule و Subtree

| معیار | Submodule | Subtree |
|-------|-----------|---------|
| Clone ساده | نیاز به `--recurse-submodules` | یک Clone کافی است |
| اندازهٔ Repo Parent | کوچک (فقط Hash) | بزرگ‌تر (محتوا داخل) |
| به‌روزرسانی Upstream | صریح در Submodule | `subtree pull` |
| جداسازی تاریخچه | عالی | ضعیف‌تر (ادغام‌شده) |
| ابزار CI | باید Submodule را Init کند | ساده‌تر |
| مناسب برای | کتابخانهٔ مشترک با چرخهٔ Release جدا | Vendor کردن با کمترین اصطکاک Clone |

---

## ۱۶.۵ کدام را انتخاب کنیم؟

| سناریو | پیشنهاد |
|--------|---------|
| Hotfix روی `stable` درحالی‌که روی `feature` کار می‌کنید | Worktree |
| دو Feature طولانی هم‌زمان بدون Stash | Worktree |
| وابستگی به Lib با تیم/Release جدا | Submodule |
| CI ساده و یک Clone برای همه | Subtree یا Monorepo |
| فقط چند فایل از پروژهٔ دیگر | Submodule/Subtree یا Package Manager (npm، Cargo) — نه لزوماً Git |
| کنترل دقیق نسخهٔ Lib در هر Commit Parent | Submodule |

Worktree **جایگزین** Submodule نیست؛ مسئلهٔ متفاوت (چند Branch vs Repo تو در تو) حل می‌کند.

---

## ۱۶.۶ اشتباهات رایج

1. **Checkout همان Branch در دو Worktree** — Git اجازه نمی‌دهد.
2. **کار روی Submodule در Detached HEAD و فراموش Push** — Parent به Commit محلی اشاره می‌کند.
3. **فقط `git submodule update` بدون فهم Commit ثبت‌شده** — تغییرات محلی Submodule از بین می‌رود.
4. **Subtree با `--squash` و انتظار تاریخچهٔ کامل Upstream** — Squash تاریخ را فشرده می‌کند.
5. **Submodule برای چیزی که Package Registry بهتر است** — پیچیدگی Git بدون ارزش.
6. **حذف پوشهٔ Worktree با `rm -rf` بدون `worktree remove`** — نیاز به `prune`.

---

## ۱۶.۷ چک‌لیست پایان فصل

- [ ] با `git worktree add/list/remove/prune` یک Branch موازی باز و می‌بندم.
- [ ] می‌دانم چرا یک Branch نمی‌تواند در دو Worktree باشد.
- [ ] Submodule را با `add`، `init`، `update` و `--recurse-submodules` راه می‌اندازم.
- [ ] Detached HEAD و Push فراموش‌شده در Submodule را توضیح می‌دهم.
- [ ] تفاوت Submodule و Subtree را در Clone و اندازهٔ Repo بیان می‌کنم.
- [ ] برای یک سناریوی واقعی (Hotfix + Lib مشترک) ابزار مناسب را انتخاب می‌کنم.

---

**قبلی:** [۱۵ — cherry-pick، bisect و reflog](15-cherry-pick-bisect-and-reflog.md) · **بعدی:** [۱۷ — Hook، CI و اتوماسیون](17-hooks-ci-and-automation.md)
