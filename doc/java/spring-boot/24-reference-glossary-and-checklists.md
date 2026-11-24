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

# ۲۴. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** برای یک علامت مشخص، واژهٔ درست و چک‌لیست همان لایه را بدون جستجو در کل مجموعه پیدا کنید.

**پیش‌نیاز:** فصل‌های ۱ تا ۲۳. این فایل جایگزین متن آن‌ها نیست. نقشهٔ چرخهٔ حیات بک‌اند در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای ۴۰۴، شکست شروع، Advice غایب، یا متریک انفجاری، چک‌لیست درست را انتخاب می‌کنید و می‌دانید عمق بعدی در کدام مجموعه است.

---

## ۲۴.۱ واژه‌نامه

| واژه | در این مجموعه یعنی |
|------|---------------------|
| ApplicationContext | بافت برنامه؛ Beanهای ساخته‌شده و Environment |
| BeanDefinition | توصیف Bean پیش از ساخت نمونه |
| Starter | POM تجمیع وابستگی؛ معمولاً بدون منطق اجرایی |
| Auto-Configuration | پیکربندی شرطی که با Import بوت کشف می‌شود |
| PropertySource | یک لایه از Environment با اولویت مشخص |
| Profile | نیمرخ؛ فیلتر Property و Bean برای یک محیط |
| Embedded Server | سرور توکار؛ Connector داخل همان Process |
| DispatcherServlet | جلوی MVC؛ Mapping را به Handler وصل می‌کند |
| Filter | دور تا دور Servlet، قبل از MVC |
| Interceptor | داخل MVC، بعد از پیدا شدن Handler |
| Scope | طول عمر نمونه: Singleton، Request، Session |
| Proxy | شیء جایگزین که فراخوانی بیرونی را می‌بیند |
| Advice | منطق دور متد: Before، After، Around |
| Self-invocation | `this.method()` که پروکسی را دور می‌زند |
| Condition | شرط Match یا رد شدن Auto-Config |
| Actuator | Endpoint عملیاتی، جدا از API دامنه |
| MeterRegistry | دفتر Micrometer؛ مقصد متریک را پنهان می‌کند |
| Tag | برچسب سری زمانی؛ تنوع زیادش حافظه را پر می‌کند |
| Liveness | Process قفل نشده؛ جای سلامت پایگاه نیست |
| Readiness | اجازهٔ دریافت بار؛ می‌تواند به Pool وصل باشد |
| FailureAnalyzer | ترجمهٔ بعضی خطاهای شروع به Action |

اصطلاح داده، امنیت و Reactive در واژه‌نامهٔ مجموعهٔ خودش است. اینجا فقط نقش Boot نسبت به آن‌ها مانده است.

---

## ۲۴.۲ سه پرسش قبل از هر تغییر

1. این رفتار از کد دامنه است، از Auto-Configuration، یا فقط از JAR یک Starter؟
2. Scope این Bean چیست و Destroy کی اجرا می‌شود؟
3. Request الان در Filter است، در Interceptor، در Controller Advice، یا داخل متد Controller؟

اگر جواب را از روی Annotation حدس می‌زنید، یک مشاهده اضافه کنید: گزارش شرط، لاگ Bind پورت، یا تستی که پروکسی را واقعاً می‌سازد (فصل ۲۳).

---

## ۲۴.۳ شروع ناموفق

- [ ] کد خروج غیر صفر است و `APPLICATION FAILED TO START` هست، یا Process بعد از Ready بد رفتار می‌کند.
- [ ] آخرین `Caused by` را نقل کرده‌ام.
- [ ] Placeholder گم‌شده را در Profile همان محیط جستجو کرده‌ام (فصل ۴ و ۵).
- [ ] رد شدن `@ConditionalOnClass` را با نبود JAR تطبیق داده‌ام (فصل ۲ و ۱۶).
- [ ] پورت اشغال را از شکست تزریق جدا کرده‌ام (فصل ۱۸).
- [ ] `--debug` یک شرط را با نام نشان داده است.

---

## ۲۴.۴ مسیر یک Request

- [ ] Connector گوش می‌دهد و نخ Worker تا پایان کار مسدودکننده اشغال است (فصل ۱۸).
- [ ] Filterها قبل از DispatcherServlet ترتیب دارند (فصل ۱۳).
- [ ] ۴۰۴ یعنی HandlerMapping جور نکرده؛ اول اسکن پکیج و مسیر Mapping (فصل ۱، ۶ و ۱۲).
- [ ] ۴۰۰ اعتبارسنجی به Advice رسیده (فصل ۱۰).
- [ ] بدنه با MessageConverter نوشته شده (فصل ۱۴).
- [ ] Security اگر در میان است ۴۰۱ یا ۴۰۳ می‌دهد؛ زنجیره در [spring-security](../spring-security/00-README.md).

---

## ۲۴.۵ AOP و Starter سفارشی

- [ ] متد هدف `public` است و `final` نیست (فصل ۱۹).
- [ ] فراخوانی از Bean دیگر است.
- [ ] Advice استثنای تراکنش را قورت نداده است.
- [ ] کشف کتابخانه با `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` است (فصل ۲۰).
- [ ] `@ConditionalOnMissingBean` با `ApplicationContextRunner` تست شده.
- [ ] نسخهٔ Boot در کتابخانه دوباره قفل نشده؛ BOM میزبان نسخه را می‌دهد.

---

## ۲۴.۶ قبل از استقرار

- [ ] Exposure شامل `health` و متریک لازم است؛ `env` و `heapdump` خاموش‌اند (فصل ۱۱ و ۲۱).
- [ ] پورت مدیریت از سوکت API جدا است.
- [ ] Liveness به پایگاه وصل نیست؛ Readiness به وابستگی حیاتی وصل است.
- [ ] Tag متریک شناسهٔ یکتا ندارد.
- [ ] MDC در `finally` پاک می‌شود.
- [ ] Graceful Shutdown روشن است و مهلت از `terminationGracePeriodSeconds` کوچک‌تر است (فصل ۱۸).
- [ ] DevTools و `spring.main.lazy-initialization` در Artifact تولید نیستند (فصل ۲۲).
- [ ] `open-in-view` دانسته روشن یا خاموش است ([java-persistence](../java-persistence/00-README.md)).
- [ ] لاگ سطح INFO بدنه و رمز را چاپ نمی‌کند.

---

## ۲۴.۷ کلیدهایی که زیاد جابه‌جا می‌شوند

| کلید | اثر کوتاه |
|------|-----------|
| `debug` | گزارش شرط در لاگ شروع |
| `spring.profiles.active` | نیمرخ مؤثر |
| `server.port` | سوکت API؛ مقدار `0` یعنی پورت تصادفی |
| `management.server.port` | سوکت Actuator |
| `management.endpoints.web.exposure.include` | کدام Endpoint روی HTTP است |
| `management.endpoint.health.probes.enabled` | مسیر liveness و readiness |
| `management.tracing.sampling.probability` | نرخ نمونه‌برداری Trace |
| `spring.main.allow-circular-references` | قبول چرخه؛ پیش‌فرض بسته |
| `spring.main.lazy-initialization` | ساخت Bean در اولین استفاده |
| `spring.autoconfigure.exclude` | حذف یک کلاس Auto-Config |

اولویت مقدار همچنان مال Environment است: متغیر محیط روی فایل می‌نشیند (فصل ۴). تغییر سطح لاگ به Rebuild نیاز ندارد.

---

## ۲۴.۸ عمق بعدی

| اگر گیر اینجاست | مجموعه |
|------------------|--------|
| لایهٔ OS تا پاسخ HTTP | [java-backend](../java-backend/00-README.md) |
| Pool، Transaction، JPA | [java-persistence](../java-persistence/00-README.md) |
| Filter Chain هویت | [spring-security](../spring-security/00-README.md) |
| WebFlux | [java-reactive](../java-reactive/00-README.md) |
| نخ و GC | [java-threads](../java-threads/00-README.md) و [java-internals](../java-internals/00-README.md) |
| تصویر و Probe خوشه | [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md) |
| BOM و Artifact | [build-and-maven](../build-and-maven/00-README.md) |
| ظرفیت مسیر بحرانی | [backend-capacity](../../architecture/backend-capacity/00-README.md) |

---

## ۲۴.۹ خروجی قابل سنجش کل مسیر

| سطح | بعد از آن می‌توانید |
|-----|----------------------|
| Foundations (۱–۵) | بگویید Boot چه را خودکار می‌کند، Property از کدام لایه است، و Ready کی است |
| Daily Use (۶–۱۱) | API با Validation و Advice بدهید و Bean را از Construct تا Destroy دنبال کنید |
| Intermediate (۱۲–۱۷) | مسیر Request داخل MVC را بکشید، شرط را بخوانید، و Slice تست را انتخاب کنید |
| Advanced / Expert (۱۸–۲۳) | Connector، پروکسی، Starter، متریک و شکست Bootstrap را با مشاهده توضیح دهید |

مرجع این فصل برای حادثه است. وقتی علامت با چک‌لیست حل نشد، به همان شمارهٔ فصل برگردید.

---

[← قبلی](23-hands-on-labs-and-expert-projects.md) | [فهرست](00-README.md)
