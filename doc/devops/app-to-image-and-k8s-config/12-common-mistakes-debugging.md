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

# ۱۲. اشتباهات رایج و عیب‌یابی

**هدف یادگیری:** وقتی «Env ست است ولی اپ نمی‌خواند» یا «Image اشتباه Deploy شده»، به‌صورت لایه‌لایه علت را پیدا کنید.

**پیش‌نیاز:** فصل‌های ۰۱ تا ۱۱

**خروجی پایان فصل:** یک چک‌لیست عیب‌یابی ۱۵ دقیقه‌ای برای Config و Image دارید.

**قبلی:** [Profile](11-profiles-and-multi-env.md) | **بعدی:** [Build پیشرفته](13-advanced-build-jib-buildpacks-layered.md)

---

## ۱. اول بپرسید: کدام لایه؟

| علامت | لایهٔ مشکوک |
|-------|-------------|
| ImagePullBackOff | Registry / Tag / Secret Pull |
| CrashLoop — نمی‌تواند به DB وصل شود | Env / شبکه / URL |
| اپ بالاست ولی تنظیمات قدیمی | ConfigMap عوض شده بدون Restart |
| لوکال با `-e` کار می‌کند، K8s نه | نام کلید Manifest یا envFrom |
| `/actuator/env` مقدار YAML را نشان می‌دهد نه Env | نام Binding یا اولویت / Profile |

## ۲. چک‌لیست ۱۵ دقیقه‌ای Config

1. **Pod واقعاً همان Deployment است؟**  
   `kubectl describe pod …` → Image و Env را ببینید.
2. **`printenv` داخل Container:**  
   `kubectl exec … -- printenv | sort`  
   آیا `SPRING_DATASOURCE_URL` هست؟
3. **غلط املایی Binding:**  
   `SPRING_DATASOURCE_URL` نه `SPRING_DATA_SOURCE_URL` (مگر تست کرده باشید).
4. **Profile فعال:**  
   `SPRING_PROFILES_ACTIVE` چیست؟ آیا فایل profile مقدار را دوباره Override می‌کند؟
5. **Placeholder بدون مقدار:**  
   `${DB_HOST}` بدون default و بدون Env → Fail استارت یا مقدار خالی.
6. **Restart بعد از تغییر ConfigMap؟**  
   اگر نه → Env قدیمی در Process زنده است.
7. **چند منبع envFrom با کلید تکراری:**  
   ترتیب لیست؛ آخرین برنده است — ممکن است غیرمنتظره باشد.
8. **Secret در Namespace اشتباه:**  
   `secretKeyRef` پیدا نمی‌شود → Pod ممکن است اصلاً Start نشود.

## ۳. چک‌لیست Image

1. Tag که Deploy کردید همان است که Push کردید؟
2. آیا کسی `latest` را دوباره Push کرده بدون عوض شدن Tag در Manifest؟
3. Digest را در `kubectl get pod -o jsonpath='{.status.containerStatuses[*].imageID}'` ببینید.
4. آیا Build از Commit درست آمده؟ Label `org.opencontainers.image.revision` یا Tag با SHA.

## ۴. دام‌های مخصوص Spring + YAML

### ۴.۱ کوتیشن و بولین

```yaml
# در ConfigMap
FEATURE_ENABLED: "false"
```

رشتهٔ `"false"` با بولین واقعی فرق معنایی دارد بسته به Binder؛ برای بولین بهتر است قرارداد واضح و تست داشته باشید.

### ۴.۲ نقطه‌ها در نام Env

نام Env معمولاً `_` است نه `.`.  
`spring.datasource.url` به‌عنوان نام Env در shell/K8s نامناسب است؛ از `SPRING_DATASOURCE_URL` استفاده کنید.

### ۴.۳ فرض «YAML دوباره از دیسک خوانده شد»

بدون Spring Cloud Refresh / مکانیزم مشابه، Startup-time است.

### ۴.۴ دو تعریف برای یک کلید

مثلاً هم `SPRING_DATASOURCE_URL` و هم در `application-prod.yml` مقدار ثابت — اولویت را به خاطر بسپارید ([فصل ۰۶](06-spring-externalized-config.md)).

## ۵. فرمان‌های مفید

```bash
kubectl get cm my-app-config -o yaml
kubectl get secret my-app-db -o yaml
kubectl describe deploy my-app
kubectl rollout restart deploy/my-app
kubectl logs deploy/my-app --tail=200
kubectl exec deploy/my-app -- printenv SPRING_DATASOURCE_URL
```

لوکال قبل از K8s:

```bash
docker run --rm -e SPRING_DATASOURCE_URL=jdbc:postgresql://host.docker.internal:5432/app my-app:1.0.0
```

اگر Docker درست و K8s غلط است → مشکل Manifest است نه Image.

## ۶. جمع‌بندی

- از `printenv` شروع کنید؛ بعد Spring.
- بیشتر باگ‌های «نمی‌خواند» نام اشتباه، Profile، یا Restart نکردن است.
- Image و Config را جدا Debug کنید.

**چک خروج:** یک باگ عمدی (نام Env غلط) بکارید و با چک‌لیست بخش ۲ پیدا کنید.
