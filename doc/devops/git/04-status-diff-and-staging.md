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

# ۴. `status`، `diff` و Staging Area

چرخهٔ روزانه قبل از هر Commit این است: وضعیت را ببینید (`status`)، تفاوت را بخوانید (`diff`)، سپس انتخاب کنید چه چیزی وارد Index شود (`add` / `rm` / `mv`). این فصل دقیقاً روی مرز Working Tree ↔ Index تمرکز دارد.

**پیش‌نیاز:** [فصل ۳ — init و clone](03-init-clone-and-repository-layout.md)

**خروجی پایان فصل:** خروجی `git status` را تفسیر می‌کنید؛ Diffهای unstaged و staged را جدا می‌بینید؛ با Optionهای `add`/`rm`/`mv` فایل را Stage یا از Index خارج می‌کنید؛ و وضعیت Untracked / Tracked / Staged را تفکیک می‌کنید.

---

**قبلی:** [فصل ۳](03-init-clone-and-repository-layout.md) | **بعدی:** [فصل ۵ — commit و amend](05-commit-message-and-amend.md)

## ۴.۱ سه وضعیت فایل از دید Git

| وضعیت | معنی | معمولاً در `status` |
|-------|------|---------------------|
| Untracked | فایل در Working Tree هست ولی Git هنوز آن را دنبال نمی‌کند | Untracked files |
| Tracked | حداقل یک‌بار Commit شده (یا Stage شده و آمادهٔ اولین Commit) | Changes not staged / to be committed |
| Staged | نسخهٔ فعلی در Index برای Commit بعدی آماده است | Changes to be committed |

یک فایل Tracked می‌تواند هم‌زمان:

- تغییر unstaged در Working Tree داشته باشد؛
- و نسخهٔ دیگری در Index staged باشد (پس از `add` جزئی یا ویرایش دوباره بعد از Stage).

## ۴.۲ `git status` — داشبورد سه ناحیه

```bash
git status
git status -s
git status -sb
git status --ignored
```

| Option | معنی |
|--------|------|
| `-s` / `--short` | خروجی فشردهٔ دو ستونی |
| `-b` / `--branch` | همراه با اطلاعات Branch و Upstream |
| `--ignored` | نمایش فایل‌های Ignoreشده |
| `-u` / `--untracked-files=` | کنترل نمایش Untracked (`no`، `normal`، `all`) |
| `--porcelain` | خروجی پایدار برای اسکریپت |

در حالت Short، دو حرف اول معمولاً:

- ستون اول: وضعیت Index نسبت به HEAD؛
- ستون دوم: وضعیت Working Tree نسبت به Index.

مثال‌ها: `M` = modified، `A` = added، `D` = deleted، `??` = untracked، `!!` = ignored (با `--ignored`).

```bash
git status -sb
# ## main...origin/main [ahead 1]
#  M README.md          ← تغییر در Working Tree، هنوز Stage نشده
# M  src/app.js         ← Stage شده در Index
# ?? temp.txt           ← Untracked
```

لمس نواحی: `status` فقط می‌خواند؛ چیزی را عوض نمی‌کند.

## ۴.۳ `git diff` — دیدن تفاوت‌ها

پیش‌فرض مهم:

```bash
git diff              # Working Tree در برابر Index  (unstaged)
git diff --staged     # Index در برابر HEAD         (staged)
git diff --cached     # معادل --staged
```

| شکل | مقایسه |
|-----|--------|
| `git diff` | WT ↔ Index |
| `git diff --staged` | Index ↔ HEAD |
| `git diff HEAD` | WT ↔ HEAD (staged+unstaged با هم، با nuance) |
| `git diff path/to/file` | محدود به مسیر |
| `git diff branchA branchB` | دو Snapshot / Tip |
| `git diff main...feature` | سه‌نقطه: از Merge-base تا feature (رایج در Review) |
| `git diff main..feature` | دونقطه: تفاوت نوک دو Ref |

```bash
git diff -- src/app.js
git diff --staged -- src/app.js
git diff main feature
git diff --stat
git diff --word-diff
```

| Option | کاربرد |
|--------|--------|
| `--stat` | خلاصهٔ فایل‌ها و حجم تغییر |
| `-w` / `--ignore-all-space` | نادیده گرفتن فاصله‌ها |
| `--name-only` | فقط نام فایل‌ها |
| `--name-status` | نام + وضعیت (M/A/D) |

لمس نواحی: `diff` فقط خواندنی است.

## ۴.۴ `git add` — ورود به Index

```bash
git add file.txt
git add src/
git add .
git add -A
git add -u
git add -p
git add -N file.txt
git add -f secret-but-needed.env.example
```

| Option | معنی | دامنهٔ اثر |
|--------|------|------------|
| مسیر / `.` | Stage کردن محتوای مشخص | از Working Tree به Index |
| `-A` / `--all` | همهٔ تغییرها از ریشهٔ Repo (جدید، حذف، ویرایش) | Index |
| `-u` / `--update` | فقط فایل‌های Tracked (حذف/ویرایش؛ Untracked را اضافه نمی‌کند) | Index |
| `-p` / `--patch` | Stage تکه‌تکه (Hunk) | Index انتخابی |
| `-N` / `--intent-to-add` | ثبت مسیر به‌عنوان intent بدون محتوای کامل | Index سبک |
| `-f` / `--force` | اجبار حتی اگر Ignore شده | Index |
| `-n` / `--dry-run` | شبیه‌سازی | بدون تغییر |

تفاوت عملی `.` و `-A` وابسته به نسخه و CWD است؛ عادت ایمن: از ریشهٔ Repo و با `status` تأیید کنید.

```bash
# جریان کلاسیک
git status -sb
git diff
git add -p
git diff --staged
```

## ۴.۵ `git rm` — حذف Tracked

```bash
git rm file.txt           # حذف از Working Tree و Stage حذف در Index
git rm --cached file.txt  # فقط از Index/Tracking خارج کن؛ فایل روی دیسک بماند
git rm -r build/          # حذف بازگشتی پوشهٔ Tracked
```

| Option | معنی |
|--------|------|
| `--cached` | Unstage/untrack از Index؛ WT را نگه دار |
| `-r` | بازگشتی |
| `-f` | اجبار (مثلاً اگر فایل تغییر local دارد) |
| `-n` | dry-run |

کاربرد `--cached`: فایلی را اشتباهاً Commit کرده‌اید و حالا باید به `.gitignore` برود، ولی محتوای محلی لازم است.

## ۴.۶ `git mv` — تغییرنام / جابه‌جایی

```bash
git mv old_name.txt new_name.txt
git mv src/app.js src/main.js
```

معادل تقریبی:

```bash
mv old_name.txt new_name.txt
git rm old_name.txt
git add new_name.txt
```

Git تغییرنام را اغلب از روی شباهت محتوا تشخیص می‌دهد (`diff` با rename detection). `git mv` فقط مسیر را در WT و Index هم‌زمان درست نگه می‌دارد.

## ۴.۷ جدول لمس نواحی

| فرمان | Working Tree | Index | Repository |
|-------|:------------:|:-----:|:----------:|
| `git status` / `diff` | خواندن | خواندن | خواندن HEAD/Ref |
| `git add` | خواندن | ✓ نوشتن | |
| `git rm` | ✓ (مگر `--cached`) | ✓ | |
| `git rm --cached` | بدون حذف فایل | ✓ | |
| `git mv` | ✓ | ✓ | |

هیچ‌کدام از این‌ها به‌تنهایی Commit جدید در تاریخچه نمی‌سازند؛ آن کار فصل ۵ است.

## ۴.۸ سناریوی کامل آموزشی

```bash
echo "hello" > note.txt
git status -sb                 # ?? note.txt
git add note.txt
git status -sb                 # A  note.txt
git commit -m "docs: add note" # ورود به Repository (فصل ۵)

echo "hello world" >> note.txt
git diff                       # تغییر unstaged
git add -p note.txt
git diff --staged
git status -sb
```

## ۴.۹ اشتباهات رایج

1. دیدن `git diff` خالی در حالی که تغییر Stage شده — باید `git diff --staged` ببینید.
2. `git add .` کور از ریشهٔ اشتباه یا با فایل‌های Secret.
3. گیج شدن بین `-A` و `-u` و جا ماندن Untrackedها.
4. `git rm` بدون `--cached` و پاک شدن فایل از دیسک برخلاف قصد.
5. فرض اینکه Save در ویرایشگر یعنی Stage.

## ۴.۱۰ چک‌لیست پایان فصل

- [ ] `status -sb` را می‌خوانم و ستون‌ها را می‌فهمم.
- [ ] فرق `diff` و `diff --staged` را بلدم.
- [ ] با `add -p` / `-A` / `-u` انتخاب Stage می‌کنم.
- [ ] `rm --cached` و `mv` را درست به‌کار می‌برم.
- [ ] Untracked / Tracked / Staged را تعریف می‌کنم.

---

**قبلی:** [فصل ۳](03-init-clone-and-repository-layout.md) | **بعدی:** [فصل ۵ — commit و amend](05-commit-message-and-amend.md)
