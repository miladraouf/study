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

# راهنمای جامع CI/CD؛ از صفر تا سطح Expert

این مجموعه، **CI/CD** را از پیش‌نیازهای Git و Test تا مدل ذهنی Pipeline (خط لوله)، پیکربندی روزمره، امنیت Supply Chain (زنجیرهٔ تأمین)، GitOps، معماری Platform و پروژه‌های عملی آموزش می‌دهد. هر فصل یک سند مستقل است؛ بااین‌حال، ترتیب پیشنهادی فصل‌ها یک مسیر یادگیری پیوسته از هیچ‌پیش‌زمینه تا سطح Expert می‌سازد.

> CI/CD فقط «یک فایل YAML روی GitHub» نیست. **Continuous Integration** (یکپارچه‌سازی پیوسته) یعنی هر تغییر کوچک، سریع و خودکار Build و Test شود تا تعارض دیر کشف نشود. **Continuous Delivery** (تحویل پیوسته) یعنی همان تغییر همیشه آمادهٔ انتشار کنترل‌شده باشد. **Continuous Deployment** (استقرار پیوسته) یک قدم جلوتر است: اگر Quality Gate (دروازهٔ کیفیت) سبز باشد، انتشار به Production هم خودکار است.

## ۱. CI/CD در یک نگاه

در یک جریان معمولی:

1. Developer روی یک Branch کد می‌نویسد و Push می‌کند (یا Pull Request باز می‌کند).
2. یک Event (رویداد) مثل `push` یا `pull_request` یک Workflow / Pipeline را Trigger (راه‌اندازی) می‌کند.
3. Runner (مجری) کد را Checkout می‌کند، وابستگی را نصب می‌کند، Build و Test و Lint را اجرا می‌کند.
4. اگر Jobها موفق باشند، Artifact (خروجی ساخت) ذخیره می‌شود؛ اگر شکست بخورند، Merge معمولاً Block می‌شود.
5. در مسیر Delivery، همان Artifact به Environmentهایی مثل Staging و سپس Production Promote (ارتقا) می‌شود — با Approval (تأیید) دستی یا خودکار.

سه پرسش اصلی قبل از هر Pipeline:

- **چه چیزی** باید ثابت بماند: همان Commit، همان Artifact، همان دستورات قابل تکرار؟
- **کجا** اجرا می‌شود: GitHub-hosted Runner، Self-hosted، یا داخل Kubernetes؟
- **چه کسی اجازه دارد** Secret ببیند، به Production Deploy کند، یا Workflow را دور بزند؟

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- واژگان و مدل ذهنی CI، Continuous Delivery و Continuous Deployment؛
- آناتومی Pipeline: Stage، Job، Step، Runner، Artifact، Cache؛
- اولین Workflow واقعی با GitHub Actions به‌عنوان مسیر اصلی تمرین؛
- Build، Test، Lint، Coverage و Quality Gate؛
- Secret، Variable، Environment محافظت‌شده و OIDC؛
- Trigger، Branching Strategy و Check روی Pull Request؛
- Caching، Matrix، Reusable Workflow؛
- Docker در CI، Image، Registry و Tag؛
- مقایسهٔ GitHub Actions، GitLab CI، Jenkins و اشاره‌ای به Azure DevOps و سایر Platformها؛
- Versioning، SemVer، Release و Changelog؛
- استراتژی Deploy: Rolling، Blue-Green، Canary، Rollback؛
- امنیت زنجیرهٔ تأمین، SAST/DAST در حد Pipeline، SLSA؛
- GitOps، Kubernetes و Infrastructure as Code در حد اتصال به CD؛
- هزینه، سرعت، Monorepo، Observability و Incident؛
- معماری Platform تیمی و Policy as Code؛
- آزمایشگاه عملی و مرجع فشرده.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش کامل Git (به [مجموعهٔ Git](../git/00-README.md) رجوع کنید)؛
- آموزش کامل Docker Engine و Dockerfile از صفر (به [مجموعهٔ Docker](../docker/00-README.md) رجوع کنید؛ اینجا فقط نقش Docker در Pipeline می‌آید)؛
- مدیریت کامل Kubernetes از داخل Cluster (Networking عمیق، Operatorنویسی)؛
- طراحی محصول Cloud خاص یک Vendor (IAM کامل AWS، تمام سرویس‌های Azure)؛
- جایگزینی کامل Platform Engineering / Internal Developer Platform به‌عنوان کتاب جدا؛
- نوشتن Exploit، Bypass امنیت، یا دور زدن کنترل دسترسی.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها: Git، Test و Environment](01-prerequisites-git-tests-and-environments.md)
2. [CI/CD چیست و مدل ذهنی Pipeline](02-what-is-ci-cd-and-mental-model.md)
3. [چرخهٔ تحویل نرم‌افزار و دلیل اتوماسیون](03-sdlc-manual-delivery-and-why-automation.md)
4. [آناتومی Pipeline: Stage، Job، Runner و Artifact](04-pipeline-anatomy-stages-jobs-runners-artifacts.md)

خروجی این سطح: می‌توانید تفاوت CI با Delivery و Deployment را بگویید، یک Pipeline را روی کاغذ بکشید، و نقش Git / Test / Environment را در مسیر تحویل توضیح دهید.

### سطح دوم: Daily Use (کاربری روزمره)

5. [YAML و اولین Pipeline با GitHub Actions](05-yaml-and-first-github-actions-pipeline.md)
6. [Build، Test، Lint و Quality Gate](06-build-test-lint-and-quality-gates.md)
7. [Secret، Variable و Environment محافظت‌شده](07-secrets-variables-and-protected-environments.md)
8. [Trigger، Branching و Check روی Pull Request](08-triggers-branching-and-pull-request-checks.md)
9. [Artifact، Release و Status Badge](09-artifacts-releases-and-status-badges.md)

خروجی این سطح: یک Workflow واقعی می‌نویسید که روی Pull Request تست کند، Secret را بدون افشا استفاده کند، و خروجی Build را به‌عنوان Artifact نگه دارد.

### سطح سوم: Intermediate (میانی)

10. [Cache، Matrix و Reusable Workflow](10-caching-matrix-reusable-workflows.md)
11. [Docker در CI: Image و Registry](11-docker-in-ci-images-and-registries.md)
12. [Continuous Delivery در برابر Continuous Deployment](12-continuous-delivery-vs-deployment.md)
13. [GitLab CI، Jenkins و مقایسهٔ Platformها](13-gitlab-ci-jenkins-and-platform-comparison.md)
14. [Versioning، SemVer و Changelog](14-versioning-semver-and-changelog.md)
15. [عیب‌یابی شکست Pipeline و اشتباهات رایج](15-debugging-failures-and-common-mistakes.md)

خروجی این سطح: Pipeline را سریع‌تر و قابل‌نگهداری می‌کنید، Image می‌سازید، بین Delivery و Deployment انتخاب آگاهانه می‌کنید، و شکست Job را سیستماتیک می‌خوانید.

### سطح چهارم: Advanced و Expert

16. [استراتژی Deploy: Blue-Green، Canary و Rollback](16-deployment-strategies-blue-green-canary-rollback.md)
17. [امنیت، Supply Chain، OIDC و Secret](17-security-supply-chain-oidc-and-secrets.md)
18. [GitOps، Kubernetes و Infrastructure as Code](18-gitops-kubernetes-and-infrastructure-as-code.md)
19. [عملکرد، هزینه، Concurrency و Monorepo](19-performance-cost-concurrency-and-monorepos.md)
20. [Observability، SRE و Runbook حادثه](20-observability-sre-and-incident-runbooks.md)
21. [معماری Platform و Policy as Code](21-platform-architecture-policy-as-code.md)
22. [آزمایشگاه‌های عملی و پروژه‌های Expert](22-hands-on-labs-and-expert-projects.md)
23. [مرجع فشرده، واژه‌نامه و چک‌لیست](23-reference-glossary-and-checklists.md)

خروجی این سطح: مسیر Promote به Production را با کنترل ریسک طراحی می‌کنید، تهدید زنجیرهٔ تأمین را می‌شناسید، GitOps را در جای درست به کار می‌برید، و برای تیم یک Platform قابل‌حسابرسی پیشنهاد می‌دهید.

## ۴. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۲۳ را به‌ترتیب بخوانید. بعد از فصل‌های ۵، ۸، ۱۱ و ۱۵ حتماً روی یک Repository آزمایشی تمرین کنید؛ فصل ۲۲ را بدون کیبورد رد نکنید.

### مسیر سریع «اولین Pipeline سبز»

`01 → 02 → 04 → 05 → 06 → 08 → 15 → 23`

### مسیر «مسئول Deploy / Release»

`02 → 07 → 09 → 12 → 14 → 16 → 20 → 22`

### مسیر Security / Platform

`04 → 07 → 11 → 17 → 18 → 21 → 22 → 23`

### مسیر Team Lead / مرور طراحی

`02 → 03 → 08 → 12 → 13 → 16 → 19 → 21`

## ۵. پیش‌نیازها

- ترمینال (Bash، PowerShell یا Git Bash روی Windows)؛
- حساب GitHub برای تمرین GitHub Actions (Repository خصوصی کافی است)؛
- آشنایی مقدماتی با Git: Commit، Branch، Push، Pull Request (اگر لازم است از [مجموعهٔ Git](../git/00-README.md) شروع کنید)؛
- یک پوشهٔ آزمایشی جدا از پروژه‌های واقعی؛ هرگز Secret تولید را در Repo تمرین نگذارید؛
- برای فصل‌های Docker و Kubernetes، نصب محلی Docker Desktop یا دسترسی به یک Cluster آزمایشی مفید است ولی برای فصل‌های ۱ تا ۱۰ ضروری نیست.

## ۶. قراردادهای این مجموعه

- اصطلاحات فنی انگلیسی می‌مانند و معنی فارسی در پرانتز می‌آید: Pipeline (خط لوله)، Runner (مجری)، Artifact (خروجی ساخت)، Secret (راز).
- مسیرها و بلوک‌های کد LTR هستند.
- مسیر اصلی تمرین **GitHub Actions** است چون برای شروع کمترین اصطکاک را دارد؛ مفاهیم به GitLab CI و Jenkins قابل‌انتقال‌اند و در فصل ۱۳ صریح مقایسه می‌شوند.
- مثال‌ها تعمداً کوچک و قابل کپی هستند؛ مقدار Secret جعلی است (`ghp_example` و مشابه) و هرگز Secret واقعی نیست.
- روی Windows، مسیرها ممکن است با `/` نوشته شوند؛ در Git Bash هر دو شکل معمولاً کار می‌کند.

## ۷. خروجی مورد انتظار کل مجموعه

پس از اتمام مسیر:

- یک Pipeline از Commit تا Artifact و Deploy کنترل‌شده طراحی می‌کنید؛
- شکست را از روی Log تشخیص می‌دهید و flaky test را از باگ محصول جدا می‌کنید؛
- Secret را بدون نوشتن در Git مدیریت می‌کنید؛
- بین Delivery و Deployment، و بین استراتژی‌های Deploy، انتخاب مستند دارید؛
- برای یک تیم کوچک سیاست Branch + Required Check + Environment Protection می‌نویسید.
