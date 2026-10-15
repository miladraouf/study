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

# ۰۲. داخل Image در برابر Config بیرونی

**هدف یادگیری:** تصمیم بگیرید چه چیزی باید داخل Image «پخته» شود و چه چیزی باید در Runtime از بیرون بیاید.

**پیش‌نیاز:** [فصل ۰۱](01-mental-model-pipeline.md)

**خروجی پایان فصل:** برای ۱۰ مقدار نمونه (URL، Secret، Port، Feature Flag، …) می‌گویید Bake یا Runtime.

**قبلی:** [مدل ذهنی](01-mental-model-pipeline.md) | **بعدی:** [از سورس تا JAR](03-from-source-to-jar.md)

---

## ۱. اصل Twelve-Factor در یک خط

> **Config محیط را در Environment نگه دارید؛ کد را یکسان بین Staging و Production نگه دارید.**

یعنی یک Image واحد (یا حداقل یک Artifact واحد) برای چند محیط؛ تفاوت محیط‌ها از Env / ConfigMap / Secret می‌آید — نه از Rebuild با `application-prod.yml` پر از پسورد.

## ۲. Bake (پختن داخل Image) یعنی چه؟

هر چیزی که در Build داخل لایه کپی یا نصب شود، برای عمر آن Image **ثابت** است مگر Image جدید بسازید:

- کلاس‌های کامپایل‌شده و وابستگی‌های JAR؛
- نسخهٔ JDK/JRE پایه؛
- فایل‌های استاتیک UI که داخل Artifact هستند؛
- `ENV`هایی که در Dockerfile با مقدار ثابت نوشته‌اید (اغلب ضدالگو برای Secret).

```dockerfile
# این مقدار داخل Image قفل می‌شود
ENV APP_NAME=payments-api
```

`APP_NAME` اگر واقعاً هویت ثابت سرویس است، Bake قابل قبول است. اگر پسورد است — اشتباه است.

## ۳. Runtime Config یعنی چه؟

هر چیزی که **بدون Rebuild Image** می‌تواند عوض شود:

| روش | مثال | کی استفاده؟ |
|-----|------|-------------|
| Environment Variable | `DB_HOST=postgres` | رایج‌ترین برای Spring |
| فایل روی Volume | `/config/application.yml` | Config بزرگ یا ساختاریافته |
| Argument خط فرمان | `--server.port=8081` | Override سریع / Debug |
| Secret Mount به‌صورت فایل | `/var/secrets/db-password` | امن‌تر از Env در بعضی سیاست‌ها |

Kubernetes این‌ها را از Manifest، ConfigMap و Secret تأمین می‌کند — [فصل ۰۹ و ۱۰](09-k8s-env-configmap-secret.md).

## ۴. جدول تصمیم‌گیری عملی

| مقدار | Bake در Image؟ | Runtime؟ | چرا |
|-------|----------------|----------|-----|
| نسخهٔ اپ / Git SHA در Meta | بله (یا Label Image) | گاهی هم Env | هویت Build |
| آدرس دیتابیس | خیر | بله | بین محیط‌ها فرق دارد |
| پسورد / Token | **هرگز** | Secret | نشت در Registry/History |
| Port داخلی اپ (`8080`) | پیش‌فرض در YAML/Image OK | قابل Override | قرارداد + انعطاف |
| Feature Flag کوتاه‌عمر | معمولاً Runtime | بله | بدون Redeploy کامل (بسته به ابزار) |
| Timeout پیش‌فرض منطقی | پیش‌فرض در YAML | Override در prod | قالب + تنظیم محیط |
| گواهی TLS خصوصی | نه در Image عمومی | Secret/Volume | امنیت |
| Locale پیش‌فرض UI | بله اگر محصول ثابت است | اختیاری | — |

## ۵. `application.yml` کجا می‌نشیند؟

مسیر رایج:

1. `src/main/resources/application.yml` داخل Source است؛
2. با `mvn package` داخل JAR می‌رود؛
3. JAR داخل Image کپی می‌شود؛
4. پس **فایل YAML داخل Image هست**؛
5. اما کلیدهایی که `${...}` دارند یا با Env همنام Relaxed Binding می‌شوند، در Runtime عوض می‌شوند.

پس دو لایه دارید:

- **ساختار و پیش‌فرض‌ها** داخل Image (قالب)؛
- **مقادیر محیط** بیرون از Image.

```yaml
spring:
  datasource:
    url: ${SPRING_DATASOURCE_URL:jdbc:h2:mem:dev}
    username: ${DB_USER:sa}
    password: ${DB_PASSWORD:}
```

این YAML داخل JAR/Image است؛ مقدار واقعی URL در prod از Env کوبرنتیز می‌آید.

## ۶. دام رایج: «برای هر محیط یک Image»

علائم:

- `my-app:prod` و `my-app:staging` که فقط در `application.yml` فرق دارند؛
- پسورد داخل لایهٔ Image؛
- تغییر یک URL نیازمند Pipeline کامل Build/Push.

هزینه:

- Imageهای تکراری؛
- اشتباه Deploy نسخهٔ محیط اشتباه؛
- Secret در Registry و Cache بیلد.

الگوی سالم‌تر:

> یک Image (با Digest مشخص) + ConfigMap/Secret جدا per Environment.

## ۷. استثناها (آگاهانه)

گاهی Bake عمدی است:

- **Air-gapped / Offline:** همه چیز باید داخل Image باشد؛
- **Binary پیکربندی‌شدهٔ خاص** (نادر در Spring معمولی)؛
- **Build-arg برای نسخهٔ وابستگی** که واقعاً بخشی از Artifact است.

استثنا را بنویسید و دلیلش را در README تیم ثبت کنید؛ پیش‌فرض همان Runtime Config است.

## ۸. جمع‌بندی

- Image = برنامه + Runtime ثابت؛ Config محیط = بیرونی.
- وجود `application.yml` داخل Image به معنی ثابت بودن همهٔ مقادیر نیست.
- Secret را Bake نکنید.

**چک خروج:** برای لیست بخش ۴، بدون نگاه به جدول، Bake/Runtime را بگویید.
