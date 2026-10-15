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

# ۱۰. Mount فایل و spring.config.location

**هدف یادگیری:** بفهمید غیر از Env، می‌توانید کل فایل YAML را از Volume به اپ بدهید و Spring از کجا آن را می‌خواند.

**پیش‌نیاز:** [فصل ۰۹](09-k8s-env-configmap-secret.md)

**خروجی پایان فصل:** یک ConfigMap فایلی را Mount می‌کنید و با `SPRING_CONFIG_ADDITIONAL_LOCATION` یا مسیر استاندارد به Spring معرفی می‌کنید.

**قبلی:** [تزریق Env](09-k8s-env-configmap-secret.md) | **بعدی:** [Profile و چند محیط](11-profiles-and-multi-env.md)

---

## ۱. چرا گاهی Env کافی نیست؟

Env برای کلید-مقدار عالی است. وقتی Config بزرگ، تو در تو، یا لیست‌های پیچیده دارید، فایل YAML روی دیسک خواناتر است.

دو الگوی رایج در K8s:

1. **Env از ConfigMap** (فصل ۰۹) — کلیدهای تخت؛
2. **فایل از ConfigMap به‌صورت Volume** — محتوای چندخطی.

## ۲. ConfigMap به‌صورت فایل

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-app-file-config
data:
  application-prod.yml: |
    server:
      port: 8080
    app:
      payment:
        base-url: https://pay.internal.example
        timeouts:
          connect-ms: 2000
          read-ms: 5000
```

Mount در Pod:

```yaml
volumeMounts:
  - name: app-config
    mountPath: /config
    readOnly: true
volumes:
  - name: app-config
    configMap:
      name: my-app-file-config
```

نتیجه داخل Container: فایل `/config/application-prod.yml`.

## ۳. چطور Spring را به آن فایل وصل کنیم؟

### روش A — مسیر اضافی

```yaml
env:
  - name: SPRING_CONFIG_ADDITIONAL_LOCATION
    value: file:/config/
  - name: SPRING_PROFILES_ACTIVE
    value: prod
```

Spring فایل‌های application در آن مسیر را هم در نظر می‌گیرد (بسته به نام و Profile).

### روش B — جایگزین کامل (با احتیاط)

```yaml
env:
  - name: SPRING_CONFIG_LOCATION
    value: optional:classpath:/;file:/config/
```

`SPRING_CONFIG_LOCATION` رفتار جست‌وجو را عوض می‌کند؛ اشتباه تنظیم کردنش یعنی از دست دادن `application.yml` داخل JAR. برای شروع، **Additional** امن‌تر است.

### روش C — فقط Secret به‌صورت فایل

بعضی تیم‌ها پسورد را Env نمی‌کنند:

```yaml
volumeMounts:
  - name: db-password
    mountPath: /var/secrets/db
    readOnly: true
```

و در YAML:

```yaml
spring:
  datasource:
    password: ${DB_PASSWORD_FILE}
```

یا با کد سفارشی خواندن فایل؛ یا Spring Cloud / مکانیزم‌های `_FILE` در بعضی استک‌ها. الگوی «فایل Secret» در سیاست‌های امنیتی سخت رایج است.

## ۴. مقایسهٔ سریع Env در برابر فایل

| معیار | Env | فایل Mount |
|-------|-----|------------|
| سادگی Spring Binding | عالی | خوب با config location |
| Config تو در تو | ضعیف (رشتهٔ تخت) | عالی |
| مشاهده در `printenv` | بله | خیر (محتوای فایل) |
| به‌روزرسانی بدون Restart | معمولاً خیر | فایل عوض می‌شود ولی اپ باید Reload بداند |
| Secret در لیست Env پروسس | دیده می‌شود | فقط فایل |

بسیاری از سرویس‌های Spring ترکیبی کار می‌کنند: Env برای چند کلید حیاتی + فایل برای بخش بزرگ.

## ۵. دام رایج Mount

- Mount روی مسیری که با فایل حیاتی Image تداخل دارد؛
- فراموش کردن `SPRING_PROFILES_ACTIVE=prod` وقتی فایل `application-prod.yml` است؛
- انتظار که تغییر ConfigMap فوری بدون Restart منطق اپ را عوض کند.

## ۶. جمع‌بندی

- Volume فایل Config را وارد Container می‌کند؛ Spring باید صریحاً (یا با قرارداد نام) آن را بخواند.
- `SPRING_CONFIG_ADDITIONAL_LOCATION=file:/config/` الگوی امن شروع است.
- Env و فایل مکمل‌اند نه دشمن.

**چک خروج:** یک YAML را Mount کنید و با Actuator یا رفتار اپ ثابت کنید کلیدهای فایل اعمال شده‌اند.
