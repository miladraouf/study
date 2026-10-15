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

# ۱۴. امنیت Image و Secret

**هدف یادگیری:** Image را تغییرناپذیر و بدون Secret نگه دارید؛ اسرار را از Registry، History و لاگ دور کنید.

**پیش‌نیاز:** [فصل ۰۲ و ۰۹](02-baked-vs-runtime-config.md)؛ [فصل ۱۳](13-advanced-build-jib-buildpacks-layered.md)

**خروجی پایان فصل:** یک سیاست حداقلی «چه چیزی هرگز داخل Image نرود» برای تیم می‌نویسید.

**قبلی:** [Build پیشرفته](13-advanced-build-jib-buildpacks-layered.md) | **بعدی:** [آزمایشگاه‌ها](15-hands-on-labs.md)

---

## ۱. Image تغییرناپذیر (Immutable)

هدف عملیاتی:

- Deploy با **Digest** نه فقط Tag شناور؛
- هیچ‌کس روی Container در Prod فایل را دستی ویرایش نکند برای «درست شدن موقت»؛
- تغییر = Image جدید یا Config جدید — قابل Audit.

```yaml
image: registry.example.com/team/my-app@sha256:abc...
```

## ۲. چیزهایی که هرگز Bake نکنید

- پسورد دیتابیس، API Key، Private Key؛
- فایل `.env` واقعی Production؛
- kubeconfig یا توکن CI؛
- `ENV PASSWORD=...` در Dockerfile.

حتی `ARG` برای Secret خطرناک است — در History بعضی لایه‌ها می‌ماند.

## ۳. سطح‌های نگهداری Secret

| سطح | مناسب برای | محدودیت |
|-----|------------|---------|
| K8s Secret + env | شروع رایج | base64؛ دسترسی RBAC مهم است |
| Secret به‌صورت فایل Mount | سیاست‌هایی که Env را دوست ندارند | اپ باید فایل بخواند |
| External Secrets / Vault | سازمانی | پیچیدگی عملیات |
| Cloud KMS / Secret Manager | ابر | وابستگی Provider |

حداقل: Secret جدا از ConfigMap، RBAC محدود، از Git خام برای مقدار واقعی پرهیز (از Sealed Secrets / SOPS / CI inject استفاده کنید).

## ۴. نشت از لاگ و Actuator

- سطح لاگ را طوری نگذارید که URL با پسورد چاپ شود؛
- `/actuator/env` را در Prod بدون احراز هویت باز نکنید؛
- در Exception پیام اتصال DB را Sanitize کنید.

## ۵. کاربر غیر root و سطح حمله Image

```dockerfile
USER nobody
# یا کاربر عددی non-root
```

Base Image حداقلی (JRE Alpine/Distroless در صورت سازگاری)، اسکن آسیب‌پذیری در CI، و عدم نصب ابزار Debug دائمی در Image Prod.

## ۶. جمع‌بندی

- Immutable Image + Config بیرونی = قابل Audit و امن‌تر.
- Secret در Image = نشت در Registry و Cache.
- Actuator و لاگ می‌توانند Env را لو بدهند.

**چک خروج:** Dockerfile و Manifest خود را با چک‌لیست «بدون Secret در Image» مرور کنید.
