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

# ۷. Branch، `switch` و `checkout`

Branch (شاخه) در Git یک **Pointer (اشاره‌گر)** سبک به یک Commit است، نه یک کپی جدا از فایل‌ها. با جابه‌جایی بین Branchها فقط `HEAD` و در نتیجه Working Tree (درخت کاری) به‌روز می‌شود. این فصل ساخت، فهرست، تغییر نام، حذف و سوئیچ ایمن را پوشش می‌دهد.

**پیش‌نیاز:** [فصل ۶ — `log`، `show`، `blame` و تاریخچه](06-log-show-blame-and-history.md)

**خروجی پایان فصل:** Branch بسازید/حذف کنید، با `git switch` جابه‌جا شوید، Detached HEAD را بشناسید، و بدانید چرا امروز `switch`/`restore` بر `checkout` ترجیح دارد.

---

**قبلی:** [۰۶ — تاریخچه](06-log-show-blame-and-history.md) | **بعدی:** [۰۸ — Merge و Conflict](08-merge-conflicts-and-strategies.md)

## ۱. Branch چیست؟

هر Branch فقط یک نام در `refs/heads/` است که به یک Commit Hash اشاره می‌کند. وقتی Commit جدید می‌سازید، Pointer همان Branch فعلی جلو می‌رود؛ تاریخچهٔ قبلی دست‌نخورده می‌ماند.

```text
main ─── C1 ─── C2 ─── C3   ← main اشاره به C3
                 \
                  C4        ← feature اشاره به C4
```

`HEAD` معمولاً به نام Branch اشاره می‌کند (مثلاً `ref: refs/heads/main`). اگر مستقیماً به یک Commit Hash بچسبد، حالت Detached HEAD دارید (بخش ۵).

## ۲. `git branch` — فهرست و مدیریت نام‌ها

```bash
git branch
git branch -a
git branch -v
git branch -vv
```

| Option | معنی |
|--------|------|
| بدون Option | فقط Branchهای محلی؛ `*` روی Branch فعلی |
| `-a` / `--all` | محلی + Remote-tracking (`remotes/origin/...`) |
| `-r` / `--remotes` | فقط Remote-tracking |
| `-v` / `--verbose` | آخرین Commit هر Branch (کوتاه) |
| `-vv` | مثل `-v` به‌علاوهٔ Upstream و فاصلهٔ Ahead/Behind |

ساخت Branch بدون سوئیچ:

```bash
git branch feature/login
git branch feature/login abc1234
```

| Option مدیریت | معنی | ایمنی |
|---------------|------|--------|
| `-d` / `--delete` | حذف اگر Merge شده باشد | امن‌تر؛ اگر Merge نشده باشد رد می‌کند |
| `-D` | حذف اجباری حتی بدون Merge | Commitهای فقط روی این Branch ممکن است «گم» شوند (هنوز در `reflog` هستند) |
| `-m` / `--move` | تغییر نام Branch فعلی یا `old new` | تاریخچهٔ Commit عوض نمی‌شود |
| `-M` | تغییر نام اجباری اگر نام مقصد وجود داشته باشد | خطر بازنویسی نام موجود |
| `-r` | فهرست Remote-tracking | فقط مشاهده |

```bash
git branch -d feature/done
git branch -D experiment-risky
git branch -m old-name new-name
```

> حذف Branch محلی، Branch روی Remote را پاک نمی‌کند. برای Remote بعداً `git push origin --delete <name>` (فصل ۹).

## ۳. `git switch` — جابه‌جایی مدرن

از Git ۲٫۲۳ به بعد، سوئیچ Branch با `git switch` و بازیابی فایل با `git restore` جدا شده‌اند تا اشتباه‌های `checkout` کمتر شود.

```bash
git switch main
git switch -c feature/api
git switch -
git switch --detach abc1234
```

| Option | معنی |
|--------|------|
| `-c <name>` / `--create` | ساخت Branch جدید از `HEAD` فعلی و سوئیچ به آن |
| `-C <name>` | ساخت/بازنویسی نام و سوئیچ (اگر از قبل باشد) |
| `--detach` | سوئیچ به Commit بدون اتصال به Branch (Detached HEAD) |
| `-` | بازگشت به Branch قبلی (مثل `cd -`) |
| `--guess` (پیش‌فرض) | اگر نام محلی نباشد، از `origin/<name>` حدس می‌زند |
| `--no-guess` | حدس نزن؛ فقط نام محلی دقیق |
| `-f` / `--force` | دور انداختن تغییرات محلی ناسازگار — **خطرناک** |

اگر تغییرات Uncommitted با فایل‌های مقصد تداخل داشته باشند، `switch` معمولاً رد می‌شود. یا Commit/Stash کنید، یا آگاهانه `--force` (با آگاهی از از‌دست‌رفتن کار).

## ۴. `git checkout` — میراث و سردرگمی

`checkout` هم سوئیچ Branch می‌کرد و هم فایل را از تاریخچه برمی‌گرداند:

```bash
git checkout -b feature/legacy    # معادل تقریبی switch -c
git checkout main
git checkout -- path/to/file      # بازیابی فایل — امروز: git restore
```

| کاربرد قدیمی | جایگزین پیشنهادی |
|--------------|-------------------|
| `checkout -b <name>` | `git switch -c <name>` |
| `checkout <branch>` | `git switch <branch>` |
| `checkout -- <file>` | `git restore <file>` |
| `checkout <commit> -- <file>` | `git restore --source=<commit> <file>` |
| `checkout --detach <commit>` | `git switch --detach <commit>` |

در این مجموعه برای سوئیچ از `switch` و برای بازگردانی فایل از `restore` استفاده کنید (جزئیات Undo در فصل ۱۱).

## ۵. Detached HEAD

وقتی `HEAD` مستقیماً به Commit اشاره کند (نه به نام Branch):

```bash
git switch --detach v1.2.0
git switch --detach abc1234
```

در این حالت اگر Commit کنید، Commit ساخته می‌شود ولی هیچ Branchی به آن اشاره ندارد؛ با سوئیچ بعدی ممکن است فقط از طریق `reflog` قابل یافتن باشد.

خروج ایمن:

```bash
git switch -c hotfix-from-tag    # Branch جدید روی همین Commit
# یا
git switch main                  # بدون نگه‌داشتن Commitهای یتیم
```

## ۶. قرارداد نام‌گذاری Branch

| الگو | مثال | کاربرد |
|------|------|--------|
| `feature/...` | `feature/auth-jwt` | قابلیت جدید |
| `fix/...` / `bugfix/...` | `fix/null-login` | رفع باگ |
| `hotfix/...` | `hotfix/payment-500` | اصلاح فوری روی Production |
| `chore/...` / `docs/...` | `docs/api-readme` | نگهداری، مستند |
| `release/...` | `release/2.1` | آماده‌سازی نسخه |

از فاصله، کاراکترهای عجیب و نام‌های مبهم مثل `test` یا `tmp` برای کار ماندگار پرهیز کنید. یک تیم باید یک قرارداد واحد داشته باشد.

## ۷. جریان عملی روزمره

```bash
git switch main
git pull --ff-only          # فصل ۹
git switch -c feature/report
# ... ویرایش، add، commit ...
git switch main
git branch -d feature/report   # بعد از Merge موفق
```

دیدن ارتباط با Upstream:

```bash
git branch -vv
```

خروجی نمونه: `feature/api  a1b2c3d [origin/feature/api: ahead 1] Add endpoint`

## ۸. اشتباهات رایج

1. **حذف با `-D` بدون بررسی** — Commitهای Merge‌نشده را از دست می‌دهید (قابل نجات با `reflog`، ولی سخت‌تر).
2. **Commit در Detached HEAD و سوئیچ فوری** — کار «یتیم» می‌شود؛ اول `switch -c` بزنید.
3. **`checkout -- file` به‌جای سوئیچ** — سهواً تغییرات فایل را دور می‌ریزید.
4. **فکر کردن که Branch کپی کامل Repo است** — فقط Pointer است؛ فضای دیسک تقریباً یکسان می‌ماند.
5. **نام‌گذاری نامنظم** — پیدا کردن و پاک‌سازی Branchها سخت می‌شود.

## ۹. چک‌لیست پایان فصل

- [ ] می‌دانم Branch فقط Pointer به Commit است.
- [ ] با `git branch -vv` وضعیت محلی و Upstream را می‌خوانم.
- [ ] Branch را با `switch -c` می‌سازم و با `switch` جابه‌جا می‌شوم.
- [ ] تفاوت `-d` و `-D` را می‌دانم.
- [ ] Detached HEAD را تشخیص می‌دهم و در صورت نیاز Branch از آن می‌سازم.
- [ ] به‌جای `checkout` برای فایل، `restore` را در نظر می‌گیرم.

---

**قبلی:** [۰۶ — تاریخچه](06-log-show-blame-and-history.md) | **بعدی:** [۰۸ — Merge و Conflict](08-merge-conflicts-and-strategies.md)
