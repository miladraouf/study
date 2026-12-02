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

**خروجی پایان فصل:** برای `POST /orders` که JSON یک چای و دو فنجان می‌گیرد و JSON برمی‌گرداند، می‌گویید کدام Converter برده، و ۴۱۵ را از ۴۰۶ جدا می‌کنید.

---

## ۱۴.۱ ورودی و خروجی دو انتخاب مستقل‌اند

هدر `Content-Type` می‌گوید بدنه چیست. Converterی که آن نوع را بخواند انتخاب می‌شود. اگر هیچ‌کدام نتواند، `HttpMediaTypeNotSupportedException` و وضعیت ۴۱۵ است. متد سفارش اجرا نمی‌شود.

هدر `Accept` می‌گوید کلاینت چه می‌خواهد. Converterی که آن نوع را بنویسد انتخاب می‌شود. اگر هیچ‌کدام جور نباشد، `HttpMediaTypeNotAcceptableException` و وضعیت ۴۰۶ است. این دو مستقل‌اند. می‌شود JSON گرفت و در سناریوی خاص پاسخ دیگری داد. در API معمولی هر دو `application/json` هستند.

`consumes` و `produces` روی `@PostMapping` هم در انتخاب Handler فصل ۹ اثر دارند و هم در Converter. اگر Handler به‌خاطر produces حذف شود، ۴۰۶ ممکن است از خود Mapping بیاید، پیش از اجرای متد. موجودی هنوز ۱۰ است. مشتری XML خواسته و شما فقط JSON تولید کرده‌اید.

این با JSON شکسته فرق دارد. JSON شکسته ۴۱۵ نیست. `HttpMessageNotReadableException` است و Advice می‌تواند آن را به چهارصد پایدار تبدیل کند. پیام خام Jackson را بی‌کم‌وکاست به کلاینت بیرونی ندهید. گاهی نام فیلد داخلی را لو می‌دهد.

## ۱۴.۲ اولین Converter که بتواند، بدنه را یک‌بار می‌خواند

Boot با Jackson روی Classpath، `MappingJackson2HttpMessageConverter` را ثبت می‌کند. فهرست را `RequestMappingHandlerAdapter` نگه می‌دارد. انتخاب، اولین Converterی است که نوع رسانه را قبول کند و نوع جاوا را هندل کند. ترتیب مهم است.

اگر یک Converter خیلی کلی با `*/*` جلوتر از Jackson باشد، JSON شما را می‌دزدد و شیء سفارش یا خالی است یا از جنس دیگری. برای اضافه کردن، `extendMessageConverters` فهرست پیش‌فرض Boot را نگه می‌دارد. `configureMessageConverters` اگر فهرست را از نو بسازید، پیش‌فرض‌ها از جمله Jackson حذف می‌شوند مگر خودتان برگردانید. برای کار روزمره گسترش امن‌تر است. بعد از حذف تصادفی Jackson، `POST` ۴۲ حتی با JSON درست به متد نمی‌رسد.

مسیر خواندن این است. Content-Type به MediaType تبدیل می‌شود. اولین `canRead` برنده است. `ObjectReader` جکسون روی InputStream شیء جاوا می‌سازد.

بعد `@Valid` و بعد متد. Stream یک‌بار مصرف است. Converter دوم شانسی برای خواندن مجدد ندارد. این همان دامی است که فصل ۱۳ دربارهٔ لاگ بدنه در Filter گفت.

نوشتن خروجی آینه است. `canWrite` و سپس `write` روی OutputStream. بعد از نوشتن، پاسخ Commit شده و فصل ۱۲ گفت Status دیر است.

اگر `Accept: */*` باشد، Boot معمولاً JSON را برای `@RestController` برمی‌گزیند، چون Converter پیش‌فرض و تولید متد این را ممکن می‌کند. اگر هم JSON و هم XML روی Classpath باشند، مثلاً با `jackson-dataformat-xml`، مذاکره واقعی می‌شود و ترتیب Converter تعیین‌کننده است. وابستگی XML را «برای یک تست» به Scope اصلی اضافه نکنید. رفتار تولید عوض می‌شود.

فصل ۲ همان بیدار شدن Auto-Config از Classpath را گفت. پارامتر `?format=json` فقط وقتی اثر دارد که استراتژی مذاکره آن را فعال کرده باشید. پیش‌فرض را دست نزنید مگر کلاینت قدیمی واقعاً هدر نمی‌فرستد. `ResponseEntity` با Content-Type صریح نتیجهٔ مذاکره را محدود می‌کند. اگر هیچ Converterی آن نوع را ننویسد، باز خطا می‌گیرید.

## ۱۴.۳ یک ObjectMapper برای وب، و Entity را به آن نسپارید

نام فیلد، نادیده گرفتن null، و ماژول تاریخ در `Jackson2ObjectMapperBuilder` یا یک `@Bean` از نوع `ObjectMapper` اثر می‌گذارد. Boot اگر ObjectMapper شما را ببیند، همان را به Converter می‌دهد. شرط `@ConditionalOnMissingBean` در فصل ۱۶ است. دو ObjectMapper نسازید که یکی در Converter باشد و یکی را دستی در سرویس صدا بزنید. API و پیام داخلی دو قرارداد پیدا می‌کنند. تعداد فنجان در HTTP یک نام دارد و در صف نام دیگر.

Entity را مستقیم به Converter وب نسپارید. چرخهٔ Lazy و پروکسی Hibernate در سریال‌سازی منفجر می‌شود. [java-persistence](../java-persistence/00-README.md) همان انفجار را دارد. پاسخ ۴۲ به‌جای DTO سفارش، خطای نشست یا حلقهٔ بی‌پایان فیلد می‌شود، بعد از آنکه موجودی واقعاً کم شده است. تبدیل خروجی دیرتر از اعتبار ورودی است. شکست سریال‌سازی دیگر چهارصد ورودی نیست.

## ۱۴.۴ جمع‌بندی

Converter مرز بایت و شیء است. ۴۱۵ مال ورودی است و ۴۰۶ مال خروجی. انتخاب از Content-Type و Accept می‌آید و ترتیب فهرست نتیجه را عوض می‌کند. بدنه یک‌بار از Stream خوانده می‌شود. ObjectMapper وب را با سریال‌سازی Entity یکی نکنید.

فصل بعد Scope را باز می‌کند. چرا کنترلر تک‌نمونه است و Bean درخواست‌محور چطور داخل آن تزریق می‌شود، بی‌آنکه سفارش ۴۲ در فیلد مشترک بماند.

---

[← قبلی](13-filters-interceptors-and-order.md) | [فهرست](00-README.md) | [بعدی →](15-scopes-singleton-request-session-proxy.md)
