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

# ۱۷. امنیت، Supply Chain، OIDC و Secret

Pipeline به کد، Secret و اغلب شبکهٔ Production دسترسی دارد. مهاجم اگر Workflow را برباید، Deploy را برده است. این فصل تهدیدها و کنترل‌های دفاعی است — بدون آموزش Bypass یا Exploit.

**هدف یادگیری:** مدل تهدید CI را بکشید؛ Pin و حداقل Privilege و تفکیک PR را اعمال کنید؛ OIDC را به‌جای کلید بلندمدت بفهمید؛ جای Scan و SBOM و امضا را در Gate بگذارید.

**پیش‌نیاز:** [فصل ۷ — Secret](07-secrets-variables-and-protected-environments.md)، [فصل ۱۱ — Docker](11-docker-in-ci-images-and-registries.md)

**خروجی پایان فصل:** یک چک‌لیست امنیتی Workflow می‌نویسید که Action را Pin می‌کند، `pull_request_target` ندارد، Prod را با Environment و OIDC (یا Secret محیط) جدا می‌کند.

**قبلی:** [فصل ۱۶ — استراتژی Deploy](16-deployment-strategies-blue-green-canary-rollback.md) | **بعدی:** [فصل ۱۸ — GitOps و IaC](18-gitops-kubernetes-and-infrastructure-as-code.md)

---

## ۱۷.۱ مدل تهدید کوتاه

دارایی‌ها: کد، Secret، Runner، Registry، محیط Prod، اعتماد کاربران به Artifact.

مسیرهای حملهٔ رایج (مفهومی):

| مسیر | نتیجه اگر موفق شود |
|------|---------------------|
| Secret در Git یا لاگ | دسترسی به Cloud/Registry |
| Action/وابستگی مسموم (`tag` متحرک) | اجرای کد مهاجم روی Runner |
| PR مخرب روی Self-hosted + Secret | اجرای کد روی شبکهٔ داخلی |
| دستکاری Artifact بعد از Build | Prod چیزی غیر از کد Reviewشده را می‌راند |
| Privilege زیاد `GITHUB_TOKEN` | تغییر کد یا Release جعلی از داخل Job |
| Dependency confused / registry spoof | بستهٔ هم‌نام مخرب |

دفاع لایه لایه است: هیچ Scanی به‌تنهایی کافی نیست.

---

## ۱۷.۲ کنترل‌های پایه (همان روز اعمال کنید)

1. **Secret در Git نه** — history rewriting کافی نیست اگر یک‌بار Push عمومی شده؛ Secret را Revoke کنید.
2. **`permissions` حداقلی** در هر Workflow.
3. **Environment protection** برای Prod.
4. **Pin Action به SHA** در Repo حساس؛ حداقل به تگ عمده روی Action رسمی.
5. **PR Fork بدون Secret و بدون Self-hosted.**
6. **Branch protection** + ممنوع Force-push روی `main`.
7. **Review اجباری** برای تغییر `.github/workflows/**` (CODEOWNERS).

```gitignore
# نمونهٔ ذهنی CODEOWNERS
/.github/workflows/ @org/platform-team
```

تغییر Pipeline باید سخت‌تر از تغییر یک دکمهٔ UI باشد.

---

## ۱۷.۳ OIDC به‌جای کلید ثابت Cloud

به‌جای ذخیرهٔ `AWS_SECRET_ACCESS_KEY` در GitHub:

1. Job `permissions: id-token: write` می‌گیرد؛
2. GitHub یک JWT کوتاه‌عمر با ادعاهایی مثل Repo، Branch، Environment صادر می‌کند؛
3. Cloud (AWS IAM Role، Azure Federated Identity، GCP Workload Identity) آن JWT را Verify می‌کند و Role موقت می‌دهد.

سود: چیزی برای دزدیدن بلندمدت در Settings Actions نیست؛ محدودیت «فقط همین Repo و همین Environment» در Cloud Enforce می‌شود.

شرط: Trust policy را دقیق بنویسید (`sub` شامل Repo و `environment:production`). Trust شل (`repo:*`) یعنی هر Workflow آن Org می‌تواند Role Prod را بگیرد.

---

## ۱۷.۴ Supply Chain نرم‌افزار

زنجیره: سورس → وابستگی → Build روی Runner → Artifact → Registry → Runtime.

**SLSA** سطوح تضمین Build را توصیف می‌کند. برای شروع عملی:

- Build در CI تمیز نه روی لپ‌تاپ برای Prod؛
- هویت SHA؛
- Provenance (فراداده: کی، کجا، از کدام Commit ساخت).

**SBOM** (Software Bill of Materials): فهرست اجزا. در CI تولید کنید (Syft و مشابه) و کنار Image نگه دارید. SBOM به‌تنهایی حمله را نمی‌گیرد؛ برای پاسخ حادثه («کدام سرویس آن CVE را دارد؟») طلاست.

**امضا:** Cosign/Sigstore Image را امضا می‌کند؛ Cluster می‌تواند فقط Image امضاشده با کلید/Identity مشخص را بپذیرد. این Admission Control است نه جادو: کلید را محافظت کنید.

**Pin وابستگی:** Lockfile، `npm ci`، Digest Image پایه. `latest` در Dockerfile Prod یعنی زنجیره هر روز عوض می‌شود بدون Review.

---

## ۱۷.۵ Scan در Pipeline: SAST، SCA، Container، DAST

| نوع | چه می‌بیند | جای Gate |
|-----|------------|----------|
| SAST | الگوهای خطرناک در سورس | PR؛ False positive را Triage کنید |
| SCA | CVE در وابستگی | PR برای Critical در Prod path |
| Container scan | CVE در Image | بعد از Build، قبل از Push به tag prod |
| Secret scan | کلید در Commit | Pre-receive / GitHub secret scanning |
| DAST | اپ در حال اجرا | Staging دوره‌ای؛ روی هر PR گران |

قانون Gate: **Critical با Exploit شناخته‌شده روی مسیر Prod** را بشکنید. هزار Warning بدون مالک = نادیده گرفته می‌شود. استثنای مستند (`# nosec` معادل) باید Issue داشته باشد.

این مجموعه نحوهٔ حمله را آموزش نمی‌دهد؛ ابزار را در حالت پیش‌فرض فروشنده برای دفاع روشن کنید.

---

## ۱۷.۶ Runner امن

- GitHub-hosted برای PR عمومی مناسب‌تر از Self-hosted است؛
- Self-hosted: OS Patch، User غیرprivileged، جداسازی Job (اپhemerال VM/Container)، دیسک رمز، ممنوع Docker socket خام روی Job غیرقابل‌اعتماد؛
- Cache مشترک بین پروژه‌های با سطح امنیت مختلف نگذارید؛
- لاگ Runner را مانند سیستم Prod نگه دارید.

---

## ۱۷.۷ `pull_request_target` و Actions پرخطر

`pull_request_target` در context ریپوی پایه اجرا می‌شود و به Secret می‌رسد. اگر سپس کد PR را Checkout و `npm test` کنید، Secret در دسترس اسکریپت PR است. این الگو را بدون Review امنیتی Platform استفاده نکنید.

Actionهایی که `pull_request_target` می‌خواهند برای لیبل زدن را با `permissions` خیلی محدود و بدون Checkout کد غیرقابل‌اعتماد نگه دارید.

---

## ۱۷.۸ Provenance یک جمله در CD

Deploy Prod باید بگوید: این Digest را از Registry داخلی کشیدم که توسط Workflow `ci.yml` روی SHA `abc` با OIDC Role `ci-builder` Push شده. اگر Image دستی از لپ‌تاپ Push شده، Gate رد کند.

---

## ۱۷.۹ چک‌لیست امنیتی Workflow

- [ ] `permissions` در سطح Workflow؛
- [ ] Action Pin؛
- [ ] Prod Environment + Reviewer یا Policy معادل؛
- [ ] OIDC یا Secret فقط در Job Deploy؛
- [ ] CODEOWNERS روی `.github/`؛
- [ ] Secret scanning روشن؛
- [ ] SCA/SAST با مالک برای Critical؛
- [ ] Image Digest + (در بلوغ) امضا؛
- [ ] هیچ `pull_request_target` + اجرای کد PR؛
- [ ] Retention لاگ و Audit دسترسی Settings.

---

**جمع‌بندی:** CI دارایی است. حداقل Privilege، Pin، تفکیک PR، OIDC و هویت Artifact دفاع‌های واقعی‌اند. Scan بدون مالک و بدون Gate، گزارش تزئینی است.

**قبلی:** [فصل ۱۶ — استراتژی Deploy](16-deployment-strategies-blue-green-canary-rollback.md) | **بعدی:** [فصل ۱۸ — GitOps و IaC](18-gitops-kubernetes-and-infrastructure-as-code.md)
