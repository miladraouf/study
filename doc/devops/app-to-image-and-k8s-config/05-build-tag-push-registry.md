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

# ۰۵. Build، Tag، Push به Registry

**هدف یادگیری:** Image ساخته‌شده را هویت بدهید، به Registry بفرستید و بفهمید کوبرنتیز از کجا آن را می‌کشد.

**پیش‌نیاز:** [فصل ۰۴](04-dockerfile-and-image-layers.md)

**خروجی پایان فصل:** Image را با Tag معنادار Push می‌کنید و در Deployment به همان مرجع اشاره می‌کنید.

**قبلی:** [Dockerfile](04-dockerfile-and-image-layers.md) | **بعدی:** [Externalized Configuration](06-spring-externalized-config.md)

---

## ۱. Build محلی

```bash
docker build -t my-app:1.0.0 .
docker images my-app
```

`-t` فقط یک **نام انسانی (Tag)** است. هویت قطعی لایهها **Digest** است:

```bash
docker image inspect my-app:1.0.0 --format '{{.Id}}'
docker build -t my-app:1.0.0 . --metadata-file meta.json
```

در Production ترجیح: Deploy با Digest (`image@sha256:...`) تا Tag جابه‌جا نشود.

## ۲. Registry چیست؟

Registry مخزن Imageهاست: Docker Hub، Harbor، GHCR، ECR، ACR، Registry داخلی شرکت.

کوبرنتیز روی Node معمولاً مستقیم از Dockerfile شما Build نمی‌کند؛ می‌گوید:

```yaml
image: registry.example.com/team/my-app:1.0.0
```

kubelet آن را **Pull** می‌کند (اگر روی Node نباشد).

## ۳. Tag و Push

```bash
docker tag my-app:1.0.0 registry.example.com/team/my-app:1.0.0
docker tag my-app:1.0.0 registry.example.com/team/my-app:git-abc1234
docker login registry.example.com
docker push registry.example.com/team/my-app:1.0.0
docker push registry.example.com/team/my-app:git-abc1234
```

قراردادهای خوب Tag:

| الگو | مثال | کاربرد |
|------|------|--------|
| SemVer | `1.2.3` | Release انسانی |
| Git SHA | `git-a1b2c3d` | Trace به Commit |
| Branch+Build | `main-542` | CI موقت |
| `latest` | — | فقط برای Demo؛ در Prod خطرناک |

## ۴. اتصال به Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: my-app
  template:
    metadata:
      labels:
        app: my-app
    spec:
      containers:
        - name: my-app
          image: registry.example.com/team/my-app:1.0.0
          ports:
            - containerPort: 8080
          # env در فصل ۰۹
```

جریان:

```text
kubectl apply
  → کنترلر Deployment ReplicaSet می‌سازد
  → Pod زمان‌بندی می‌شود روی Node
  → runtime Image را Pull می‌کند
  → Container Start با ENTRYPOINT
```

اگر ImagePullBackOff دیدید: Tag اشتباه، Registry خصوصی بدون imagePullSecrets، یا شبکه.

## ۵. Image محلی در برابر خوشه

| محیط | چطور Image می‌رسد؟ |
|------|---------------------|
| Docker Desktop لوکال | گاهی Build محلی کافی است (`imagePullPolicy: IfNotPresent`) |
| خوشه واقعی | باید در Registry قابل Pull باشد |
| Kind / Minikube | گاهی `kind load docker-image` یا Registry محلی |

بدون فهم این تفاوت، «لوکال کار می‌کند، خوشه Image ندارد» گیج‌کننده است.

## ۶. تفکیک مسئولیت با Config

Push کردن Image **Config دیتابیس را عوض نمی‌کند**. دو Pipeline جدا:

1. **Build/Push Image** وقتی کد عوض شد؛
2. **تغییر ConfigMap/Secret** وقتی فقط تنظیمات محیط عوض شد — اغلب بدون Image جدید.

اگر برای عوض کردن URL دیتابیس دوباره Build می‌کنید، به [فصل ۰۲](02-baked-vs-runtime-config.md) برگردید.

## ۷. جمع‌بندی

- Build → Image محلی؛ Push → قابل استفاده توسط خوشه.
- Tag نام است؛ Digest هویت قطعی.
- Deployment فقط به Image اشاره می‌کند؛ Env جدا تزریق می‌شود.

**چک خروج:** Image را Push کنید و یک Deployment مینیمال با همان `image:` اعمال کنید (Env را در فصل ۰۹ اضافه می‌کنید).
