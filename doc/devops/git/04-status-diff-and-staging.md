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

**هدف یادگیری:** قبل از Commit سفارش چای مشتری ۴۲، با `status` و `diff` مرز Working Tree و Index را بخوانید و فقط همان تکه‌ای را Stage کنید که باید وارد تاریخچه شود.

**پیش‌نیاز:** [فصل ۳ — init و clone](03-init-clone-and-repository-layout.md)

**خروجی پایان فصل:** خروجی `git status` را تفسیر می‌کنید، Diffهای unstaged و staged را جدا می‌بینید، با `add` و `rm` و `mv` فایل را Stage یا از Index خارج می‌کنید، و Untracked و Tracked و Staged را از هم تفکیک می‌کنید.

---

**قبلی:** [فصل ۳](03-init-clone-and-repository-layout.md) | **بعدی:** [فصل ۵ — commit و amend](05-commit-message-and-amend.md)

## سه وضعیت فایل روی سفارش

چرخهٔ روزانه، پیش از هر Commit قیمت فنجان، این است که وضعیت را ببینید، تفاوت را بخوانید، و بعد انتخاب کنید چه چیزی وارد Index شود. این فصل دقیقاً روی مرز Working Tree و Index می‌ایستد و هنوز Commit نمی‌سازد. Untracked یعنی فایل روی دیسک هست ولی Git هنوز آن را دنبال نمی‌کند و در `status` زیر Untracked files می‌آید. Tracked یعنی حداقل یک‌بار Commit شده، یا Stage شده و آمادهٔ اولین Commit است، و معمولاً در Changes not staged یا Changes to be committed دیده می‌شود. Staged یعنی نسخهٔ فعلی در Index برای Commit بعدی آماده است و همان بخش Changes to be committed را پر می‌کند.

یک فایل Tracked می‌تواند هم‌زمان تغییر unstaged در Working Tree داشته باشد و نسخهٔ دیگری در Index staged باشد؛ این بعد از `add` جزئی، یا بعد از ویرایش دوباره پس از Stage، پیش می‌آید. فرض کنید قیمت چای مشتری ۴۲ را Stage کرده‌اید و بعد در ویرایشگر یک خط تازه تایپ می‌کنید: Index هنوز قیمت قبلی را برای Commit نگه داشته و دیسک خط جدید را دارد. Save در ویرایشگر به‌معنی Stage نیست. `git status` هر سه ناحیه را فقط می‌خواند و هیچ‌چیز را عوض نمی‌کند؛ اگر خروجی عوض شد، به‌خاطر فرمان دیگری بوده است.

## خواندن `status` و `diff`

`git status` شکل بلند را می‌دهد، `git status -s` یا `--short` خروجی فشردهٔ دو ستونی است، و `-b` یا `--branch` اطلاعات Branch و Upstream را کنارش می‌گذارد، پس `git status -sb` فرم روزمره است. `--ignored` فایل‌های Ignoreشده را هم نشان می‌دهد. `-u` یا `--untracked-files=` نمایش Untracked را با مقدارهای `no` و `normal` و `all` کنترل می‌کند. `--porcelain` خروجی پایدار برای اسکریپت است و برای چشم انسان ساخته نشده. در حالت Short دو حرف اول معمولاً این‌طور خوانده می‌شوند: ستون اول وضعیت Index نسبت به HEAD است و ستون دوم وضعیت Working Tree نسبت به Index.

حرف‌ها کوتاه‌اند ولی جای خالی‌شان معنی دارد. `M` یعنی modified، `A` یعنی added، `D` یعنی deleted، `??` یعنی untracked، و `!!` یعنی ignored وقتی `--ignored` روشن باشد. اگر فاصله قبل از `M` باشد تغییر هنوز در Working Tree است و Stage نشده؛ اگر `M` در ستون اول باشد نسخه در Index نشسته است. نمونهٔ فشردهٔ همین سرویس، وقتی شاخه یک Commit از `origin/main` جلوتر است، این شکل را دارد.

```text
## main...origin/main [ahead 1]
 M README.md
M  src/app.js
?? temp.txt
```

`git diff` بدون آرگومان، Working Tree را با Index مقایسه می‌کند و همان تفاوت unstaged است. `git diff --staged` ایندکس را با HEAD مقایسه می‌کند و `git diff --cached` معادل آن است. `git diff HEAD` دیسک را با HEAD می‌سنجد، یعنی staged و unstaged را با هم نشان می‌دهد، با این nuance که مرز Index در آن گم می‌شود. `git diff -- src/app.js` و `git diff --staged -- src/app.js` مقایسه را به یک مسیر محدود می‌کنند. `git diff branchA branchB`، و شکل آشنای `git diff main feature`، دو Snapshot یا نوک دو Ref را کنار هم می‌گذارد.

`git diff main...feature` از Merge-base تا feature می‌رود و در Review رایج است، در حالی که `git diff main..feature` تفاوت نوک دو Ref است و این دو شکل یکی نیستند. `--stat` خلاصهٔ فایل‌ها و حجم تغییر را می‌دهد و `--word-diff` تفاوت را در سطح کلمه نشان می‌دهد. `-w` یا `--ignore-all-space` فاصله‌ها را نادیده می‌گیرد. `--name-only` فقط نام فایل‌ها را می‌آورد و `--name-status` نام را با وضعیت `M` یا `A` یا `D` همراه می‌کند. خود `diff` فقط خواندنی است؛ اگر `git diff` خالی بود ولی می‌دانید فایل عوض شده، اغلب تغییر Stage شده و باید `git diff --staged` را ببینید.

## ورود به Index با `add` و `rm` و `mv`

`git add file.txt` یا `git add src/` یا `git add .` محتوای مشخص را از Working Tree به Index می‌برد. `-A` یا `--all` همهٔ تغییرها را از ریشهٔ Repo برمی‌دارد، چه فایل جدید، چه حذف، چه ویرایش. `-u` یا `--update` فقط فایل‌های Tracked را به‌روز می‌کند، یعنی ویرایش و حذف، و Untracked را اضافه نمی‌کند. `-p` یا `--patch` Hunk را تکه‌تکه Stage می‌کند و Index را انتخابی می‌سازد. فرق عملی `.` و `-A` به نسخهٔ Git و به CWD بستگی دارد؛ عادت ایمن این است که از ریشهٔ Repo کار کنید و با `status` تأیید کنید، وگرنه `git add .` کور از ریشهٔ اشتباه یا روی فایل Secret دردسر می‌سازد.

`-N` یا `--intent-to-add` مسیر را به‌عنوان intent ثبت می‌کند بدون آنکه محتوای کامل وارد Index شود و یک ورودی سبک می‌سازد. `-f` یا `--force` حتی فایل Ignoreشده را وارد می‌کند، مثل `git add -f secret-but-needed.env.example`. `-n` یا `--dry-run` فقط شبیه‌سازی می‌کند و چیزی را عوض نمی‌کند. جریان کلاسیک همان سفارش این است: `git status -sb`، بعد `git diff`، بعد `git add -p`، بعد `git diff --staged`. اگر `-A` و `-u` را قاطی کنید، Untrackedها جا می‌مانند و فایل تازهٔ سفارش هرگز به Commit نمی‌رسد. هیچ‌کدام از این فرمان‌ها به‌تنهایی Commit جدید در تاریخچه نمی‌سازند؛ آن کار فصل ۵ است.

`git rm file.txt` فایل را از Working Tree پاک می‌کند و حذف را در Index هم Stage می‌کند. `git rm --cached file.txt` فقط از Index و Tracking خارج می‌کند و فایل را روی دیسک نگه می‌دارد. `git rm -r build/` پوشهٔ Tracked را بازگشتی حذف می‌کند. `--cached` یعنی Unstage یا untrack با نگه داشتن Working Tree، `-r` بازگشتی است، `-f` اجبار است وقتی فایل تغییر local دارد، و `-n` همان dry-run است. کاربرد اصلی `--cached` این است که فایلی را اشتباهاً Commit کرده‌اید و حالا باید به `.gitignore` برود، ولی محتوای محلی هنوز لازم است. `git rm` بدون `--cached`، برخلاف همین قصد، فایل را از دیسک هم پاک می‌کند.

`git mv old_name.txt new_name.txt` و `git mv src/app.js src/main.js` نام را در Working Tree و Index با هم جابه‌جا می‌کنند. معادل تقریبی این است که اول `mv` کنید، بعد `git rm` روی نام قدیم، و بعد `git add` روی نام جدید. Git تغییرنام را اغلب از روی شباهت محتوا تشخیص می‌دهد و `diff` با rename detection همان را نشان می‌دهد؛ `git mv` فقط مسیر را هم‌زمان در دو ناحیه درست نگه می‌دارد. از نظر لمس ناحیه‌ها، `status` و `diff` دیسک و Index و HEAD را می‌خوانند، `add` از دیسک می‌خواند و Index را می‌نویسد، `rm` مگر با `--cached` دیسک را هم عوض می‌کند و Index را می‌نویسد، و `mv` هر دو ناحیه را می‌نویسد. Repository تا Commit دست‌نخورده می‌ماند.

## یک مسیر تا مرز Commit

روی یک Repo آزمایشی از همان سرویس، `echo "hello" > note.txt` یک یادداشت می‌سازد و `git status -sb` آن را `?? note.txt` نشان می‌دهد، یعنی Untracked. `git add note.txt` آن را به Index می‌برد و وضعیت کوتاه به `A  note.txt` عوض می‌شود. `git commit -m "docs: add note"` همین Snapshot را وارد Repository می‌کند و جزئیاتش مال فصل ۵ است. بعد `echo "hello world" >> note.txt` خط را در Working Tree عوض می‌کند، `git diff` همان تغییر unstaged را نشان می‌دهد، `git add -p note.txt` Hunk را انتخاب می‌کند، و `git diff --staged` به‌همراه `git status -sb` تأیید می‌کند چه چیزی برای Commit بعدی نشسته است. اگر ستون‌های Short را بخوانید، `diff` را از `diff --staged` جدا کنید، با `-p` و `-A` و `-u` انتخاب Stage کنید، و `rm --cached` و `mv` را درست به‌کار ببرید، خروجی این فصل کامل است.

---

**قبلی:** [فصل ۳](03-init-clone-and-repository-layout.md) | **بعدی:** [فصل ۵ — commit و amend](05-commit-message-and-amend.md)
