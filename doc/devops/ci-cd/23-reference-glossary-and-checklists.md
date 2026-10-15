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

# ۲۳. مرجع فشرده، واژه‌نامه و چک‌لیست

این فصل برای برگشت سریع است نه یادگیری اول. جزئیات در فصل‌های شماره‌دار است.

**هدف یادگیری:** واژه‌های مجموعه را یک‌جا پیدا کنید؛ چک‌لیست روزانه/Production را مرور کنید؛ مسیر «اگر X می‌خواهم کدام فصل» را ببینید.

**پیش‌نیاز:** هیچ؛ لینک به فصل منبع.

**خروجی پایان فصل:** می‌توانید این صفحه را کنار Pipeline باز نگه دارید.

**قبلی:** [فصل ۲۲ — آزمایشگاه‌ها](22-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)

---

## ۲۳.۱ واژه‌نامه

| اصطلاح | معنی کوتاه | فصل |
|--------|------------|-----|
| Artifact | خروجی ماندگار یک Build برای همان Commit | ۴، ۹ |
| Branch protection / Ruleset | قوانین Merge روی Branch | ۸ |
| Cache | شتاب نصب/لایه؛ منبع حقیقت Deploy نیست | ۴، ۱۰ |
| Canary | درصد کم ترافیک روی نسخهٔ جدید | ۱۶ |
| CD | Continuous Delivery یا Deployment؛ مبهم — دقیق بگویید | ۲، ۱۲ |
| CI | یکپارچه‌سازی پیوسته: Build/Test مکرر روی ادغام | ۲ |
| Concurrency group | محدود کردن Runهای همزمان / Cancel | ۸، ۱۹ |
| Digest | هویت محتوایی Image (`sha256:…`) | ۱۱ |
| Environment | مقصد + Secret + Approval در Platform | ۷، ۱۲ |
| Exit Code | صفر موفق؛ غیرصفر شکست Job | ۱ |
| Feature Flag | رفتار خاموش/روشن بدون Deploy جدید | ۱۲ |
| Flaky test | نتیجهٔ ناپایدار روی همان کد | ۶، ۱۵ |
| GitOps | Agent داخل Cluster وضعیت Git را اعمال می‌کند | ۱۸ |
| Golden Path | مسیر توصیه‌شدهٔ Platform برای تیم‌ها | ۲۱ |
| IaC | زیرساخت به‌صورت کد (Terraform و مشابه) | ۱۸ |
| Job | واحد Isolation روی یک Runner | ۴ |
| Matrix | تکرار Job روی ترکیب نسخه‌ها/OS | ۱۰ |
| OIDC | هویت فدریت برای Role موقت Cloud | ۱۷ |
| Pipeline / Workflow | واکنش کدشده به رویداد | ۲، ۵ |
| Promote | بردن همان Artifact به محیط بالاتر | ۹، ۱۲ |
| Quality Gate | شرط Merge/Deploy (Check اجباری، Scan) | ۶ |
| Required Check | Check که بدون آن Merge بسته است | ۶، ۸ |
| Rollback | نصب Artifact قبلی با همان مکانیزم Deploy | ۱۶، ۲۰ |
| Runner / Agent | ماشینی که Step را اجرا می‌کند | ۴، ۱۳ |
| SBOM | صورت‌وضعیت اجزای نرم‌افزار | ۱۷ |
| Secret | مقدار افشایش خسارت امنیتی دارد | ۷، ۱۷ |
| Self-hosted | Runner روی ماشین شما | ۴، ۱۷ |
| Semantic Versioning | `MAJOR.MINOR.PATCH` برای API | ۱۴ |
| SHA | هویت Commit | ۱، ۱۴ |
| SLI/SLO | شاخص و هدف سطح خدمت | ۲۰ |
| Stage | گروه ترتیبی Jobها | ۴، ۱۳ |
| Step | یک Action یا فرمان داخل Job | ۴ |
| Supply Chain | مسیر سورس تا Runtime | ۱۷ |
| Tag | برچسب Git یا Image؛ Release بهتر است immutable باشد | ۸، ۱۴ |
| Trigger | رویداد شروع Pipeline | ۸ |
| Trunk-based | ادغام مکرر به `main` با Branch کوتاه | ۸ |
| Workflow_call | Workflow قابل‌فراخوانی | ۱۰ |

---

## ۲۳.۲ نقشهٔ «می‌خواهم X»

| می‌خواهم | برو به |
|-----------|--------|
| بفهمم CI با CD چه فرقی دارد | ۲، ۱۲ |
| اولین YAML را سبز کنم | ۵، ۲۲ Lab1 |
| Merge بدون تست ممنوع شود | ۶، ۸ |
| Secret را درست بگذارم | ۷، ۱۷ |
| Image بسازم | ۱۱، Docker docs |
| بین GitLab و Jenkins انتخاب کنم | ۱۳ |
| نسخه و Changelog | ۱۴ |
| Log قرمز را بخوانم | ۱۵ |
| Canary / Blue-Green | ۱۶ |
| OIDC و Scan | ۱۷ |
| Argo/Flux | ۱۸ |
| Pipeline را ارزان‌تر کنم | ۱۰، ۱۹ |
| Runbook حادثه | ۲۰ |
| Template سازمانی | ۲۱ |

---

## ۲۳.۳ چک‌لیست روزانهٔ Developer

- [ ] فرمان Lint/Test محلی با CI یکی است؛
- [ ] PR کوچک؛ صبر برای Check؛
- [ ] Secret و `.env` در Diff نیست؛
- [ ] اگر CI قرمز است، اول Log همان SHA نه Re-run بی‌هدف.

---

## ۲۳.۴ چک‌لیست Workflow (قبل از Required کردن)

- [ ] `on` دقیق است (`pull_request` برای کیفیت، نه Deploy Prod از PR)؛
- [ ] `permissions` حداقلی؛
- [ ] `checkout` + نسخهٔ Runtime قفل؛
- [ ] نصب از Lockfile (`npm ci` و معادل)؛
- [ ] `needs` برای Build/Deploy؛
- [ ] Artifact با SHA؛ Cache جدا؛
- [ ] `concurrency` روی PR با cancel؛ روی Prod با احتیاط؛
- [ ] Actionهای غیررسمی Pin به SHA؛
- [ ] Job جمع‌کننده برای یک Required Check.

---

## ۲۳.۵ چک‌لیست Production

- [ ] Artifact همان Staging Promote می‌شود (نه Rebuild)؛
- [ ] Environment protection یا سیاست معادل؛
- [ ] Rollback یک فرمان / یک Sync GitOps به Digest قبلی؛
- [ ] Smoke واقعی نه فقط HTTP 200 صفحهٔ خالی؛
- [ ] Annotation متریک روی Deploy؛
- [ ] On-call مشخص اگر Deployment پیوسته است؛
- [ ] Migration DB Expand/Contract یا جدا از Deploy اپ؛
- [ ] Image Digest؛ نه تنها `latest`؛
- [ ] Secret از Git و از Job تست جداست.

---

## ۲۳.۶ اسکلت YAML جیبی

```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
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
  unit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm test
  ci-success:
    needs: [lint, unit]
    runs-on: ubuntu-latest
    steps:
      - run: echo ok
```

این اسکلت جایگزین طراحی سرویس شما نیست؛ فقط حافظهٔ عضلانی است.

---

## ۲۳.۷ اشتباهات یک‌خطی

- CI بدون Test = Compile خودکار؛
- Cache به‌جای Artifact = Deploy شانسی؛
- `latest` در Prod = غیرقابل Rollback دقیق؛
- Approve انسانی بدون اسکریپت = Delivery نیست، ویکی است؛
- Scan بدون Gate = PDF؛
- دو منبع Apply (CI و GitOps همزمان روی Prod) = Drift؛
- `[skip ci]` به‌عنوان فرهنگ = Gate مرده.

---

## ۲۳.۸ پیوند مجموعهٔ مرتبط

- Git: [doc/git](../git/00-README.md) — هویت Commit، Branch، Hook؛
- Docker: [doc/docker](../docker/00-README.md) — Dockerfile، لایه، Registry.

---

## ۲۳.۹ اگر فقط یک ساعت وقت دارید

`02 → 04 → 05 → 06 → 07 → 08 → 15 → این فصل` سپس Lab 1 و 2 فصل ۲۲.

---

**جمع‌بندی مجموعه:** CI بازخورد سریع روی هر ادغام است؛ Delivery آماده نگه‌داشتن همان Artifact است؛ Deployment فشار کنترل‌شده یا خودکار به Production است. ماشین Exit Code را می‌فهمد؛ انسان سیاست و Rollback را طراحی می‌کند.

**قبلی:** [فصل ۲۲ — آزمایشگاه‌ها](22-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)
