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

# ۱۴. `.gitignore`، Attributes و Git LFS

**هدف یادگیری:** بتوانید فایل‌های ناخواسته را با `.gitignore` از Tracking خارج کنید، Attributeهای خط‌پایان و Merge را با `.gitattributes` کنترل کنید، و بدانید Git LFS چه زمانی لازم است و چگونه فایل‌های بزرگ را Track می‌کند.

**پیش‌نیاز:** [فصل ۱۳ — Tag و Release](13-tags-releases-and-notes.md)؛ آشنایی با Working Tree، Index و `git add` / `git status`.

**خروجی پایان فصل:** Patternهای Ignore را می‌نویسید و با `git check-ignore -v` عیب‌یابی می‌کنید؛ فایل Trackشده را با `git rm --cached` از Index برمی‌دارید؛ حداقل یک قاعدهٔ `.gitattributes` و یک مسیر LFS را پیکربندی می‌کنید.

**قبلی:** [۱۳ — Tag، Release و Annotated Tag](13-tags-releases-and-notes.md) · **بعدی:** [۱۵ — cherry-pick، bisect و reflog](15-cherry-pick-bisect-and-reflog.md)

---

## ۱۴.۱ چرا Ignore و Attributes جدا هستند؟

| سازوکار | سؤال اصلی | اثر روی تاریخچه |
|---------|-----------|-----------------|
| `.gitignore` | کدام مسیرها اصلاً نباید Stage شوند؟ | فایل‌های جدید Untracked را پنهان می‌کند؛ روی فایل‌های قبلاً Trackشده به‌تنهایی اثر ندارد |
| `.gitattributes` | این مسیر هنگام Checkout/Merge/Export چگونه رفتار کند؟ | رفتار پردازش را تغییر می‌دهد؛ محتوا را «حذف» نمی‌کند |
| Git LFS | فایل‌های بزرگ را کجا و چگونه نگه داریم؟ | در Repo یک Pointer می‌ماند؛ Blob بزرگ در LFS Store |

---

## ۱۴.۲ `.gitignore` — الگوها (Pattern)

فایل `.gitignore` معمولاً در ریشهٔ Repo قرار می‌گیرد و می‌تواند در زیرپوشه‌ها هم تکرار شود (نزدیک‌ترین قاعدهٔ منطبق غالب است). خطوط خالی و `#` برای توضیح نادیده گرفته می‌شوند.

### الگوهای پایه

```gitignore
# همهٔ فایل‌های با پسوند log
*.log

# پوشهٔ وابستگی‌ها
node_modules/

# یک فایل مشخص در ریشه
/secret.env

# هر پوشهٔ build در هر عمق
**/build/

# استثنا از یک الگوی کلی
!important.log
!**/vendor/keep-me/
```

| نماد / شکل | معنی |
|------------|------|
| `*` | هر رشته به‌جز `/` در یک بخش مسیر |
| `?` | یک کاراکتر (غیر از `/`) |
| `[]` | یک کاراکتر از مجموعه، مثل `[abc]` یا `[0-9]` |
| `**` | تطبیق در عمق‌های مختلف |
| `/` در ابتدا | فقط نسبت به محل فایل Ignore (معمولاً ریشهٔ Repo) |
| `/` در انتها | فقط Directory (پوشه) |
| `!` | Negation (لغو Ignore) — مسیر را دوباره قابل‌Track می‌کند |
| `#` | توضیح |

نکات ظریف:

- `docs/` هر پوشه‌ای به نام `docs` را در هر سطحی (بسته به نسخه/محل) هدف می‌گیرد؛ برای فقط ریشه از `/docs/` استفاده کنید.
- Negation فقط وقتی کار می‌کند که پوشهٔ والد Ignored نباشد؛ اگر کل پوشه Ignore شده، فایل داخل آن با `!` به‌تنهایی برنمی‌گردد — ابتدا پوشه را با الگوی دقیق‌تر باز کنید.
- فاصلهٔ انتهای خط در Pattern معنی‌دار است؛ معمولاً از فاصلهٔ اضافه پرهیز کنید.

### مثال‌های کاربردی

```gitignore
# سیستم‌عامل و IDE
.DS_Store
Thumbs.db
.idea/
.vscode/*
!.vscode/extensions.json

# Build و Cache
dist/
*.pyc
__pycache__/
.cache/

# اسرار — هرگز Commit نکنید
.env
.env.*
!.env.example
*.pem
```

---

## ۱۴.۳ Global Excludes (فایل Ignore سراسری)

برای فایل‌های مخصوص ماشین شما (نه پروژه)، یک excludes سراسری تنظیم کنید تا به `.gitignore` پروژه آلوده نشود:

```bash
git config --global core.excludesFile ~/.gitignore_global
```

روی Windows (PowerShell / مسیر کاربر):

```bash
git config --global core.excludesFile "$HOME/.gitignore_global"
```

محتوای نمونهٔ سراسری:

```gitignore
.DS_Store
Thumbs.db
*.swp
.idea/
```

ترتیب اثرگذاری تقریبی: قوانین داخل Repo + excludes سراسری + در برخی موارد excludeهای دیگر سیستم؛ برای عیب‌یابی همیشه `check-ignore` بزنید.

---

## ۱۴.۴ عیب‌یابی با `git check-ignore -v`

```bash
git check-ignore -v path/to/file
git check-ignore -v --non-matching path/to/file
git check-ignore -v *.log build/output.bin
```

| Option | معنی |
|--------|------|
| `-v` / `--verbose` | نشان می‌دهد کدام فایل Ignore و کدام خط Pattern باعث شده |
| `-n` / `--non-matching` | حتی مسیرهای غیرتطبیق را هم گزارش می‌کند (با `-v` مفید است) |
| `-q` | فقط Exit Code (کد خروج)؛ مناسب Script |

اگر خروجی خالی است و فایل همچنان Untracked دیده می‌شود، یا Track شده، یا Pattern اشتباه است. اگر فایل در `git status` به‌عنوان Modified می‌آید، Ignore روی آن اعمال نمی‌شود — باید از Index خارج شود (بخش بعد).

---

## ۱۴.۵ فایلی که قبلاً Track شده — `git rm --cached`

`.gitignore` جلوی Tracking **جدید** را می‌گیرد؛ فایل‌هایی که یک‌بار Commit شده‌اند همچنان Versioned می‌مانند.

حذف از Index بدون پاک کردن از دیسک:

```bash
git rm --cached secret.env
git rm --cached -r build/
```

سپس Commit کنید و Pattern را در `.gitignore` اضافه کنید:

```bash
echo secret.env >> .gitignore
git add .gitignore
git commit -m "Stop tracking secret.env; add to gitignore"
```

| Option | معنی |
|--------|------|
| `--cached` | فقط از Index/Staging؛ Working Tree دست‌نخورده می‌ماند |
| `-r` | بازگشتی برای Directory |
| `-f` / `--force` | اجبار در شرایط خاص (با احتیاط) |

> تاریخچهٔ قبلی هنوز ممکن است حاوی Secret باشد. برای پاک‌سازی تاریخچه به ابزارهایی مثل `git filter-repo` نیاز است (فصل امنیت/عیب‌یابی). فوراً Secret را Rotate کنید.

---

## ۱۴.۶ `.gitattributes` — رفتار مسیرها

فایل `.gitattributes` در ریشه (یا زیرپوشه) Attribute (ویژگی) مسیرها را تعریف می‌کند:

```gitattributes
* text=auto eol=lf

*.sh text eol=lf
*.bat text eol=crlf
*.png binary
*.jpg binary

docs/generated/** linguist-generated=true
vendor/** linguist-vendored=true

secret-export-dir/** export-ignore

database.xml merge=ours
```

### End of Line (پایان خط)

| Attribute | معنی |
|-----------|------|
| `text` | فعال بودن تبدیل نرمال‌سازی متن |
| `text=auto` | Git تشخیص می‌دهد متن است یا نه |
| `eol=lf` / `eol=crlf` | پایان خط هنگام Checkout |
| `binary` | معادل `-text -diff`؛ بدون تبدیل EOL |

روی تیم‌های چندسیستمی (Windows/macOS/Linux)، تعیین صریح `eol` برای Scriptها از Conflict و «کل فایل تغییر کرده» جلوگیری می‌کند. تنظیم مرتبط: `core.autocrlf` — ترجیحاً سیاست را در `.gitattributes` متمرکز کنید تا برای همه یکسان باشد.

### Diff، Merge و Export

| Attribute | کاربرد |
|-----------|--------|
| `-diff` یا `binary` | Diff متنی نشان نده |
| `diff=csharp` (نمونه) | Driver سفارشی Diff |
| `merge=ours` | در Conflict، نسخهٔ Branch فعلی را ترجیح بده (با درک عواقب) |
| `merge=union` | ادغام خط‌محور ساده |
| `export-ignore` | در `git archive` این مسیرها نیایند |

### GitHub Linguist (زبان‌شناسی آماری)

برای آمار زبان در GitHub:

| Attribute | اثر |
|-----------|-----|
| `linguist-vendored=true` | به‌عنوان Vendor شمرده می‌شود |
| `linguist-generated=true` | تولیدشده؛ از آمار زبان کم می‌شود |
| `linguist-detectable=false` | از تشخیص زبان خارج می‌شود |
| `linguist-language=Java` | اجبار زبان |

بعد از تغییر Attributes روی فایل‌های موجود، گاهی نیاز به نرمال‌سازی دوباره است:

```bash
git add --renormalize .
git status
```

---

## ۱۴.۷ Git LFS — چه زمانی و چگونه؟

Git برای Snapshotهای متنی و فایل‌های نسبتاً کوچک طراحی شده است. فایل‌های بزرگ یا باینری پرتغییر (ویدیو، مدل ML، PSD، آرشیوهای چندده‌مگابایتی) باعث می‌شوند:

- Clone و Fetch کند و حجیم شود؛
- Delta Compression ضعیف عمل کند؛
- تاریخچهٔ Repo برای همیشه سنگین بماند.

**Git LFS (Large File Storage)** فایل بزرگ را با یک Pointer File (فایل اشاره‌گر متنی کوچک) در Git جایگزین می‌کند و محتوای واقعی را در LFS Store روی Remote نگه می‌دارد.

### نصب و فعال‌سازی

```bash
# نصب بستهٔ git-lfs روی سیستم (بسته به OS)
git lfs install
```

`git lfs install` Hookهای لازم را در Repo/ماشین تنظیم می‌کند.

### Track کردن الگوها

```bash
git lfs track "*.psd"
git lfs track "*.mp4"
git lfs track "datasets/**/*.bin"
```

این فرمان معمولاً `.gitattributes` را به‌روز می‌کند؛ آن را Commit کنید:

```bash
git add .gitattributes
git add design/hero.psd
git commit -m "Track PSD files with Git LFS"
git push origin main
```

مشاهدهٔ الگوهای Trackشده:

```bash
git lfs track
git lfs ls-files
```

### Pointer از نظر مفهومی

به‌جای باینری کامل، چیزی شبیه این در Git ذخیره می‌شود:

```text
version https://git-lfs.github.com/spec/v1
oid sha256:4d7a89a0...
size 13264591
```

هنگام Checkout، Git LFS (اگر نصب و پیکربندی شده باشد) محتوای واقعی را دانلود و جایگزین می‌کند. اگر LFS نباشد، ممکن است فقط Pointer را ببینید — علامت هشدار کلاسیک «فایل عجیب متنی به‌جای تصویر».

| فرمان | کاربرد |
|-------|--------|
| `git lfs track` | افزودن Pattern به Attributes |
| `git lfs untrack "*.psd"` | برداشتن Pattern |
| `git lfs ls-files` | فهرست فایل‌های LFS در Commit فعلی |
| `git lfs pull` / `fetch` | دریافت Objectهای LFS |
| `git lfs migrate` | مهاجرت تاریخچهٔ موجود به LFS (پیشرفته؛ روی تیم هماهنگ کنید) |

محدودیت‌ها: Host (میزبان) باید LFS را پشتیبانی و سهمیه داشته باشد؛ Clone بدون LFS ناقص است؛ بازنویسی تاریخچه برای مهاجرت قدیمی‌ها هزینهٔ تیمی دارد.

---

## ۱۴.۸ اشتباهات رایج

1. **اضافه کردن Pattern بعد از Commit فایل** — Ignore اثر ندارد تا `git rm --cached`.
2. **Ignore کردن کل پوشه و انتظار `!file`** — Negation برای فایل داخل پوشهٔ کاملاً Ignored کافی نیست.
3. **Commit کردن `.env` و تکیه به Ignore بعدی** — Secret در تاریخچه می‌ماند.
4. **اتکا فقط به `core.autocrlf` بدون Attributes** — رفتار بین Developerها ناهماهنگ می‌شود.
5. **گذاشتن باینری بزرگ بدون LFS** — Repo برای همیشه سنگین می‌شود.
6. **Commit نکردن `.gitattributes` بعد از `git lfs track`** — بقیهٔ تیم همان Pattern را ندارند.
7. **فرض اینکه `export-ignore` یعنی از Repo حذف شده** — فقط روی `git archive` اثر دارد.

---

## ۱۴.۹ چک‌لیست پایان فصل

- [ ] یک `.gitignore` با `*`، `**/`، `/` ریشه و `!` می‌نویسم.
- [ ] `core.excludesFile` سراسری را برای فایل‌های IDE ماشین خودم تنظیم می‌کنم.
- [ ] با `git check-ignore -v` منبع Ignore یک مسیر را پیدا می‌کنم.
- [ ] فایل Trackشده را با `git rm --cached` از Index خارج و Ignore می‌کنم.
- [ ] در `.gitattributes` حداقل `eol` و `binary` را تنظیم می‌کنم.
- [ ] می‌توانم توضیح دهم LFS چه چیزی در Git می‌گذارد و چه چیزی را بیرون نگه می‌دارد.

---

**قبلی:** [۱۳ — Tag، Release و Annotated Tag](13-tags-releases-and-notes.md) · **بعدی:** [۱۵ — cherry-pick، bisect و reflog](15-cherry-pick-bisect-and-reflog.md)
