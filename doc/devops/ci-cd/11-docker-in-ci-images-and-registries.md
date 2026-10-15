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

# ۱۱. Docker در CI: Image و Registry

وقتی Artifact یک Container Image باشد، CI و CD به Registry وصل می‌شوند. این فصل نقش Docker را در Pipeline می‌گوید، نه بازنویسی کل Docker — جزئیات Image و Dockerfile در [مجموعهٔ Docker](../docker/00-README.md).

**هدف یادگیری:** در CI Image بسازید، با Tag و Digest هویت بدهید، به Registry Push کنید، و همان Digest را Deploy کنید نه `latest`.

**پیش‌نیاز:** [فصل ۱۰ — Cache و Matrix](10-caching-matrix-reusable-workflows.md)؛ آشنایی با `docker build` در حد فصل‌های Daily Use داکر.

**خروجی پایان فصل:** Workflowای توصیف می‌کنید که بعد از Test، Image را Build و Push می‌کند و Tag آن شامل SHA است.

**قبلی:** [فصل ۱۰ — Cache، Matrix و Reusable Workflow](10-caching-matrix-reusable-workflows.md) | **بعدی:** [فصل ۱۲ — Delivery در برابر Deployment](12-continuous-delivery-vs-deployment.md)

---

## ۱۱.۱ چرا Docker در CI؟

سه نقش جدا:

1. **محیط اجرای Job:** `container: node:20` تا Runtime قفل شود؛
2. **ابزار ساخت:** Job روی Ubuntu، داخلش `docker build`؛
3. **محصول:** Image همان Artifact قابل Deploy.

قاطی کردن ۱ و ۳ یعنی Image تست را به Prod بفرستید. Image محصول باید از Dockerfile برنامه ساخته شود؛ Image Job فقط ابزار است.

---

## ۱۱.۲ Build در GitHub Actions

GitHub-hosted Docker دارد. الگوی رایج با Buildx:

```yaml
jobs:
  docker:
    needs: [unit]
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v4

      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - uses: docker/setup-buildx-action@v3

      - uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: |
            ghcr.io/${{ github.repository }}:${{ github.sha }}
            ghcr.io/${{ github.repository }}:main
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

توضیح Tag:

- `:SHA` غیرقابل حرکت برای Promote؛
- `:main` راحتی انسان (حرکت می‌کند — برای Prod کافی نیست).

`latest` را برای Prod استفاده نکنید. Digest (`sha256:...`) بعد از Push در لاگ Buildx هست؛ CD باید Digest یا Tag SHA را به Orchestrator بدهد.

---

## ۱۱.۳ Registryها

| Registry | نکته |
|----------|------|
| GHCR (ghcr.io) | نزدیک GitHub؛ Permission با `packages` |
| Docker Hub | Rate limit روی Pull ناشناس |
| GitLab Container Registry | کنار GitLab CI طبیعی است |
| ECR / ACR / GCR / GAR | نزدیک Cloud Deploy؛ OIDC بهتر از کلید ثابت |

Login با Token حداقل‌دسترسی. Password حساب شخصی را در Secret تیم نگذارید.

---

## ۱۱.۴ ترتیب: Test اول، Image بعد؟

دو مکتب:

**الف) تست روی Runner، بعد Build Image**  
سریع‌تر برای واحد؛ ممکن است OS Runner با Image Prod فرق کند.

**ب) اول Image، بعد `docker run` همان Image برای تست**  
«همان بایت که تست شد Deploy می‌شود» — کندتر و صحیح‌تر برای تحویل.

ترکیب عملی:

1. Unit سریع روی Runner (بازخورد دقیقهٔ ۲)؛
2. Build Image؛
3. Integration/Smoke با `docker run image@sha256:...`؛
4. Push فقط اگر ۳ سبز باشد.

Push قبل از تست Integration، Registry را با Image قرمز پر می‌کند. Tag `pr-123` جدا از Tag `main` نگه دارید.

---

## ۱۱.۵ Multi-stage و اندازه در CI

Dockerfile چندمرحله‌ای Image نهایی را کوچک می‌کند و زمان Pull در Deploy را کم می‌کند. در CI:

- لایهٔ وابستگی را طوری بچینید که Cache بخورد (`COPY package-lock.json` قبل از `COPY` کل سورس)؛
- Secret را با `RUN --mount=type=secret` بدهید نه `ARG` که در History بماند.

جزئیات بهینه‌سازی Dockerfile در مجموعهٔ Docker؛ اینجا فقط اثر Pipeline: Cache miss به‌خاطر `COPY .` در خط اول، هر Commit را از صفر می‌سازد.

---

## ۱۱.۶ Image به‌عنوان محیط Job

```yaml
jobs:
  unit:
    runs-on: ubuntu-latest
    container:
      image: node:20.11.1-bookworm
    steps:
      - uses: actions/checkout@v4
      - run: npm ci && npm test
```

نکته: `actions/checkout` باید با این الگو سازگار باشد (معمولاً هست). Docker-in-Docker برای `docker build` داخل `container:` پیچیده است — برای Build Image بهتر است Job معمولی با Docker Host باشد نه Container تو در تو مگر بدانید.

نسخهٔ Image Job را Pin کنید (`20.11.1`) نه فقط `node:20` اگر تکرارپذیری برایتان حیاتی است.

---

## ۱۱.۷ امنیت پایهٔ Image در Pipeline

حداقل‌هایی که همین‌جا جا دارند (عمق در [فصل ۱۷](17-security-supply-chain-oidc-and-secrets.md)):

- Image پایه از منبع معتبر با Digest؛
- Scan آسیب‌پذیری (Trivy/Grype) به‌عنوان Job؛ Gate سخت روی Critical برای `main`؛
- عدم اجرای Container Prod با User root در Dockerfile نهایی؛
- SBOM کنار Image.

نمونهٔ مفهومی Scan:

```yaml
- uses: aquasecurity/trivy-action@0.24.0
  with:
    image-ref: ghcr.io/${{ github.repository }}:${{ github.sha }}
    exit-code: "1"
    severity: CRITICAL
```

نسخهٔ Action را در زمان استفاده به‌روز و Pin کنید.

---

## ۱۱.۸ Compose در CI

`docker compose up -d` + تست HTTP برای Stack چندسرویسه مناسب Integration است. در پایان `docker compose down -v` تا Volume تست نماند — روی GitHub-hosted Job می‌میرد؛ روی Self-hosted حیاتی است.

---

## ۱۱.۹ چک‌لیست

- [ ] Image محصول Tag SHA (و ترجیحاً Digest) دارد؛
- [ ] `latest` تنها برچسب انسانی است نه هویت Prod؛
- [ ] Test واحد سریع جدا از Build سنگین Image؛
- [ ] Login Registry با Token محدود؛
- [ ] Cache Build باعث نشدن استفاده از لایهٔ Secretدار نشود.

---

**جمع‌بندی:** در CI، Docker یا Runtime Job است یا Artifact قابل‌ثبت در Registry. CD باید Digest/SHA را Promote کند. `latest` دشمن تکرارپذیری است.

**قبلی:** [فصل ۱۰ — Cache، Matrix و Reusable Workflow](10-caching-matrix-reusable-workflows.md) | **بعدی:** [فصل ۱۲ — Delivery در برابر Deployment](12-continuous-delivery-vs-deployment.md)
