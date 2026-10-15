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

# ۸. Trigger، Branching و Check روی Pull Request

Pipeline درست روی رویداد غلط، یا بی‌فایده است یا Production را از Branch آزمایشی آتش می‌زند. این فصل Triggerها را به استراتژی Branch وصل می‌کند.

**هدف یادگیری:** رویدادهای `push`، `pull_request`، Tag و Schedule را انتخاب کنید؛ سه استراتژی رایج Branch را با CI سازگار کنید؛ Required Check و Ruleset را به Merge ببندید.

**پیش‌نیاز:** [فصل ۷ — Secret و Environment](07-secrets-variables-and-protected-environments.md)

**خروجی پایان فصل:** می‌توانید بگویید هر Workflow روی کدام رویداد و کدام Branch باید اجرا شود، و چرا Deploy از PR مستقیم به Prod ممنوع است.

**قبلی:** [فصل ۷ — Secret، Variable و Environment](07-secrets-variables-and-protected-environments.md) | **بعدی:** [فصل ۹ — Artifact، Release و Status Badge](09-artifacts-releases-and-status-badges.md)

---

## ۸.۱ رویداد، فیلتر مسیر و شاخه

```yaml
on:
  push:
    branches: [main]
    paths:
      - "src/**"
      - "package.json"
      - "package-lock.json"
      - ".github/workflows/ci.yml"
  pull_request:
    paths:
      - "src/**"
      - "package.json"
      - "package-lock.json"
      - ".github/workflows/**"
```

`paths` جلوی اجرای بیهوده وقتی فقط README عوض شده را می‌گیرد. دام: فراموش کردن خود YAML در `paths` یعنی تغییر Workflow روی PR تست نمی‌شود.

`paths-ignore` برای مستندات:

```yaml
on:
  pull_request:
    paths-ignore:
      - "docs/**"
      - "**/*.md"
```

اگر Docs هم سایت Build می‌شود، این Ignore غلط است.

---

## ۸.۲ `pull_request` چه SHAای را تست می‌کند؟

روی `pull_request`، GitHub معمولاً یک Merge Commit موقت (`refs/pull/N/merge`) Checkout می‌کند: یعنی کد Branch شما **ادغام‌شده با پایه**. این خوب است چون تعارض پنهان را زود نشان می‌دهد.

روی `push` به Branch فیچر، فقط همان Branch است بدون Merge با `main`. برای Check Merge، `pull_request` منبع حقیقت بهتری است.

`pull_request_target` را بدون مطالعهٔ امنیتی روشن نکنید — [فصل ۷](07-secrets-variables-and-protected-environments.md) و ۱۷.

---

## ۸.۳ سه استراتژی Branch و اثر روی CI

### Trunk-Based (پیشنهادی برای CI قوی)

- عمر Branch کوتاه (ساعت تا حداکثر یکی‌دو روز)؛
- ادغام مکرر به `main`؛
- Feature Flag برای کارهای ناتمام؛
- CI: همهٔ PRها به `main`؛ CD از `main`.

### GitHub Flow

- Branch از `main`، PR، Review، Merge، Deploy؛
- شبیه Trunk با تأکید روی PR؛
- CI روی PR؛ Deploy روی Merge به `main`.

### Git Flow کلاسیک

- `develop` + `main` + `release/*` + `hotfix/*`؛
- برای Releaseهای نسخه‌ای با تاریخ ثابت هنوز دیده می‌شود؛
- هزینه: دو Pipeline، Drift بین `develop` و `main`، ادغام دیر.

| استراتژی | Trigger CI | Trigger Deploy Prod |
|-----------|------------|---------------------|
| Trunk / GitHub Flow | PR → `main` | Tag یا `main` + Approval |
| Git Flow | PR → `develop` و `release/*` | Merge به `main` / Tag |

CI از Branch بلندمدت متنفر است: هرچه دیرتر Merge کنید، Integration گران‌تر است. این همان حرف فصل ۲ است.

محافظت `main`:

- بدون Push مستقیم (اجبار PR)؛
- Required Check؛
- Review حداقل یک نفر (برای تیم >1)؛
- محدودیت Force Push.

---

## ۸.۴ Concurrency: جلوگیری از صف و Deploy روی‌هم

اگر سه Commit پشت‌سرهم به `main` Push شود، سه Deploy همزمان می‌تواند Staging را خراب کند.

```yaml
concurrency:
  group: deploy-staging
  cancel-in-progress: true
```

برای CI روی PR:

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

یعنی Push جدید به همان PR، Run قبلی را Cancel می‌کند — دقیقهٔ Runner ذخیره می‌شود و نتیجهٔ کهنه Merge نمی‌شود.

برای Production، `cancel-in-progress: false` گاهی امن‌تر است تا Deploy نیمه‌کاره کشته نشود؛ به‌جای آن صف کنید. جزئیات در [فصل ۱۹](19-performance-cost-concurrency-and-monorepos.md).

---

## ۸.۵ Schedule (Cron) و Workflow دستی

```yaml
on:
  schedule:
    - cron: "0 2 * * *"   # 02:00 UTC هر روز
  workflow_dispatch:
    inputs:
      reason:
        description: Why are we running this?
        required: false
```

کاربرد Cron:

- E2E کامل شبانه؛
- Scan امنیتی؛
- Rebuild تا وابستگی خراب زود دیده شود.

دام: Cron روی Repo غیرفعال بعد از ۶۰ روز بی‌فعالیتی GitHub ممکن است نایستد طبق سیاست فعلی — مستند Vendor را چک کنید. Cron جایگزین Check PR نیست.

`workflow_dispatch` برای Deploy اضطراری یا Lab آموزشی عالی است.

---

## ۸.۶ Tag به‌عنوان رویداد Release

```yaml
on:
  push:
    tags:
      - "v*.*.*"
```

قرارداد: انسان یا ابزار `v1.4.0` می‌زند، Workflow Publish و Deploy Prod را با همان Tag جلو می‌برد. Versioning عمیق در [فصل ۱۴](14-versioning-semver-and-changelog.md).

هرگز الگوی Tag را با `push` به همهٔ Branchها قاطی نکنید وگرنه هر آزمایش `v0-test` ممکن است Publish شود. فیلتر `v*.*.*` هنوز `v1.2.3-beta` را بسته به الگو ممکن است بگیرد — الگو را تست کنید.

---

## ۸.۷ Required Check، Ruleset و Merge Queue

Branch protection کلاسیک و Ruleset جدیدتر همان هدف را دارند: بدون سبز بودن Jobهای نام‌برده، Merge نشود.

نکات عملی:

- نام Check باید **ثابت** باشد. Matrix با نام پویا (`test (20, ubuntu)`) را عیناً در Settings انتخاب کنید؛
- Check Skip شده (`if: false`) برای Required یعنی قفل ابدی — برای Jobهای شرطی از الگوی `if` + Job نتیجهٔ خنثی یا `paths` استفاده کنید؛ تکنیک متداول: یک Job `ci-success` که `needs` همه را جمع می‌کند و همان یک نام Required می‌شود:

```yaml
jobs:
  lint: ...
  unit: ...
  ci-success:
    needs: [lint, unit]
    runs-on: ubuntu-latest
    steps:
      - run: echo "ok"
```

در Settings فقط `ci-success` را Required کنید. اگر یکی بشکند، `ci-success` Skip/Fail می‌شود و Merge بسته است.

Merge Queue (صف ادغام) روی Repo شلوغ: PRها یکی‌یکی با `main` به‌روز و دوباره تست می‌شوند تا «سبز روی شاخهٔ کهنه» Merge نشود. وقتی تیم کوچک است لازم نیست؛ وقتی `main` هر ساعت می‌شکند، ارزش دارد.

---

## ۸.۸ چه چیزی را از کدام رویداد Deploy کنیم؟

| رویداد | Lint/Test | Deploy Staging | Deploy Prod |
|---------|-----------|----------------|-------------|
| PR | بله | معمولاً Preview محیطی جدا، نه Staging مشترک | هرگز |
| Push `main` | بله | بله (Delivery) | فقط اگر Deployment پیوسته سیاست شماست |
| Tag `v*` | تست کوتاه / امضا | اختیاری | رایج در Delivery |
| Cron | Scan / E2E | نه به‌عنوان مسیر اصلی | نه |

Preview Environment (مثل URL موقت برای هر PR) عالی است ولی هزینه و پاک‌سازی دارد. Staging مشترک را از هر PR overwrite نکنید؛ آخرین `main` باید آنجا باشد.

---

## ۸.۹ Skip کردن CI با پیام Commit؟

بعضی Platformها `[skip ci]` را می‌فهمند. برای مستندات صرف وسوسه‌انگیز است؛ برای تغییر Workflow یا کد خطرناک است چون عادت می‌شود. بهتر: `paths` دقیق، نه فرهنگ Skip.

---

## ۸.۱۰ سناریوی مرجع تیم کوچک

1. هیچ‌کس به `main` مستقیم Push نمی‌کند.
2. هر PR Workflow `ci.yml` را اجرا می‌کند؛ `ci-success` Required است.
3. Merge به `main` Workflow `cd.yml` را به Staging می‌برد.
4. Tag `v*` بعد از تأیید محصول، Prod را با Environment protection می‌برد.
5. Concurrency روی `cd.yml` یک Deploy همزمان به Staging.

این ترکیب GitHub Flow + Continuous Delivery است نه Git Flow سنگین.

---

**جمع‌بندی:** Trigger سیاست است نه جزئیات YAML. PR برای کیفیت، `main` برای Staging، Tag یا Approve برای Prod. Branch بلندمدت و Check غیراجباری، CI را تشریفاتی می‌کنند.

**قبلی:** [فصل ۷ — Secret، Variable و Environment](07-secrets-variables-and-protected-environments.md) | **بعدی:** [فصل ۹ — Artifact، Release و Status Badge](09-artifacts-releases-and-status-badges.md)
