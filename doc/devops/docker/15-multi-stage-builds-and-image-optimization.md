<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Multi-stage Build و بهینه‌سازی Image

**پیش‌نیاز:** [فصل ۶](06-dockerfile-building-images.md)

**خروجی:** Image کوچک، سریع و با Attack Surface (سطح حمله) کمتر.

---

**قبلی:** [امنیت](14-security-hardening-and-supply-chain.md) | **بعدی:** [CI/CD](16-ci-cd-and-automation.md)

## ۱. Multi-stage Build

```dockerfile
# stage 1: build
FROM golang:1.22-alpine AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /out/app ./cmd/server

# stage 2: runtime
FROM gcr.io/distroless/static-debian12
COPY --from=builder /out/app /app
USER nonroot:nonroot
ENTRYPOINT ["/app"]
```

فقط Artifact نهایی در Image Runtime — بدون compiler، source، cache.

## ۲. Node.js نمونه

```dockerfile
FROM node:20-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci

FROM node:20-alpine AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

FROM node:20-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package*.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=build /app/dist ./dist
USER node
CMD ["node", "dist/main.js"]
```

## ۳. کاهش حجم

| تکنیک | اثر |
|-------|-----|
| alpine/distroless | Base کوچک |
| multi-stage | حذف build tools |
| `--no-cache` در apk/apt | لایه کوچک‌تر |
| `.dockerignore` | Context کمتر |
| یک RUN برای apt | لایه کمتر |

```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates && \
    rm -rf /var/lib/apt/lists/*
```

## ۴. Cache Mount (BuildKit)

```dockerfile
# syntax=docker/dockerfile:1
RUN --mount=type=cache,target=/root/.npm \
    npm ci
```

## ۵. Secret Mount در Build

```dockerfile
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci
```

Secret در Image باقی نمی‌ماند.

## ۶. اندازه‌گیری

```bash
docker images myapp
docker history myapp:latest
 dive myapp:latest   # ابزار dive
```

## ۷. Anti-pattern

- `FROM ubuntu` + نصب دستی همه‌چیز；
- کپی `node_modules` از Host；
- چند RUN apt بدون cleanup；
- نگه‌داشتن dev dependency در runtime.

## ۸. جمع‌بندی

Multi-stage + distroless = Image Production-grade. فصل ۱۶ Pipeline خودکار.

---

**قبلی:** [امنیت](14-security-hardening-and-supply-chain.md) | **بعدی:** [CI/CD](16-ci-cd-and-automation.md)
