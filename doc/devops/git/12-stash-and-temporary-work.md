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

# ۱۲. Stash و کار موقت

Stash (انبار موقت) Snapshot تغییرات Uncommitted را کنار می‌گذارد تا Working Tree تمیز شود — مثلاً برای `switch` فوری به Branch دیگر. Stash جایگزین Commit نیست؛ برای کار ماندگار یا اشتراکی، WIP Commit روی Branch شخصی معمولاً امن‌تر است.

**پیش‌نیاز:** [فصل ۱۱ — Undo](11-undo-reset-restore-revert-clean.md)

**خروجی پایان فصل:** Stash بسازید/اعمال/حذف کنید، تفاوت `apply` و `pop` را بدانید، Conflictهای Stash را مدیریت کنید، و تشخیص دهید کی نباید از Stash استفاده کرد.

---

**قبلی:** [۱۱ — Undo](11-undo-reset-restore-revert-clean.md) | **بعدی:** [۱۳ — Tag و Release](13-tags-releases-and-notes.md)

## ۱. Stash چیست؟

`git stash` تغییرات Tracked (و اختیاری Untracked) را در یک Ref ویژه (`refs/stash`) ذخیره می‌کند و WT را به حالت تمیز نزدیک `HEAD` برمی‌گرداند. تاریخچهٔ Branch بازنویسی نمی‌شود؛ فقط کار ناتمام موقتاً کنار می‌رود.

```bash
git status
git stash push -m "wip: form validation"
git switch main
# ... کار فوری ...
git switch feature
git stash pop
```

## ۲. ساخت Stash — `push` و Optionها

شکل مدرن:

```bash
git stash push
git stash push -m "describe why"
git stash push -u
git stash push -a
git stash push -p
git stash push -- path/to/dir
```

`git stash` بدون زیرفرمان در بسیاری نسخه‌ها معادل `stash push` است.

| Option | معنی | چه چیزی ذخیره می‌شود؟ |
|--------|------|-------------------------|
| `-m <msg>` | پیام خوانا در `stash list` | — |
| `-u` / `--include-untracked` | فایل‌های Untracked هم | Tracked + Untracked (نه ignored) |
| `-a` / `--all` | Untracked + ignored | تقریباً همه‌چیز — سنگین و گاهی غافلگیرکننده |
| `-p` / `--patch` | انتخاب تکه‌تکهٔ Hunkها | فقط بخش‌های انتخابی |
| `-- <path>` | محدود به مسیر | فقط همان مسیرها |
| `--keep-index` | Stage را سر جایش نگه دار؛ فقط WT Unstaged را Stash کن | برای تست چیزی که Stage کرده‌اید |

بدون `-u`، فایل‌های جدید Untracked در Stash نمی‌روند و بعد از Stash هم در WT می‌مانند — یکی از رایج‌ترین سوءتفاهم‌ها.

## ۳. فهرست و مشاهده

```bash
git stash list
git stash show
git stash show -p
git stash show stash@{1} -p
```

| فرمان | معنی |
|-------|------|
| `list` | پشتهٔ Stashها با پیام و Branch مبدأ تقریبی |
| `show` | Diff خلاصه نسبت به پایه |
| `show -p` | Patch کامل |

شناسه‌ها: `stash@{0}` (آخرین)، `stash@{1}`، ...

## ۴. اعمال، حذف و Branch از روی Stash

```bash
git stash apply
git stash apply stash@{1}
git stash pop
git stash pop stash@{1}
git stash drop stash@{1}
git stash clear
git stash branch recovery-branch stash@{0}
```

| فرمان | اثر روی پشته | اثر روی WT |
|-------|--------------|------------|
| `apply` | Stash می‌ماند | تلاش برای اعمال تغییرات |
| `pop` | در صورت موفقیت حذف از پشته | مثل apply + drop |
| `drop` | حذف یک ورودی | WT را عوض نمی‌کند |
| `clear` | حذف **همه** Stashها | غیرقابل برگشت آسان |
| `branch <name> [<stash>]` | Branch جدید از Commit پایهٔ Stash، اعمال، و در موفقیت drop | نجات وقتی اعمال روی Branch فعلی سخت است |

اگر بعد از `pop` Conflict رخ دهد، در بسیاری نسخه‌ها Stash حذف نمی‌شود تا خودتان Resolve کنید — با این حال همیشه `stash list` را چک کنید.

## ۵. Conflict با Stash

اعمال Stash مثل Merge کوچک است؛ اگر همان خطوط عوض شده باشند:

```bash
git stash pop
# CONFLICT ...
git status
# ویرایش و حذف Markerها
git add .
# دیگر stash drop جدا اگر pop حذف نکرده:
git stash drop stash@{0}
```

اگر خراب شد و هنوز Stash هست:

```bash
git merge --abort   # فقط اگر در Merge واقعی هستید
# یا بازگردانی فایل‌ها و تلاش مجدد با apply روی Branch تمیزتر
git stash branch temp-from-stash stash@{0}
```

## ۶. چه زمانی از Stash استفاده نکنیم؟

| سناریو | بهتر است |
|--------|----------|
| کار چندساعته / چندروزه | Commit روی Branch با پیام `WIP:` |
| نیاز به اشتراک با همکار | Push همان Branch |
| چند مجموعهٔ جدا از تغییرات موازی | Branchهای جدا یا Worktree (فصل ۱۶) نه ده Stash بی‌نام |
| فایل‌های Untracked مهم + تنظیمات محلی | Commit یا کپی آگاهانه؛ `-a` را عادت نکنید |
| قبل از `pull`/`rebase` پیچیده با تغییرات زیاد | WIP Commit؛ بازیابی شفاف‌تر از Stash قدیمی |

Stash روی ماشین محلی است؛ Clone دیگر آن را ندارد. Backup واقعی نیست.

## ۷. جریان‌های پیشنهادی

**سوئیچ فوری:**

```bash
git stash push -u -m "wip before hotfix"
git switch main
git switch -c hotfix/null-ref
# ... تمام ...
git switch feature
git stash pop
```

**بازرسی قبل از pop:**

```bash
git stash list
git stash show -p stash@{0}
git stash apply stash@{0}
# اگر خوب بود:
git stash drop stash@{0}
```

`apply` سپس `drop` کنترل بیشتری از `pop` یک‌مرحله‌ای می‌دهد.

## ۸. اشتباهات رایج

1. **فراموش `-u` و فکر اینکه فایل‌های جدید Stash شده‌اند** — هنوز در WT هستند یا گم‌شده به نظر می‌رسند.
2. **`stash clear` اشتباهی** — پاکسازی کامل پشته.
3. **انباشتن ده‌ها Stash بدون پیام** — بعد از دو هفته معلوم نیست کدام است.
4. **`pop` روی Branch اشتباه** — Conflict یا کد نابه‌جا؛ اول `switch` درست.
5. **اتکا به Stash به‌جای Commit قبل از Rebase/Reset سخت** — بعد از `--hard` ممکن است فقط Stash نجات‌تان دهد اگر از قبل زده باشید.

## ۹. ارتباط با ایمنی Undo

| هدف | ابزار |
|-----|--------|
| کنار گذاشتن موقت WIP | `stash` |
| دور ریختن WIP Tracked | `restore` / `reset --hard` |
| دور ریختن Untracked | `clean -n` سپس `-fd` |
| ثبت ناتمام قابل Push | `commit` با `WIP` |

Stash تاریخچهٔ Remote را بازنویسی نمی‌کند؛ خطر اصلی از‌دست‌دادن کار محلی با `drop`/`clear` یا فراموشی است.

## ۱۰. چک‌لیست پایان فصل

- [ ] با `stash push -m` و در صورت نیاز `-u` Stash می‌سازم.
- [ ] تفاوت `apply` و `pop` را می‌دانم.
- [ ] قبل از `clear`/`drop` فهرست را می‌خوانم.
- [ ] برای کار ماندگار WIP Commit را به Stash ترجیح می‌دهم.
- [ ] در Conflict بعد از Stash، `status` و در صورت نیاز `stash branch` را بلدم.

---

**قبلی:** [۱۱ — Undo](11-undo-reset-restore-revert-clean.md) | **بعدی:** [۱۳ — Tag و Release](13-tags-releases-and-notes.md)
