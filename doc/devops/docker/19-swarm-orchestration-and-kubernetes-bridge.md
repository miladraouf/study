<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Docker Swarm، Orchestration و پل به Kubernetes

**پیش‌نیاز:** فصل‌های [۸](08-networking-port-mapping-and-dns.md)، [۹](09-docker-compose-multi-container-apps.md)، [۱۷](17-production-patterns-and-operations.md)

**خروجی:** انتخاب Compose vs Swarm vs Kubernetes.

---

**قبلی:** [جزئیات داخلی](18-internals-namespaces-cgroups-and-storage.md) | **بعدی:** [آزمایشگاه](20-hands-on-labs-and-expert-projects.md)

## ۱. چرا Orchestration؟

یک Host + Compose برای Dev کافی است. Production مقیاس‌پذیر نیاز دارد:

- چند Replica
- Self-healing
- Rolling update
- Secret/Config توزیع‌شده
- Service discovery چند Host

## ۲. Docker Swarm

Swarm mode built-in Docker Engine:

```bash
docker swarm init
docker service create --name web -p 80:80 --replicas 3 nginx:alpine
docker service ls
docker service ps web
```

| مفهوم | معنی |
|-------|------|
| Manager node | کنترل Cluster |
| Worker node | اجرای Task |
| Service | تعریف اپ |
| Task | یک Container |

Overlay network بین nodeها. Secret و Config native در Swarm.

### محدودیت Swarm

- اکوسیستم کوچک‌تر از K8s
- Feature پیشرفته کمتر
- Adoption سازمانی کمتر

## ۳. Kubernetes (K8s)

استاندارد de facto برای Cluster بزرگ:

- Pod (گروه Container)
- Deployment، Service، Ingress
- HPA، Operator، CRD

Docker فقط **Container Runtime** (containerd) — `kubectl` Orchestrator است.

برای یادگیری عمیق: [مجموعه microservices — فصل ۱۴](../../architecture/microservices/14-containers-orchestration-and-deployment.md).

## ۴. مقایسه

| | Compose | Swarm | Kubernetes |
|---|---------|-------|------------|
| پیچیدگی | پایین | متوسط | بالا |
| Multi-host | خیر | بله | بله |
| مناسب | Dev، کوچک | SME | Enterprise |
| YAML | compose.yaml | stack | manifests/helm |

## ۵. مسیر مهاجرت

```text
Dev: Compose → CI build Image →
  Small prod: Swarm یا single Compose →
  Scale: Kubernetes + same Image
```

Image OCI در همه یکسان است.

## ۶. Podman و Nomad

جایگزین‌های دیگر — OCI Image مشترک.

## ۷. جمع‌بندی

Compose برای Dev؛ Swarm برای Cluster ساده؛ K8s برای مقیاس و اکوسیستم. Image Docker در همه قابل استفاده است.

---

**قبلی:** [جزئیات داخلی](18-internals-namespaces-cgroups-and-storage.md) | **بعدی:** [آزمایشگاه](20-hands-on-labs-and-expert-projects.md)
