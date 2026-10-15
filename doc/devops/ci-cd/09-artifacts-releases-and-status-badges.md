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

# ۹. Artifact، Release و Status Badge

وقتی Test سبز شد، هنوز چیزی برای نصب روی سرور ندارید مگر خروجی Build را نگه دارید. این فصل Artifact را به Release وصل می‌کند و Badge را به‌عنوان سیگنال تیم نشان می‌دهد.

**هدف یادگیری:** Artifact را Upload/Download کنید؛ تفاوت Artifact موقت Actions با GitHub Release و Container Registry را بگویید؛ Badge وضعیت را در README بگذارید بدون افشای اطلاعات حساس.

**پیش‌نیاز:** [فصل ۸ — Trigger و Branching](08-triggers-branching-and-pull-request-checks.md)

**خروجی پایان فصل:** Job `build` یک Artifact نام‌گذاری‌شده با SHA می‌سازد؛ Job بعدی همان را Download می‌کند؛ می‌دانید Publish به Release چه زمانی مناسب است.

**قبلی:** [فصل ۸ — Trigger، Branching و Check](08-triggers-branching-and-pull-request-checks.md) | **بعدی:** [فصل ۱۰ — Cache، Matrix و Reusable Workflow](10-caching-matrix-reusable-workflows.md)

---

## ۹.۱ چرا Artifact را بین Job Pass کنیم؟

هر Job ماشین جدا است. اگر `build` پوشهٔ `dist/` بسازد و `deploy` Job دیگری باشد، `deploy` آن پوشه را ندارد مگر:

- دوباره Build کند (خطر Drift و اتلاف زمان)؛ یا
- Artifact Download کند (درست).

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-artifact@v4
        with:
          name: dist-${{ github.sha }}
          path: dist/
          if-no-files-found: error
          retention-days: 7

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: dist-${{ github.sha }}
          path: dist
      - run: ls -la dist
```

`if-no-files-found: error` جلوی سبز شدن Build خالی را می‌گیرد (مثلاً مسیر `dist` غلط).

---

## ۹.۲ نام‌گذاری و Retention

| الگو | خوب؟ | چرا |
|------|------|-----|
| `dist` | متوسط | در Runهای موازی ممکن است گیج شوید |
| `dist-${{ github.sha }}` | خوب | هویت Commit |
| `dist-latest` | بد برای Prod | Latest حرکت می‌کند |

Retention پیش‌فرض Artifactهای Actions محدود است (روز تا چند ده روز). برای Rollback ماه بعد، Actions Artifact کافی نیست. گزینه‌های ماندگار:

- GitHub Release / GitLab Package؛
- Object Storage نسخه‌دار (S3 با کلید SHA)؛
- Container Registry با Digest — [فصل ۱۱](11-docker-in-ci-images-and-registries.md).

---

## ۹.۳ Release یعنی قرارداد با انسان و ماشین

**GitHub Release** یک Tag + یادداشت + فایل‌های پیوست است. مناسب:

- باینری CLI؛
- Changelog عمومی؛
- منبع حقیقت «نسخهٔ ۱.۴.۰ یعنی این فایل‌ها».

نمونهٔ مفهومی روی Tag:

```yaml
on:
  push:
    tags: ["v*.*.*"]

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm run build
      - name: Upload release assets
        uses: softprops/action-gh-release@v2
        with:
          files: dist/**
```

Action سوم‌شخص را مثل هر وابستگی بسنجید (Pin به SHA در محیط حساس). جایگزین: `gh release create` با `GITHUB_TOKEN`.

Release را از PR نسازید. فقط از Tag روی Commitی که CI سبز بوده.

Versioning و Changelog در [فصل ۱۴](14-versioning-semver-and-changelog.md).

---

## ۹.۴ Checksum و اثبات هویت فایل

برای باینری عمومی، همراه فایل یک Checksum بگذارید:

```bash
sha256sum dist/app.zip > dist/app.zip.sha256
```

کاربر (یا اسکریپت نصب) Hash را مقایسه می‌کند. امضای رمزنگاری (Sigstore، Cosign) سطح Expert است — [فصل ۱۷](17-security-supply-chain-oidc-and-secrets.md). حداقلِ روزانه: Hash + HTTPS از منبع معتبر.

---

## ۹.۵ Badge وضعیت

در README:

```markdown
![CI](https://github.com/ORG/REPO/actions/workflows/ci.yml/badge.svg)
```

Badge می‌گوید آخرین Run روی Branch پیش‌فرض چه رنگی است — نه اینکه Production سالم است. برای Repo خصوصی، Badge ممکن است نیاز به دسترسی داشته باشد یا بی‌فایده باشد.

گمراه‌کننده:

- Badge سبز در حالی که Workflow فقط `echo hello` است؛
- چند Workflow و Badge فقط یکی از آن‌ها.

اگر صفحهٔ وضعیت محصول دارید (Statuspage)، آن را با Badge CI قاطی نکنید. CI = کد قابل Build؛ Status = خدمت زنده.

---

## ۹.۶ گزارش‌ها به‌عنوان Artifact

علاوه بر `dist/`:

- Coverage HTML؛
- نتایج Playwright؛
- SBOM (در فصل ۱۷).

این‌ها Deploy نمی‌شوند. Retention کوتاه کافی است. مواظب PII در اسکرین‌شات E2E باشید.

---

## ۹.۷ Promote همان Artifact

جریان سالم Staging → Prod:

```text
build یک‌بار روی SHA abc123 → artifact dist-abc123
deploy-staging دانلود dist-abc123
approve
deploy-prod دانلود dist-abc123   (نه rebuild)
```

اگر Prod دوباره `npm run build` کند، ممکن است npm Registry بسته‌ای را عوض کرده باشد (هرچند Lockfile کمک می‌کند) یا Flag کامپایلر فرق کند. Image با Digest این مشکل را تمیزتر حل می‌کند — فصل ۱۱.

---

## ۹.۸ محدودیت حجم و مسیر

Artifact خیلی بزرگ Pipeline را کند و گران می‌کند. `node_modules` را Artifact نکنید (Cache است). `.git` را Upload نکنید. مسیر را محدود کنید:

```yaml
path: |
  dist/
  !dist/**/*.map
```

Source map را اگر برای Debug Prod لازم است جدا و محافظت‌شده نگه دارید.

---

## ۹.۹ چک‌لیست

- [ ] Upload بعد از Build موفق با `if-no-files-found: error`؛
- [ ] Deploy از Download همان نام/SHA؛
- [ ] Retention متناسب با نیاز Rollback؛
- [ ] Release فقط از Tag؛
- [ ] Badge نمایندهٔ Workflow واقعی کیفیت است.

---

**جمع‌بندی:** Artifact پل بین Jobها و بین CI و CD است. Release قرارداد نسخه‌ای با انسان است. Cache و `node_modules` را به‌جای محصول نگذارید. Prod همان بایتی را بگیرد که Staging گرفته.

**قبلی:** [فصل ۸ — Trigger، Branching و Check](08-triggers-branching-and-pull-request-checks.md) | **بعدی:** [فصل ۱۰ — Cache، Matrix و Reusable Workflow](10-caching-matrix-reusable-workflows.md)
