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

# ۱۳. GitLab CI، Jenkins و مقایسهٔ Platformها

مفاهیم فصل‌های قبل Platform-agnostic بودند. این فصل ترجمهٔ همان مفاهیم به GitLab CI و Jenkins است و جدول انتخاب می‌دهد تا ابزار را با مد عوض نکنید.

**هدف یادگیری:** `.gitlab-ci.yml` و Jenkinsfile را در حد خواندن و نوشتن اسکلت بشناسید؛ تفاوت Runner/Agent، Include و Plugin را بگویید؛ برای یک تیم فرضی Platform مناسب پیشنهاد دهید.

**پیش‌نیاز:** [فصل ۵](05-yaml-and-first-github-actions-pipeline.md) و [فصل ۱۲](12-continuous-delivery-vs-deployment.md)

**خروجی پایان فصل:** یک Pipeline سه‌Jobی را در ذهن به Actions، GitLab و Jenkins ترجمه می‌کنید و Trade-off هر کدام را لیست می‌کنید.

**قبلی:** [فصل ۱۲ — Delivery در برابر Deployment](12-continuous-delivery-vs-deployment.md) | **بعدی:** [فصل ۱۴ — Versioning و Changelog](14-versioning-semver-and-changelog.md)

---

## ۱۳.۱ چرا مقایسه لازم است؟

تیم‌ها اغلب دو بار CI می‌نویسند: یک‌بار «هرچه GitHub Actions در آموزش بود»، یک‌بار وقتی سازمان GitLab یا Jenkins دارد. مدل ذهنی (رویداد، Job، Artifact، Gate) ثابت است؛ نحو و اکوسیستم فرق می‌کند.

معیار مقایسهٔ مفید:

| معیار | سؤال |
|--------|------|
| Repo کجاست | GitHub / GitLab / Bitbucket / Git داخلی |
| شبکه | SaaS عمومی یا On-prem اجباری |
| Compliance | Audit، نگهداری داده در کشور |
| هزینهٔ نگهداری | چه کسی Plugin و Runner را Patch می‌کند |
| اکوسیستم | Marketplace Action در برابر Image Docker خالص |

---

## ۱۳.۲ GitLab CI — همان Pipeline نزدیک Merge Request

فایل ریشه: `.gitlab-ci.yml`.

```yaml
stages:
  - test
  - build
  - deploy

variables:
  NODE_VERSION: "20"

lint:
  stage: test
  image: node:20
  script:
    - npm ci
    - npm run lint

unit:
  stage: test
  image: node:20
  script:
    - npm ci
    - npm test

build:
  stage: build
  image: node:20
  script:
    - npm ci
    - npm run build
  artifacts:
    paths:
      - dist/
    expire_in: 7 days

deploy-staging:
  stage: deploy
  script:
    - ./scripts/deploy.sh staging
  environment:
    name: staging
    url: https://staging.example.com
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
  when: on_success
```

تطبیق واژگان:

| GitHub Actions | GitLab CI |
|----------------|-----------|
| Workflow file | `.gitlab-ci.yml` + `include` |
| Job `runs-on` | Runner Tag + `image` |
| `needs` | `needs` / Stage |
| `environment` + reviewers | `environment` + Protected + Manual |
| `secrets` | CI/CD Variables (Masked, Protected) |
| `workflow_dispatch` | `when: manual` / Run pipeline |
| Marketplace Actions | اغلب `image` + `script` یا Component |

نقاط قوت GitLab: Pipeline، Registry، Environment، Merge Request در یک محصول؛ `rules` قدرتمند؛ Child Pipeline برای Monorepo.

`when: manual` روی Job Prod معادل Approval Delivery است.

Protected Variable فقط روی Protected Branch تزریق می‌شود — مشابه Environment Secret.

---

## ۱۳.۳ Jenkins — انعطاف و هزینهٔ مالکیت

Jenkins روی سرور خودتان (یا Kubernetes) اجرا می‌شود. Pipeline as Code با `Jenkinsfile`.

Declarative نمونه:

```groovy
pipeline {
  agent any
  options {
    timestamps()
  }
  stages {
    stage('Test') {
      parallel {
        stage('Lint') {
          steps { sh 'npm ci && npm run lint' }
        }
        stage('Unit') {
          steps { sh 'npm ci && npm test' }
        }
      }
    }
    stage('Build') {
      steps { sh 'npm ci && npm run build' }
    }
    stage('Deploy staging') {
      when { branch 'main' }
      steps { sh './scripts/deploy.sh staging' }
    }
  }
}
```

ویژگی‌ها:

- Agent (برچسب ماشین‌ها) معادل Runner؛
- Plugin برای همه‌چیز — و منبع اصلی درد Patch و CVE؛
- Shared Library برای منطق مشترک (قدرتمند و اگر بی‌نسخه باشد شکننده)؛
- UI تاریخی Job کلیکی هنوز در سازمان‌ها هست؛ از آن به Jenkinsfile مهاجرت کنید.

نقاط قوت: پشت فایروال، هر ابزاری، بدون وابستگی به SaaS Git.

نقاط ضعف: شما Platform Engineer هستید؛ Backup Jenkins Home، Plugin pin، امنیت Controller حیاتی است. Controller نباید Jobهای غیرقابل‌اعتماد را روی خودش اجرا کند (Agent جدا).

Blue Ocean و Pipeline view فقط UIاند.

---

## ۱۳.۴ Azure DevOps، CircleCI، Buildkite، TeamCity

اشارهٔ کوتاه برای انتخاب، نه آموزش کامل:

| Platform | چه زمانی وارد کوتاه‌لیست شود |
|----------|-------------------------------|
| Azure Pipelines | سازمان روی Azure DevOps / Microsoft ecosystem |
| CircleCI | SaaS سریع، Orb، Docker محور |
| Buildkite | Hybrid: Orchestrator ابری، Agent روی ماشین شما (شبکهٔ سخت) |
| TeamCity | تاریخچهٔ .NET/JetBrains در سازمان |
| Bitbucket Pipelines | کد روی Bitbucket Cloud |
| Gitea/Gogs Actions یا Woodpecker | Self-host سبک |

معیار نه «کدام در توییتر محبوب است» بلکه کجا Repo و Identity (SSO) شماست.

---

## ۱۳.۵ جدول ترجمهٔ یک Pipeline سه Jobی

هدف: lint ∥ test → build

| | Actions | GitLab | Jenkins |
|--|---------|--------|---------|
| تعریف | دو Job + `needs` روی build | `stage: test` موازی، بعد `build` | `parallel` داخل `stage('Test')` |
| تصویر Node | `setup-node` یا `container` | `image: node:20` | Agent Docker یا ابزار روی Node |
| Artifact | `upload-artifact` | `artifacts: paths` | `archiveArtifacts` |
| PR Check | GitHub Checks | Merge request pipeline | Branch source plugin / Multibranch |

اگر اسکریپت‌های `npm run *` و `scripts/deploy.sh` را در Repo نگه دارید، تعویض Platform عمدتاً **پوسته** است نه مغز. این یکی از دلایل Makefile/`package.json` به‌عنوان منبع حقیقت در فصل ۶ بود.

---

## ۱۳.۶ Include، Template و انفجار پیچیدگی

همهٔ Platformها Template دارند:

- GitHub: reusable workflow / composite؛
- GitLab: `include: project:` / CI Catalog؛
- Jenkins: Shared Libraries.

خطر یکسان: Template مرکزی بدون نسخه، یک تغییر، صد Pipeline قرمز. SemVer و Changelog برای Template اجباری است.

---

## ۱۳.۷ انتخاب برای تیم‌های مختلف

| موقعیت | پیشنهاد شروع |
|---------|----------------|
| Repo روی GitHub، تیم کوچک | GitHub Actions |
| GitLab Self-managed از قبل | GitLab CI نه Actions موازی |
| هواگپ / رگولاتوری بدون SaaS | Jenkins یا GitLab+Runner داخلی یا Buildkite Agent |
| چندصد Repo و سیاست واحد | Template مرکزی + Platform تیم (فصل ۲۱) |

دو CI موازی (Jenkins و Actions) فقط به‌عنوان پل مهاجرت قابل دفاع است؛ مقصد را تاریخ بزنید.

---

## ۱۳.۸ آنچه عمداً عمیق نشد

- تمام کلیدواژه‌های GitLab `rules`؛
- Scripted Pipeline کامل Groovy؛
- قیمت دقیق دقیقهٔ SaaS (مدام عوض می‌شود).

مستند Vendor را برای Syntax نهایی بخوانید؛ مدل ذهنی را از این مجموعه.

---

**جمع‌بندی:** Actions، GitLab CI و Jenkins هر سه رویداد → Job → Artifact → Environment را پیاده می‌کنند. انتخاب با محل کد، شبکه و توان نگهداری است. مغز Pipeline را در اسکریپت Repo بگذارید تا پوسته قابل تعویض بماند.

**قبلی:** [فصل ۱۲ — Delivery در برابر Deployment](12-continuous-delivery-vs-deployment.md) | **بعدی:** [فصل ۱۴ — Versioning و Changelog](14-versioning-semver-and-changelog.md)
