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

# ۷. Secret، Variable و Environment محافظت‌شده

Pipeline بدون Secret نمی‌تواند به Registry یا سرور Deploy کند؛ با Secret بد، همان Pipeline بزرگ‌ترین حفرهٔ تیم می‌شود. این فصل مدیریت راز و تفکیک Environment است — قبل از هر `deploy.yml`.

**هدف یادگیری:** تفاوت Secret، Variable و Environment را بگویید؛ Secret را در GitHub بسازید و در Job مصرف کنید؛ Permission حداقل و ممنوعیت چاپ را رعایت کنید.

**پیش‌نیاز:** [فصل ۶ — Quality Gate](06-build-test-lint-and-quality-gates.md)

**خروجی پایان فصل:** Job تست بدون Secret Prod اجرا می‌شود؛ Job استقرار فقط روی Environment مشخص و با Approval فرضی طراحی شده؛ می‌دانید چرا Fork PR خطرناک است.

**قبلی:** [فصل ۶ — Build، Test، Lint و Quality Gate](06-build-test-lint-and-quality-gates.md) | **بعدی:** [فصل ۸ — Trigger، Branching و Check](08-triggers-branching-and-pull-request-checks.md)

---

## ۷.۱ سه نوع مقدار

| نوع | نمونه | در Git؟ | در لاگ؟ |
|-----|--------|---------|---------|
| Config غیرحساس | `NODE_ENV=staging`، URL عمومی API | گاهی بله (`.env.example`) | معمولاً اشکال ندارد |
| Variable سازمانی | `REGION=eu-west-1` | نه لزوماً؛ در Settings Platform | معمولاً نه Secret |
| Secret | رمز DB، `NPM_TOKEN`، کلید SSH | **هرگز** | باید Mask شود |

`.env` را Commit نکنید. `.env.example` با کلید خالی را Commit کنید تا Developer بداند چه چیزهایی لازم است.

قانون: اگر افشای مقدار به مهاجم اجازهٔ Deploy، خواندن داده، یا جعل هویت بدهد، Secret است.

---

## ۷.۲ Secret در GitHub Actions

مسیر: Repository → Settings → Secrets and variables → Actions → New repository secret.

مصرف:

```yaml
jobs:
  publish:
    runs-on: ubuntu-latest
    environment: staging
    env:
      REGISTRY_URL: ghcr.io
    steps:
      - uses: actions/checkout@v4
      - name: Login
        env:
          TOKEN: ${{ secrets.REGISTRY_TOKEN }}
        run: echo "$TOKEN" | docker login ghcr.io -u USER --password-stdin
```

نکات:

- به Secret از طریق `secrets.NAME` دسترسی دارید؛ اگر تعریف نشده باشد رشتهٔ خالی است و Login بی‌صدا می‌شکند — نام را دقیق بگذارید؛
- Organization Secret می‌تواند به Repoهای منتخب برسد؛
- Environment Secret فقط وقتی Job `environment: name` دارد تزریق می‌شود.

Environment در GitHub (Settings → Environments) می‌تواند داشته باشد:

- Required reviewers (Approve قبل از Job)؛
- Wait timer؛
- محدود کردن Branchهای مجاز (`main` فقط)؛
- Secret جدا برای `staging` و `production`.

```yaml
jobs:
  deploy-prod:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: production
      url: https://app.example.com
    steps:
      - run: echo "deploy using secrets of production"
```

تا وقتی Reviewer Approve نکند، Job در وضعیت waiting می‌ماند. این مکانیزم قلب Continuous Delivery است — [فصل ۱۲](12-continuous-delivery-vs-deployment.md).

---

## ۷.۳ `permissions` و `GITHUB_TOKEN`

هر Job یک `GITHUB_TOKEN` می‌گیرد. پیش‌فرض تاریخی گاهی دسترسی نوشتن زیاد داشت. صریح بنویسید:

```yaml
permissions:
  contents: read
```

اگر Job باید Package به GitHub Packages بفرستد:

```yaml
permissions:
  contents: read
  packages: write
```

اگر Checkout روی PR و Push کامنت وضعیت:

```yaml
permissions:
  contents: read
  pull-requests: write
```

حداقل Privilege یعنی Job `test` هرگز `packages: write` یا `id-token: write` بی‌دلیل ندارد. `id-token: write` برای OIDC است — [فصل ۱۷](17-security-supply-chain-oidc-and-secrets.md).

---

## ۷.۴ Mask، چاپ و نشت از طریق Artifact

GitHub سعی می‌کند مقدار Secret را در لاگ `***` کند. این محافظ کامل نیست:

- اگر Secret را `base64` کنید یا خرد کنید، Mask ممکن است از دست برود؛
- Debug `set -x` در Bash همهٔ متغیرها را چاپ می‌کند؛
- Upload کردن `.env` به‌عنوان Artifact نشت است؛
- Coverage یا لاگ برنامه اگر Connection String را echo کند، در Artifact می‌ماند.

ممنوع:

```yaml
- run: echo ${{ secrets.REGISTRY_TOKEN }}   # نکنید
```

حتی برای «تست کردن که Secret ست شده»:

```yaml
- run: |
    if [ -z "${TOKEN}" ]; then echo "TOKEN missing"; exit 1; fi
    echo "TOKEN is set (${#TOKEN} chars)"
  env:
    TOKEN: ${{ secrets.REGISTRY_TOKEN }}
```

طول چاپ شود کافی است؛ خود مقدار نه.

---

## ۷.۵ متغیرهای محیط لایه‌ای

ترتیب رایج: Variable سازمانی → Repo → Environment → Job `env` → Step `env`.

```yaml
env:
  NODE_ENV: test   # سطح Workflow

jobs:
  unit:
    env:
      LOG_LEVEL: warn
    steps:
      - env:
          LOG_LEVEL: debug
        run: npm test
```

برای مقادیر غیر Secret که بین محیط‌ها فرق می‌کند (`API_BASE_URL`)، Environment Variable در GitHub مناسب‌تر از Hardcode در YAML است. برای مقادیر یکسان همه جا، YAML خواناتر است.

---

## ۷.۶ Fork Pull Request و Secret

اگر Repository عمومی است (یا Fork مجاز است):

- Workflow روی PR از Fork به‌صورت پیش‌فرض به Secretهای Repo دسترسی ندارد؛
- این محدودیت عمدی است: وگرنه مهاجم یک PR می‌فرستد که Secret را به سرورش `curl` کند؛
- `pull_request_target` خطرناک است چون در context پایهٔ Repo اجرا می‌شود و ممکن است به Secret برسد در حالی که کد PR را Checkout کرده‌اید.

قانون ساده تا فصل ۱۷:

> روی PR ناشناس، کد PR را اجرا کنید **بدون** Secret. Deploy و Publish فقط از Branch داخلی بعد از Merge.

Self-hosted Runner + PR عمومی ترکیبی پرریسک است؛ Runner شما کد غریبه را اجرا می‌کند.

---

## ۷.۷ Secret در Job تست در برابر Job استقرار

| Job | Secret مجاز |
|-----|-------------|
| lint / unit | معمولاً هیچ؛ حداکثر کلید تست جعلی |
| integration | رمز DB داخل Service Container یا Secret تست جدا |
| build | گاهی Signing key (حساس — جدا کنید) |
| deploy-staging | Credential Staging |
| deploy-prod | Credential Prod؛ Environment protection |

اگر یک Secret همه‌کاره به همهٔ Jobها تزریق شود، هر Action مخرب یا اسکریپت تست می‌تواند Prod را بردارد.

---

## ۷.۸ جایگزین‌های بهتر از کلید بلندمدت (پیش‌نمایش)

کلید ثابت در Secret بهتر از کلید داخل Git است، ولی هنوز می‌چرخد و لو می‌رود. الگوی بالغ: **OIDC** تا Cloud موقتاً Role بدهد بدون `AWS_SECRET_ACCESS_KEY` بلندمدت. جزئیات در فصل ۱۷. برای شروع، Repository Secret + Environment کافی است.

Rotation: وقتی کسی تیم را ترک می‌کند Token را عوض کنید. وقتی در لاگ لو رفت، فوراً Revoke کنید نه اینکه «بعداً».

---

## ۷.۹ نمونهٔ تفکیک دو محیط

```yaml
jobs:
  deploy-staging:
    if: github.ref == 'refs/heads/main'
    environment: staging
    runs-on: ubuntu-latest
    steps:
      - run: echo "deploy staging"

  deploy-production:
    needs: deploy-staging
    if: github.ref == 'refs/heads/main'
    environment: production
    runs-on: ubuntu-latest
    steps:
      - run: echo "deploy production after approval"
```

`production` را با Required reviewers بگذارید؛ `staging` را می‌توانید بدون Approve بگذارید تا Delivery سریع بماند.

---

## ۷.۱۰ چک‌لیست

- [ ] هیچ Secret در Git، README، اسکرین‌شات، یا Issue؛
- [ ] `permissions` حداقلی در Workflow؛
- [ ] Environment جدا برای Prod با Reviewer؛
- [ ] Job تست بدون Credential Prod؛
- [ ] Fork PR با اجرای کد + Secret همزمان ندارید؛
- [ ] Artifact شامل `.env` نیست.

---

**جمع‌بندی:** Secret هویت و اجازه است؛ Environment مرز اجازه و Approval است؛ Token Job باید حداقل Privilege داشته باشد. CI بدون این تفکیک، ماشین نشت است.

**قبلی:** [فصل ۶ — Build، Test، Lint و Quality Gate](06-build-test-lint-and-quality-gates.md) | **بعدی:** [فصل ۸ — Trigger، Branching و Check](08-triggers-branching-and-pull-request-checks.md)
