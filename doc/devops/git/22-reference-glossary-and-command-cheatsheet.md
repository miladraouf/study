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

# ۲۲. مرجع فشرده، واژه‌نامه و Cheat Sheet فرمان‌ها

این فصل برای مراجعهٔ سریع است نه یادگیری از صفر. مفاهیم را در فصل‌های ۱–۲۱ بخوانید؛ اینجا معنی کوتاه، فرمان‌ها با Optionهای کلیدی، درخت تصمیم Undo و چک‌لیست Zero→Expert را یک‌جا دارید.

**هدف یادگیری:** بدون ورق زدن همهٔ مجموعه، فرمان درست و مسیر Undo را پیدا کنید.

**پیش‌نیاز:** هیچ برای «جستجو»؛ برای فهم عمیق از [فهرست](00-README.md) شروع کنید.

**خروجی پایان فصل:** واژه‌نامه، جداول Cheat Sheet، ماتریس «چگونه X را Undo کنم؟» و چک‌لیست نهایی مسیر Expert.

**قبلی:** [آزمایشگاه‌ها](21-hands-on-labs-and-expert-projects.md) | **بعدی:** بازگشت به [فهرست مجموعه](00-README.md)

---

## ۲۲.۱ واژه‌نامه فشرده

| اصطلاح | توضیح فارسی کوتاه |
|--------|-------------------|
| Repository (Repo) | مخزن؛ مجموعهٔ تاریخچه + Metadata در `.git` به‌همراه Working Tree |
| Working Tree | فایل‌های قابل‌ویرایش روی دیسک |
| Index / Staging Area | ناحیهٔ آماده‌سازی؛ آنچه وارد Commit بعدی می‌شود |
| Commit | Snapshot ثبت‌شده با پیام، Author، Parent(ها) و Tree |
| Object | واحد ذخیره‌سازی Git: blob، tree، commit، tag |
| Blob | محتوای یک فایل (بدون نام مسیر) |
| Tree | فهرست نام‌ها → Objectها (شبیه پوشه) |
| Ref | اشاره‌گر نام‌دار به یک Commit (Branch، Tag، …) |
| HEAD | اشاره‌گر به Branch فعلی یا Commit فعلی (Detach) |
| Branch | Ref متحرک روی یک خط توسعه |
| Tag | Ref معمولاً ثابت برای علامت Release؛ Annotated یا Lightweight |
| Remote | نام مستعار برای Repo دیگر (غالباً `origin`) |
| Tracking Branch | Branch محلی که Upstream دارد (مثلاً `main` ← `origin/main`) |
| Upstream | Branch Remoteیی که Push/Pull پیش‌فرض به آن وصل است |
| Fast-forward | جلو بردن Branch بدون Merge Commit چون تاریخچه خطی است |
| Merge | ادغام تاریخچه‌ها؛ گاهی Merge Commit دوال‌والد |
| Rebase | بازنویسی با Replay کردن Commitها روی پایهٔ جدید |
| Conflict | تداخل تغییرات روی یک Hunk که Git خودکار حل نمی‌کند |
| Cherry-pick | کپی اثر یک Commit روی Branch فعلی |
| Reflog | دفترچهٔ محلی جابه‌جایی‌های HEAD/Branch |
| Detached HEAD | حالتی که HEAD به Commit چسبیده نه به Branch |
| Stash | قفسهٔ موقت برای تغییرات Commit‌نشده |
| Hook | اسکریپت رویداد محلی (pre-commit، …) |
| Shallow Clone | Clone با عمق تاریخچهٔ محدود |
| Partial Clone | Clone با فیلتر Object (مثلاً بدون Blob) |
| Sparse-checkout | Checkout فقط بخشی از درخت فایل‌ها |
| Protected Branch | محدودیت‌های Host روی Push/Merge به Branch حساس |
| Signing | امضای رمزنگاری Commit/Tag با GPG یا SSH |
| Conventional Commits | قرارداد ساخت‌یافته برای پیام Commit |
| Plumbing | فرمان‌های سطح پایین (`cat-file`، `hash-object`، …) |
| Porcelain | فرمان‌های سطح بالای کاربر (`status`، `commit`، …) |
| Orphan / Unreachable | Commitهایی که از Refهای جاری قابل‌رسیدن نیستند |
| Force-with-lease | Force Push مشروط به این‌که Remote عوض نشده باشد |

---

## ۲۲.۲ Cheat Sheet — Config

| فرمان | Option / نکتهٔ کلیدی |
|-------|----------------------|
| `git config --global user.name "…"` | هویت Author در همهٔ Repoها |
| `git config --global user.email "…"` | ایمیل؛ با Host هماهنگ باشد |
| `git config user.email "…"` | فقط همین Repo (local) |
| `git config --list --show-origin` | همهٔ کلیدها با منبع فایل |
| `git config --global core.editor "…"` | ویرایشگر پیام Commit / rebase -i |
| `git config --global init.defaultBranch main` | نام Branch اولیه |
| `git config --global pull.rebase false\|true\|merges` | رفتار پیش‌فرض `pull` |
| `git config --global core.autocrlf true\|input\|false` | Line Ending روی Windows/Unix |
| `git config --global alias.st status` | Alias کوتاه |
| `git config --global commit.gpgsign true` | امضای پیش‌فرض Commit |
| `git config --global gpg.format ssh` | Signing با SSH به‌جای GPG |
| `git config --global user.signingkey …` | کلید امضا |
| `git config --global fetch.prune true` | پاک‌سازی Refهای Remote حذف‌شده هنگام fetch |
| `git config --global rebase.autoStash true` | Stash خودکار هنگام rebase (با آگاهی) |
| `git config --global push.autoSetupRemote true` | Setup Upstream در اولین Push (نسخه‌های جدید) |

سطح‌ها: `--system` < `--global` < `--local` (قوی‌تر محلی‌تر است).

---

## ۲۲.۳ Cheat Sheet — روزانه (Daily)

| فرمان | Option / نکته |
|-------|----------------|
| `git init` | Repo جدید؛ `--bare` برای Server بدون Working Tree |
| `git clone <url>` | `--depth 1`، `--branch <name>`، `--filter=blob:none`، `--recurse-submodules` |
| `git status` | `-sb` کوتاه؛ `-u` کنترل Untracked؛ `--ignored` |
| `git diff` | Working Tree در برابر Index |
| `git diff --staged` | Index در برابر آخرین Commit (`--cached` معادل) |
| `git diff HEAD` | Working Tree+Index در برابر HEAD |
| `git add <path>` | `-p` تکه‌ای؛ `-A` همه؛ `-u` فقط Track‌شده‌ها |
| `git commit -m "…"` | `-a` add خودکار Track‌شدهها؛ `--amend`؛ `-S` امضا؛ `--no-verify` دور زدن Hook (اجتناب) |
| `git rm <path>` | حذف از Working Tree و Index؛ `--cached` فقط از Index |
| `git mv old new` | Rename تحت نظر Git |
| `git clean -fdn` | Dry-run پاک‌سازی Untracked؛ سپس `-fd` |
| `git stash push -m "…"` | `-u` شامل Untracked؛ `pop` / `apply` / `list` / `drop` |
| `git help <cmd>` | مستند کامل؛ `-w` در مرورگر اگر پیکربندی شده |

---

## ۲۲.۴ Cheat Sheet — Branch و Merge

| فرمان | Option / نکته |
|-------|----------------|
| `git branch` | `-vv` با Upstream و هش؛ `-a` همه؛ `-d` حذف ایمن؛ `-D` اجباری |
| `git switch <branch>` | `-c` ساخت+جابه‌جایی؛ `--detach`؛ `--orphan` |
| `git checkout <branch>` | معادل کلاسیک؛ `checkout -b`؛ Checkout مسیر: `checkout -- <path>` (ترجیح مدرن: `restore`) |
| `git merge <branch>` | `--no-ff` اجباری Merge Commit؛ `--ff-only`؛ `--abort`؛ `-m` |
| `git rebase <base>` | `-i` تعاملی؛ `--abort`؛ `--continue`؛ `--onto` |
| `git rebase -i HEAD~n` | `pick` / `squash` / `fixup` / `reword` / `edit` / `drop` |
| `git cherry-pick <hash>` | `-n` بدون Commit؛ `--abort`؛ سری: چند هش |
| `git tag` | `-a` Annotated؛ `-s` Signed؛ `-d` حذف محلی؛ `push origin <tag>`؛ `--tags` |
| `git worktree add ../path branch` | Working Tree دوم؛ `list`؛ `remove` |

Conflict:

```bash
# بعد از ویرایش فایل‌ها
git add <resolved-paths>
git commit          # برای merge
git rebase --continue
```

---

## ۲۲.۵ Cheat Sheet — Remote

| فرمان | Option / نکته |
|-------|----------------|
| `git remote -v` | فهرست با URL |
| `git remote add origin <url>` | نام‌گذاری Remote |
| `git remote set-url origin <url>` | تغییر URL |
| `git fetch` | `--all`؛ `--prune` / `-p`؛ `--tags` |
| `git pull` | معادل fetch+merge یا fetch+rebase بسته به Config؛ `pull --rebase` |
| `git push` | `-u` / `--set-upstream`؛ `--tags`؛ `--force-with-lease`؛ `--delete origin branch` |
| `git push origin HEAD` | Push Branch فعلی با همان نام |
| `git ls-remote origin` | دیدن Refهای Remote بدون Update محلی کامل |
| `git branch -u origin/main` | تنظیم Upstream |

پیام `non-fast-forward` → اول `fetch` و همگام‌سازی؛ Force فقط با سیاست تیم.

---

## ۲۲.۶ Cheat Sheet — Undo و بازیابی

| فرمان | Option / نکته | اثر تقریبی |
|-------|----------------|------------|
| `git restore <path>` | بازگردانی Working Tree از Index/HEAD | فایل‌های Commit‌نشده |
| `git restore --staged <path>` | Unstage | فقط Index |
| `git restore --source=HEAD~1 <path>` | نسخه از Commit دیگر | فایل خاص |
| `git reset` | `--soft` / `--mixed` (پیش‌فرض) / `--hard` | جابه‌جایی HEAD/Branch ± Index ± WT |
| `git reset HEAD~1` | mixed: Commit برگردد، تغییرات در WT بماند | محلی |
| `git reset --hard <commit>` | همه چیز به آن Commit | مخرب برای تغییرات Commit‌نشده |
| `git revert <commit>` | Commit جدید خنثی‌کننده | امن برای تاریخچهٔ مشترک |
| `git revert -m 1 <merge>` | خنثی‌سازی Merge Commit | Parent اصلی را مشخص کنید |
| `git commit --amend` | اصلاح آخرین Commit | اگر Push شده خطرناک |
| `git reflog` | `show`؛ `HEAD@{n}` | نجات محلی |
| `git fsck --lost-found` | یافتن Dangling Objects | پیشرفته |

---

## ۲۲.۷ Cheat Sheet — Inspect و تاریخچه

| فرمان | Option / نکته |
|-------|----------------|
| `git log` | `--oneline`؛ `--graph`؛ `--decorate`؛ `--all`؛ `-n`؛ `--author=`؛ `--since=`؛ `-S`؛ `-G`؛ `--follow` |
| `git log -p` | با Diff |
| `git show <rev>` | Commit/Tag/Object؛ `--stat`؛ `--show-signature` |
| `git blame <file>` | `-L 10,20` محدودهٔ خطوط |
| `git bisect start\|good\|bad\|reset\|run` | شکار Commit خراب |
| `git shortlog -sn` | آمار Contributor |
| `git describe` | نزدیک‌ترین Tag به Commit |
| `git name-rev <hash>` | نام‌گذاری خوانا برای هش |
| `git rev-parse HEAD` | هش کامل Ref |
| `git cat-file -t\|-p <hash>` | نوع و محتوای Object (Plumbing) |
| `git ls-files` | `-s` Stage؛ `--others` Untracked |
| `git grep <pattern>` | جستجو در فایل‌های Track‌شده |
| `git verify-commit <hash>` | بررسی امضا |
| `git log --show-signature` | امضا در Log |

---

## ۲۲.۸ Cheat Sheet — پیشرفته و نگهداری

| فرمان | Option / نکته |
|-------|----------------|
| `git gc` | `--aggressive`؛ `--prune=now` |
| `git repack -ad` | بازPack |
| `git count-objects -vH` | اندازه Object DB |
| `git prune` | حذف Unreachable (معمولاً داخل gc) |
| `git fsck` | `--full` سلامت |
| `git submodule update --init --recursive` | Submodule |
| `git sparse-checkout set <dirs>` | Cone mode رایج |
| `git clone --filter=blob:none` | Partial Clone |
| `git fetch --unshallow` | تبدیل Shallow به کامل |
| `git notes` | یادداشت جدا از Tree اصلی |
| `git replace` | جایگزین موقت Object (متخصص) |
| `git filter-repo` | بازنویسی تاریخچه (ابزار خارجی توصیه‌شده؛ خطرناک) |
| `git bundle create` | انتقال آفلاین تاریخچه |

---

## ۲۲.۹ تصمیم سریع: چگونه X را Undo کنم؟

```text
چه چیزی را می‌خواهید برگردانید؟
│
├─ تغییر فایل، هنوز Stage نشده
│     → git restore <file>
│
├─ فایل Stage شده، Commit نشده
│     → git restore --staged <file>
│     → اختیاری: git restore <file> برای محتوای Working Tree
│
├─ آخرین Commit محلی، هنوز Push نشده — فقط پیام
│     → git commit --amend
│
├─ آخرین Commit محلی، هنوز Push نشده — کل Commit
│     → git reset --soft HEAD~1   (تغییرات Stage بماند)
│     → git reset HEAD~1         (تغییرات Unstaged بماند)
│     → git reset --hard HEAD~1  (دور ریختن — خطرناک)
│
├─ چند Commit محلی تمیزکاری پیام/ترتیب
│     → git rebase -i HEAD~n     (فقط Branch شخصی)
│
├─ Commit قبلاً Push شده روی Branch مشترک
│     → git revert <commit> && git push
│     → نه reset --hard + force مگر Runbook رسمی
│
├─ Merge بد که Push شده
│     → git revert -m 1 <merge-commit>
│
├─ بعد از reset --hard اشتباه
│     → git reflog → git reset --hard HEAD@{n}
│     → یا git switch -c recover HEAD@{n}
│
├─ فایل Untracked اضافه / پوشهٔ زائد
│     → git clean -fdn سپس git clean -fd
│
├─ کار نیمه‌تمام برای تعویض Branch
│     → git stash push -u -m "…"
│
└─ Conflict وسط merge/rebase و پشیمانی
      → git merge --abort  یا  git rebase --abort
```

سه سؤال قبل از هر Undo مخرب:

1. آیا Push شده؟  
2. آیا کس دیگری بر پایهٔ آن Commit کار می‌کند؟  
3. آیا `reflog` / Branch پشتیبان دارم؟

---

## ۲۲.۱۰ میان‌برهای وضعیت سه‌ناحیه‌ای

| وضعیت `git status` | معنی | فرمان معمول بعدی |
|--------------------|------|-------------------|
| Untracked | Git هنوز دنبال نمی‌کند | `add` یا افزودن به `.gitignore` |
| Changes not staged | WT ≠ Index | `add` یا `restore` |
| Changes to be committed | Index ≠ HEAD | `commit` یا `restore --staged` |
| Ahead of upstream | محلی جلوتر | `push` |
| Behind upstream | Remote جلوتر | `pull` / `pull --rebase` |
| Diverged | هر دو طرف Commit جدید | rebase یا merge آگاهانه |
| Detached HEAD | روی Branch نیستید | `switch -c` یا `switch <branch>` |
| Unmerged paths | Conflict باز | حل فایل → `add` → ادامه |

---

## ۲۲.۱۱ Optionهای همه‌جایی مفید

| Option | کجا | معنی |
|--------|-----|------|
| `-n` / `--dry-run` | بسیاری فرمان‌ها | فقط نشان بده |
| `-v` / `-vv` | status، branch، … | جزئیات بیشتر |
| `-q` | push، fetch، … | کم‌حرف |
| `--` | checkout/restore/… | جدا کردن مسیر از Ref |
| `-m` | commit، merge، tag | پیام |
| `--no-verify` | commit، push | رد Hook — فقط استثنا |
| `--force-with-lease` | push | Force ایمن‌تر از `--force` |

بازبینی همیشه:

```bash
git status
git diff
git diff --staged
git log -1 --stat
```

---

## ۲۲.۱۲ چک‌لیست نهایی Zero → Expert

### Foundations

- [ ] سه ناحیه (Working Tree / Index / Repository) را بلدم توضیح دهم
- [ ] `init` / `clone` / `config` / `status` / `diff` / `add` را بدون مراجعه انجام می‌دهم

### Daily Use

- [ ] Commit با پیام معنی‌دار می‌سازم؛ `log`/`show`/`blame` را می‌خوانم
- [ ] Branch می‌سازم، `switch` می‌کنم، Merge و Conflict را حل می‌کنم
- [ ] `fetch` / `pull` / `push` و Upstream را بلدم

### Intermediate

- [ ] فرق Merge و Rebase را برای تیم توضیح می‌دهم؛ `rebase -i` روی Branch شخصی
- [ ] Undo ایمن: `restore` / `reset` / `revert` / `clean` را با آگاهی از دامنه انتخاب می‌کنم
- [ ] Stash، Tag، Cherry-pick، Bisect، Reflog را حداقل یک‌بار تمرین کرده‌ام
- [ ] `.gitignore` و Attributes پایه را بلدم؛ از Commit Secret پرهیز می‌کنم

### Advanced / Expert

- [ ] Worktree / Submodule در حد نیاز پروژه
- [ ] Hook و CI را لایهٔ اجباری می‌دانم نه تزئین
- [ ] Object Model (blob/tree/commit) و Ref را برای Debug بلدم
- [ ] Signing، Protected Branch، Workflow تیمی را پیکربندی یا پیشنهاد می‌کنم
- [ ] عیب‌یابی Detach، non-FF، lock، CRLF، Case و Repo بزرگ را بلدم
- [ ] Labهای فصل ۲۱ و حداقل پیش‌نویس Runbook Expert را تمام کرده‌ام

اگر موردی باز است، از [نقشهٔ فصل‌ها در README](00-README.md) همان سطح را دوباره بخوانید و در پوشهٔ Labs تکرار کنید.

---

## ۲۲.۱۳ ارجاع به فصل‌ها بر اساس نیاز

| نیاز | فصل |
|------|-----|
| مدل ذهنی | [۰۱](01-what-is-git-and-mental-model.md) |
| Config و Alias | [۰۲](02-install-config-and-aliases.md) |
| Staging و Diff | [۰۴](04-status-diff-and-staging.md) |
| پیام Commit | [۰۵](05-commit-message-and-amend.md) |
| Branch | [۰۷](07-branch-switch-and-checkout.md) |
| Merge / Conflict | [۰۸](08-merge-conflicts-and-strategies.md) |
| Remote | [۰۹](09-remote-fetch-pull-push.md) |
| Rebase | [۱۰](10-rebase-interactive-and-vs-merge.md) |
| Undo | [۱۱](11-undo-reset-restore-revert-clean.md) |
| Reflog / Bisect | [۱۵](15-cherry-pick-bisect-and-reflog.md) |
| Hooks / CI | [۱۷](17-hooks-ci-and-automation.md) |
| Internals | [۱۸](18-internals-objects-refs-and-plumbing.md) |
| امنیت و Workflow | [۱۹](19-security-signing-and-team-workflows.md) |
| عیب‌یابی | [۲۰](20-troubleshooting-performance-and-pitfalls.md) |
| تمرین عملی | [۲۱](21-hands-on-labs-and-expert-projects.md) |

---

## ۲۲.۱۴ جمع‌بندی مجموعه

Git ابزار Snapshot و همکاری است: اول بفهمید کدام ناحیه را لمس می‌کنید، بعد کوچک‌ترین فرمان ایمن را بزنید، و همیشه مسیر برگشت داشته باشید. این مرجع برای لحظهٔ عمل است؛ عمق در فصل‌های شماره‌دار مانده است.

**قبلی:** [آزمایشگاه‌ها و پروژه‌های Expert](21-hands-on-labs-and-expert-projects.md)  
**بازگشت:** [فهرست کامل مجموعه — 00-README](00-README.md)
