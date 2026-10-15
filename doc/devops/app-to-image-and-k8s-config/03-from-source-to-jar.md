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

# ۰۳. از سورس تا JAR

**هدف یادگیری:** بفهمید قبل از Docker، پروژهٔ Spring Boot به چه Artifactی تبدیل می‌شود و همان Artifact بعداً داخل Image می‌رود.

**پیش‌نیاز:** [فصل ۰۲](02-baked-vs-runtime-config.md)؛ آشنایی سطحی با Maven مفید است — عمق در [Build و Maven](../../java/build-and-maven/00-README.md).

**خروجی پایان فصل:** با `jar tf` بگویید `application.yml` و کلاس‌ها کجایند؛ فرق Fat JAR و Thin را بدانید.

**قبلی:** [Bake در برابر Runtime](02-baked-vs-runtime-config.md) | **بعدی:** [Dockerfile و لایه‌ها](04-dockerfile-and-image-layers.md)

---

## ۱. چرا قبل از Image باید JAR را بفهمید؟

Docker «پروژهٔ Maven» را جادویی اجرا نمی‌کند. یکی از این دو اتفاق می‌افتد:

1. **لوکال/CI اول JAR می‌سازد**، بعد Dockerfile فقط JAR را کپی می‌کند؛ یا
2. **داخل Dockerfile** مرحلهٔ Build اجرا می‌شود (`RUN mvn package`) و باز هم خروجی همان JAR است.

در هر دو حالت، قرارداد اجرایی معمولاً این است:

```bash
java -jar app.jar
```

پس Image اغلب = **JRE + یک Fat JAR + فرمان اجرا**.

## ۲. مسیر Maven کوتاه

```text
src/main/java      → compile → target/classes/*.class
src/main/resources → copy    → target/classes/application.yml و ...
dependencies       → resolve → در Fat JAR جاسازی می‌شوند
package            →         → target/my-app-1.0.0.jar
```

فرمان رایج:

```bash
./mvnw -DskipTests package
```

خروجی: `target/*.jar` — برای Spring Boot معمولاً **Executable Fat JAR** (همهٔ وابستگی‌ها داخلش).

جزئیات فازها: مجموعهٔ Maven؛ اینجا فقط نقش Artifact در مسیر Image مهم است.

## ۳. داخل Fat JAR چه خبر است؟

```bash
jar tf target/my-app-1.0.0.jar | head
```

ساختار تقریبی Spring Boot:

```text
BOOT-INF/classes/          ← کد شما + application.yml
BOOT-INF/lib/              ← وابستگی‌ها (spring-*.jar و ...)
org/springframework/boot/loader/  ← Loader برای java -jar
META-INF/MANIFEST.MF       ← Main-Class و Start-Class
```

نکتهٔ مهم برای Config:

- `application.yml` زیر `BOOT-INF/classes/` است؛
- وقتی Container بالا می‌آید، Spring آن را از Classpath می‌خواند؛
- Env بیرونی هنوز می‌تواند Override کند — [فصل ۰۶](06-spring-externalized-config.md).

## ۴. بررسی سریع قبل از Docker

```bash
# اجرا لوکال مثل Production
java -jar target/my-app-1.0.0.jar

# با Env مثل Kubernetes
set SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:5432/app
java -jar target/my-app-1.0.0.jar
```

اگر لوکال با Env کار کرد، احتمال زیاد همان قرارداد روی کوبرنتیز هم کار می‌کند — مشروط به نام متغیر درست ([فصل ۰۷](07-yml-placeholders-and-relaxed-binding.md)).

## ۵. Layered JAR (پیش‌نمایش)

Spring Boot می‌تواند JAR را به لایه‌های منطقی بشکند (dependencies، spring-boot-loader، application) تا Image Cache بهتری داشته باشید. جزئیات در [فصل ۱۳](13-advanced-build-jib-buildpacks-layered.md). در سطح مبانی کافی است بدانید: **اول JAR درست، بعد Image بهینه**.

## ۶. Gradle هم همان ایده است

```bash
./gradlew bootJar
```

خروجی در `build/libs/` — باز هم `java -jar`. تفاوت Tool؛ قرارداد Image یکی است.

## ۷. جمع‌بندی

- Docker پروژه را «مستقیم» نمی‌فهمد؛ Artifact را می‌فهمد.
- Fat JAR = کد + Resource + وابستگی‌ها + Loader.
- `application.yml` داخل JAR است؛ مقادیر محیط از بیرون می‌آیند.

**چک خروج:** یک JAR بسازید، با `jar tf` مسیر `application.yml` را پیدا کنید، یک‌بار با Env لوکال اجرا کنید.
