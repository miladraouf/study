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

# ۱۱. لاگ و Actuator پایه برای روزمره

**هدف یادگیری:** لاگ را روی نخ همان Request ببینید و Actuator را به‌عنوان Endpoint مدیریتی با چرخهٔ جدا از API دامنه پیکربندی کنید.

**پیش‌نیاز:** فصل ۳ و ۱۰. همبستگی لاگ در [java-backend](../java-backend/00-README.md) (فصل ۱۷). محافظت Endpointها با [spring-security](../spring-security/00-README.md).

**خروجی پایان فصل:** سطح لاگ یک پکیج را بدون تغییر کد عوض می‌کنید، `health` را می‌خوانید، و Exposure را از نمایش همهٔ Endpointها جدا می‌کنید.

---

## ۱۱.۱ لاگ در Boot چه چیزی است

`spring-boot-starter` به‌طور پیش‌فرض `spring-boot-starter-logging` را می‌آورد: SLF4J به‌عنوان API و Logback به‌عنوان پیاده‌سازی. کد دامنه فقط SLF4J را می‌بیند.

```java
@Service
public class OrderService {
    private static final Logger log = LoggerFactory.getLogger(OrderService.class);

    public OrderResponse find(long id) {
        log.debug("loading order {}", id);
        return new OrderResponse(id);
    }
}
```

پارامتر `{}` را به رشته جوش ندهید. اگر سطح Debug خاموش باشد، Logback آرگومان را فرمت نمی‌کند و هزینهٔ رشتهٔ اضافه نمی‌پردازید. استثنا را با پارامتر آخر بفرستید: `log.error("failed {}", id, ex)` تا Stack Trace بچسبد.

سطح‌ها از کم‌حرف به پرحرف: `ERROR`، `WARN`، `INFO`، `DEBUG`، `TRACE`. خروجی یک خط وقتی نوشته می‌شود که سطح Logger و سطح Appender هر دو اجازه بدهند.

---

## ۱۱.۲ پیکربندی سطح بدون کامپایل دوباره

```yaml
logging:
  level:
    root: INFO
    com.shop.service: DEBUG
    org.springframework.web: INFO
```

این کلیدها Property معمولی‌اند (فصل ۴): متغیر `LOGGING_LEVEL_COM_SHOP_SERVICE=DEBUG` همان کار را می‌کند. تغییر سطح، Bean جدید نمی‌سازد؛ Logger موجود آستانه را عوض می‌کند.

`logging.pattern.level` را می‌توان با Trace شناسه غنی کرد. MDC (نقشهٔ تشخیصی) روی Thread است:

```java
MDC.put("orderId", Long.toString(id));
try {
    log.info("priced");
} finally {
    MDC.remove("orderId");
}
```

اگر `remove` نکنید، Thread Pool سرور همان Map را به Request بعدی می‌دهد و شناسه دروغین می‌چسبد. این باگ در بار بالا ظاهر می‌شود نه در یک درخواست دستی. جزئیات Thread درخواست در [java-threads](../java-threads/00-README.md).

لاگ را داخل Git با رمز کارت یا توکن ننویسید. سطح DEBUG روی پکیج امنیت یا کلاینت HTTP اغلب Header را چاپ می‌کند.

---

## ۱۱.۳ Actuator یک برنامهٔ کوچک روی همان Context است

`spring-boot-starter-actuator` Endpointهایی زیر `/actuator` ثبت می‌کند. آن‌ها Controller دامنه نیستند ولی از همان پورت و همان DispatcherServlet (مگر مدیریت را جدا کنید) عبور می‌کنند.

```yaml
management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      show-details: when_authorized
      probes:
        enabled: true
```

| مفهوم | معنی |
|--------|------|
| Endpoint موجود | کلاس روی Classpath و شرط برقرار است (`beans`، `env`، `health`, …) |
| Exposure | کدام‌یک روی HTTP باز است. پیش‌فرض وب: فقط `health` |
| `show-details` | آیا سلامت اجزا به کلاینت نشان داده شود |

وجود Endpoint با در معرض بودن یکی نیست. `env` ممکن است رمز Property را نشان بدهد. آن را بدون مجوز شبکه یا امنیت باز نکنید. فصل ۲۱ متریک و Endpoint عملیاتی را عمیق‌تر می‌کند.

`health` یک Status جمع از HealthIndicatorهاست. DataSource ناسالم می‌تواند کل را `DOWN` کند. برای Kubernetes، `livenessState` و `readinessState` با `probes.enabled` جدا می‌شوند تا وابستگی خارجی، Liveness را بی‌دلیل خراب نکند و Pod را در حلقهٔ Restart نیندازد.

---

## ۱۱.۴ گروه و پورت مدیریت

```yaml
management:
  server:
    port: 9090
  endpoints:
    web:
      exposure:
        include: health,info,metrics
```

پورت جدا یعنی API عمومی و ابزار عملیاتی یک Socket نیستند. Firewall می‌تواند ۹۰۹۰ را فقط به شبکهٔ داخلی بدهد. Security همچنان باید روی آن پورت زنجیره داشته باشد اگر مسیر قابل دسترسی است؛ پورت مخفی مجوز نیست.

`info` از `info.*` در Environment پر می‌شود. نسخهٔ Build را آنجا بگذارید تا حادثه با Artifact درست تطبیق داده شود.

---

## ۱۱.۵ چه چیزی را لاگ نکنید و چه چیزی را حتماً لاگ کنید

حتماً: شناسهٔ درخواست، نتیجهٔ تصمیم دامنهٔ مهم، استثنا با نوع، مدت تماس بیرونی در سطح INFO فقط اگر حجم قابل تحمل است.

هرگز به‌عنوان عادت: بدنهٔ کامل درخواست در INFO، هر Query موفق در INFO، Stack Trace برای ۴۰۰ اعتبارسنجی (هشدار کوتاه کافی است). لاگ پرحجم خودش ظرفیت دیسک و I/O را می‌خورد ([backend-capacity](../../architecture/backend-capacity/00-README.md)).

---

## ۱۱.۶ چک‌لیست

- [ ] در کد فقط SLF4J را صدا می‌زنم.
- [ ] MDC را در `finally` پاک می‌کنم.
- [ ] Exposure را حداقلی نگه می‌دارم.
- [ ] Liveness را از سلامت پایگاه‌داده جدا می‌فهمم.
- [ ] می‌دانم تغییر `logging.level` به Rebuild نیاز ندارد.

---

## ۱۱.۷ جمع‌بندی

لاگ روایت Thread است و Actuator پنجرهٔ عملیاتی همان Process. با این فصل سطح استفادهٔ روزمره کامل می‌شود. از فصل ۱۲ به داخل DispatcherServlet می‌رویم، جایی که Mapping فصل ۹ واقعاً اجرا می‌شود.

---

[← قبلی](10-validation-and-controlleradvice.md) | [فهرست](00-README.md) | [بعدی →](12-dispatcherservlet-and-handler-chain.md)
