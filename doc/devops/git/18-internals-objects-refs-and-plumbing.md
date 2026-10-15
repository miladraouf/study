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

# ۱۸. داخلی‌ها: Object، Ref و Plumbing

**هدف یادگیری:** مدل Object (شیء) Git — Blob، Tree، Commit، Tag — را بفهمید؛ با فرمان‌های Plumbing (لوله‌کشی) پایه کار کنید؛ Refها و Reachability (دسترس‌پذیری) را بشناسید؛ و نقش `git gc` / `git fsck` را در نگهداری Repository بدانید.

**پیش‌نیاز:** [فصل ۱۷ — Hook، CI و اتوماسیون](17-hooks-ci-and-automation.md)؛ آشنایی با Commit، Branch، Tag و Hash.

**خروجی پایان فصل:** نوع Object یک Hash را با `cat-file` تشخیص می‌دهید؛ درخت یک Commit را با `ls-tree` می‌بینید؛ تفاوت Porcelain و Plumbing را توضیح می‌دهید؛ با احتیاط از `update-ref` می‌خوانید و می‌دانید Reflog چگونه از فاجعه نجات می‌دهد.

**قبلی:** [۱۷ — Hook، CI و اتوماسیون](17-hooks-ci-and-automation.md) · **بعدی:** [۱۹ — امنیت، Signing و گردش‌کار تیمی](19-security-signing-and-team-workflows.md)

---

## ۱۸.۱ Git از بالا: Snapshot + DAG

Git تاریخچه را **Directed Acyclic Graph (گراف جهت‌دار بدون حلقه)** از Commitها نگه می‌دارد. هر Commit به Tree (درخت Snapshot) و Parent(های) قبلی اشاره می‌کند. Branch و Tag فقط **Ref (اشاره)** به یک Commit یا Tag Object هستند.

چهار نوع Object اصلی:

| نوع | نقش | محتوای خلاصه |
|-----|-----|--------------|
| Blob | محتوای فایل | بایت‌های خام فایل |
| Tree | Directory | لیست `(mode, name, hash)` |
| Commit | Snapshot + متادیتا | Tree، Parent، Author، Committer، پیام |
| Tag | برچسب Annotated | Object هدف، Tagger، پیام، (امضا) |

همهٔ Objectها با **Hash (چکیده)** شناسایی می‌شوند — معمولاً SHA-1؛ در Repoهای جدیدتر گزینهٔ SHA-256 (`objectFormat`) وجود دارد.

---

## ۱۸.۲ SHA-1 و SHA-256

| الگوریتم | طول Hash نمایشی | وضعیت |
|----------|-----------------|--------|
| SHA-1 | 40 کاراکتر hex | پیش‌فرض تاریخی؛ هنوز غالب |
| SHA-256 | 64 کاراکتر hex | برای مقاومت بلندمدت؛ سازگاری ابزارها را چک کنید |

Hash = `hash( type + " " + size + "\0" + content )` — بنابراین نوع و اندازه در Hash نقش دارند. Object یک‌بار نوشته می‌شود و **Immutable (تغییرناپذیر)** است؛ «تغییر» یعنی Object جدید با Hash جدید.

---

## ۱۸.۳ ذخیره‌سازی — `.git/objects`

Objectها در `.git/objects/` به‌صورت:

```text
.git/objects/ab/cdef1234...
```

پوشهٔ دو کاراکتر اول + بقیهٔ Hash. فشرده با zlib. Packfileها در `.git/objects/pack/` برای کارایی.

---

## ۱۸.۴ `git cat-file` — خواندن Object

```bash
git cat-file -t HEAD
git cat-file -p HEAD
git cat-file -s HEAD
git cat-file blob HEAD:README.md
```

| Option | معنی |
|--------|------|
| `-t` | نوع: blob، tree، commit، tag |
| `-p` | pretty-print محتوا |
| `-s` | اندازه |
| `blob <object>` | محتوای Blob |

مثال خروجی Commit:

```text
tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904
parent 1a2b3c4d5e6f7890abcdef1234567890abcdef12
author Name <email> 1690000000 +0330
committer Name <email> 1690000001 +0330

Initial commit message
```

---

## ۱۸.۵ `git hash-object` — ساخت Hash بدون Commit

```bash
echo "hello" | git hash-object -t blob --stdin
git hash-object -w myfile.txt
```

| Option | معنی |
|--------|------|
| `-t blob` | نوع (معمولاً blob) |
| `-w` | نوشتن در Object Database |
| `--stdin` | خواندن از ورودی استاندارد |
| `-f` | فرمت (برای برخی انواع) |

`-w` بدون Ref جدید، Object **Unreachable (غیرقابل‌دسترس)** می‌سازد تا `gc` آن را حذف کند — برای آزمایش مفید است.

---

## ۱۸.۶ `git ls-tree` — محتوای Tree

```bash
git ls-tree HEAD
git ls-tree -r HEAD
git ls-tree HEAD src/
git ls-tree HEAD:src
```

| Option | معنی |
|--------|------|
| `-r` | بازگشتی |
| `-l` | اندازه |
| `-t` | Treeها را هم مثل Directory نشان بده |
| `-d` | فقط Directory (tree) |
| `HEAD:path` | Tree در مسیر داخل Commit |

خروجی نمونه:

```text
100644 blob a1b2c3... README.md
040000 tree d4e5f6... src
100755 blob 789abc... scripts/run.sh
```

Mode: `100644` فایل عادی، `100755` اجرایی، `040000` پوشه (tree)، `120000` symlink.

---

## ۱۸.۷ `git rev-parse` — تبدیل Ref به Hash

```bash
git rev-parse HEAD
git rev-parse main~3
git rev-parse v1.0.0^{commit}
git rev-parse --symbolic-full-name HEAD
git rev-parse --is-inside-work-tree
```

| Option / عبارت | معنی |
|----------------|------|
| `^{commit}` | اگر Annotated Tag است، Commit زیرین |
| `^{tree}` | Tree مربوط |
| `~n` | nامین Parent خطی |
| `^n` | nامین Parent در Merge |
| `--verify` | خطا اگر Ref نامعتبر |
| `--short` | Hash کوتاه |

---

## ۱۸.۸ Refها — heads، tags، remotes

Ref فایل یا رکورد متنی است که به Object اشاره می‌کند:

| مسیر | معنی |
|------|------|
| `.git/refs/heads/main` | نوک Branch محلی |
| `.git/refs/tags/v1.0.0` | Tag |
| `.git/refs/remotes/origin/main` | آخرین Fetch از Remote |
| `.git/HEAD` | Ref فعلی (مثلاً `ref: refs/heads/main`) |
| `.git/packed-refs` | Refهای فشرده برای کارایی |

```bash
cat .git/HEAD
cat .git/refs/heads/main
git show-ref
git show-ref --heads --tags
```

### `packed-refs`

پس از تعداد زیاد Ref یا `git gc`، Refها در یک فایل Pack می‌شوند. Git خودکار Merge می‌کند؛ دستی ویرایش نکنید.

---

## ۱۸.۹ `git update-ref` — تغییر Ref (با احتیاط)

Plumbing برای جابه‌جایی اشاره — معادل بخشی از `branch` / `commit` / `reset`:

```bash
# فقط مطالعه — روی Repo آزمایشی
git update-ref refs/heads/experiment abcdef1234567890...
git update-ref -d refs/heads/experiment
```

| Option | معنی |
|--------|------|
| `-m <reason>` | دلیل در Reflog |
| `-d` | حذف Ref |
| `<oldvalue>` | Compare-and-swap ایمن — فقط اگر Ref فعلی همان باشد |

> بدون `-m` و بدون oldvalue، Reflog ممکن است ثبت نشود. روی Branch مشترک یا Production **دستکاری مستقیم update-ref توصیه نمی‌شود** — از Porcelain استفاده کنید. برای بازیابی، `reflog` + `reset` امن‌تر است.

---

## ۱۸.۱۰ Reachability و Garbage Collection

Object **Reachable** است اگر از یک Ref (Branch، Tag، Remote-tracking) یا Reflog قابل رسیدن باشد.

```bash
git gc
git gc --prune=now --aggressive
```

| فرمان | نقش |
|-------|-----|
| `git gc` | Pack کردن Objectها، حذف Unreachable قدیمی |
| `git prune` | حذف Objectهای Unreachable |
| `git repack` | بازسازی Packfileها |

Config:

```bash
git config gc.auto
git config gc.pruneExpire
```

بعد از `reset --hard` یا Rebase، Commitهای بدون Ref ممکن است مدتی از Reflog Reachable بمانند — سپس `gc` پاک می‌کند. **قبل از gc** اگر شک دارید، `reflog` و Branch نجات بسازید.

---

## ۱۸.۱۱ `git fsck` — یکپارچگی Repository

```bash
git fsck
git fsck --full
git fsck --lost-found
git fsck --no-reflogs
```

| Option | معنی |
|--------|------|
| `--full` | بررسی عمیق‌تر |
| `--lost-found` | Commit/Blob آویزان را در `.git/lost-found/` می‌گذارد |
| `--no-reflogs` | Reflog را در Reachability لحاظ نکن |

پیام‌های `dangling commit` یعنی Commit بدون Ref — گاهی همان «گم‌شدهٔ» قابل بازیابی. `missing blob` یا `broken link` نشانهٔ خرابی جدی است.

---

## ۱۸.۱۲ Porcelain در برابر Plumbing

| Porcelain (ظرف چینی — رابط کاربر) | Plumbing (لوله‌کشی — موتور) |
|-----------------------------------|------------------------------|
| `git status`، `git commit`، `git log` | `git update-index`، `git write-tree`، `git commit-tree` |
| خروجی انسان‌محور | خروجی ماشین‌محور |
| برای کار روزمره | برای ابزار، اسکریپت، درک داخلی |

ساخت Commit دستی (فقط آموزشی):

```bash
echo "Manual tree content" > manual.txt
git add manual.txt
tree_hash=$(git write-tree)
commit_hash=$(git commit-tree "$tree_hash" -p HEAD -m "Manual commit via plumbing")
git update-ref refs/heads/plumbing-demo "$commit_hash"
```

این مسیر همان کاری را می‌کند که `git commit` — با درک دقیق‌تر لایه‌ها.

---

## ۱۸.۱۳ Index (Staging) — لایهٔ میانی

Index نقشهٔ `(path → blob hash + mode + stat)` است — `.git/index`. Porcelain:

```bash
git add
git restore --staged
```

Plumbing:

```bash
git update-index --add manual.txt
git ls-files -s
git read-tree HEAD
```

برای Expert، Index همان «درخت پیشنهادی Commit بعدی» است.

---

## ۱۸.۱۴ مدل ذهنی یک `git commit` از داخل

1. Working Tree → `git add` → Index به‌روز می‌شود.
2. `git write-tree` از Index یک **Tree** می‌سازد.
3. `git commit-tree` با Parent و پیام یک **Commit** می‌سازد.
4. `git update-ref` نوک Branch را به Commit جدید می‌برد.
5. Reflog (برای HEAD و Branch) ورودی جدید می‌گیرد.

هیچ‌کدام فایل را «ویرایش» نمی‌کند — فقط Object و Ref جدید.

---

## ۱۸.۱۵ اشتباهات رایج

1. **فرض اینکه Branch محتوا را نگه می‌دارد** — Branch فقط Ref است؛ محتوا در Commit/Tree/Blob است.
2. **`update-ref` روی `main` بدون Reflog backup** — بازیابی سخت.
3. **اجرای `git gc --prune=now` بلافاصله بعد از اشتباه** — Commitهای Unreachable از Reflog هم زودتر می‌روند.
4. **ویرایش دستی `.git/packed-refs`** — Ref خراب.
5. **اشتباه گرفتن Hash کوتاه** — در Repo بزرگ ممکن است Ambiguous باشد؛ `--verify` یا Hash کامل.
6. **انتظار تغییر Object موجود** — Immutable؛ Rebase یعنی Commit جدید.
7. **نادیده گرفتن `^{commit}` روی Annotated Tag** — `rev-parse` روی Tag ≠ Commit.

---

## ۱۸.۱۶ چک‌لیست پایان فصل

- [ ] چهار نوع Object و نقش هر کدام را توضیح می‌دهم.
- [ ] با `git cat-file -t -p` نوع و محتوای یک Hash را می‌خوانم.
- [ ] با `git ls-tree -r HEAD` ساختار Tree یک Commit را می‌بینم.
- [ ] `git rev-parse` را برای Ref نسبی و `^{commit}` استفاده می‌کنم.
- [ ] تفاوت `refs/heads`، `refs/tags` و `refs/remotes` را می‌دانم.
- [ ] Reachability، `git gc` و `git fsck --lost-found` را در یک سناریوی بازیابی به‌کار می‌برم.
- [ ] تفاوت Porcelain و Plumbing را با یک مثال `commit-tree` بیان می‌کنم.

---

**قبلی:** [۱۷ — Hook، CI و اتوماسیون](17-hooks-ci-and-automation.md) · **بعدی:** [۱۹ — امنیت، Signing و گردش‌کار تیمی](19-security-signing-and-team-workflows.md)
