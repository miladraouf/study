<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# CI/CD و Automation با Docker

**پیش‌نیاز:** فصل‌های [۶](06-dockerfile-building-images.md)، [۱۰](10-image-management-registries-and-tags.md)، [۱۴](14-security-hardening-and-supply-chain.md)

**خروجی:** Pipeline Build → Scan → Push → Deploy.

---

**قبلی:** [Multi-stage](15-multi-stage-builds-and-image-optimization.md) | **بعدی:** [Production](17-production-patterns-and-operations.md)

## ۱. الگوی Pipeline

```text
commit → lint/test → docker build → scan → push tag → deploy
```

## ۲. GitHub Actions نمونه

```yaml
name: docker-ci
on:
  push:
    branches: [main]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ghcr.io/${{ github.repository }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
      - name: Scan
        run: |
          docker pull ghcr.io/${{ github.repository }}:${{ github.sha }}
          trivy image --exit-code 1 --severity HIGH,CRITICAL ghcr.io/${{ github.repository }}:${{ github.sha }}
```

## ۳. Tag Strategy

| Tag | استفاده |
|-----|---------|
| `sha-abc123` | Immutable deploy |
| `1.2.3` | Release semver |
| `main` | Dev/staging (با احتیاط) |

## ۴. Docker-in-Docker vs Socket

| روش | ریسک |
|-----|------|
| `docker/build-push-action` (پیشنهادی) | پایین‌تر |
| Mount `/var/run/docker.sock` | دسترسی Host |
| DinD | Privileged container |

## ۵. Test در Container

```yaml
- run: docker compose -f compose.test.yaml run --rm test
```

## ۶. Deploy

- SSH + `docker compose pull && up` برای سرور ساده；
- Kubernetes `kubectl set image`；
- ArgoCD / Flux GitOps.

## ۷. Registry Cache

BuildKit GHA cache سرعت rebuild را بالا می‌برد.

## ۸. جمع‌بندی

CI باید Scan و Tag Immutable داشته باشد. فصل ۱۷ الگوی Production.

---

**قبلی:** [Multi-stage](15-multi-stage-builds-and-image-optimization.md) | **بعدی:** [Production](17-production-patterns-and-operations.md)
