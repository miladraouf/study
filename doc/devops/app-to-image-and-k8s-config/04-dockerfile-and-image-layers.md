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

# ۰۴. Dockerfile و لایه‌های Image

**هدف یادگیری:** ببینید دستورات Dockerfile چطور پروژه/JAR را به Image لایه‌لایه تبدیل می‌کنند؛ مخصوص Spring Boot.

**پیش‌نیاز:** [فصل ۰۳](03-from-source-to-jar.md)؛ برای عمق عمومی Docker: [فصل Dockerfile](../docker/06-dockerfile-building-images.md).

**خروجی پایان فصل:** یک Dockerfile Multi-stage برای Spring Boot می‌نویسید و نقش هر لایه را توضیح می‌دهید.

**قبلی:** [از سورس تا JAR](03-from-source-to-jar.md) | **بعدی:** [Build، Tag، Push](05-build-tag-push-registry.md)

---

## ۱. Image از نظر فیزیکی چیست؟

Image مجموعه‌ای از **Layer**های فقط‌خواندنی است. هر دستور معنادار Dockerfile (مثل `RUN`، `COPY`) معمولاً یک لایه می‌سازد. در اجرا، یک Writable Layer روی آن‌ها می‌نشیند → Container.

```text
Layer: base OS/JRE
Layer: کپی JAR
Layer: (اختیاری) تنظیمات کاربر غیر root
Metadata: ENTRYPOINT / CMD / ENV / EXPOSE
```

`docker history IMAGE` لایه‌ها را نشان می‌دهد.

## ۲. ساده‌ترین Dockerfile (JAR از قبل ساخته‌شده)

فرض: CI قبلاً `mvn package` زده و `target/app.jar` آماده است.

```dockerfile
FROM eclipse-temurin:21-jre-alpine
WORKDIR /app
COPY target/app.jar /app/app.jar
USER nobody
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
```

چه اتفاقی افتاد؟

1. Base Image یک JRE دارد؛
2. JAR شما یک لایهٔ جدید شد؛
3. هنگام `docker run` / Start در K8s، فرمان `java -jar` اجرا می‌شود؛
4. هیچ Secretی Bake نشده؛ Config از Env می‌آید.

## ۳. Multi-stage: Build داخل Docker

وقتی نمی‌خواهید JDK روی ماشین Developer اجباری باشد، یا CI تمیزتر می‌خواهید:

```dockerfile
# ----- stage: build -----
FROM eclipse-temurin:21-jdk-alpine AS build
WORKDIR /workspace
COPY mvnw pom.xml ./
COPY .mvn .mvn
COPY src src
RUN ./mvnw -q -DskipTests package

# ----- stage: run -----
FROM eclipse-temurin:21-jre-alpine
WORKDIR /app
COPY --from=build /workspace/target/*.jar /app/app.jar
USER nobody
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
```

نکات:

- مرحلهٔ `build` در Image نهایی **نمی‌ماند** (فقط خروجی `COPY --from` منتقل می‌شود)؛
- Image نهایی فقط JRE + JAR است → کوچک‌تر و سطح حمله کمتر؛
- Cache بهتر می‌شود اگر اول `pom.xml` را کپی کنید و وابستگی‌ها را جدا Resolve کنید (بهینه‌سازی بعدی).

## ۴. `.dockerignore` را فراموش نکنید

بدون آن، `COPY . .` ممکن است `target/`، `.git/` و فایل‌های محلی را بفرستد داخل Context:

```text
.git
.idea
target
*.md
.env
```

کوچک‌تر بودن Context = Build سریع‌تر و امن‌تر.

## ۵. ENV در Dockerfile در برابر Env کوبرنتیز

```dockerfile
ENV SERVER_PORT=8080
ENV JAVA_OPTS=""
```

- این‌ها **پیش‌فرض** داخل Image هستند؛
- Kubernetes با `env:` در Pod Spec آن‌ها را Override می‌کند؛
- برای Secret از `ENV` در Dockerfile استفاده نکنید — در History Image می‌مانند.

ترتیب ذهنی Override:

```text
پیش‌فرض Dockerfile ENV
  ← env در docker run / Compose
  ← env در Kubernetes Pod
  ← (و در Spring) سیستم Property / CLI args با اولویت بالاتر — فصل ۰۶
```

## ۶. ENTRYPOINT و سیگنال‌ها

فرم exec توصیه می‌شود:

```dockerfile
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
```

نه:

```dockerfile
ENTRYPOINT java -jar /app/app.jar
```

فرم shell مانع دریافت درست SIGTERM می‌شود و Shutdown در کوبرنتیز بد می‌شود.

برای JVM Options رایج:

```dockerfile
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar /app/app.jar"]
```

یا بهتر: استفاده از `JAVA_TOOL_OPTIONS` که JVM خودش می‌خواند — بدون shell wrapper پیچیده.

## ۷. چه چیزی «Image شدن» را تمام می‌کند؟

```bash
docker build -t my-app:1.0.0 .
```

بعد از موفقیت:

- یک Image محلی با Tag `my-app:1.0.0` دارید؛
- لایه‌ها در Storage داکر ذخیره شده‌اند؛
- هنوز روی کوبرنتیز چیزی اجرا نشده تا Push و Deploy کنید — [فصل ۰۵](05-build-tag-push-registry.md).

## ۸. جمع‌بندی

- Dockerfile دستور پخت لایه‌هاست؛ خروجی Image فقط‌خواندنی است.
- برای Spring: JRE + Fat JAR + `java -jar` الگوی پایه است.
- Multi-stage JDK را از Runtime جدا می‌کند.
- Config حساس را در لایه Bake نکنید.

**چک خروج:** Dockerfile Multi-stage بنویسید، `docker build` بزنید، با `docker history` لایه‌ها را ببینید.
