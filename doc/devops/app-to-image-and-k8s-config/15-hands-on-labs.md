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

# ۱۵. آزمایشگاه‌های عملی

**هدف یادگیری:** مسیر Source → Image → Pod → Env → Spring را یک‌بار دست‌به‌کیبورد طی کنید.

**پیش‌نیاز:** فصل‌های ۰۱ تا ۱۴؛ دسترسی به Docker؛ ترجیحاً یک خوشهٔ کوچک (Kind / Minikube / Docker Desktop Kubernetes).

**خروجی پایان فصل:** یک سرویس نمونه با ConfigMap/Secret روی خوشه پاسخ می‌دهد.

**قبلی:** [امنیت](14-security-immutable-images-secrets.md) | **بعدی:** [واژه‌نامه و چک‌لیست](16-glossary-and-checklists.md)

---

## آزمایشگاه ۱ — JAR و Env لوکال (۳۰ دقیقه)

1. یک Spring Boot خالی با Web بسازید.
2. در `application.yml`:

```yaml
server:
  port: ${SERVER_PORT:8080}
app:
  message: ${APP_MESSAGE:hello-local}
```

3. یک Controller که `app.message` را برمی‌گرداند (`@ConfigurationProperties` یا `@Value`).
4. `mvn -DskipTests package` سپس:

```bash
java -jar target/*.jar
# در ترمینال دیگر
curl localhost:8080/...

set APP_MESSAGE=from-env
java -jar target/*.jar
```

موفقیت: بدون Rebuild JAR، پیام عوض می‌شود.

## آزمایشگاه ۲ — Docker Image (۴۵ دقیقه)

1. Dockerfile Multi-stage از [فصل ۰۴](04-dockerfile-and-image-layers.md) را بنویسید.
2. Build:

```bash
docker build -t demo-app:1.0.0 .
docker run --rm -p 8080:8080 -e APP_MESSAGE=from-docker demo-app:1.0.0
```

3. با `docker history demo-app:1.0.0` لایه‌ها را ببینید.

موفقیت: همان قرارداد Env روی Container کار می‌کند.

## آزمایشگاه ۳ — Kubernetes ConfigMap/Secret (۶۰–۹۰ دقیقه)

1. Image را به Registry در دسترس خوشه Push کنید (یا `kind load`).
2. ConfigMap و Secret و Deployment از [فصل ۰۹](09-k8s-env-configmap-secret.md) را اعمال کنید؛ `APP_MESSAGE` را در ConfigMap بگذارید.
3. Port-forward و curl.
4. ConfigMap را عوض کنید؛ **بدون restart** curl بزنید — انتظار: مقدار قدیمی.
5. `kubectl rollout restart` — انتظار: مقدار جدید.
6. عمداً نام Env را غلط کنید و با چک‌لیست [فصل ۱۲](12-common-mistakes-debugging.md) پیدا کنید.

موفقیت: تفاوت «تغییر ConfigMap» و «اعمال روی Process» را تجربه کرده‌اید.

## آزمایشگاه ۴ — فایل Mount (۴۵ دقیقه)

1. ConfigMap فایلی با `application-prod.yml` بسازید ([فصل ۱۰](10-volume-mount-and-spring-config-location.md)).
2. Mount روی `/config` + `SPRING_CONFIG_ADDITIONAL_LOCATION` + `SPRING_PROFILES_ACTIVE=prod`.
3. کلید تودرتو را از فایل بخوانید.

موفقیت: ترکیب Env و فایل را دیده‌اید.

## آزمایشگاه ۵ (Expert) — Digest و غیرقابل‌تغییر بودن

1. Image را Push کنید و Digest را بردارید.
2. Deployment را با `image@sha256:...` بنویسید.
3. همان Tag را با محتوای دیگر Push کنید؛ ثابت کنید Pod با Digest عوض نمی‌شود تا Manifest عوض شود.

موفقیت: خطر `latest`/Tag شناور را حس کرده‌اید.

---

## معیار اتمام مسیر Expert

- می‌توانید به همکار توضیح دهید Image شدن یعنی چه؛
- می‌توانید از `printenv` تا DataSource مسیر را بکشید؛
- می‌توانید یک باگ Config را در کمتر از ۱۵ دقیقه ایزوله کنید.
