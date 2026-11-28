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

**هدف یادگیری:** سرویس سفارش چای مشتری ۴۲ را یا با `git init` از صفر بسازید، یا با `git clone` از Remote بیاورید، و بدانید تاریخچه داخل `.git/` کجا می‌نشیند.

**پیش‌نیاز:** [فصل ۲ — نصب و config](02-install-config-and-aliases.md)

**خروجی پایان فصل:** Repo می‌سازید یا کلون می‌کنید، Optionهای مهم `init` و `clone` را انتخاب می‌کنید، ساختار سطح‌بالای `.git/` را شرح می‌دهید، و ریشه را با `git rev-parse --show-toplevel` پیدا می‌کنید.

---

**قبلی:** [فصل ۲](02-install-config-and-aliases.md) | **بعدی:** [فصل ۴ — status و staging](04-status-diff-and-staging.md)

## از پوشهٔ خالی تا `git init`

دو راه برای ورود سرویس سفارش به Git هست: Repository خالی بسازید، یا یک Repo موجود را کپی کنید. راه اول `git init` است. اگر پوشهٔ `orders` را بسازید، داخلش بروید و `git init` بزنید، پوشهٔ `.git/` ساخته می‌شود و آن Repository واقعی است، Working Tree همان پوشهٔ فعلی است، و تا اولین `commit` هنوز Commitی از فنجان مشتری ۴۲ وجود ندارد. Index در این لحظه یک Index خالی اولیه است. درک همین پوشه به شما می‌گوید تاریخچه، Refها و Config کجا زندگی می‌کنند، بدون آنکه Plumbing عمیق فصل‌های Expert از حالا لازم باشد.

`-b` یا `--initial-branch` نام Branch اولیه را می‌گذارد، مثلاً `main`، و همان جایی است که `init.defaultBranch` از فصل قبل اثرش را نشان می‌دهد. `--bare` یک Repo بدون Working Tree می‌سازد و برای سرور مرکزی مناسب است؛ نمونهٔ مسیرش `git init --bare /srv/repos/app.git` است. `--quiet` یا `-q` خروجی را کم‌حرف می‌کند و `--separate-git-dir` متادیتای Git را در مسیر جدا می‌گذارد. Bare Repository فایل‌های پروژه را برای ویرایش روزمره checkout نمی‌کند؛ برای `push` به‌عنوان Remote روی سرور رایج است، نه برای کدنویسی مستقیم روی سفارش چای. پس `git init` پوشه را آماده می‌کند، Index خالی می‌سازد و `.git/` را می‌نویسد، ولی `git init --bare` معمولاً Working Tree ندارد و فقط محتوایی شبیه `.git` روی دیسک می‌گذارد.

## `clone` از Remote یا از دیسک

راه دوم `git clone` است. فرمانی مثل `git clone https://github.com/example/app.git`، یا همان فرمان با نام پوشهٔ مقصد `my-app`، معمولاً چهار کار را پشت سر هم انجام می‌دهد. Remote به‌نام `origin` ساخته می‌شود، Objectها و Refها گرفته می‌شوند، یک Branch checkout می‌شود که اغلب `main` یا پیش‌فرض Remote است، و Working Tree با همان Snapshot پر می‌شود. بعد از Clone معمولی، Repository پر از Object و Ref است، Index با Commit چک‌اوت‌شده منطبق است، و فایل‌های روی دیسک همان Commit هستند. اگر سرویس سفارش از قبل روی GitHub یا GitLab باشد، این همان راهی است که تاریخچهٔ مشتری ۴۲ را روی ماشین شما می‌آورد.

شکل آدرس، نوع ورود را عوض می‌کند. HTTPS مثل `https://github.com/org/repo.git` ساده است و معمولاً با Credential Manager کار می‌کند. SSH مثل `git@github.com:org/repo.git` به کلید SSH تکیه دارد. مسیر محلی مثل `/path/to/repo.git` یا `C:/repos/app` کلون از دیسک است، و پروتکل `git://` کمتر در سازمان‌ها دیده می‌شود.

`--depth` تاریخچهٔ کم‌عمق یا Shallow می‌سازد و برای CI و دانلود سریع است، مثل `git clone --depth 1 -b develop https://github.com/example/app.git`. `-b` یا `--branch` Branch یا Tag را برای checkout اولیه انتخاب می‌کند. `--single-branch` فقط یک Branch را track می‌کند و حجم را کم می‌کند، مثل `git clone --single-branch --branch main` روی همان آدرس. `--recurse-submodules` Submoduleها را هم می‌گیرد و برای پروژه‌های چندماژولی است. `--mirror` آینهٔ کامل است، معمولاً bare به‌علاوهٔ همهٔ Refها، برای پشتیبان، مثل `git clone --mirror https://github.com/example/app.git app-mirror.git`، و `--bare` خود Clone را بدون Working Tree برای سرور یا آینه می‌سازد. `-o` نام Remote را به‌جای `origin` می‌گذارد وقتی چند منبع دارید.

هشدار Shallow Clone این است که بعضی فرمان‌های تاریخچه، مثل Blame عمیق، بعضی Rebaseها، و مقایسه با Commitهای قدیمی، ممکن است محدود شوند؛ برای کار روزمرهٔ کامل معمولاً Clone عادی بهتر است. اگر پروژه کاملاً جدید است و Remote ندارد، `git init` بزنید و بعداً `remote add` کنید. اگر کد از قبل روی GitHub یا GitLab است، `git clone` درست است. آینه یا پشتیبان سروری با `clone --mirror` یا bare ساخته می‌شود، و اگر فقط آخرین Snapshot برای Build لازم است `clone --depth 1` کافی است. جریان رایج بعد از init این است: `git init -b main`، ساختن فایل‌ها، `git add .`، سپس `git commit` با پیامی مثل `chore: initial commit`، بعد `git remote add origin git@github.com:org/app.git` و `git push -u origin main`؛ جزئیات commit و push در فصل‌های ۵ و ۹ می‌آید.

## نقشهٔ سطح‌بالای `.git/`

داخل `.git/` لازم نیست همه چیز را حفظ کنید، ولی نقشه باید در ذهن بماند تا وقتی status سفارش عجیب شد بدانید کدام فایل را دارید می‌خوانید. `HEAD` به Branch فعلی اشاره می‌کند، مثلاً به شکل `ref: refs/heads/main`، و معنی‌اش این است که الان کجا ایستاده‌اید. `config` تنظیمات local همین Repo است، از جمله Remoteها و upstream شاخه‌ها. `index` فایل باینری Staging Area روی دیسک است. `objects/` جسم تاریخچه است و Blob و Tree و Commit و Tag آنجا زنده‌اند، و `refs/` نام‌های خوانا روی Hashهاست: `refs/heads/` برای Branchهای محلی، `refs/tags/` برای Tagها، و `refs/remotes/` برای Remote-tracking Branchها مثل `origin/main`.

```text
.git/  →  HEAD, config, index, objects/, refs/, hooks/, logs/, info/
```

`hooks/` اسکریپت‌های رویداد مثل `pre-commit` را نگه می‌دارد و جزئیاتش در فصل Hook می‌آید. `logs/` از جمله اطلاعات مرتبط با reflog است و `info/` چیزهایی مثل exclude محلی را دارد. هرگز بدون پشتیبان `.git/` را دستی خراب نکنید و برای تمرین امن از Repo آزمایشی استفاده کنید. پاک کردن تصادفی `.git` تمام تاریخچهٔ محلی سفارش را می‌برد، حتی اگر فایل‌های Working Tree هنوز روی دیسک مانده باشند.

## ریشهٔ Working Tree و انتخاب مسیر

`git rev-parse --show-toplevel` مسیر مطلق ریشهٔ Working Tree را چاپ می‌کند، یعنی جایی که `.git` به آن تعلق دارد یا gitdir به آن اشاره می‌کند. اسکریپت‌ها با این مسیر، صرف‌نظر از پوشهٔ فعلی، به ریشه برمی‌گردند و از یک subdirectory هم می‌توانید مطمئن شوید هنوز داخل همان Repo هستید. اگر چند `.git` تو در تو داشته باشید، همین فرمان نشان می‌دهد کدام ریشه واقعاً شما را در بر گرفته است. `git rev-parse --git-dir` مسیر متادیتای Git را می‌دهد، `--is-inside-work-tree` می‌گوید داخل Working Tree هستید یا نه، و `git rev-parse HEAD` در صورت وجود Commit، Hash فعلی را برمی‌گرداند.

`git init` داخل پوشه‌ای که از قبل `.git` دارد، یا داخل زیرپوشهٔ یک Repo دیگر، Repo تو در تو می‌سازد و ریشه را گم می‌کند. اگر `-b` به یک Tag بخورد و Branch نسازید، Clone شما را روی Detached HEAD می‌گذارد و ویرایش روزمره آنجا نامطلوب است. اتکا به Shallow Clone برای کاری که تاریخچهٔ کامل می‌خواهد، و باز کردن Bare Repo به‌عنوان پوشهٔ کدنویسی، دو خطای دیگر همین فصل‌اند. برای تمرین، پوشهٔ `learn-git` را بسازید، `git init -b main` بزنید، `git rev-parse --show-toplevel` را ببینید، و با `ls -la .git` یا در PowerShell با `Get-ChildItem -Force .git` داخل متادیتا را نگاه کنید. در پوشهٔ دیگر می‌توانید `git clone --depth 1 -b main https://github.com/git/git.git git-shallow-demo` را امتحان کنید و بعد دوباره `--show-toplevel` و `git remote -v` را بزنید. اگر تفاوت init و clone، Optionهای `--bare` و `-b` و `--depth` و `--single-branch` و `--recurse-submodules` و `--mirror`، و نقش objects و refs و HEAD و config و hooks را بتوانید روی همین سرویس بگویید، فصل تمام است و نوبت status و staging است.

---

**قبلی:** [فصل ۲](02-install-config-and-aliases.md) | **بعدی:** [فصل ۴ — status و staging](04-status-diff-and-staging.md)
