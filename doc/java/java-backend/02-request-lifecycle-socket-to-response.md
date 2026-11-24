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

# ۲. چرخهٔ حیات یک Request واقعی: از Socket تا Response

**هدف یادگیری:** مسیر کامل یک HTTP Request را مرحله‌به‌مرحله ردگیری کنید — از رسیدن بایت‌ها روی Socket تا نوشتن Response و آزاد شدن منابع — بدون پرش از لایه‌ها.

**پیش‌نیاز:** فصل ۱ (مدل لایه‌ها). آشنایی سطحی با HTTP کافی است؛ جزئیات پروتکل در [communication-protocols](../../network/communication-protocols/00-README.md).

**خروجی پایان فصل:** می‌توانید برای یک `GET`/`POST` جدول مراحل بکشید و بگویید Thread، Filter، Controller، Transaction و Serialization هر کدام کجا وارد/خارج می‌شوند.

---

## ۲.۱ تصویر بزرگ

```text
Client
  → TCP (+TLS)
  → بایت‌های HTTP روی Socket
  → Servlet Container پارس می‌کند → HttpServletRequest / Response
  → Filter Chain (امنیت، CORS، …)
  → DispatcherServlet
  → Controller → Service → (اختیاری) DB/Transaction
  → تبدیل نتیجه به Body (مثلاً JSON)
  → نوشتن روی Socket
  → آزادسازی منابع Request-scoped
```

هر مرحله یک **چرخهٔ حیات کوتاه** داخل چرخهٔ بزرگ Request دارد.

---

## ۲.۲ مرحله ۱ — اتصال و خواندن

1. Client به `host:port` وصل می‌شود (یا از Keep-Alive استفاده می‌کند).
2. Connector سرور (مثلاً Tomcat) اتصال را می‌پذیرد.
3. یک Worker Thread (یا Virtual Thread در پیکربندی‌های جدید) مسئول این درخواست می‌شود.
4. Headerها و در صورت نیاز Body خوانده می‌شود.

اگر Client کند باشد یا Body بزرگ باشد، همین Thread ممکن است روی I/O **Block** کند — موضوع فصل ۲۲.

---

## ۲.۳ مرحله ۲ — ساخت Request/Response API

Container اشیاء `HttpServletRequest` و `HttpServletResponse` را می‌سازد:

- **ایجاد:** بعد از Parse اولیهٔ HTTP
- **عمر:** فقط تا پایان پردازش این درخواست
- **پایان:** بعد از Commit شدن Response؛ نگه‌داشتن Reference بعد از آن باگ است

Parameter، Attribute، Session و InputStream همگی به همین عمر وابسته‌اند.

---

## ۲.۴ مرحله ۳ — Filter Chain

قبل از رسیدن به کد MVC، Filterها به‌ترتیب اجرا می‌شوند:

```text
FilterA.doFilter → FilterB.doFilter → … → Servlet/DispatcherServlet → برگشت معکوس
```

نمونهٔ رایج: Spring Security Filter Chain هویت را اینجا می‌سازد و در `SecurityContext` می‌گذارد (فصل ۲۶ و [spring-security](../spring-security/00-README.md)).

چرخهٔ هر Filter: `init` (یک‌بار) → بارها `doFilter` → `destroy` (Shutdown).

---

## ۲.۵ مرحله ۴ — DispatcherServlet تا Service

در Spring MVC:

1. `DispatcherServlet` Handler مناسب را پیدا می‌کند (Mapping).
2. Argument Resolver پارامترها/`@RequestBody` را می‌سازد.
3. متد Controller اجرا می‌شود؛ معمولاً به Service تفویض می‌کند.
4. اگر `@Transactional` روی Service باشد، اینجا Proxy تراکنش را باز می‌کند (فصل ۲۰).

مسیر اجرا از دید شما یک فراخوانی متد است؛ از دید Framework چند لایهٔ Resolver و Interceptor هم هست ([spring-boot](../spring-boot/00-README.md)).

---

## ۲.۶ مرحله ۵ — داده و مرز واحد کار

اگر به دیتابیس بروید:

```text
Borrow Connection از Pool
  → BEGIN (صریح یا ضمنی)
  → SQL
  → COMMIT یا ROLLBACK
  → Return Connection
```

شکست بعد از Commit با شکست قبل از Commit رفتار متفاوتی دارد. «Exception در Controller» به‌خودی‌خود Rollback نیست مگر مرز تراکنش درست تعریف شده باشد.

---

## ۲.۷ مرحله ۶ — ساخت Response و پایان

1. مقدار برگشتی Controller (DTO، `ResponseEntity`، …) به Byte تبدیل می‌شود (مثلاً Jackson).
2. Status و Header روی `HttpServletResponse` نوشته می‌شود.
3. Body روی Socket flush می‌شود.
4. منابع Request-scoped پاک می‌شوند؛ Thread به Pool برمی‌گردد (یا Virtual Thread تمام می‌شود).

از این لحظه به بعد، Attributeهای Request و Entityهای وابسته به Persistence Contextِ همان Request دیگر قابل اتکا نیستند.

---

## ۲.۸ جدول چرخهٔ حیات منابع در یک Request

| منبع | ایجاد | پایان موفق | پایان با خطا |
|------|--------|------------|--------------|
| Worker Thread | پذیرش درخواست | بازگشت به Pool | معمولاً همان؛ Context پاک می‌شود |
| `HttpServletRequest` | Parse HTTP | بعد از Response | همان |
| SecurityContext | Filter احراز هویت | پاک‌سازی در پایان درخواست | همان (مهم برای Thread Pool) |
| Transaction | ورود به متد Proxy | Commit | Rollback طبق قاعده |
| DB Connection | Borrow | Return بعد از Tx | Return بعد از Rollback |
| Output Buffer | اولین نوشتن | Flush/Close | ممکن است Response ناقص بماند |

---

## ۲.۹ اشتباهات رایج

- فرض اینکه «متد Controller که برگشت، همهٔ کار تمام شده» — در حالی که Serialization و Filterهای برگشتی هنوز اجرا می‌شوند.
- نگه‌داشتن Entity یا Stream بعد از پایان Request.
- باز کردن Transaction در Controller و انجام I/O خارجی طولانی داخل همان مرز.
- نادیده گرفتن اینکه Exception در Filter ممکن است هرگز به `@ControllerAdvice` نرسد.

---

## ۲.۱۰ جمع‌بندی

Request یک چرخه است نه یک خط کد. اگر بتوانید برای هر منبع بگویید کی Borrow و کی Return می‌شود، جعبهٔ سیاه Framework باز می‌شود.

فصل بعد به شکاف‌های زبان برمی‌گردیم که همین مسیر را لیز می‌کنند: Type، Reference، `null` و Equality.

---

[← قبلی](01-mental-model-layers-os-to-code.md) | [فهرست](00-README.md) | [بعدی →](03-everyday-syntax-gaps-type-reference-null-equality.md)
