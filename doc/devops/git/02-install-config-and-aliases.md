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

# ۲. نصب، `git config` و Alias

قبل از اولین Commit باید Git را نصب کنید و هویت Author (نویسنده) را با `git config` تنظیم کنید. پیکربندی اشتباه (به‌ویژه `core.autocrlf` روی Windows یا ایمیل سازمانی) بعدها در Diff و Blame دردسر می‌سازد.

**پیش‌نیاز:** [فصل ۱ — مدل ذهنی](01-what-is-git-and-mental-model.md)

**خروجی پایان فصل:** Git را روی سیستم خود تأیید می‌کنید؛ تفاوت سطوح `--system` / `--global` / `--local` / `--worktree` را می‌دانید؛ تنظیمات پایه و چند Alias مفید می‌سازید؛ و با `git help` صفحهٔ راهنما را باز می‌کنید.

---

**قبلی:** [فصل ۱](01-what-is-git-and-mental-model.md) | **بعدی:** [فصل ۳ — init و clone](03-init-clone-and-repository-layout.md)

## ۲.۱ نصب مختصر روی Windows، macOS و Linux

### Windows

1. از [https://git-scm.com/download/win](https://git-scm.com/download/win) نصب‌کنندهٔ رسمی را بگیرید.
2. معمولاً Git Bash، Git Credential Manager و یک editor پیش‌فرض پیشنهاد می‌شود.
3. در PowerShell یا Git Bash:

```bash
git --version
```

### macOS

```bash
# با Xcode Command Line Tools
xcode-select --install

# یا با Homebrew
brew install git
git --version
```

### Linux (نمونه)

```bash
# Debian / Ubuntu
sudo apt update && sudo apt install git

# Fedora
sudo dnf install git

git --version
```

پس از نصب، مسیر اجرایی را در `PATH` داشته باشید تا IDE و ترمینال یک نسخه را ببینند.

## ۲.۲ سطوح `git config`

Git تنظیمات را از چند لایه می‌خواند؛ مقدار نزدیک‌تر به Repository بر مقدار عمومی‌تر اولویت دارد.

| سطح | Option | محل تقریبی | دامنه |
|-----|--------|------------|-------|
| System | `--system` | فایل سیستمی نصب Git | همهٔ کاربران ماشین |
| Global | `--global` | معمولاً `~/.gitconfig` | همهٔ Repoهای کاربر |
| Local | `--local` (پیش‌فرض داخل Repo) | `.git/config` | فقط همان Repository |
| Worktree | `--worktree` | تنظیمات وابسته به Worktree | همان Working Tree (در سناریوی چند Worktree) |

ترتیب اولویت عملی (از ضعیف به قوی برای مقدار نهایی): system → global → local → worktree (و همچنین متغیرهای محیطی/CLI در موارد خاص).

مثال نوشتن:

```bash
git config --global user.name "Maryam Raouf"
git config --global user.email "maryam@example.com"

# فقط برای همین Repository
git config --local user.email "maryam@company.com"
```

خواندن با مبدأ:

```bash
git config --list --show-origin
```

خروجی نشان می‌دهد هر کلید از کدام فایل آمده است — برای عیب‌یابی «چرا این مقدار عجیب است» ضروری است.

## ۲.۳ کلیدهای پرکاربرد

| کلید | معنی | توصیهٔ آموزشی |
|------|------|----------------|
| `user.name` | نام Author/Committer | واقعی و پایدار |
| `user.email` | ایمیل ثبت‌شده در Commit | با حساب GitHub/GitLab هم‌خوان |
| `init.defaultBranch` | نام Branch اولیه در `git init` | اغلب `main` |
| `core.editor` | ویرایشگر برای پیام Commit و Rebase | چیزی که بلدید (`code --wait`، `vim`، …) |
| `core.autocrlf` | تبدیل پایان خط CRLF/LF | Windows: معمولاً `true`؛ تیم‌های LFمحور: دقت کنید |
| `pull.rebase` | رفتار پیش‌فرض `git pull` | `false` (Merge) یا `true` / `merges` طبق سیاست تیم |
| `credential.helper` | ذخیرهٔ Credential | روی Windows اغلب Git Credential Manager |

نمونه‌ها:

```bash
git config --global init.defaultBranch main
git config --global core.editor "code --wait"
git config --global pull.rebase false

# Windows — تبدیل CRLF هنگام checkout/commit (سناریوی رایج)
git config --global core.autocrlf true

# macOS / Linux — معمولاً تبدیل خودکار خاموش
git config --global core.autocrlf input
```

> `core.autocrlf` روی Working Tree اثر می‌گذارد (نرمال‌سازی پایان خط)، نه روی «معنی Commit» به‌تنهایی. اگر تیم روی LF توافق کرده، `.gitattributes` را هم در فصل‌های بعدی جدی بگیرید.

## ۲.۴ خواندن، نوشتن و حذف تنظیمات

```bash
# مقدار یک کلید
git config --get user.email
git config --global --get user.email

# همهٔ کلیدهای منطبق با الگو
git config --get-regexp user

# تنظیم
git config --global alias.st status

# حذف
git config --global --unset alias.st
git config --local --unset user.email
```

نکته‌ها:

- بدون `--global` / `--system`، اگر داخل Repo باشید، معمولاً `--local` اعمال می‌شود.
- `--unset` فقط یک Occurrence را برمی‌دارد؛ برای چند مقدار تکراری ممکن است نیاز به تکرار یا ویرایش فایل باشد.
- هرگز Secret (رمز) را داخل `git config` به‌صورت متن ساده برای اشتراک‌گذاری Commit نکنید؛ از Credential Helper استفاده کنید.

## ۲.۵ Alias (نام مستعار)

Alias فرمان‌های طولانی را کوتاه می‌کند. تعریف در config:

```bash
git config --global alias.st "status -sb"
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.cm "commit -m"
git config --global alias.unstage "restore --staged"
```

استفاده:

```bash
git st
git lg
git cm "fix: correct login redirect"
```

اگر Alias با `!` شروع شود، به‌عنوان Shell Command اجرا می‌شود (قدرتمند و خطرناک‌تر):

```bash
git config --global alias.root "!pwd"
```

روی Windows در Git Bash معمولاً بهتر عمل می‌کند تا `cmd.exe` خام.

## ۲.۶ راهنما: `git help`، `-h`، `--help`

| شکل | رفتار تقریبی |
|-----|----------------|
| `git help status` | صفحهٔ کامل مستندات (مانند man) |
| `git status --help` | معادل کمک همان فرمان |
| `git status -h` | خلاصهٔ Optionها در ترمینال |

```bash
git help
git help config
git config -h
git help --all
```

برای این دوره عادت کنید قبل از حفظ‌کردن همهٔ Optionها، `-h` را ببینید؛ جدول‌های فصل‌ها پرکاربردها را پوشش می‌دهند، نه کل سطح man page را.

## ۲.۷ کدام لایه را لمس می‌کند؟

| عمل | Working Tree | Index | Repository | خارج از Repo |
|-----|:------------:|:-----:|:----------:|:------------:|
| `git config --global ...` | | | | ✓ (`~/.gitconfig`) |
| `git config --local ...` | | | ✓ (`.git/config`) | |
| تغییر `core.autocrlf` | اثر غیرمستقیم بعدی | | تنظیم در config | |
| تعریف Alias | | | یا global | ✓ |

خودِ `git config` معمولاً Snapshot تاریخچه را عوض نمی‌کند؛ فقط قوانین رفتار فرمان‌های بعدی را تنظیم می‌کند.

## ۲.۸ اشتباهات رایج

1. `user.email` شخصی روی Repo سازمانی (یا برعکس) بدون `--local`.
2. نصب چند نسخهٔ Git و گیج شدن IDE از نسخهٔ قدیمی‌تر در `PATH`.
3. Alias overlapping با نام فرمان داخلی یا تیپو که خطای مبهم می‌دهد.
4. اتکا به حافظه به‌جای `git config --list --show-origin` هنگام Conflict تنظیمات.
5. ent کردن `credential` حساس در فایل‌هایی که Commit می‌شوند (مثلاً اشتباه در scriptها).

## ۲.۹ تمرین کوتاه

```bash
git --version
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --list --show-origin | head
git config --global alias.st "status -sb"
git st -h
```

## ۲.۱۰ چک‌لیست پایان فصل

- [ ] `git --version` را اجرا کرده‌ام.
- [ ] تفاوت `--system` / `--global` / `--local` / `--worktree` را بلدم.
- [ ] `user.name` و `user.email` را درست گذاشته‌ام.
- [ ] حداقل یک Alias مفید دارم.
- [ ] می‌دانم `git help <cmd>` و `-h` چه فرقی دارند.

---

**قبلی:** [فصل ۱](01-what-is-git-and-mental-model.md) | **بعدی:** [فصل ۳ — init و clone](03-init-clone-and-repository-layout.md)
