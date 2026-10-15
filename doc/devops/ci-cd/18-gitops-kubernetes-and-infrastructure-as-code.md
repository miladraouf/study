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

# ۱۸. GitOps، Kubernetes و Infrastructure as Code

CD همیشه «اسکریپت `kubectl apply` داخل GitHub Actions» نیست. GitOps می‌گوید وضعیت مطلوب در Git است و یک Agent داخل Cluster آن را همگام می‌کند. این فصل مرز CI با CD روی Kubernetes و ربط به IaC است — نه آموزش کامل K8s.

**هدف یادگیری:** GitOps را از CI-driven Deploy جدا کنید؛ بگویید Image Digest چگونه به Manifest می‌رسد؛ نقش Terraform/Ansible را نسبت به Pipeline اپ مشخص کنید.

**پیش‌نیاز:** [فصل ۱۶ — استراتژی Deploy](16-deployment-strategies-blue-green-canary-rollback.md)، [فصل ۱۱ — Image](11-docker-in-ci-images-and-registries.md)

**خروجی پایان فصل:** برای یک سرویس روی Cluster، جریان «CI Image می‌سازد، GitOps آن را اعمال می‌کند» را گام‌به‌گام می‌نویسید و می‌گویید Secret Cluster از کجا می‌آید (نه از YAML ساده در Git).

**قبلی:** [فصل ۱۷ — امنیت Supply Chain](17-security-supply-chain-oidc-and-secrets.md) | **بعدی:** [فصل ۱۹ — عملکرد و Monorepo](19-performance-cost-concurrency-and-monorepos.md)

---

## ۱۸.۱ دو مکتب Deploy به Kubernetes

**CI-driven (Push):** Workflow بعد از Build، با kubeconfig یا OIDC به Cluster وصل می‌شود و `kubectl apply` / Helm upgrade می‌زند.

مزیت: یک جا، ساده برای شروع.  
ضرر: CI به شبکهٔ Cluster نیاز دارد؛ Secret kubeconfig در GitHub؛ Audit پخش؛ همگام‌سازی دستی اگر کسی داخل Cluster عوض کند.

**GitOps (Pull):** Manifest (یا Helm values) در Git. Agent (Argo CD، Flux) داخل Cluster Git را می‌خواند و وضعیت را اعمال می‌کند.

مزیت: Cluster به بیرون Push اجباری ندارد (Pull)؛ Git منبع حقیقت؛ Drift دیده می‌شود.  
ضرر: دو Repo یا دو پوشه (اپ و config)؛ یادگیری Agent؛ هنوز باید Image را از CI به Registry برسانید.

هر دو «CD» هستند. GitOps جادو نیست؛ قرارداد همگام‌سازی است.

---

## ۱۸.۲ جریان مرجع GitOps

```text
PR کد اپ → CI test → build Image → push Digest
        → CI PR خودکار روی Repo Manifest (به‌روزرسانی tag/digest)
        → Review (یا خودکار روی staging namespace)
        → Merge Manifest
        → Argo/Flux Apply
        → Sync status در UI Agent
```

نکتهٔ حیاتی: **CI نباید به Prod `kubectl` بزند** اگر GitOps را انتخاب کردید؛ وگرنا دو منبع حقیقت دارید.

به‌روزرسانی Digest در Manifest باید Review شود یا با Rule (فقط bump Image در path مشخص) خودکار Merge شود. خودکار کامل روی Prod یعنی Continuous Deployment از مسیر Git.

---

## ۱۸.۳ Manifest و Kustomize / Helm

وضعیت مطلوب: Deployment، Service، HPA، Ingress. نسخهٔ Image:

```yaml
image: ghcr.io/org/app@sha256:abcd...
```

بهتر از `:latest` یا حتی `:main`. Tag SemVer به‌علاوه Digest در فیلد `image` ایده‌آل است اگر Platform پشتیبانی کند.

Kustomize overlay برای `staging` / `prod`. Helm values جدا. CI اپ معمولاً Helm را Render نمی‌کند مگر Template تست شود (`helm lint`, `kubeconform`).

---

## ۱۸.۴ Secret در Cluster

Secret را Plain در Git نگذارید. گزینه‌ها (دفاعی، در حد انتخاب):

- Sealed Secrets / SOPS با کلید در Cluster؛
- External Secrets Operator از Vault / Cloud Secret Manager؛
- CSI driver.

GitOps فایل رمزشده را نگه می‌دارد نه رمز باز. Pipeline اپ نیازی به دانستن رمز DB Prod ندارد.

---

## ۱۸.۵ Infrastructure as Code در کنار CI اپ

Terraform / Pulumi / CloudFormation **زیرساخت** را می‌سازند: VPC، Cluster، Bucket، DNS. Pipeline جدا با State قفل‌شده:

| Pipeline | محصول | فرکانس |
|----------|--------|---------|
| App CI/CD | Image و Deploy سرویس | بالا |
| Infra CI | Plan روی PR، Apply با Approval | پایین |

روی PR Terraform: `terraform plan` و ذخیرهٔ Plan به‌عنوان Artifact؛ Apply همان Plan روی `main` — نه `plan` دوباره که Drift زمانی بسازد.

Ansible بیشتر پیکربندی VM است؛ در مدل Container کمتر در مسیر داغ اپ است.

قاطی نکنید: هر Merge فیچر نباید Cluster جدید بسازد. عمر Infra طولانی‌تر از نسخهٔ اپ است.

---

## ۱۸.۶ Policy روی Cluster

Admission: فقط Image از Registry داخلی؛ فقط Digest امضاشده؛ محدودیت Privilege Pod. این مکمل CI Scan است: حتی اگر کسی `kubectl` دستی بزند، Policy رد می‌کند.

GitOps + Policy = CD با ترمز. جزئیات Platform در [فصل ۲۱](21-platform-architecture-policy-as-code.md).

---

## ۱۸.۷ Preview Environment

برای هر PR یک Namespace موقت:

- CI Image `pr-123` می‌سازد؛
- GitOps یا Job CI Namespace را با Helm می‌سازد؛
- URL در کامنت PR؛
- بعد از Merge/بستن PR پاک‌سازی اجباری (Cron).

هزینه و امنیت: Namespace باید NetworkPolicy داشته باشد تا PR به Prod DB نرسد.

---

## ۱۸.۸ چه زمانی GitOps نکنید

- یک VM و یک سرویس: `deploy.sh` + SSH/WinRM کافی است؛
- تیم هنوز Image Digest و Registry ندارد؛
- Cluster پایدار نیست و Agent هر پنج دقیقه Sync را خراب می‌کند.

اول Artifact نسخه‌دار، بعد GitOps.

---

## ۱۸.۹ چک‌لیست

- [ ] یک منبع حقیقت برای Prod Apply (یا CI یا Agent، نه هر دو)؛
- [ ] Image با Digest در Manifest؛
- [ ] Secret باز در Git نیست؛
- [ ] Terraform plan در PR؛ Apply جدا با Lock State؛
- [ ] پاک‌سازی Preview؛
- [ ] دسترسی `kubectl` انسانی به Prod محدود و Auditدار.

---

**جمع‌بندی:** GitOps یعنی Cluster Git را Pull می‌کند؛ CI هنوز Image می‌سازد. IaC زیرساخت را با آهنگ آهسته‌تر از اپ تغییر می‌دهد. دو منبع حقیقت برای Apply، Drift و حادثه می‌سازد.

**قبلی:** [فصل ۱۷ — امنیت Supply Chain](17-security-supply-chain-oidc-and-secrets.md) | **بعدی:** [فصل ۱۹ — عملکرد و Monorepo](19-performance-cost-concurrency-and-monorepos.md)
