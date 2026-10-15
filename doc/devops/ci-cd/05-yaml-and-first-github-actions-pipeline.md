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

# ۵. YAML و اولین Pipeline با GitHub Actions

این فصل اولین Workflow واقعی را می‌سازید. GitHub Actions مسیر تمرین مجموعه است؛ مفاهیم به Platformهای دیگر منتقل می‌شود.

**هدف یادگیری:** ساختار YAML یک Workflow را بخوانید و بنویسید؛ یک Pipeline روی `push` و `pull_request` سبز کنید؛ Actionهای `checkout` و `setup-node` را درست Pin کنید.

**پیش‌نیاز:** [فصل ۴ — آناتومی Pipeline](04-pipeline-anatomy-stages-jobs-runners-artifacts.md)؛ حساب GitHub و یک Repository.

**خروجی پایان فصل:** فایل `.github/workflows/ci.yml` در Repo آزمایشی دارید که Checkout، نصب وابستگی و Test را اجرا می‌کند و وضعیت سبز/قرمز در تب Actions دیده می‌شود.

**قبلی:** [فصل ۴ — آناتومی Pipeline](04-pipeline-anatomy-stages-jobs-runners-artifacts.md) | **بعدی:** [فصل ۶ — Build، Test، Lint و Quality Gate](06-build-test-lint-and-quality-gates.md)

---

## ۵.۱ YAML به اندازهٔ لازم (نه یک کتاب جدا)

YAML برای Workflow یعنی:

- تورفتگی با فاصله (معمولاً ۲ Space) معنا دارد؛ Tab مخلوط ممنوع؛
- `key: value` برای مقدار ساده؛
- `-` برای آیتم لیست؛
- `|` برای بلوک چندخطی.

مثال شکسته در برابر درست:

```yaml
# غلط: تورفتگی jobs زیر on نیست
on: push
jobs:
ci:
  runs-on: ubuntu-latest
```

```yaml
# درست
on: push
jobs:
  ci:
    runs-on: ubuntu-latest
```

اگر Workflow «syntax error» داد، اول تورفتگی و دوم نقل‌قول رشته‌هایی که `:` دارند را چک کنید.

رشته‌هایی که با `*` یا `{` شروع می‌شوند را در نقل‌قول بگذارید. برای `run:` چندخطی:

```yaml
- name: Run tests
  run: |
    npm ci
    npm test
```

---

## ۵.۲ محل فایل و نام‌گذاری

GitHub فقط این مسیر را می‌خواند:

```text
.github/workflows/*.yml
.github/workflows/*.yaml
```

قرارداد نام:

| فایل | نقش پیشنهادی |
|------|----------------|
| `ci.yml` | Lint + Test + Build روی PR و `main` |
| `cd.yml` یا `deploy.yml` | Deploy بعد از سبز بودن / Tag |
| `nightly.yml` | Cron سنگین |

یک فایل غول‌آسا برای همه چیز، Review را سخت می‌کند. دو Workflow کوچک بهتر از یک YAML ۲۰۰ خطی قاطی است — تا وقتی منطق مشترک را در [فصل ۱۰](10-caching-matrix-reusable-workflows.md) استخراج کنید.

---

## ۵.۳ اسکلت حداقل که کار می‌کند

فرض: پروژهٔ Node با `package-lock.json` و اسکریپت `"test"` در `package.json`.

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Node
        uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm

      - name: Install
        run: npm ci

      - name: Test
        run: npm test
```

چه اتفاقی می‌افتد:

1. `on` مشخص می‌کند Push به `main` یا هر Pull Request این Workflow را Trigger کند؛
2. `permissions` حداقل دسترسی Token را می‌دهد (اینجا فقط خواندن کد)؛
3. یک Job به نام `test` روی Ubuntu گیت‌هاب اجرا می‌شود؛
4. کد SHA همان رویداد Checkout می‌شود؛
5. Node 20 نصب می‌شود و کش npm در صورت امکان بازیابی می‌شود؛
6. `npm ci` از Lockfile نصب می‌کند؛ `npm test` باید Exit Code صفر بدهد.

برای Python معادل ذهنی: `actions/setup-python` + `pip install -r requirements.txt` + `pytest`. برای Go: `actions/setup-go` + `go test ./...`.

---

## ۵.۴ `on` را دقیق بفهمید

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
```

- اگر فقط `push` بدون `pull_request` باشد، Check روی PR از Fork/شاخه ممکن است ناقص دیده شود؛
- اگر `pull_request` به `main` باشد، هر به‌روزرسانی PR یک Run جدید می‌سازد؛
- `workflow_dispatch` دکمهٔ اجرای دستی در UI می‌آورد — برای تمرین عالی است.

```yaml
on:
  workflow_dispatch:
  push:
    branches: [main]
```

رویدادهای دیگر (Tag، Schedule، `workflow_call`) در [فصل ۸](08-triggers-branching-and-pull-request-checks.md) و ۱۰.

---

## ۵.۵ `uses` و Pin کردن نسخهٔ Action

`uses: actions/checkout@v4` یعنی Action رسمی Checkout نسخهٔ ۴. تگ عمده (`v4`) راحت است ولی برای حساسیت امنیتی بهتر است SHA کامل Pin شود:

```yaml
uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11 # v4.1.1
```

چرا مهم است: Action کد شخص/سازمان دیگری است که روی Runner شما اجرا می‌شود. `v4` می‌تواند جابه‌جا شود. عمق Supply Chain در [فصل ۱۷](17-security-supply-chain-oidc-and-secrets.md).

قانون شروع: از Actionهای رسمی `actions/*` با تگ عمده استفاده کنید؛ Action ناشناس را بدون خواندن README و تعداد ستاره/نگهدارنده نگذارید.

---

## ۵.۶ Context و Expression

GitHub Expressions داخل `${{ }}` هستند:

```yaml
- name: Print SHA
  run: echo "SHA=${GITHUB_SHA}"

- name: Conditional
  if: github.ref == 'refs/heads/main'
  run: echo "only on main"
```

Contextهای پرکاربرد:

| Context | نمونه |
|---------|--------|
| `github.sha` | SHAی Commit این Run |
| `github.ref` | `refs/heads/main` یا `refs/pull/12/merge` |
| `github.event_name` | `push`، `pull_request` |
| `secrets.NAME` | مقدار Secret (در لاگ Mask می‌شود) |
| `env.NAME` | متغیر محیط Job/Step |

هرگز `${{ secrets.X }}` را در `echo` نگذارید تا «تست» کنید؛ Mask کامل نیست اگر خودتان خردش کنید. جزئیات در [فصل ۷](07-secrets-variables-and-protected-environments.md).

---

## ۵.۷ چند Job و `needs`

```yaml
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm run lint

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm test
```

این دو Job موازی‌اند. تکرار Checkout عمدی است — Isolation فصل ۴. بهینه‌سازی تکراری بودن با Cache و Reusable در فصل ۱۰.

اگر Job سوم فقط بعد از هر دو:

```yaml
  build:
    needs: [lint, test]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm run build
```

---

## ۵.۸ مسیر دست‌به‌کیبورد (۱۰ دقیقه)

1. روی GitHub یک Repo خالی Private بسازید (مثلاً `cicd-lab`).
2. محلی:

```bash
mkdir cicd-lab && cd cicd-lab
git init
echo '{"name":"cicd-lab","scripts":{"test":"node -e \"console.log(\\\"ok\\\"); process.exit(0)\""}}' > package.json
echo "node_modules/" > .gitignore
mkdir -p .github/workflows
```

3. فایل `ci.yml` بخش ۵.۳ را بگذارید.
4. اگر Node واقعاً ندارید، همان اسکریپت `node -e` کافی است؛ یا `package.json` را با یک پروژهٔ واقعی عوض کنید.
5. Commit و Push به `main`.
6. تب **Actions** را باز کنید؛ Run باید سبز شود.
7. یک Branch بسازید، `package.json` را خراب کنید تا `test` با `process.exit(1)` قرمز شود، PR باز کنید و قرمز بودن Check را ببینید.

اگر Actions اجرا نشد:

- فایل زیر `.github/workflows/` است؟
- Actions برای Repo فعال است (Settings → Actions)؟
- Push به Remote رسیده؟

---

## ۵.۹ Windows و PowerShell

`runs-on: windows-latest` Shell پیش‌فرض PowerShell است. `&&` همیشه مثل Bash نیست. برای فرمان‌های قابل حمل، ترجیح دهید `bash` را صریح کنید یا از Actionهای Setup استفاده کنید.

روی `ubuntu-latest` زندگی روزمره ساده‌تر است مگر پروژه واقعاً ویندوزی است (مثلاً MSBuild).

---

## ۵.۱۰ اشتباهات اولین Workflow

| نشانه | علت شایع | رفع |
|--------|-----------|-----|
| YAML invalid | Tab یا `jobs` غلط | Validator، تورفتگی |
| `npm ci` fail | نبود Lockfile | `package-lock.json` را Commit کنید |
| Test محلی سبز، CI قرمز | نسخهٔ Node، OS، متغیر محیط | `setup-node` را با نسخهٔ محلی یکی کنید |
| هیچ Runی ساخته نشد | `on` با Branch نمی‌خواند | `workflow_dispatch` اضافه کنید |
| Checkout خالی | فراموش کردن `actions/checkout` | اولین Step |

---

## ۵.۱۱ از اینجا به بعد

Workflow شما هنوز Lint جدا، Artifact، Secret و Required Check ندارد. فصل ۶ کیفیت را به Jobها اضافه می‌کند بدون عوض کردن مدل ذهنی.

---

**جمع‌بندی:** Workflow یک YAML در `.github/workflows` است که به رویداد جواب می‌دهد، روی Runner اجرا می‌شود و موفقیت را از Exit Code می‌گیرد. اولین هدف «سبز شدن قابل تکرار» است نه کامل بودن CD.

**قبلی:** [فصل ۴ — آناتومی Pipeline](04-pipeline-anatomy-stages-jobs-runners-artifacts.md) | **بعدی:** [فصل ۶ — Build، Test، Lint و Quality Gate](06-build-test-lint-and-quality-gates.md)
