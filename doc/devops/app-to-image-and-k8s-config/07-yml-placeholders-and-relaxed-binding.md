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

# ۰۷. Placeholder و Relaxed Binding

**هدف یادگیری:** دو مکانیزم اصلی اتصال YAML به Env را مسلط شوید: `${...}` و Relaxed Binding.

**پیش‌نیاز:** [فصل ۰۶](06-spring-externalized-config.md)

**خروجی پایان فصل:** برای هر کلید `spring.*` نام Env معادل را می‌نویسید و Placeholder با default می‌سازید.

**قبلی:** [Externalized Configuration](06-spring-externalized-config.md) | **بعدی:** [از Env پردازه تا Property](08-process-env-to-spring-property.md)

---

## ۱. دو راه که مردم قاطی می‌کنند

### راه A — Placeholder صریح

```yaml
spring:
  datasource:
    url: ${SPRING_DATASOURCE_URL}
    username: ${DB_USER}
    password: ${DB_PASSWORD}
```

اینجا YAML می‌گوید: «مقدار را از Property/Env به نام `SPRING_DATASOURCE_URL` بگیر». اگر نباشد و default نداشته باشید، استارت ممکن است Fail شود.

### راه B — Relaxed Binding بدون Placeholder

```yaml
spring:
  datasource:
    url: jdbc:h2:mem:dev
```

اگر در محیط داشته باشید:

```bash
SPRING_DATASOURCE_URL=jdbc:postgresql://db:5432/app
```

Spring این Env را به‌عنوان override برای `spring.datasource.url` قبول می‌کند — چون قوانین **Relaxed Binding** را می‌داند.

هر دو راه معتبرند؛ تیم‌ها اغلب Placeholder می‌گذارند تا قرارداد Env در خود فایل دیده شود.

## ۲. سینتکس Placeholder

```yaml
# اجباری — اگر نباشد خطا / مقدار خالی بسته به زمینه
url: ${SPRING_DATASOURCE_URL}

# با مقدار پیش‌فرض
url: ${SPRING_DATASOURCE_URL:jdbc:h2:mem:dev}

# پیش‌فرض خالی
password: ${DB_PASSWORD:}
```

نکته: default بعد از `:` است. برای URLهایی که خودشان `:` دارند، معمولاً کل default را می‌نویسید؛ در موارد پیچیده گاهی بهتر است default را در YAML نگذارید و فقط در Profile dev بگذارید.

ارجاع تو در تو:

```yaml
app:
  region: ${REGION:eu}
  bucket: my-data-${app.region}
```

## ۳. Relaxed Binding — قوانین نگاشت

Spring عمداً سخت‌گیر نیست تا Env (که معمولاً `UPPER_SNAKE`) با Property نقطه‌دار جور شود.

برای کلید `spring.datasource.url` این‌ها تقریباً معادل‌اند:

| شکل | مثال |
|-----|------|
| Canonical | `spring.datasource.url` |
| Env استاندارد | `SPRING_DATASOURCE_URL` |
| System property | `spring.datasource.url` |
| فرم‌های دیگر | `spring.datasource.URL` (در بایندینگ) |

قواعد سرانگشتی برای ساختن نام Env از Property:

1. به حروف بزرگ تبدیل کن؛
2. `.` و `-` را به `_` تبدیل کن.

```text
spring.datasource.url          → SPRING_DATASOURCE_URL
server.port                    → SERVER_PORT
my-app.feature-flags.new-ui    → MY_APP_FEATUREFLAGS_NEWUI
                                 یا MYAPP_FEATUREFLAGS_NEWUI
                                 (باید با سند/آزمایش تأیید شود — خط تیره حساس است)
```

برای کلیدهای سفارشی با `-`، بهترین کار: یک‌بار با Actuator `/env` یا تست یکپارچگی نام دقیق Env را قفل کنید.

## ۴. مثال کامل روزمره

`application.yml` داخل JAR:

```yaml
server:
  port: ${SERVER_PORT:8080}

spring:
  datasource:
    url: ${SPRING_DATASOURCE_URL:jdbc:h2:mem:dev}
    username: ${SPRING_DATASOURCE_USERNAME:sa}
    password: ${SPRING_DATASOURCE_PASSWORD:}

app:
  payment:
    base-url: ${PAYMENT_BASE_URL:http://localhost:9090}
```

در Kubernetes (پیش‌نمایش فصل ۰۹):

```yaml
env:
  - name: SERVER_PORT
    value: "8080"
  - name: SPRING_DATASOURCE_URL
    value: jdbc:postgresql://postgres:5432/payments
  - name: SPRING_DATASOURCE_USERNAME
    valueFrom:
      secretKeyRef:
        name: payments-db
        key: username
  - name: SPRING_DATASOURCE_PASSWORD
    valueFrom:
      secretKeyRef:
        name: payments-db
        key: password
  - name: PAYMENT_BASE_URL
    value: https://pay.internal.example
```

هیچ Rebuildای لازم نیست؛ همان Image، مقادیر جدید.

## ۵. نام‌گذاری: Spring-native در برابر نام کسب‌وکاری

دو سبک قرارداد:

| سبک | Env | YAML |
|-----|-----|------|
| Spring-native | `SPRING_DATASOURCE_URL` | بدون `${}` هم Override می‌شود |
| کسب‌وکاری | `DB_HOST`, `DB_NAME` | `url: jdbc:postgresql://${DB_HOST}:5432/${DB_NAME}` |

سبک کسب‌وکاری خواناتر است وقتی URL را از چند تکه می‌سازید. سبک native با ابزارها و داک Spring هم‌خوان‌تر است. مهم: **یک قرارداد تیمی** انتخاب کنید.

## ۶. دام‌ها

1. **غلط املایی Env:** `SPRING_DATASOURCE_UR L` یا `SPRING_DATA_SOURCE_URL` → اپ روی default یا خطا می‌ماند.
2. **فرض اینکه YAML «دوباره خوانده می‌شود» بعد از Start:** معمولاً خیر؛ تغییر ConfigMap بدون Restart Pod اثر ندارد مگر مکانیزم Reload داشته باشید.
3. **کوتیشن در YAML کوبرنتیز:** عدد Port را `"8080"` بگذارید تا به int اشتباه تفسیر نشود در بعضی زمینه‌ها؛ برای Env مقدار همیشه رشته است.
4. **رمز با کاراکتر خاص در Placeholder default:** بهتر است Secret را default نکنید.

## ۷. جمع‌بندی

- `${VAR}` صریح است؛ Relaxed Binding ضمنی.
- `SPRING_DATASOURCE_URL` ↔ `spring.datasource.url` قرارداد طلایی است.
- default با `${VAR:default}` برای لوکال عالی است؛ Secret را default نکنید.

**چک خروج:** سه کلید سفارشی بنویسید و نام Env معادل + یک Placeholder با default بسازید.
