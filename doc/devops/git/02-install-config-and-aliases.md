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

**هدف یادگیری:** قبل از اولین Commit سفارش چای مشتری ۴۲، Git را نصب کنید و هویت Author (نویسنده) را با `git config` درست بگذارید.

**پیش‌نیاز:** [فصل ۱ — مدل ذهنی](01-what-is-git-and-mental-model.md)

**خروجی پایان فصل:** نسخهٔ Git را تأیید می‌کنید، چهار سطح config را جدا می‌کنید، چند کلید پایه و یک Alias می‌سازید، و با `git help` راهنما را باز می‌کنید.

---

**قبلی:** [فصل ۱](01-what-is-git-and-mental-model.md) | **بعدی:** [فصل ۳ — init و clone](03-init-clone-and-repository-layout.md)

## نصب تا اولین `git --version`

قبل از آنکه قیمت فنجان چای مشتری ۴۲ وارد تاریخچه شود، باید Git روی ماشین باشد و هویت Author مشخص باشد. پیکربندی اشتباه، به‌ویژه `core.autocrlf` روی Windows یا ایمیل سازمانی، بعدها در Diff (تفاوت) و Blame (سرزنش خط) دردسر می‌سازد. روی Windows نصب‌کنندهٔ رسمی را از [git-scm.com/download/win](https://git-scm.com/download/win) بگیرید؛ معمولاً Git Bash، Git Credential Manager و یک ویرایشگر پیش‌فرض پیشنهاد می‌شود. بعد در PowerShell یا Git Bash فرمان `git --version` را بزنید. اگر IDE نسخهٔ قدیمی‌تری را از جای دیگری در PATH (مسیر اجرایی) بردارد، ترمینال و ویرایشگر دو Git متفاوت می‌بینند و عیب‌یابی Alias بی‌خود طولانی می‌شود.

روی macOS همان نقش را Xcode Command Line Tools با `xcode-select --install` بازی می‌کند، یا Homebrew با `brew install git`، و باز هم `git --version` پایان کار است. روی Debian و Ubuntu زنجیرهٔ `sudo apt update && sudo apt install git` بسته را می‌آورد و روی Fedora فرمان `sudo dnf install git` همان کار را می‌کند. در هر سه سیستم مسیر اجرایی باید در PATH باشد تا IDE و ترمینال یک نسخه را ببینند. دو نصب کنار هم اغلب خودش را به‌صورت «این Alias روی ترمینال هست و داخل IDE نیست» نشان می‌دهد، نه به‌صورت خطای خود سفارش چای.

## چهار سطح config و کلیدهای پایه

Git تنظیمات را از چند لایه می‌خواند و مقدار نزدیک‌تر به Repository بر مقدار عمومی‌تر اولویت دارد. سطح System با `--system` در فایل سیستمی نصب Git است و برای همهٔ کاربران ماشین است. سطح Global با `--global` معمولاً در `~/.gitconfig` می‌نشیند و همهٔ Repoهای همین کاربر را پوشش می‌دهد. سطح Local با `--local`، که داخل Repo پیش‌فرض است، در `.git/config` فقط همان Repository را عوض می‌کند، و سطح Worktree با `--worktree` به همان Working Tree در سناریوی چند Worktree محدود می‌ماند. ترتیب از ضعیف به قوی این است: system، بعد global، بعد local، بعد worktree، و در موارد خاص متغیر محیطی یا خود CLI هم می‌تواند جلوتر بایستد.

برای سرویس سفارش، نام و ایمیل عمومی را Global بگذارید. اگر همین Repo سازمانی است، ایمیل شرکت را فقط Local کنید تا Commit مشتری ۴۲ با ایمیل شخصی به Remote سازمان نرود. `git config --list --show-origin` نشان می‌دهد هر کلید از کدام فایل آمده است و وقتی مقداری عجیب است جای حدس از حافظه را می‌گیرد. بدون `--global` یا `--system`، اگر داخل Repo باشید معمولاً `--local` اعمال می‌شود.

`git config --get user.email` مقدار مؤثر را می‌دهد. `git config --global --get user.email` فقط لایهٔ Global را می‌خواند، و `git config --get-regexp user` کلیدهای منطبق با الگو را فهرست می‌کند. `--unset` فقط یک Occurrence (رخداد) را برمی‌دارد و اگر مقدار تکراری باشد باید فرمان را تکرار کنید یا خود فایل را ویرایش کنید.

```bash
git config --global user.name "Maryam Raouf"
git config --global user.email "maryam@example.com"
git config --local user.email "maryam@company.com"
```

`user.name` نام Author و Committer است و باید واقعی و پایدار بماند، و `user.email` ایمیلی است که در Commit ثبت می‌شود و بهتر است با حساب GitHub یا GitLab هم‌خوان باشد. `init.defaultBranch` نام Branch اولیهٔ `git init` است و اغلب با `git config --global init.defaultBranch main` روی `main` می‌نشیند. `core.editor` ویرایشگر پیام Commit و Rebase است؛ چیزی را بگذارید که بلدید، مثل `code --wait` یا `vim`، با فرمانی مثل `git config --global core.editor "code --wait"`. این کلیدها Snapshot امروز را عوض نمی‌کنند و فقط قوانین Commit بعدی سفارش را تنظیم می‌کنند.

`core.autocrlf` تبدیل پایان خط CRLF و LF است. روی Windows سناریوی رایج `git config --global core.autocrlf true` است تا هنگام Checkout و Commit تبدیل انجام شود، و روی macOS و Linux معمولاً `git config --global core.autocrlf input` می‌گذارند تا هنگام Commit به LF برود و هنگام Checkout تبدیل معکوس نشود. این تنظیم روی Working Tree اثر می‌گذارد و نرمال‌سازی پایان خط است، نه اینکه به‌تنهایی معنی Commit را عوض کند. اگر تیم روی LF توافق کرده، در فصل‌های بعد `.gitattributes` را هم جدی بگیرید. `pull.rebase` رفتار پیش‌فرض `git pull` را تعیین می‌کند: `false` یعنی Merge و `true` یا `merges` طبق سیاست تیم است، مثل `git config --global pull.rebase false`. `credential.helper` ذخیرهٔ Credential (اطلاعات ورود) است و روی Windows اغلب Git Credential Manager همان نقش را دارد؛ رمز را هرگز به‌صورت متن ساده داخل config نگذارید تا Commit یا هم‌رسانی شود، و Credential حساس را هم داخل اسکریپت‌هایی که وارد تاریخچه می‌شوند رها نکنید.

## Alias و راهنمای فرمان

Alias (نام مستعار) فرمان طولانی را کوتاه می‌کند و خودش تاریخچه را جلو نمی‌برد. نمونه‌های مفید این‌ها هستند: `alias.st` برابر `status -sb`، `alias.lg` برابر `log --oneline --graph --decorate --all`، `alias.co` برابر `checkout`، `alias.br` برابر `branch`، `alias.cm` برابر `commit -m`، و `alias.unstage` برابر `restore --staged`. بعد از تعریف Global، `git st` و `git lg` و `git cm` با یک پیام همان فرمان بلند را اجرا می‌کنند؛ تعریفشان با چیزی مثل `git config --global alias.st "status -sb"` است و حذفشان با `git config --global --unset alias.st`. اگر Alias با `!` شروع شود به‌عنوان Shell Command اجرا می‌شود، مثل `alias.root` برابر `!pwd`، و این شکل قدرتمندتر و خطرناک‌تر است. روی Windows معمولاً در Git Bash بهتر از `cmd.exe` خام کار می‌کند، و اگر نام Alias روی فرمان داخلی بیفتد یا غلط املایی داشته باشد خطا مبهم می‌شود.

`git help status` صفحهٔ کامل مستندات را مثل man باز می‌کند و `git status --help` معادل کمک همان فرمان است، در حالی که `git status -h` فقط خلاصهٔ Optionها را در خود ترمینال نشان می‌دهد. `git help`، `git help config`، `git config -h` و `git help --all` هم همین خانواده هستند. عادت این دوره این است که قبل از حفظ کردن همهٔ Optionها `-h` را ببینید؛ فصل‌ها پرکاربردها را پوشش می‌دهند نه کل man page را. خود `git config --global` بیرون Repo و در `~/.gitconfig` می‌نویسد و `git config --local` داخل `.git/config` همان Repository می‌نویسد. عوض کردن `core.autocrlf` اول فقط config را عوض می‌کند و اثرش بعداً غیرمستقیم روی Working Tree می‌آید، و تعریف Alias یا در Global است یا در config همان Repo. خود فرمان config معمولاً Snapshot تاریخچه را عوض نمی‌کند.

قبل از بستن این فصل، روی ماشین خود `git --version` را بزنید، `user.name` و `user.email` را بگذارید، و با `git config --list --show-origin` ببینید هر کلید از کدام فایل آمده است؛ اگر خروجی بلند بود می‌توانید آن را با `head` کوتاه کنید. یک Alias مثل `alias.st` با مقدار `status -sb` بسازید و `git st -h` را امتحان کنید. ایمیل شخصی روی Repo سازمانی، یا برعکس، بدون `--local` همان خطایی است که Blame سفارش مشتری ۴۲ را ماه‌ها بعد گمراه‌کننده می‌کند. اگر بتوانید چهار سطح را از هم جدا کنید، حداقل یک Alias مفید داشته باشید، و فرق `git help` با `-h` را بگویید، خروجی این فصل کامل است و فصل بعد همان سرویس را با `git init` و `git clone` روی دیسک می‌سازد.

---

**قبلی:** [فصل ۱](01-what-is-git-and-mental-model.md) | **بعدی:** [فصل ۳ — init و clone](03-init-clone-and-repository-layout.md)
