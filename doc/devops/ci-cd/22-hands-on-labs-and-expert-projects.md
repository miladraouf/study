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

# ۲۲. آزمایشگاه‌های عملی و پروژه‌های Expert

خواندن YAML بدون Push، مهارت پایدار نمی‌سازد. این فصل پنج Lab با معیار Verification و یک پروژهٔ Expert برای طراحی سیاست تحویل دارد.

**هدف یادگیری:** از اولین Workflow سبز تا Promote مصنوعی Staging/Prod، Cache، شکست عمدی و سند Platform را دست‌به‌کیبورد تمام کنید.

**پیش‌نیاز:** فصل‌های ۱ تا ۱۵ برای Labهای ۱–۴؛ فصل‌های ۱۶ تا ۲۱ برای Lab ۵ و پروژهٔ Expert. حساب GitHub و Repo **خصوصی آزمایشی**.

**خروجی پایان فصل:** پنج Lab با معیار پذیرش پاس‌شده؛ یک سند سیاست تحویل (Branch + Check + Environment + Rollback).

**قبلی:** [فصل ۲۱ — معماری Platform](21-platform-architecture-policy-as-code.md) | **بعدی:** [فصل ۲۳ — مرجع و واژه‌نامه](23-reference-glossary-and-checklists.md)

---

## نکات ایمنی

- Repo را Private بسازید؛ در پایان می‌توانید حذف کنید؛
- هیچ Token واقعی Prod در Secret نگذارید؛ مقدار جعلی یا Token محدود آزمایشی؛
- Self-hosted روی شبکهٔ شرکت برای این Lab لازم نیست و توصیه هم نمی‌شود؛
- نام پیشنهادی پوشهٔ محلی: `cicd-labs` جدا از پروژه‌های واقعی.

---

## Lab 1 — اولین CI سبز و سپس قرمز

**هدف:** Workflow فصل ۵ را زنده ببینید.

### گام‌ها

1. روی GitHub ریپوی `cicd-lab1` بسازید و کلون کنید.
2. `package.json`:

```json
{
  "name": "cicd-lab1",
  "private": true,
  "scripts": {
    "test": "node -e \"require('fs').readFileSync('should-pass.txt'); console.log('ok')\""
  }
}
```

3. فایل `should-pass.txt` با یک خط متن بسازید.
4. `.github/workflows/ci.yml` مطابق اسکلت فصل ۵.۳ (با `workflow_dispatch` اضافه).
5. Push به `main`؛ Actions را باز کنید تا سبز شود.
6. Branch `break-test`: `should-pass.txt` را حذف کنید؛ PR بزنید؛ Check را قرمز ببینید.
7. فایل را برگردانید؛ PR را سبز و Merge کنید.

### معیار پذیرش

- [ ] حداقل یک Run سبز روی `main`؛
- [ ] حداقل یک Run قرمز روی PR با پیام مربوط به فایل موجود نبودن؛
- [ ] می‌توانید SHA Run سبز را از UI بخوانید.

---

## Lab 2 — Lint موازی، Build و Artifact

**هدف:** فصل ۶ و ۹.

### گام‌ها

1. اسکریپت‌ها:

```json
{
  "scripts": {
    "lint": "node -e \"console.log('lint-ok')\"",
    "test": "node -e \"console.log('test-ok')\"",
    "build": "node -e \"require('fs').mkdirSync('dist',{recursive:true}); require('fs').writeFileSync('dist/index.txt', process.env.GITHUB_SHA || 'local')\""
  }
}
```

2. سه Job: `lint`, `unit` موازی؛ `build` با `needs` و `upload-artifact` با `if-no-files-found: error`.
3. Job چهارم اختیاری `verify-artifact` با `download-artifact` و `cat dist/index.txt`.

### معیار پذیرش

- [ ] در UI گراف، `build` بعد از هر دو سبز شروع می‌شود؛
- [ ] Artifact قابل دانلود شامل SHA است؛
- [ ] اگر `path` را عمداً `dist-wrong/` کنید، `build` قرمز می‌شود.

---

## Lab 3 — Environment، Secret جعلی و Waiting

**هدف:** فصل ۷ و ۱۲ (Delivery).

### گام‌ها

1. در Settings دو Environment: `staging` (بدون Reviewer)، `production` (Required reviewers: خودتان).
2. Secret محیط `staging` به نام `SAMPLE_TOKEN` با مقدار `staging-token-fake`.
3. Workflow `cd.yml` روی `workflow_dispatch` و/یا `push` به `main`:

```yaml
jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - run: |
          test -n "$SAMPLE_TOKEN"
          echo "staging length=${#SAMPLE_TOKEN}"
        env:
          SAMPLE_TOKEN: ${{ secrets.SAMPLE_TOKEN }}
  deploy-prod:
    needs: deploy-staging
    runs-on: ubuntu-latest
    environment: production
    steps:
      - run: echo "prod would deploy ${GITHUB_SHA}"
```

4. Run را بزنید؛ Job Prod را در حالت waiting Approve کنید.
5. عمداً `echo ${{ secrets.SAMPLE_TOKEN }}` نگذارید. یک بار در Log ببینید Mask اگر مقدار را چاپ کنید چه شکلی است — سپس آن Step را حذف کنید.

### معیار پذیرش

- [ ] Staging بدون کلیک Approve تمام می‌شود؛
- [ ] Prod تا Approve شما صبر می‌کند؛
- [ ] Job تست جدا (از Lab 2) به `SAMPLE_TOKEN` دسترسی ندارد.

---

## Lab 4 — Cache miss و Matrix کوچک

**هدف:** فصل ۱۰.

### گام‌ها

1. `package-lock.json` واقعی بسازید (حتی با صفر وابستگی: `npm init -y && npm install --package-lock-only` یا یک وابستگی dev کوچک مثل یک بستهٔ سبک).
2. `setup-node` با `cache: npm`.
3. دو Run پشت‌سرهم: دومی باید Cache hit در لاگ Setup Node نشان دهد.
4. Matrix `node: ["20", "22"]` با `fail-fast: false` فقط روی `workflow_dispatch` تا PR را گران نکند.

### معیار پذیرش

- [ ] لاگ Cache hit/miss را می‌توانید نقل کنید؛
- [ ] دو نسخهٔ Node در UI دو سلول‌اند؛
- [ ] می‌دانید چرا Required Check روی نام ماتریس ممکن است قفل شود (اگر Ruleset بگذارید، از الگوی `ci-success` استفاده کنید).

---

## Lab 5 — شکست عمدی، خواندن Log، Revert ذهنی

**هدف:** فصل ۱۵.

### گام‌ها

1. PR با تست عمداً `process.exit(1)` و پیام `LAB5-EXPECTED-FAIL`.
2. بدون نگاه به حدس، از UI به Step بروید و خط پیام را پیدا کنید.
3. محلی همان SHA را Checkout کنید و همان `npm test` را بزنید.
4. جدول چهار سطل (محصول / CI / flake / infra) را برای این شکست پر کنید (باید «محصول» باشد).
5. PR را Merge نکنید؛ ببندید.

### معیار پذیرش

- [ ] مسیر UI تا خط خطا را می‌توانید برای همکار شرح دهید؛
- [ ] Reproduce محلی مستند شده (یک اسکرین‌شات یا کپی ترمینال در یادداشت شخصی‌تان).

---

## پروژهٔ Expert — سیاست تحویل یک صفحه + Workflowها

برای یک سرویس فرضی «فروشگاه» (API + Image):

بنویسید `docs/delivery-policy.md` شامل:

1. CI روی PR: Jobها و Required Check واحد؛
2. Artifact: Image با Tag SHA (حتی اگر Lab Docker را واقعاً Push نکنید، YAML را بنویسید)؛
3. Staging خودکار از `main`؛ Prod با Environment Reviewer؛
4. استراتژی Deploy انتخاب‌شده (مثلاً Recreate یا Rolling) و فرمان Rollback؛
5. ممنوعیت‌ها: `latest` در Prod، Secret در Git، `pull_request_target`؛
6. SLO داخلی: زمان PR و اقدام اگر `main` قرمز شد؛
7. CODEOWNERS برای `.github/`.

سپس در همان Repo آزمایشی (یا پوشه) فایل‌های YAML را طوری بگذارید که با سند بخوانند — حتی اگر Registry واقعی ندارید، Jobها `echo` Digest جعلی کنند.

### معیار پذیرش Expert

- [ ] سند بدون خواندن ذهن نویسنده برای یک همکار جدید قابل اجراست؛
- [ ] تناقض بین سند و YAML نیست؛
- [ ] Rollback یک فرمان مشخص دارد؛
- [ ] بخش تهدید (حداقل پنج کنترل فصل ۱۷) تیک خورده.

---

## بعد از Labها

مسیر سریع را در [README](00-README.md) با تجربهٔ واقعی دوباره بخوانید؛ واژه‌نامهٔ [فصل ۲۳](23-reference-glossary-and-checklists.md) را به‌عنوان برگهٔ تقلب کنار دست بگذارید.

---

**قبلی:** [فصل ۲۱ — معماری Platform](21-platform-architecture-policy-as-code.md) | **بعدی:** [فصل ۲۳ — مرجع و واژه‌نامه](23-reference-glossary-and-checklists.md)
