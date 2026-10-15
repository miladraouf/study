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

# ۱۰. Cache، Matrix و Reusable Workflow

وقتی Workflow روزانه کار می‌کند، سه درد ظاهر می‌شود: کندی نصب وابستگی، تکرار تست روی چند نسخه، و کپی‌پیست YAML بین Repoها. این فصل هر سه را جدا می‌کند.

**هدف یادگیری:** Cache را طوری کلید بزنید که نتیجهٔ Build را غلط نکند؛ Matrix را برای نسخه‌های Runtime به کار ببرید؛ Workflow قابل‌فراخوانی بنویسید تا تکرار کم شود.

**پیش‌نیاز:** [فصل ۹ — Artifact و Release](09-artifacts-releases-and-status-badges.md)

**خروجی پایان فصل:** `setup-node` با `cache: npm` یا `actions/cache` دستی دارید؛ یک Job ماتریس Node 18/20؛ و می‌دانید `workflow_call` چه چیزی را باید پارامتر بگیرد.

**قبلی:** [فصل ۹ — Artifact، Release و Status Badge](09-artifacts-releases-and-status-badges.md) | **بعدی:** [فصل ۱۱ — Docker در CI](11-docker-in-ci-images-and-registries.md)

---

## ۱۰.۱ Cache: شتاب، نه منبع حقیقت

یادآوری از [فصل ۴](04-pipeline-anatomy-stages-jobs-runners-artifacts.md): اگر Cache نباشد، Build باید همچنان درست باشد — فقط کندتر.

در Node، `setup-node` کش npm را بر اساس Lockfile می‌سازد:

```yaml
- uses: actions/setup-node@v4
  with:
    node-version: "20"
    cache: npm
```

کش دستی وقتی ابزار Setup ندارد:

```yaml
- uses: actions/cache@v4
  with:
    path: ~/.cache/pip
    key: ${{ runner.os }}-pip-${{ hashFiles('requirements.txt') }}
    restore-keys: |
      ${{ runner.os }}-pip-
```

`key` دقیق = همان وابستگی‌ها. `restore-keys` پیشوندی = نزدیک‌ترین کش (ممکن است ناقص باشد؛ نصب بقیه را تکمیل می‌کند).

دام‌ها:

| دام | نتیجه |
|-----|--------|
| کلید فقط `linux-deps` بدون Hash | وابستگی عوض می‌شود ولی کش کهنه می‌ماند |
| کش کردن `dist/` | Artifact غلط به‌عنوان Cache |
| کش روی Self-hosted بدون جداسازی Repo | آلودگی بین پروژه |
| اعتماد به کش برای تست بدون نصب مجدد | فایل ناقص، تست دروغین سبز |

بعد از تغییر Lockfile باید انتظار Cache miss داشته باشید؛ این سالم است.

---

## ۱۰.۲ چه چیزی را Cache کنیم؟

| مناسب | نامناسب |
|--------|----------|
| دانلود npm/pip/Maven/Go pkg | خروجی Build محصول |
| لایه‌های Docker (با دقت) — فصل ۱۱ | Secret و `.env` |
| Cache کامپایلر (ccache) با کلید Compiler+سورس | Workspace کثیف Self-hosted به‌جای سیاست |

GitHub محدودیت اندازهٔ Cache دارد؛ LRU حذف می‌کند. کش بزرگ بی‌فایده را ذخیره نکنید.

---

## ۱۰.۳ Matrix: یک Job، چند بعد

```yaml
jobs:
  unit:
    strategy:
      fail-fast: false
      matrix:
        node: ["20", "22"]
        os: [ubuntu-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node }}
          cache: npm
      - run: npm ci
      - run: npm test
```

`fail-fast: false` همهٔ سلول‌ها را نشان می‌دهد. هزینه = ضرب ابعاد. ماتریس ۳ OS × ۴ نسخهٔ Node = ۱۲ ماشین؛ روی هر PR گران است.

الگوی بالغ:

- روی PR: یک نسخهٔ «اصلی» (همان Production)؛
- nightly یا `main`: ماتریس کامل.

`include` / `exclude` برای سلول خاص:

```yaml
matrix:
  node: ["20", "22"]
  include:
    - node: "22"
      experimental: true
```

سپس `continue-on-error: ${{ matrix.experimental }}` تا نسخهٔ آینده اطلاع بدهد ولی Merge را نبندد.

نام Check ماتریس در Branch protection چندتاست؛ الگوی `ci-success` فصل ۸ اینجا خیلی مفید است.

---

## ۱۰.۴ Reusable Workflow (`workflow_call`)

فایل `.github/workflows/reusable-npm-ci.yml`:

```yaml
name: reusable-npm-ci

on:
  workflow_call:
    inputs:
      node-version:
        type: string
        default: "20"
    secrets:
      optional_token:
        required: false

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ inputs.node-version }}
          cache: npm
      - run: npm ci
      - run: npm test
```

فراخوان از `ci.yml`:

```yaml
jobs:
  call-ci:
    uses: ./.github/workflows/reusable-npm-ci.yml
    with:
      node-version: "20"
```

بین Repoها:

```yaml
uses: my-org/actions/.github/workflows/reusable-npm-ci.yml@v1
```

Pin به Tag/SHA. تغییر `v1` همهٔ مصرف‌کننده‌ها را تحت تأثیر می‌دهد — SemVer برای خود Pipeline.

محدودیت‌ها: تو در توی `workflow_call` سقف دارد؛ برخی Contextها در callee فرق می‌کنند. Composite Action (یک Step چندمرحله‌ای) برای Checkout+Setup کوچک‌تر از Workflow کامل است.

```yaml
# .github/actions/setup-node-ci/action.yml
name: setup-node-ci
runs:
  using: composite
  steps:
    - uses: actions/setup-node@v4
      with:
        node-version: "20"
        cache: npm
    - run: npm ci
      shell: bash
```

استفاده: `uses: ./.github/actions/setup-node-ci`.

انتخاب:

| نیاز | ابزار |
|------|--------|
| چند Step تکراری داخل Job | Composite Action |
| کل Job/گراف تکراری | `workflow_call` |
| منطق پیچیدهٔ چندزبانه | اسکریپت در `scripts/ci/` + یک `run` |

---

## ۱۰.۵ DRY در برابر خوانایی

کپی سه خط `checkout` + `setup-node` بین دو Job بهتر از Abstraction مبهم است. وقتی چهار Repo همان قالب را دارند، Reusable ارزش پیدا می‌کند. YAML صددرصد DRY لزوماً قابل‌نگهداری نیست.

---

## ۱۰.۶ خروجی Job (`outputs`) برای اتصال نرم

```yaml
jobs:
  version:
    runs-on: ubuntu-latest
    outputs:
      tag: ${{ steps.v.outputs.tag }}
    steps:
      - id: v
        run: echo "tag=v0.0.0-${GITHUB_SHA::7}" >> "$GITHUB_OUTPUT"

  build:
    needs: version
    runs-on: ubuntu-latest
    steps:
      - run: echo "building ${{ needs.version.outputs.tag }}"
```

برای عبور فایل بزرگ از Output استفاده نکنید؛ Artifact است.

---

## ۱۰.۷ Service در Matrix

هر سلول ماتریس می‌تواند Service Container خودش را داشته باشد. هزینه و تداخل Port روی یک Runner معمولاً مسئله نیست چون Job جدا است. روی Self-hosted با Runner مشترک، Port ثابت Postgres ممکن است تصادم کند — از Dynamic یا Isolation استفاده کنید.

---

## ۱۰.۸ چک‌لیست

- [ ] Cache key شامل Hash Lockfile و OS است؛
- [ ] نبود Cache تست را خراب نمی‌کند؛
- [ ] Matrix PR کوچک است؛ ماتریس کامل روی مسیر گران‌تر؛
- [ ] Reusable نسخه‌دار است اگر بین Repo باشد؛
- [ ] یک Job جمع‌کننده برای Required Check دارید.

---

**جمع‌بندی:** Cache زمان می‌خرد اگر کلید درست باشد. Matrix ابعاد واقعیت Runtime را می‌سنجد اگر هزینه را بپذیرید. Reusable تکرار سیاست را کم می‌کند اگر نسخه و ورودی‌هایش صریح باشند.

**قبلی:** [فصل ۹ — Artifact، Release و Status Badge](09-artifacts-releases-and-status-badges.md) | **بعدی:** [فصل ۱۱ — Docker در CI](11-docker-in-ci-images-and-registries.md)
