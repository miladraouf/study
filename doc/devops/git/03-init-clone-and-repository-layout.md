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

# ۳. `init`، `clone` و ساختار Repository

دو راه ورود به Git: ساخت Repository خالی با `git init`، یا کپی کردن یک Repo موجود با `git clone`. درک محتویات `.git/` به شما می‌گوید تاریخچه، Refها و Config کجا زندگی می‌کنند — بدون اینکه هنوز Plumbing عمیق فصل‌های Expert را لازم داشته باشید.

**پیش‌نیاز:** [فصل ۲ — نصب و config](02-install-config-and-aliases.md)

**خروجی پایان فصل:** می‌توانید Repo بسازید یا کلون کنید؛ Optionهای مهم `init`/`clone` را انتخاب کنید؛ ساختار سطح‌بالای `.git/` را شرح دهید؛ و ریشهٔ Working Tree را با `git rev-parse --show-toplevel` پیدا کنید.

---

**قبلی:** [فصل ۲](02-install-config-and-aliases.md) | **بعدی:** [فصل ۴ — status و staging](04-status-diff-and-staging.md)

## ۳.۱ `git init` — ساخت Repository جدید

```bash
mkdir demo && cd demo
git init
```

پس از اجرا:

- پوشهٔ `.git/` ساخته می‌شود (Repository واقعی)؛
- Working Tree همان پوشهٔ فعلی است؛
- هنوز Commitی وجود ندارد تا اولین `commit`.

### Optionهای مهم

| Option | معنی |
|--------|------|
| `-b <name>` / `--initial-branch=<name>` | نام Branch اولیه (مثلاً `main`) |
| `--bare` | Repo بدون Working Tree؛ مناسب سرور مرکزی |
| `--quiet` / `-q` | خروجی کم‌حرف |
| `--separate-git-dir=<path>` | قرار دادن متادیتای Git در مسیر جدا |

```bash
git init -b main
git init --bare /srv/repos/app.git
```

تأثیر روی سه ناحیه:

| عمل | Working Tree | Index | Repository |
|-----|:------------:|:-----:|:----------:|
| `git init` | پوشه آماده است | Index خالی اولیه | `.git/` ساخته می‌شود |
| `git init --bare` | معمولاً ندارد | — | فقط محتوایی شبیه `.git` |

> Bare Repository فایل‌های پروژه را برای ویرایش روزمره checkout نمی‌کند؛ برای `push` به‌عنوان Remote روی سرور رایج است، نه برای کدنویسی مستقیم.

## ۳.۲ `git clone` — کپی از Remote یا مسیر

```bash
git clone https://github.com/example/app.git
git clone https://github.com/example/app.git my-app
cd my-app
```

Clone معمولاً:

1. Remote به‌نام `origin` می‌سازد؛
2. Objectها و Refها را می‌گیرد؛
3. یک Branch را checkout می‌کند (اغلب `main` یا پیش‌فرض Remote)؛
4. Working Tree را با آن Snapshot پر می‌کند.

### شکل‌های URL

| شکل | مثال | یادداشت |
|-----|------|---------|
| HTTPS | `https://github.com/org/repo.git` | ساده؛ Credential Manager |
| SSH | `git@github.com:org/repo.git` | کلید SSH |
| Local path | `/path/to/repo.git` یا `C:/repos/app` | کلون از دیسک |
| Git protocol | `git://...` | کمتر رایج در سازمان‌ها |

### Optionهای پرکاربرد Clone

| Option | معنی | چه زمانی |
|--------|------|----------|
| `--depth <n>` | تاریخچهٔ کم‌عمق (shallow) | CI، دانلود سریع |
| `--branch <name>` / `-b` | Branch یا Tag برای checkout اولیه | کار روی Branch مشخص |
| `--single-branch` | فقط یک Branch را track کند | کاهش حجم |
| `--recurse-submodules` | Submoduleها را هم بگیرد | پروژه‌های چندماژولی |
| `--mirror` | Mirror کامل (معمولاً bare + همهٔ Refها) | پشتیبان/آینه |
| `--bare` | Clone بدون Working Tree | سرور/آینه |
| `-o <name>` | نام Remote به‌جای `origin` | چند منبع |

```bash
git clone --depth 1 -b develop https://github.com/example/app.git
git clone --single-branch --branch main https://github.com/example/app.git
git clone --recurse-submodules https://github.com/example/app.git
git clone --mirror https://github.com/example/app.git app-mirror.git
```

هشدار Shallow Clone: بعضی فرمان‌های تاریخچه (`blame` عمیق، بعضی Rebaseها، مقایسه با Commitهای قدیمی) ممکن است محدود شوند؛ برای کار روزمرهٔ کامل معمولاً Clone عادی بهتر است.

تأثیر روی سه ناحیه پس از Clone معمولی:

| ناحیه | وضعیت |
|-------|--------|
| Repository | پر از Object و Ref |
| Index | منطبق با Commit checkout‌شده |
| Working Tree | فایل‌های همان Commit |

## ۳.۳ داخل `.git/` چه خبر است؟ (سطح بالا)

نیازی نیست همه چیز را حفظ کنید؛ نقشهٔ ذهنی کافی است:

```text
.git/
  HEAD            ← اشاره به Branch فعلی (مثلاً ref: refs/heads/main)
  config          ← تنظیمات local همین Repo
  index           ← فایل باینری Staging Area
  objects/        ← Blob / Tree / Commit / Tag (محتوای تاریخچه)
  refs/
    heads/        ← Branchهای محلی
    tags/         ← Tagها
    remotes/      ← Remote-tracking Branchها (مثل origin/main)
  hooks/          ← اسکریپت‌های رویداد (pre-commit و …)
  logs/           ← از جمله اطلاعات مرتبط با reflog
  info/           ← مثلاً exclude محلی
```

| بخش | نقش آموزشی |
|-----|------------|
| `objects/` | جسم تاریخچه؛ Commitها اینجا زنده می‌مانند |
| `refs/` | نام‌های خوانا روی Hashها |
| `HEAD` | «الان کجا ایستاده‌ام» |
| `config` | Remoteها، Branch upstream، تنظیمات local |
| `index` | همان Staging Area روی دیسک |
| `hooks/` | اتوماسیون محلی (جزئیات در فصل Hook) |

هرگز بدون پشتیبان، `.git/` را دستی خراب نکنید. برای تمرین امن، از Repo آزمایشی استفاده کنید.

## ۳.۴ پیدا کردن ریشهٔ Repository

```bash
git rev-parse --show-toplevel
```

خروجی: مسیر مطلق ریشهٔ Working Tree (جایی که `.git` متعلق به آن است — یا جایی که gitdir به آن اشاره می‌کند).

کاربردها:

- اسکریپت‌ها صرف‌نظر از پوشهٔ فعلی به ریشه بروند؛
- مطمئن شوید داخل Subdirectory هنوز در همان Repo هستید؛
- عیب‌یابی وقتی چند `.git` تو در تو دارید (اشتباه رایج).

فرمان‌های مرتبط مفید:

```bash
git rev-parse --git-dir          # مسیر متادیتای Git
git rev-parse --is-inside-work-tree
git rev-parse HEAD               # Hash Commit فعلی (اگر وجود داشته باشد)
```

## ۳.۵ init در برابر clone — انتخاب مسیر

| نیاز | انتخاب |
|------|--------|
| پروژهٔ کاملاً جدید بدون Remote | `git init` سپس بعداً `remote add` |
| شروع از کد موجود روی GitHub/GitLab | `git clone` |
| آینه/پشتیبان سروری | `clone --mirror` یا bare |
| فقط آخرین Snapshot برای Build | `clone --depth 1` |

جریان رایج بعد از `init`:

```bash
git init -b main
# فایل‌ها را بسازید
git add .
git commit -m "chore: initial commit"
git remote add origin git@github.com:org/app.git
git push -u origin main
```

(جزئیات `commit` و `push` در فصل‌های ۵ و ۹.)

## ۳.۶ اشتباهات رایج

1. `git init` داخل پوشه‌ای که از قبل `.git` دارد یا زیرپوشهٔ یک Repo دیگر — Repo تو در تو.
2. Clone کردن و ویرایش روی Detached HEAD وقتی `-b` به Tag خورده بدون ساخت Branch.
3. اتکا به Shallow Clone برای کارهایی که به تاریخچهٔ کامل نیاز دارند.
4. باز کردن Bare Repo به‌عنوان پوشهٔ کدنویسی روزمره.
5. پاک کردن تصادفی `.git` و از دست دادن تمام تاریخچهٔ محلی.

## ۳.۷ تمرین کوتاه

```bash
mkdir learn-git && cd learn-git
git init -b main
git rev-parse --show-toplevel
ls -la .git   # در PowerShell: Get-ChildItem -Force .git

# در پوشهٔ دیگر:
git clone --depth 1 -b main https://github.com/git/git.git git-shallow-demo
cd git-shallow-demo
git rev-parse --show-toplevel
git remote -v
```

## ۳.۸ چک‌لیست پایان فصل

- [ ] تفاوت `init` و `clone` را بلدم.
- [ ] `--bare`، `-b`، `--depth`، `--single-branch`، `--recurse-submodules`، `--mirror` را می‌شناسم.
- [ ] نقش `objects`، `refs`، `HEAD`، `config`، `hooks` را در یک جمله می‌گویم.
- [ ] با `git rev-parse --show-toplevel` ریشه را پیدا می‌کنم.

---

**قبلی:** [فصل ۲](02-install-config-and-aliases.md) | **بعدی:** [فصل ۴ — status و staging](04-status-diff-and-staging.md)
