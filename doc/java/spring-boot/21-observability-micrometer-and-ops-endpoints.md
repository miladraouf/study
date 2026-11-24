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

# ۲۱. Observability: Micrometer و Endpointهای عملیاتی

**هدف یادگیری:** متریک را از لاگ جدا کنید، با Micrometer (نما) شمارنده و زمان‌سنج کم‌تنوع بسازید، و Endpoint عملیاتی را طوری باز کنید که حادثه دیده شود و راز لو نرود.

**پیش‌نیاز:** فصل ۱۱ و ۱۸. سه سیگنال یک Request در [java-backend](../java-backend/00-README.md) (فصل ۲۸). حجم لاگ در [backend-capacity](../../architecture/backend-capacity/00-README.md).

**خروجی پایان فصل:** یک Timer با Tag محدود ثبت می‌کنید، `/actuator/prometheus` را از API جدا می‌کنید، و Liveness را از سلامت پایگاه‌داده جدا توضیح می‌دهید.

---

## ۲۱.۱ سه سیگنال، یک رخداد

Log (لاگ) روایت یک رخداد است. Metric (متریک) عدد تجمیع‌شده در زمان است. Trace (رد) رابطهٔ Span (بازه)ها بین سرویس‌هاست. Spring Boot ۳ این‌ها را پشت Observation (مشاهده) جمع می‌کند: یک فراخوانی که Timer می‌سازد و اگر Tracer روی Classpath باشد Span هم باز می‌کند.

فصل ۱۱ لاگ، MDC و `health` روزمره را پوشاند. اینجا ابزار اندازه‌گیری و Endpointهایی است که برای عملیات باز می‌کنید. Micrometer برای متریک همان نقش SLF4J را برای لاگ دارد. کد شما پیاده‌سازی Prometheus یا OTLP را نمی‌شناسد.

---

## ۲۱.۲ MeterRegistry دفتر است نه انبار

`MeterRegistry` (دفتر متر) را Auto-Configuration می‌سازد. شما Counter (شمارنده)، Timer (زمان‌سنج) یا Gauge (شاخص لحظه‌ای) ثبت می‌کنید. Binding مقصد یک JAR جدا روی Classpath است.

```java
@Component
public class OrderMetrics {
    private final Counter placed;

    public OrderMetrics(MeterRegistry registry) {
        this.placed = Counter.builder("shop.orders.placed")
                .description("orders accepted")
                .register(registry);
    }

    public void accepted() {
        placed.increment();
    }
}
```

Timer را یک‌بار بسازید و در فراخوانی `record` کنید. ساخت متر داخل هر Request نام تکراری تولید می‌کند.

```java
timer.record(() -> client.call());
```

`publishPercentileHistogram()` سطل صدکی می‌دهد و تعداد سری را چند برابر می‌کند. فقط روی مسیر بحرانی روشن کنید. با این وابستگی، Endpoint به نام `prometheus` نامزد می‌شود؛ Exposure هنوز جداست (فصل ۱۱). نسخه از BOM می‌آید (فصل ۲).

```xml
<dependency>
    <groupId>io.micrometer</groupId>
    <artifactId>micrometer-registry-prometheus</artifactId>
</dependency>
```

---

## ۲۱.۳ Tag و انفجار کاردینالیتی

Tag (برچسب) بخشی از هویت سری زمانی است. هر ترکیب تازه از مقدارها یک سری در حافظهٔ Registry و در Prometheus است.

| مناسب | نامناسب |
|--------|---------|
| `method=GET`، `status=200`، قالب `uri` | شناسهٔ سفارش، ایمیل، متن آزاد خطا |
| نام محدود استثنا | SKU یا شناسهٔ کاربر |

متر پیش‌فرض سرور، `http.server.requests`، قالب Mapping را می‌گذارد نه مقدار Path را. Tag به نام `orderId` برای هر سفارش یک سری می‌سازد.

سقف دفاعی روی همان نام:

```java
@Bean
MeterFilter capSku() {
    return MeterFilter.maximumAllowableTags(
            "shop.orders", "sku", 50, MeterFilter.deny());
}
```

طراحی درست این است که Tag پرکاردینال اصلاً ثبت نشود. سری‌های قبلی سمت Prometheus با حذف کد شما فوراً از تاریخچه پاک نمی‌شوند؛ انتشار را متوقف کنید و نگهداشت ذخیره‌گاه متریک را جدا بدانید.

---

## ۲۱.۴ Observation و مرز پروکسی

```java
Observation.createNotStarted("shop.place", observations)
        .lowCardinalityKeyValue("channel", "web")
        .observe(() -> service.place(cmd));
```

`ObservationRegistry` یک Bean بوت است. `lowCardinalityKeyValue` وارد متریک می‌شود. `highCardinalityKeyValue` برای Span است، مثلاً شناسهٔ درخواست، و نباید به متریک نشت کند. اگر پل Tracing نباشد، همان کد فقط متریک می‌سازد.

`@Observed` روی متد `public`، وقتی AOP روی Classpath باشد، از پروکسی رد می‌شود. فراخوانی `this` زمان را ثبت نمی‌کند (فصل ۱۹). Bean مربوط به `@Timed` را خودتان تعریف می‌کنید؛ بودنش را پیش‌فرض نگیرید.

نرخ نمونه را Property نگه دارید تا در حادثه بدون انتشار کد بالا برود:

```yaml
management:
  tracing:
    sampling:
      probability: 0.1
```

اگر پل Tracing حاضر باشد، `traceId` وارد الگوی لاگ می‌شود. MDC دست‌ساز خودتان همچنان در `finally` پاک می‌شود (فصل ۱۱).

---

## ۲۱.۵ Endpoint عملیاتی

```yaml
management:
  server:
    port: 9090
  endpoints:
    web:
      exposure:
        include: health,info,metrics,prometheus
  endpoint:
    health:
      probes:
        enabled: true
      show-details: when_authorized
    env:
      enabled: false
    heapdump:
      enabled: false
  metrics:
    tags:
      application: shop
```

| Endpoint | کاربرد حادثه | اگر دائم باز بماند |
|----------|----------------|---------------------|
| `prometheus` | Scrape دوره‌ای | هزینهٔ سری‌ها |
| `metrics` | خواندن یک نام | کند وقتی نام‌ها زیاد است |
| `threaddump` | نخ گیرکرده | گران؛ فقط حادثه |
| `heapdump` | نشت حافظه | فایل بزرگ و دادهٔ زنده |
| `env` | منشأ Property | رمز و نشانی |
| `loggers` | عوض کردن سطح زنده | ماندن DEBUG بعد از حادثه |

پورت `9090` مجوز نیست؛ سوکت را از API جدا می‌کند تا شبکهٔ کاربر به آن نرسد (فصل ۱۱ و ۱۸). هر دو پورت به یک Context وصل‌اند. `enabled: false` از `include: "*"` تصادفی هم جلوتر است.

Liveness (`/actuator/health/liveness`) یعنی فرآیند قفل نشده. Readiness می‌تواند Pool را ببیند. قطع پایگاه باید Pod را از چرخش بار خارج کند. Probeها در [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md).

---

## ۲۱.۶ آزمایش فکری

بعد از یک روز Prometheus کند شده و `shop.orders` هزاران سری با Tag به نام `sku` دارد. علت در کد ثبت است. Tag را بردارید، فیلتر سقف را بگذارید، و اسکرپ را دوباره ببینید. Restart برنامه سری جدید نمی‌سازد؛ سری قدیمی تا تمام شدن retention سمت جمع‌کننده می‌ماند. این حادثه با اضافه کردن RAM فرآیند جاوا جمع نمی‌شود.

---

## ۲۱.۷ چک‌لیست

- [ ] روند را متریک می‌گیرم و رخداد تکی را لاگ.
- [ ] Tag را به مجموعهٔ کوچک محدود می‌کنم.
- [ ] خودفراخوانی را اندازه‌گیری‌شده فرض نمی‌کنم.
- [ ] `env` و `heapdump` حتی با Exposure گسترده خاموش‌اند.
- [ ] Liveness را از سلامت وابستگی جدا می‌کنم.

---

## ۲۱.۸ جمع‌بندی

Micrometer قرارداد ثبت است و Actuator پنجرهٔ خواندن همان Process. عدد بدون مرز Tag خودش حادثه می‌سازد. فصل بعد وقتی همین Process بالا نمی‌آید، یا در محیط واقعی بد رفتار می‌کند، مسیر عیب‌یابی Bootstrap را مشخص می‌کند.

---

[← قبلی](20-custom-starter-and-autoconfiguration.md) | [فهرست](00-README.md) | [بعدی →](22-production-pitfalls-and-bootstrap-diagnostics.md)
