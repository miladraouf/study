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

# ۱۱. Profile و چند محیط

**هدف یادگیری:** `dev` / `staging` / `prod` را با Spring Profile و Config کوبرنتیز بدون پختن Secret در Image مدیریت کنید.

**پیش‌نیاز:** [فصل ۱۰](10-volume-mount-and-spring-config-location.md)

**خروجی پایان فصل:** یک Image واحد را در دو Namespace با Profile و ConfigMap متفاوت اجرا می‌کنید.

**قبلی:** [Mount فایل](10-volume-mount-and-spring-config-location.md) | **بعدی:** [اشتباهات و عیب‌یابی](12-common-mistakes-debugging.md)

---

## ۱. Profile چیست؟

Spring Profile برش اختیاری Config و Bean است:

- `application.yml` — مشترک؛
- `application-prod.yml` — فقط وقتی `prod` فعال است.

فعال‌سازی:

```bash
java -jar app.jar --spring.profiles.active=prod
# یا
SPRING_PROFILES_ACTIVE=prod
```

در Kubernetes:

```yaml
env:
  - name: SPRING_PROFILES_ACTIVE
    value: prod
```

## ۲. الگوی پیشنهادی برای خوشه

| لایه | چه چیزی فرق می‌کند؟ | کجا نگه دارید؟ |
|------|---------------------|----------------|
| کد / Image | یکسان بین staging و prod | Registry با Digest |
| Profile | گاهی `prod` در برابر `staging` | Env `SPRING_PROFILES_ACTIVE` |
| مقادیر محیط | URL، سطح لاگ، feature | ConfigMap per Namespace |
| اسرار | پسورد، کلید | Secret per Namespace |

```text
Namespace staging  → ConfigMap staging + Secret staging + PROFILE=staging
Namespace prod     → ConfigMap prod    + Secret prod    + PROFILE=prod
Image              → همان Digest
```

## ۳. چه چیزهایی داخل `application-prod.yml` بماند؟

مناسب:

- ساختار کلیدها و پیش‌فرض‌های غیرمحرمانه؛
- تنظیمات که بین همهٔ prod clusterها یکسان‌اند (مثلاً نام فرمت لاگ).

نامناسب:

- پسورد واقعی؛
- URL دیتابیس یک خوشهٔ خاص اگر چند prod دارید — بهتر در ConfigMap همان خوشه باشد.

ایده: Profile رفتار را شکل می‌دهد؛ ConfigMap هویت محیط را.

## ۴. ضدالگو: Image جدا برای هر محیط فقط به‌خاطر YAML

اگر تنها فرق `my-app:prod` و `my-app:staging` محتوای `application.yml` پر از مقدار است، به [فصل ۰۲](02-baked-vs-runtime-config.md) برگردید.

استثنای معقول: نیاز قانونی به Artifact جدا با امضای جدا — آن را صریح مستند کنید.

## ۵. چند Profile هم‌زمان

```text
SPRING_PROFILES_ACTIVE=prod,kubernetes,secure
```

ترتیب و اولویت فایل‌های profile-specific را در سند Spring ببینید؛ در عمل از انباشت Profileهای زیاد بدون قرارداد تیمی پرهیز کنید.

## ۶. جمع‌بندی

- یک Image؛ چند محیط با Profile + ConfigMap/Secret.
- `SPRING_PROFILES_ACTIVE` خودش یک Env است که از کوبرنتیز می‌آید.
- Secret را در فایل Profile داخل Git/Image نگذارید.

**چک خروج:** همان Image را با دو ConfigMap در دو Namespace (یا دو Deployment) بالا بیاورید و رفتار متفاوت ببینید.
