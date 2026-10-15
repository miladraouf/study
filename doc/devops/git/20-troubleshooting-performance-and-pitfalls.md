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

# ۲۰. عیب‌یابی، Performance و دام‌های رایج

وقتی Git «کار نمی‌کند»، معمولاً یکی از این‌هاست: وضعیت Ref غیرمنتظره (مثل Detached HEAD)، رد شدن Push به‌خاطر تاریخچهٔ واگرا، قفل Index، تفاوت Line Ending یا Case روی Windows، یا Repo خیلی بزرگ. این فصل درخت تصمیم و فرمان‌های نجات را یک‌جا جمع می‌کند.

**هدف یادگیری:** خطاهای پرتکرار را تشخیص و رفع کنید؛ برای Repoهای بزرگ Clone/Status را سبک کنید؛ `gc`/`repack` را بشناسید؛ فرمان‌های خطرناک را قبل از اجرا بسنجید؛ با Playbook به `reflog`/`reset`/`revert` برگردید.

**پیش‌نیاز:** [فصل ۱۹](19-security-signing-and-team-workflows.md)؛ تسلط عملی بر [Undo](11-undo-reset-restore-revert-clean.md) و [`reflog`](15-cherry-pick-bisect-and-reflog.md).

**خروجی پایان فصل:** برای هر خطای رایج یک مسیر تشخیص دارید؛ می‌دانید چه زمانی Shallow/Partial/Sparse معنی دارد؛ قبل از فرمان مخرب چک‌لیست خطر را مرور می‌کنید.

**قبلی:** [امنیت و Workflow](19-security-signing-and-team-workflows.md) | **بعدی:** [آزمایشگاه‌ها](21-hands-on-labs-and-expert-projects.md)

---

## ۲۰.۱ درخت تصمیم سریع

```text
پیام خطا چیست؟
├─ detached HEAD
│    → Commit روی Branch نبوده؛ Branch بسازید یا به Branch برگردید
├─ rejected (non-fast-forward)
│    → Remote جلوتر است؛ fetch + merge/rebase؛ Force فقط با آگاهی
├─ index.lock / unable to create lock
│    → فرآیند قبلی مرده؟ قفل کهنه را با احتیاط بردارید
├─ CRLF / LF warnings یا Diff مصنوعی
│    → core.autocrlf / .gitattributes
├─ فایل «ناپدید» یا دو فایل هم‌نام روی Windows
│    → Case-sensitivity و rename
└─ خیلی کند (status/clone)
     → shallow، partial clone، sparse-checkout، gc
```

همیشه اول وضعیت را بخوانید:

```bash
git status
git branch -vv
git remote -v
git log --oneline --graph --decorate -15
```

---

## ۲۰.۲ خطاهای رایج و رفع

### Detached HEAD

یعنی `HEAD` مستقیم به یک Commit اشاره می‌کند نه به یک Branch.

علت‌های معمول: `git checkout <hash>`، `git switch --detach`، Checkout کردن Tag، بعضی عملیات Bisect.

```bash
git status
# HEAD detached at abc1234

# اگر کار ارزشمند کرده‌اید — اول Branch بگیرید
git switch -c recovery/wip-from-detach

# اگر فقط می‌خواستید برگردید
git switch main
```

اگر بدون Branch جا‌به‌جا شوید، Commitهای فقط‌Detach ممکن است فقط از طریق `reflog` پیدا شوند.

### Rejected non-fast-forward

```text
! [rejected] main -> main (non-fast-forward)
error: failed to push some refs
hint: Updates were rejected because the tip of your current branch is behind
```

معنی: Remote Commitهایی دارد که شما ندارید؛ Push ساده تاریخچه را بازنویسی می‌کرد.

مسیر ایمن:

```bash
git fetch origin
git log --oneline HEAD..origin/main   # چه چیزی روی Remote هست که ندارید
git pull --rebase origin main         # یا merge؛ سیاست تیم را رعایت کنید
git push origin main
```

`--force` / `--force-with-lease` فقط وقتی عمداً تاریخچهٔ Remote را بازنویسی می‌کنید (و Branch مشترک Protected نباشد). ترجیح: `--force-with-lease` تا اگر کس دیگری Push کرده، کورOverwrite نکنید.

### `index.lock`

```text
fatal: Unable to create '.git/index.lock': File exists.
```

معمولاً یک فرمان Git قبلی Crash کرده یا هنوز در حال اجراست.

1. مطمئن شوید هیچ `git` دیگری روی این Repo در حال اجرا نیست (IDE، GUI، اسکریپت).
2. اگر قفل کهنه است، حذف فایل قفل:

```bash
# فقط وقتی مطمئنید فرآیند زنده‌ای نیست
rm -f .git/index.lock
# Windows PowerShell:
# Remove-Item -Force .git\index.lock
```

هرگز هم‌زمان دو عملیات نوشتنی روی یک Working Tree اجرا نکنید.

### Line Ending: CRLF در برابر LF

روی Windows، Git ممکن است LF را به CRLF تبدیل کند یا هشدار بدهد.

```bash
git config --show-origin core.autocrlf
# true  = checkout CRLF، commit LF (رایج Windows)
# input = فقط commit را LF کن
# false = دست نزن
```

راه‌حل تیمی پایدار: `.gitattributes`

```text
* text=auto
*.sh text eol=lf
*.bat text eol=crlf
*.png binary
```

بعد از تغییر Attributes گاهی نیاز به re-normalize است (هماهنگی با تیم؛ روی Branch جدا).

### Case-sensitive بودن نام فایل روی Windows

Windows معمولاً File System را Case-insensitive می‌بیند؛ Git روی Linux حساس به حروف است. نتیجه: `Utils.js` و `utils.js` روی دیسک یکی به‌نظر می‌رسند ولی در Index دو Blob هستند.

علائم: Clone روی Linux/CI می‌شکند؛ Rename فقط تغییر Case دیده نمی‌شود.

```bash
git mv -f oldname.js TempName.js
git mv -f TempName.js OldName.js
git status
```

سیاست: یک Convention ثابت (مثلاً همیشه PascalCase برای Component) و اجتناب از دو فایل که فقط در Case فرق دارند.

سایر خطاهای پرتکرار:

| پیام / وضعیت | معنی کوتاه | اقدام اول |
|--------------|------------|-----------|
| `merge conflict` | دو تاریخچه روی یک Hunk | فایل را حل کنید؛ `git add`؛ `git commit` / ادامه rebase |
| `not a git repository` | خارج از Working Tree یا `.git` حذف شده | `cd` به ریشه؛ یا `git init` فقط اگر عمدی است |
| `Please tell me who you are` | `user.name`/`email` تنظیم نیست | `git config` طبق فصل ۲ |
| `Permission denied (publickey)` | SSH Key برای Remote | Agent، کلید، دسترسی Deploy Key |
| `large file` / Hook رد کرده | فایل حجیم یا Secret | LFS یا حذف از Commit؛ فصل ۱۴ و ۱۹ |

---

## ۲۰.۳ Repoهای بزرگ و Performance

### چرا `git status` کند می‌شود؟

- تعداد زیاد فایل Track‌شده یا Untracked؛
- Antivirus که هر فایل Working Tree را اسکن می‌کند (رایج روی Windows)؛
- Disk کند یا Network Drive؛
- Submoduleهای زیاد؛
- عدم به‌روز بودن Bitmap/Index در Repo بسیار بزرگ.

اقدامات سبک:

```bash
git status -uno          # Untracked را لیست نکن (موقت برای تشخیص)
git count-objects -vH    # اندازه Object Database
git fsck --no-full       # سلامت پایه (ممکن است زمان‌بر باشد)
```

روی Windows: مسیر Repo را در Exclusion آنتی‌ویروس بگذارید اگر سیاست امنیتی اجازه می‌دهد؛ از Network Drive برای Repo فعال پرهیز کنید.

### Shallow Clone

فقط عمق محدودی از تاریخچه:

```bash
git clone --depth 1 https://example.com/org/repo.git
git clone --depth 50 --branch main https://example.com/org/repo.git
```

مفید برای CI و Checkout سریع. محدودیت: Bisect عمیق، Blame کامل و بعضی عملیات تاریخچه‌ای ناقص می‌مانند.

عمیق‌تر کردن بعداً:

```bash
git fetch --unshallow
# یا
git fetch --depth=1000
```

### Partial Clone با `--filter`

Blobها را به‌صورت Lazy می‌گیرد:

```bash
git clone --filter=blob:none https://example.com/org/repo.git
git clone --filter=tree:0 https://example.com/org/repo.git
```

| فیلتر | ایده |
|-------|------|
| `blob:none` | بدون Blob؛ هنگام نیاز Download |
| `tree:0` | حتی Treeها هم تنبل؛ بسیار سبک، بعضی فرمان‌ها محدودتر |

نیاز به پشتیبانی Server (Git پروتکل مدرن / Hostهای رایج معمولاً OK).

### Sparse-checkout (خلاصه)

فقط بخشی از درخت فایل را در Working Tree می‌آورید:

```bash
git clone --no-checkout https://example.com/org/repo.git
cd repo
git sparse-checkout init --cone
git sparse-checkout set src/app docs
git switch main
```

مناسب Monorepo وقتی فقط یک Package را لازم دارید. با Partial Clone ترکیب می‌شود.

---

## ۲۰.۴ نگهداری: `gc`، `repack`، `count-objects`

```bash
git count-objects -vH
```

خروجی مفید: تعداد Loose Objects، اندازه Pack، اندازه کلی. اگر Loose زیاد است یا بعد از Rewrite بزرگ، خانه تکانی لازم است.

```bash
git gc
git gc --aggressive --prune=now   # سنگین‌تر؛ روی Repo بزرگ زمان‌بر
git repack -ad
```

| فرمان | نقش |
|-------|-----|
| `git gc` | Garbage Collection: Pack کردن Objectهای سست، حذفunreachableهای قابل‌حذف |
| `git repack` | بازچینی Packها برای دسترسی/فشرده‌سازی بهتر |
| `git prune` | حذف Objectهای unreachable (معمولاً داخل `gc`) |
| `git count-objects -vH` | آمار خوانا از Object DB |

نکته‌ها:

- `gc` خودکار گاهی در پس‌زمینه اجرا می‌شود؛ اجباری کردنش همیشه لازم نیست؛
- `--aggressive` را عادت روزانه نکنید؛
- بعد از `filter-repo` معمولاً `gc` و هماهنگی Remote اجباری است؛
- هرگز روی Disk پر، `gc` طولانی را بدون نظارت رها نکنید.

بررسی سلامت:

```bash
git fsck --full
```

خرابی نادر است؛ اگر Corruption دیدید از Backup/Remote سالم Clone دوباره بگیرید.

---

## ۲۰.۵ چک‌لیست فرمان‌های خطرناک

قبل از اجرا از خود بپرسید: Working Tree؟ Index؟ تاریخچهٔ محلی؟ Remote مشترک؟

| فرمان / الگو | ریسک | شرط استفاده |
|--------------|------|-------------|
| `git reset --hard` | حذف تغییرات Commit‌نشده و جابه‌جایی Branch | Backup/`stash`؛ فقط محلی یا با آگاهی کامل |
| `git clean -fd` | حذف فایل Untracked | اول `git clean -fdn` (dry-run) |
| `git push --force` | بازنویسی Remote | ممنوع روی `main` مشترک مگر Runbook |
| `git push --force-with-lease` | امن‌تر از force خام | باز هم روی Branch مشترک حساس |
| `git rebase` روی Branch عمومی | بازنویسی Commitهای دیگران | فقط Branch شخصی |
| `git commit --amend` بعد از Push | نیاز به Force | اگر دیگران بر پایهٔ آن Commit کار کرده‌اند نکنید |
| `git branch -D` | حذف Branch محلی | نام را دوباره چک کنید |
| `git tag -d` + Push حذف Tag | شکستن Release | هماهنگی Release Manager |
| `git submodule` تغییر URL سرسری | شکستن Clone دیگران | PR جدا و اطلاع تیم |
| History Rewrite (`filter-repo` و مشابه) | اجبار همه به Re-clone | فقط با Rotate Secret و اعلام عمومی |

قانون شست: اگر فرمان روی تاریخچهٔ **منتشرشده** اثر می‌گذارد، اول Branch پشتیبان بسازید:

```bash
git branch backup/main-$(date +%Y%m%d) main
```

---

## ۲۰.۶ Playbook بازیابی (لینک به Undo / Reflog)

سناریو را با ناحیهٔ اثر تشخیص دهید؛ جزئیات کامل در فصل‌های ۱۱ و ۱۵ است.

### الف) فایل را خراب کردم؛ هنوز Commit نشده

```bash
git restore path/to/file
git restore --staged path/to/file   # اگر Stage شده
```

### ب) آخرین Commit محلی بد بود؛ هنوز Push نشده

```bash
git reset --soft HEAD~1    # تغییرات بماند، Commit برگردد
# یا
git commit --amend         # فقط پیام/همان Commit را اصلاح
```

### ج) `reset --hard` اشتباه؛ Commit «گم» شد

```bash
git reflog
git show HEAD@{2}
git switch -c recover/lost-work HEAD@{2}
# یا
git reset --hard HEAD@{2}  # فقط اگر می‌خواهید Branch فعلی برگردد
```

### د) روی Remote چیزی Merge شده که باید خنثی شود

```bash
git revert <bad-commit>
git push
```

`revert` تاریخچه را بازنویسی نمی‌کند — برای `main` مشترک معمولاً درست‌ترین راه است.

### هـ) Conflict وحشتناک وسط Rebase/Merge

```bash
git merge --abort
git rebase --abort
```

سپس با `status` و Branch پشتیبان دوباره برنامه‌ریزی کنید.

### و) Detach + Commitهای باارزش

```bash
git branch recover/detached-work
git switch main
git merge recover/detached-work
```

جدول ارجاع سریع:

| هدف | ابزار اصلی | فصل |
|-----|------------|-----|
| بازگردانی Working Tree | `restore` | ۱۱ |
| جابه‌جایی Branch محلی | `reset` | ۱۱ |
| خنثی‌سازی روی تاریخچهٔ مشترک | `revert` | ۱۱ |
| پیدا کردن Commit گم‌شده | `reflog` | ۱۵ |
| پیدا کردن Commit خراب‌کننده | `bisect` | ۱۵ |
| کپی یک Commit | `cherry-pick` | ۱۵ |

---

## ۲۰.۷ چک‌لیست پایان فصل

- [ ] می‌توانم Detached HEAD را تشخیص دهم و با `switch -c` نجات دهم
- [ ] برای non-fast-forward اول `fetch` می‌کنم نه `--force`
- [ ] می‌دانم `index.lock` را فقط پس از اطمینان از نبود فرآیند حذف کنم
- [ ] برای تیم، Line Ending را با `.gitattributes` ثابت می‌کنم
- [ ] Rename فقط‌Case را روی Windows درست انجام می‌دهم
- [ ] برای CI از `--depth` / `--filter` در جای مناسب استفاده می‌کنم
- [ ] `git count-objects -vH` و نقش `gc` را بلدم
- [ ] قبل از `reset --hard` / `clean -fd` / Force Push چک‌لیست خطر را مرور می‌کنم
- [ ] مسیر بازیابی از `reflog` را بدون نگاه به چیت‌شیت می‌توانم اجرا کنم

---

## ۲۰.۸ جمع‌بندی

عیب‌یابی Git یعنی خواندن `status`، فهمیدن کدام ناحیه آسیب دیده، و انتخاب کوچک‌ترین فرمان امن. Performance در Repo بزرگ با Clone هوشمند و نگهداری Object DB به‌دست می‌آید نه با خاموش کردن ویژگی‌ها. فرمان‌های خطرناک مجازند فقط وقتی مسیر برگشت (`reflog`، Branch پشتیبان، `revert`) از قبل روشن است.

**قبلی:** [امنیت، Signing و گردش‌کار تیمی](19-security-signing-and-team-workflows.md)  
**بعدی:** [آزمایشگاه‌ها و پروژه‌های Expert](21-hands-on-labs-and-expert-projects.md)
