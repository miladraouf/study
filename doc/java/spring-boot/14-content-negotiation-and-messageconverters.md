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

# ۱۴. Content Negotiation و MessageConverter

**هدف یادگیری:** انتخاب Media Type (نوع رسانه) را از خواندن بدنهٔ ورودی تا نوشتن بدنهٔ خروجی دنبال کنید و بدانید ۴۰۶ و ۴۱۵ دقیقاً کجای زنجیره ساخته می‌شوند.

**پیش‌نیاز:** فصل ۹ و ۱۲. خلاصهٔ Serialization در [java-backend](../java-backend/00-README.md) (فصل ۱۵).

**خروجی پایان فصل:** یک API که JSON می‌گیرد و JSON می‌دهد را با `consumes`/`produces` محدود می‌کنید و می‌گویید کدام Converter برده است.

---

## ۱۴.۱ دو جهت جدا

**ورودی:** هدر `Content-Type` می‌گوید بدنه چیست. Converterی که آن نوع را بخواند انتخاب می‌شود. اگر هیچ‌کدام نتواند، `HttpMediaTypeNotSupportedException` و وضعیت ۴۱۵.

**خروجی:** هدر `Accept` می‌گوید کلاینت چه می‌خواهد. Converterی که آن نوع را بنویسد انتخاب می‌شود. اگر هیچ‌کدام جور نباشد، `HttpMediaTypeNotAcceptableException` و وضعیت ۴۰۶.

این دو مستقل‌اند. می‌توان JSON گرفت و در سناریوهای خاص پاسخ دیگری داد. در API معمولی هر دو `application/json` هستند.

```java
@PostMapping(value = "/orders", consumes = "application/json", produces = "application/json")
ResponseEntity<OrderResponse> create(@RequestBody CreateOrderRequest body) {
    return ResponseEntity.ok(orders.create(body));
}
```

`consumes` و `produces` هم در انتخاب Handler (فصل ۹) اثر دارند و هم در Converter. اگر Handler به‌خاطر produces حذف شود، ممکن است ۴۰۶ از خود Mapping بیاید قبل از اینکه متد اجرا شود.

---

## ۱۴.۲ فهرست Converter

Boot با Jackson روی Classpath، `MappingJackson2HttpMessageConverter` را ثبت می‌کند. فهرست را `RequestMappingHandlerAdapter` نگه می‌دارد. انتخاب، اولین Converterی است که Media Type را قبول کند و بتواند نوع جاوا را هندل کند.

ترتیب مهم است. اگر یک Converter خیلی کلی (`*/*`) را جلوتر از Jackson بگذارید، JSON شما را می‌دزدد. اضافه کردن Converter:

```java
@Configuration
public class WebConfig implements WebMvcConfigurer {
    @Override
    public void extendMessageConverters(List<HttpMessageConverter<?>> converters) {
        // اضافه کنید؛ فهرست پیش‌فرض Boot را دور نریزید
    }
}
```

`configureMessageConverters` اگر فهرست را از نو بسازید، پیش‌فرض‌های Boot از جمله Jackson حذف می‌شوند مگر خودتان برگردانید. برای کار روزمره `extendMessageConverters` امن‌تر است.

---

## ۱۴.۳ مسیر خواندن `@RequestBody`

```text
Content-Type درخواست
  → ContentNegotiation / MediaType
  → اولین Converter با canRead(type, mediaType)
  → ObjectReader جکسون روی InputStream
  → شیء جاوا
  → @Valid
  → متد Controller
```

Stream بدنه یک‌بار مصرف است. Converter دوم شانسی برای خواندن مجدد ندارد. شکست پارس (ویرگول اضافی، نوع اشتباه) `HttpMessageNotReadableException` است و Advice می‌تواند آن را به ۴۰۰ پایدار تبدیل کند. پیام خام Jackson را بی کم و کاست به کلاینت بیرونی ندهید؛ گاهی نام فیلد داخلی را لو می‌دهد.

نوشتن خروجی آینهٔ همین مسیر است: `canWrite`، سپس `write` روی OutputStream پاسخ. بعد از نوشتن، پاسخ Commit شده است.

---

## ۱۴.۴ مذاکره وقتی Accept مبهم است

اگر `Accept: */*` باشد، Boot معمولاً JSON را برای `@RestController` برمی‌گزیند چون Converter پیش‌فرض و تولید متد این را ممکن می‌کند. اگر هم JSON و هم XML روی Classpath باشند (`jackson-dataformat-xml`)، مذاکره واقعی می‌شود و ترتیب Converter تعیین‌کننده است. وابستگی XML را «برای یک تست» به Scope اصلی اضافه نکنید؛ رفتار تولید عوض می‌شود (فصل ۲).

پارامتر `?format=json` فقط وقتی اثر دارد که استراتژی مذاکره آن را فعال کرده باشید. پیش‌فرض را دستکاری نکنید مگر کلاینت قدیمی واقعاً Header نمی‌فرستد.

`ResponseEntity` با `Content-Type` صریح، نتیجهٔ مذاکره را محدود می‌کند. اگر آن نوع را هیچ Converterی ننویسد، باز هم خطا می‌گیرید.

---

## ۱۴.۵ Jackson روی همان Converter

نام فیلد، نادیده گرفتن null، و ماژول تاریخ در `Jackson2ObjectMapperBuilder` یا یک `@Bean` از نوع `ObjectMapper` / بیلدر سفارشی اثر می‌گذارد. Boot اگر ObjectMapper شما را ببیند، همان را به Converter می‌دهد (`@ConditionalOnMissingBean`، فصل ۱۶).

دو ObjectMapper نسازید که یکی در Converter باشد و یکی را دستی در Service صدا بزنید؛ وگرنه API و پیام داخلی دو قرارداد دارند. برای Persistence، Entity را مستقیم به Converter وب نسپارید. چرخهٔ Lazy و پروکسی Hibernate در سریال‌سازی منفجر می‌شود ([java-persistence](../java-persistence/00-README.md)).

---

## ۱۴.۶ چک‌لیست

- [ ] ۴۱۵ را ورودی و ۴۰۶ را خروجی می‌دانم.
- [ ] `extendMessageConverters` را به بازنویسی کامل فهرست ترجیح می‌دهم.
- [ ] می‌دانم بدنه یک‌بار از Stream خوانده می‌شود.
- [ ] ObjectMapper وب و سریال‌سازی Entity را قاطی نمی‌کنم.
- [ ] وابستگی XML/CSV را بدون قصد مذاکره به Classpath اصلی اضافه نمی‌کنم.

---

## ۱۴.۷ جمع‌بندی

Converter مرز بایت و شیء است. انتخابش از Content-Type و Accept می‌آید و ترتیب Beanها نتیجه را عوض می‌کند. فصل بعد Scope را باز می‌کند: چرا Controller تک‌نمونه است و Bean درخواست‌محور چطور داخل آن تزریق می‌شود.

---

[← قبلی](13-filters-interceptors-and-order.md) | [فهرست](00-README.md) | [بعدی →](15-scopes-singleton-request-session-proxy.md)
