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

# ۹. Remote، `fetch`، `pull` و `push`

Remote (راه دور) یک نام برای نشانی Repository دیگر است (معمولاً روی سرور). رایج‌ترین نام `origin` است — Remote پیش‌فرض بعد از `clone`. این فصل مدیریت Remote، به‌روزرسانی بدون ادغام، Pull، Push و تفاوت Force خطرناک با Force-with-lease را پوشش می‌دهد.

**پیش‌نیاز:** [فصل ۸ — Merge و Conflict](08-merge-conflicts-and-strategies.md)

**خروجی پایان فصل:** Remote را مدیریت کنید، `fetch` را از `pull` جدا بفهمید، با `-u` Upstream بگذارید، و بدانید `--force` چه چیزی را روی سرور بازنویسی می‌کند.

---

**قبلی:** [۰۸ — Merge](08-merge-conflicts-and-strategies.md) | **بعدی:** [۱۰ — Rebase](10-rebase-interactive-and-vs-merge.md)

## ۱. مفهوم Remote و `origin`

```bash
git remote
git remote -v
```

| نام رایج | نقش |
|----------|-----|
| `origin` | Remote اصلی Clone |
| `upstream` | (اختیاری) Repo والد در Fork |

Remote-tracking Branchها مثل `origin/main` عکس آخرین وضعیت دانسته‌شدهٔ سرور هستند؛ با `fetch` به‌روز می‌شوند، نه با ویرایش محلی مستقیم.

## ۲. `git remote` — مدیریت

```bash
git remote add origin https://example.com/team/app.git
git remote rename origin github
git remote remove old-server
git remote set-url origin git@example.com:team/app.git
git remote -v
```

| زیرفرمان / Option | معنی |
|-------------------|------|
| `add <name> <url>` | افزودن Remote |
| `rename <old> <new>` | تغییر نام |
| `remove` / `rm <name>` | حذف تنظیم Remote (تاریخچهٔ محلی پاک نمی‌شود) |
| `set-url <name> <url>` | عوض کردن URL |
| `-v` / `--verbose` | نمایش Fetch/Push URL |

## ۳. `git fetch` — گرفتن بدون ادغام

```bash
git fetch
git fetch origin
git fetch --all
git fetch --prune
git fetch origin main
```

| Option | معنی |
|--------|------|
| (پیش‌فرض) | از Remote پیش‌فرض/Upstream مربوطه |
| `--all` | همهٔ Remoteها |
| `--prune` / `-p` | حذف Remote-trackingهایی که روی سرور پاک شده‌اند |
| `<remote> <ref>` | محدود به یک Ref |

Fetch فقط `refs/remotes/...` و Objectها را به‌روز می‌کند؛ Working Tree و Branch محلی شما جابه‌جا نمی‌شوند مگر خودتان Merge/Rebase/Reset کنید.

### Refspec به‌صورت کوتاه

Refspec می‌گوید کدام Ref راه دور به کدام Ref محلی نگاشت شود، مثلاً در `.git/config`:

```text
fetch = +refs/heads/*:refs/remotes/origin/*
```

علامت `+` اجازهٔ به‌روزرسانی غیر Fast-forward برای آن Tracking Ref را می‌دهد (روی Remote-tracking محلی، نه لزوماً Branch کاری شما). برای کار روزمره معمولاً نیازی به دستکاری دستی نیست.

## ۴. `git pull` = Fetch + ادغام

```bash
git pull
git pull --ff-only
git pull --rebase
git pull origin main
```

| شکل | رفتار تقریبی |
|-----|----------------|
| `pull` | `fetch` + `merge` (یا طبق `pull.rebase`) |
| `pull --rebase` | `fetch` + `rebase` روی Upstream |
| `pull --ff-only` | فقط اگر Fast-forward ممکن باشد |

| Option | معنی | ایمنی |
|--------|------|--------|
| `--ff-only` | رد کردن اگر نیاز به Merge Commit / واگرایی باشد | برای `main` محلی توصیه‌شده |
| `--rebase` | به‌جای Merge، Replay Commitهای محلی | Conflict روی Rebase؛ تاریخچهٔ محلی را جابه‌جا می‌کند |
| `--no-rebase` | اجبار به Merge بعد از Fetch | |

پیشنهاد آموزشی: اغلب `git fetch` سپس بررسی با `log`/`status`، بعد `merge --ff-only` یا `rebase` آگاهانه — شفاف‌تر از `pull` کور.

## ۵. `git push` — ارسال به Remote

```bash
git push
git push -u origin feature/api
git push --set-upstream origin feature/api
git push --tags
git push origin --delete feature/old
```

| Option | معنی | بازنویسی روی سرور؟ |
|--------|------|---------------------|
| `-u` / `--set-upstream` | Push و تنظیم Tracking | خیر (معمولاً FF) |
| `--tags` | ارسال Tagها | خیر مگر Tag جابه‌جا شود |
| `--delete` / `:branch` | حذف Branch روی Remote | Ref سرور حذف می‌شود |
| `--force` / `-f` | اجبار به‌روزرسانی غیر FF | **بله — تاریخچهٔ Remote بازنویسی می‌شود** |
| `--force-with-lease` | Force فقط اگر Remote همان باشد که شما آخر دیده‌اید | **بازنویسی کنترل‌شده‌تر؛ اگر کسی Push کرده باشد رد می‌شود** |

```bash
# خطرناک — فقط با توافق تیم روی Branch شخصی
git push --force-with-lease origin feature/api

# خطرناک‌تر — ممکن است کار دیگران را روی Remote پاک کند
git push --force origin feature/api
```

هرگز روی `main`/`master` مشترک بدون سیاست تیمی `--force` نزنید.

## ۶. Tracking Branch و `@{u}`

بعد از `-u`، Branch محلی Upstream دارد:

```bash
git status
# Your branch is ahead of 'origin/main' by 2 commits.
git rev-parse --abbrev-ref @{u}
git log @{u}..HEAD
git log HEAD..@{u}
```

| عبارت | معنی |
|-------|------|
| `@{u}` / `@{upstream}` | Commitی که Upstream به آن اشاره دارد |
| `HEAD..@{u}` | Commitهایی روی Remote که شما ندارید |
| `@{u}..HEAD` | Commitهای محلی که هنوز Push نشده‌اند |

```bash
git branch -vv
```

برای دیدن `[origin/feature: ahead 1, behind 2]`.

## ۷. جریان ایمن پیشنهادی

```bash
git fetch --prune
git status
git log --oneline --graph --decorate --all -n 20
git merge --ff-only @{u}     # یا: git rebase @{u}
git push
```

اگر `--ff-only` شکست خورد، واگرایی دارید: Merge صریح، Rebase، یا هماهنگی با تیم — نه Force عجولانه.

## ۸. اشتباهات رایج

1. **`pull` روزانه بدون فهم Merge/Rebase** — تاریخچهٔ شلوغ یا Rebase ناخواسته.
2. **`--force` به‌جای `--force-with-lease`** — کار همکار روی همان Branch پاک می‌شود.
3. **فرض اینکه `fetch` Branch محلی را جلو می‌برد** — فقط Remote-tracking به‌روز می‌شود.
4. **فراموش `-u` در Push اول Feature** — Push/`pull` بعدی مبهم می‌شود.
5. **حذف Remote با `remote remove` به‌معنی حذف سرور** — فقط تنظیم محلی پاک می‌شود.

## ۹. چک‌لیست پایان فصل

- [ ] `remote -v` را می‌خوانم و URL را در صورت نیاز `set-url` می‌کنم.
- [ ] تفاوت `fetch` و `pull` را توضیح می‌دهم.
- [ ] با `-u` Tracking می‌گذارم و `@{u}` را بلدم.
- [ ] `--force-with-lease` را بر `--force` ترجیح می‌دهم و روی Branch مشترک Force نمی‌زنم.
- [ ] قبل از ادغام، بعد از `fetch` گراف را می‌بینم.

---

**قبلی:** [۰۸ — Merge](08-merge-conflicts-and-strategies.md) | **بعدی:** [۱۰ — Rebase](10-rebase-interactive-and-vs-merge.md)
