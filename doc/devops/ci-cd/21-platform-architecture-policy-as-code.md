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

# ۲۱. معماری Platform و Policy as Code

در مقیاس چند تیم، هر Repo یک YAML منحصربه‌فرد یعنی هرج‌ومرج امنیتی و سرعت کاذب. سطح Expert این است که CI/CD را به‌عنوان **محصول داخلی** طراحی کنید.

**هدف یادگیری:** Internal Developer Platform را در حد مسیر طلایی تحویل توصیف کنید؛ Policy as Code را از اسلاید جدا کنید؛ مدل چندمستأجری Runner و قالب نسخه‌دار را پیشنهاد دهید.

**پیش‌نیاز:** فصل‌های ۱۷ تا ۲۰

**خروجی پایان فصل:** برای سازمانی با ۲۰ سرویس، لایه‌های Template، Policy، Runner و Self-service را روی کاغذ می‌کشید و می‌گویید تیم اپ چه چیزی را نباید از صفر بنویسد.

**قبلی:** [فصل ۲۰ — Observability و Incident](20-observability-sre-and-incident-runbooks.md) | **بعدی:** [فصل ۲۲ — آزمایشگاه‌ها](22-hands-on-labs-and-expert-projects.md)

---

## ۲۱.۱ CI/CD به‌عنوان محصول

تیم Platform مشتری دارد: تیم‌های اپ. محصول خوب:

- **Golden Path:** «سرویس Node را با این Template بساز؛ PR بزن؛ Staging خودکار؛ Prod با Approve»؛
- مستند یک صفحه‌ای + نمونه Repo؛
- SLO داخلی (فصل ۲۰) برای خود Pipeline؛
- پشتیبانی و Changelog برای Template (فصل ۱۳ و ۱۴).

محصول بد: Wiki سی صفحه‌ای، ده Jenkins Job موروثی، هیچ‌کس جرئت تغییر ندارد.

معیار موفقیت Platform: زمان «اولین Deploy Staging برای سرویس جدید» و درصد Repoهایی که از Template پشتیبانی‌شده استفاده می‌کنند — نه تعداد ابزارهای نصب‌شده.

---

## ۲۱.۲ لایه‌های معماری

```text
Developer
   ▼
Golden Path (Cookiecutter / copier / Backstage template)
   ▼
Reusable Workflows / CI Catalog  (نسخه‌دار)
   ▼
Policy as Code (چه چیزی اجازه Merge/Deploy دارد)
   ▼
Runners + Registry + Secret store + Cluster
   ▼
Observability + Audit
```

تیم اپ: منطق تست و Dockerfile سرویس.  
تیم Platform: نحوهٔ Checkout، Cache، Scan اجباری، OIDC، Deploy Interface.

اگر هر تیم Scan را خودش اختیاری روشن کند، Compliance تصادفی است.

---

## ۲۱.۳ Policy as Code

سیاست را در سند PDF نگذارید؛ در چیزی که **ماشین Enforce** کند:

| سیاست | Enforce |
|--------|---------|
| PR بدون Review Merge نشود | Branch Ruleset |
| Image بدون Scan Critical به Prod نرود | Job Gate + Admission Cluster |
| فقط Workflow از Org مجاز `uses:` | GitHub Actions policy / SHA allowlist |
| Terraform apply فقط از Pipeline | IAM: انسان Plan محلی، Apply Role فقط CI |
| هیچ Secret در Git | Pre-receive / secret scanning + Push protection |

ابزارهای Policy (OPA/Conftest، Kyverno، Checkov): ورودی Manifest یا Terraform Plan است، خروجی Allow/Deny با پیام. سیاست را در Git با Review نگه دارید — خود Policy هم Pipeline دارد.

شروع کوچک: پنج قانون که واقعاً Block می‌کنند، نه پنجاه هشدار.

---

## ۲۱.۴ چندمستأجری Runner

| مدل | جداسازی | هزینه |
|-----|---------|--------|
| GitHub-hosted | خوب بین Job | صورت‌حساب SaaS |
| یک VM مشترک همهٔ تیم‌ها | ضعیف | ارزان و خطرناک |
| Pool به ازای تیم | متوسط | نگهداری |
| Ephemeral VM/Pod per Job | قوی | پیچیدگی |

سیاست: Repoهای عمومی و Fork روی Pool داخلی Prod نروند. Label: `public-untrusted` در برابر `prod-oidc`.

Quota: یک تیم ماتریس ۱۰۰تایی نباید صف دیگران را بکشد — [فصل ۱۹](19-performance-cost-concurrency-and-monorepos.md).

---

## ۲۱.۵ هویت و مسیر Deploy استاندارد

قرارداد واحد:

```text
build → push ghcr.io/org/${service}@digest
      → bump manifest (GitOps) OR helm upgrade --atomic --wait
      → smoke
      → annotate metrics
```

نام Environmentها در همهٔ Repoها یکی: `staging`, `production`. Secret naming convention: `REGISTRY_WRITER` نه ده اسم برای یک چیز.

OIDC Role به ازای Environment نه به ازای هر Repo در شروع (با شرط `repo` در Trust اگر جداسازی لازم است).

---

## ۲۱.۶ Inner loop در برابر Outer loop

- Inner: تست محلی، pre-commit، Dev Compose — ثانیه تا دقیقه؛
- Outer: CI کامل، Scan، Deploy — دقیقه.

Platform نباید Inner را بکشد (اجبار E2E ۱۵ دقیقه‌ای قبل از هر Commit). Hook محلی اختیاری و CI اجباری — یادآوری [Git Hook](../git/17-hooks-ci-and-automation.md).

---

## ۲۱.۷ مهاجرت و Strangler

از Jenkins به Actions: موازی برای یک سرویس، تاریخ قطع، سپس Template. اندازه‌گیری: تعداد Jobهای Jenkins فعال هفته‌به‌هفته. «Big bang جمعه» برای CI معمولاً شکست می‌خورد.

---

## ۲۱.۸ ضدالگوهای Platform

- Framework YAML آن‌قدر انتزاعی که Debug ناممکن است؛
- اجبار میکروسرویس و Kubernetes برای تیم سه نفره؛
- Ticket برای هر تغییر Variable؛
- Policy بدون پیام خطای قابل‌عمل؛
- Template بدون SemVer که یک‌شبه صد Pipeline را می‌شکند.

---

## ۲۱.۹ سند معماری یک صفحه‌ای (قالب Expert)

- هدف SLO تحویل؛
- Golden Path (لینک Template نسخه `v3`)؛
- چه چیزی مرکزی است / چه چیزی آزاد؛
- مدل تهدید و OIDC؛
- Runner topology؛
- مسیر مهاجرت؛
- مالک On-call Platform.

این سند خروجی پروژهٔ Expert در [فصل ۲۲](22-hands-on-labs-and-expert-projects.md) است.

---

**جمع‌بندی:** در سطح Expert، CI/CD Platform است: مسیر طلایی، Policy Enforceشده، Runner جداسازی‌شده، هویت استاندارد Deploy. تیم اپ روی محصول تمرکز می‌کند؛ تیم Platform روی تکرارپذیری و ترمزهای واقعی.

**قبلی:** [فصل ۲۰ — Observability و Incident](20-observability-sre-and-incident-runbooks.md) | **بعدی:** [فصل ۲۲ — آزمایشگاه‌ها](22-hands-on-labs-and-expert-projects.md)
