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

# ۴. آناتومی Pipeline: Stage، Job، Runner و Artifact

تا اینجا Pipeline یک «جعبهٔ خودکار» بود. از این فصل به بعد باید بتوانید داخل جعبه را نام‌گذاری کنید؛ وگرنه Log یک Job شکست‌خورده شبیه نویز است.

**هدف یادگیری:** اجزای یک Pipeline را از Workflow تا Step جدا کنید، تفاوت Artifact با Cache را بگویید، و نقش Runner را در امنیت و تکرارپذیری توضیح دهید.

**پیش‌نیاز:** [فصل ۳ — چرخهٔ تحویل](03-sdlc-manual-delivery-and-why-automation.md)

**خروجی پایان فصل:** یک Pipeline سه‌مرحله‌ای (lint / test / build) را روی کاغذ می‌کشید و مشخص می‌کنید چه چیزی بین Jobها باید Pass شود و چه چیزی نباید.

**قبلی:** [فصل ۳ — چرخهٔ تحویل](03-sdlc-manual-delivery-and-why-automation.md) | **بعدی:** [فصل ۵ — YAML و اولین Pipeline](05-yaml-and-first-github-actions-pipeline.md)

---

## ۴.۱ نقشهٔ واژگان — یک بار برای همیشه

Platformها اسم‌های متفاوت می‌گذارند؛ مفهوم‌ها یکی‌اند.

| مفهوم | GitHub Actions | GitLab CI | Jenkins |
|--------|----------------|-----------|---------|
| تعریف خط لوله به‌صورت کد | Workflow (فایل YAML) | `.gitlab-ci.yml` | Jenkinsfile |
| یک اجرای مشخص | Workflow run | Pipeline | Build |
| گروه ترتیبی | اغلب با `needs` / محیط | Stage | Stage در declarative |
| واحد روی یک ماشین | Job | Job | Stage/Job |
| فرمان داخل واحد | Step | Script / `before_script` | Step |
| ماشین اجرا | Runner | Runner | Agent / Node |
| خروجی ماندگار ساخت | Artifact (Actions) | Artifact / Release | Artifact |
| شتاب نصب وابستگی | Cache | Cache | Cache / stash |

وقتی مستند Vendor می‌خوانید، اول جدول بالا را در ذهن بیاورید.

---

## ۴.۲ Workflow / Pipeline Run

هر اجرا یک هویت دارد: شمارهٔ Run، SHAی Commit، Branch، Actor (چه کسی Trigger کرد)، و وضعیت نهایی (`success`، `failure`، `cancelled`، `skipped`).

وضعیت‌های مهم:

| وضعیت | معنی عملی |
|--------|-----------|
| `success` | همهٔ Jobهای لازم موفق |
| `failure` | حداقل یک Job لازم شکست |
| `cancelled` | انسان یا Concurrency آن را کشت |
| `skipped` | شرط `if` برقرار نبود |
| `queued` / `waiting` | منتظر Runner یا Approval |

یک Commit می‌تواند چند Workflow موازی داشته باشد: `ci.yml` و `codeql.yml` جدا. Required Checkها باید صریح نام Workflow/Job را قفل کنند وگرنه «یک Workflow سبز» برای Merge کافی نیست.

---

## ۴.۳ Job: مرز Isolation

**Job** واحد Isolation است:

- روی یک Runner جدا (معمولاً VM یا Container تمیز) شروع می‌شود؛
- Checkout مخصوص خودش را دارد؛
- متغیرهای محیط Job دیگر را نمی‌بیند مگر Output/Artifact؛
- شکست یک Job می‌تواند بقیه را Cancel کند یا نکند (`fail-fast`).

چرا Job را می‌شکنیم؟

- موازی‌سازی: `lint` و `unit` همزمان؛
- تصویر متفاوت: یک Job روی `windows-latest`، یکی `ubuntu-latest`؛
- حداقل Privilege: Job دیپلوی Secret Prod را دارد، Job تست ندارد.

هزینه: هر Job Checkout و Setup را تکرار می‌کند مگر Cache/Artifact هوشمند باشد. زیاده‌روی در خرد کردن Job، Pipeline را کند و گران می‌کند.

---

## ۴.۴ Step: دستورات داخل Job

Stepها **ترتیبی** روی همان فایل‌سیستم Job اجرا می‌شوند. اگر Step اول `npm ci` کند، Step دوم `node_modules` را دارد.

دو سبک Step در GitHub Actions:

1. **Action آماده:** `uses: actions/checkout@v4`
2. **فرمان Shell:** `run: npm test`

ترتیب مرگبار رایج:

```yaml
- run: npm test      # شکست: node_modules نیست
- run: npm ci
```

ترتیب درست: Checkout → Setup Runtime → نصب وابستگی → Lint/Test → Build → Upload Artifact.

اگر Step میانی شکست بخورد، Stepهای بعدی همان Job اجرا نمی‌شوند (مگر `if: always()` برای Upload لاگ). Jobهای موازی دیگر ممکن است ادامه دهند.

---

## ۴.۵ Stage و وابستگی (`needs`)

Stage یک برچسب ذهنی/پیکربندی است: «اول کیفیت، بعد انتشار».

در GitHub Actions Stage رسمی اجباری نیست؛ با `needs` گراف می‌سازید:

```text
lint ──┐
       ├──► build ──► deploy-staging
test ──┘
```

`deploy-staging` نباید قبل از موفقیت `build` شروع شود. اگر `build` Artifact را Upload کند، `deploy` آن را Download می‌کند — نه اینکه دوباره کامپایل کند.

در GitLab، `stages:` یک لیست ترتیبی است و Jobها `stage: test` می‌گیرند.

---

## ۴.۶ Runner: جایی که فرمان واقعاً اجرا می‌شود

**Runner** ماشین یا Containerی است که Stepها را اجرا می‌کند.

| نوع | مزیت | هزینه / ریسک |
|-----|------|----------------|
| GitHub-hosted / GitLab shared | بدون نگهداری، تمیز بودن نسبی | دقیقهٔ بیلینگ، محدودیت OS/CPU، شبکهٔ خروجی |
| Self-hosted | دسترسی به شبکهٔ داخلی، سخت‌افزار خاص، Cache دیسک | Patch امنیتی، آلودگی ماشین، Secret روی دیسک |
| Runner داخل Kubernetes | مقیاس افقی | پیچیدگی، امنیت Pod، Eviction |

نکات امنیتی که از همین فصل باید بدانید (عمق در [فصل ۱۷](17-security-supply-chain-oidc-and-secrets.md)):

- Jobهای Fork Pull Request را روی Self-hosted با Secret نگذارید؛ کد مهاجم ممکن است روی Runner شما اجرا شود؛
- Runner مشترک آلوده، Cache را مسموم می‌کند؛
- Image Runner باید نسخه‌دار باشد نه `latest` بی‌هویت.

GitHub-hosted در هر Job تقریباً ماشین تازه می‌دهد. Self-hosted ممکن است Workspace قبلی را نگه دارد؛ این «سریع‌تر» است و منبع باگ‌های «روی CI پاس می‌شود چون فایل دیروز مانده».

---

## ۴.۷ Artifact در برابر Cache

این دو را تیم‌ها مدام عوضی می‌گیرند.

| | Artifact (خروجی ساخت) | Cache (شتاب‌دهنده) |
|--|------------------------|---------------------|
| سؤال | چه چیزی را باید نگه دارم چون **محصول این Commit** است؟ | چه چیزی را دوباره دانلود نکنم چون **گران و نسبتاً پایدار** است؟ |
| مثال | `dist/`، `.jar`، گزارش Coverage، Image ID | `node_modules`، کش Gradle، لایه‌های Docker |
| هویت | باید به SHA Commit گره بخورد | کلیدش نسخهٔ Lockfile است |
| اگر خراب/کهنه باشد | نسخهٔ غلط Deploy می‌شود | حداکثر Build کند یا نادر می‌شکند |
| ماندگاری | برای Promote و Rollback لازم | قابل حذف؛ نبودنش باید Build را فقط کند کند نه غلط |

قانون:

> از Cache هرگز به‌عنوان مکانیزم Deploy استفاده نکنید. Artifact را هرگز با کلید مبهم «latest» بدون SHA جایگزین نکنید.

در GitHub Actions: `actions/upload-artifact` و `actions/download-artifact` برای Artifact؛ `actions/cache` برای Cache. Retention Artifact محدود است (مثلاً روزها تا ۹۰ روز بسته به پلن)؛ برای Release واقعی از GitHub Release یا Registry استفاده کنید — [فصل ۹](09-artifacts-releases-and-status-badges.md).

---

## ۴.۸ Workspace، Checkout و «ماشین تمیز»

شروع استاندارد یک Job:

1. Runner Workspace خالی (یا باید خالی فرض شود)؛
2. `checkout` کد همان SHA؛
3. نصب Runtime (`setup-node` با نسخهٔ قفل‌شده)؛
4. نصب وابستگی از Lockfile (`npm ci` نه `npm install` بی‌قفل).

اگر Checkout را فراموش کنید، فرمان‌ها روی Workspace خالی شکست می‌خورند. اگر Checkout پیش‌فرض Branch غلط باشد، «تست سبز» ممکن است کد PR شما نباشد. همیشه SHA را در لاگ اول Job ببینید.

---

## ۴.۹ Matrix، Service Container و Permission (پیش‌نمایش)

سه قابلیت که در فصل‌های بعد عمیق می‌شوند، همین‌جا نام‌گذاری می‌شوند:

- **Matrix:** یک Job تعریف می‌کنید، روی ترکیب‌ها اجرا می‌شود (Node 18/20، OSهای مختلف) — [فصل ۱۰](10-caching-matrix-reusable-workflows.md).
- **Service Container:** کنار Job یک Postgres برای Integration Test — باز هم فصل ۱۰ و ۶.
- **Permissions:** Token پیش‌فرض Job چه دسترسی به Repo دارد؛ حداقل Privilege — [فصل ۷](07-secrets-variables-and-protected-environments.md) و ۱۷.

---

## ۴.۱۰ یک Pipeline مرجع روی کاغذ

برای یک سرویس Node ساده:

| Job | Runner | ورودی | خروجی | شکست یعنی |
|-----|--------|--------|--------|-----------|
| `lint` | ubuntu | کد | هیچ Artifact اجباری | سبک کد یا باگ ایستا |
| `test` | ubuntu | کد + (اختیاری) Postgres | گزارش JUnit / Coverage | رفتار غلط |
| `build` | ubuntu | کد بعد از سبز بودن تست | Artifact `dist/` | بسته‌بندی ناممکن |
| `deploy-staging` | ubuntu + Secret محدود | Artifact `dist/` | نسخه روی Staging | محیط یا Config |

`deploy-staging` به Secret Prod دسترسی ندارد. `lint` و `test` موازی‌اند. `build` به هر دو `needs` دارد.

---

## ۴.۱۱ آنچه هنوز پیاده نمی‌کنیم

این فصل YAML کامل نمی‌نویسد تا مدل در ذهن بنشیند. پیاده‌سازی از [فصل ۵](05-yaml-and-first-github-actions-pipeline.md) با همان آناتومی شروع می‌شود.

---

**جمع‌بندی:** Workflow به رویداد جواب می‌دهد؛ Job روی Runner ایزوله اجرا می‌شود؛ Step فرمان است؛ Artifact محصول Commit است؛ Cache فقط شتاب است. اگر این پنج‌تا قاطی شوند، هم دیباگ سخت می‌شود هم Deploy خطرناک.

**قبلی:** [فصل ۳ — چرخهٔ تحویل](03-sdlc-manual-delivery-and-why-automation.md) | **بعدی:** [فصل ۵ — YAML و اولین Pipeline](05-yaml-and-first-github-actions-pipeline.md)
