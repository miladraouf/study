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

# ۱. مدل ذهنی بک‌اند جاوا: لایه‌ها از OS تا کد شما

**هدف یادگیری:** پشتهٔ بک‌اند جاوا را لایه‌به‌لایه ببینید تا هیچ لایه‌ای Black Box (جعبهٔ سیاه) نماند؛ بدانید هر لایه چه مسئولیتی دارد و وقتی مشکلی پیش می‌آید اول کدام لایه را باید پرسید.

**پیش‌نیاز:** آشنایی روزمره با نوشتن کلاس جاوا و اجرای یک سرویس (حتی ساده).

**خروجی پایان فصل:** می‌توانید روی کاغذ از OS تا متد `Service` لایه‌ها را بکشید و برای یک باگ نمونه بگویید محتمل‌ترین لایه کجاست.

---

## ۱.۱ پشته در یک نگاه

```text
┌─────────────────────────────────────┐
│  کد دامنه: Controller / Service     │  ← شما اینجا می‌نویسید
├─────────────────────────────────────┤
│  Framework: Spring MVC / Security   │  ← مسیریابی، DI، امنیت
├─────────────────────────────────────┤
│  Servlet API / Embedded Server     │  ← HTTP → Request/Response
├─────────────────────────────────────┤
│  JDK + Libraries on Classpath       │  ← JDBC Driver، Jackson، …
├─────────────────────────────────────┤
│  JVM (HotSpot): Heap، GC، Thread    │  ← Runtime
├─────────────────────────────────────┤
│  Process سیستم‌عامل + شبکه + دیسک   │  ← OS
└─────────────────────────────────────┘
```

هر Request (درخواست) از پایین به بالا و بعد دوباره پایین حرکت می‌کند: بایت روی Socket وارد می‌شود، تا کد شما می‌رسد، بعد دوباره به بایت Response تبدیل می‌شود.

---

## ۱.۲ مسئولیت هر لایه

| لایه | چه می‌سازد / چه نگه می‌دارد | کی تمام می‌شود |
|------|------------------------------|----------------|
| OS Process | حافظهٔ مجازی، فایل Descriptor، Threadهای OS | با `exit` یا Kill |
| JVM | Heap، Metaspace، GC، Interpreter/JIT | با پایان Process |
| Classpath | کلاس‌ها و Resourceهای بارگذاری‌شده | تا وقتی ClassLoader زنده است |
| Servlet Container | اتصال TCP، Parse HTTP، Thread درخواست | با Stop سرور |
| Spring Context | Beanها، Environment، Eventها | با بستن Context |
| کد دامنه | منطق کسب‌وکار و وضعیت کوتاه‌عمر Request | معمولاً با پایان متد/تراکنش |

> جزئیات JVM در [java-internals](../java-internals/00-README.md) است. اینجا فقط جایگاه لایه مهم است.

---

## ۱.۳ چرخهٔ حیات یک «چیز» در هر لایه

قبل از هر API از خود بپرسید:

1. **کی ایجاد می‌شود؟** (Startup، اولین Request، هر فراخوانی، …)
2. **مالک کیست؟** (Pool، Context، Thread محلی، شما با `new`)
3. **کی آزاد/Commit/Close می‌شود؟** و اگر Exception بیاید چه؟

مثال‌ها:

- `Bean` از نوع Singleton: یک‌بار در Bootstrap ساخته می‌شود؛ با Shutdown Context از بین می‌رود.
- `HttpServletRequest`: per-request؛ بعد از ارسال Response دیگر معتبر نیست.
- `Connection` از Pool: Borrow در شروع کار واحد؛ Return بعد از Commit/Rollback.
- `byte[]` پاسخ JSON: روی Heap؛ بعد از ارسال، اگر Reference نماند، کاندید GC است.

---

## ۱.۴ مسیر اجرا در برابر مسیر پیکربندی

دو مسیر را قاطی نکنید:

- **مسیر پیکربندی (Startup):** `main` → ساخت Context → Beanها → گوش‌دادن روی Port.
- **مسیر اجرا (Request):** Socket → Filter → Controller → Service → DB → Response.

بیشتر باگ‌های «اولین بار کار کرد، زیر بار ترکید» روی مسیر اجرا و منابع اشتراکی (Pool، Thread، Connection) هستند؛ نه روی سینتکس.

---

## ۱.۵ سه پرسش عیب‌یابی لایه‌ای

| علامت | لایهٔ محتمل اول |
|--------|------------------|
| `OutOfMemoryError`، GC طولانی | JVM / تخصیص حافظه |
| `ClassNotFoundException` | Classpath / Packaging |
| اتصال Reset، Timeout شبکه | OS / شبکه / Client |
| `404`/`415`/`400` از Framework | MVC / Binding / Mapping |
| داده Commit نشده یا Partial | Transaction / JDBC |
| منطق اشتباه با Status ۲۰۰ | کد دامنه |

---

## ۱.۶ آزمایش فکری

یک `POST /orders` را تصور کنید که سفارش می‌سازد. برای هر مورد بگویید در کدام لایه است:

1. TLS Handshake
2. خواندن JSON Body
3. چک Role کاربر
4. `INSERT` در جدول
5. نوشتن Log با Trace Id
6. Compact شدن Heap بعد از اتمام Request

پاسخ نمونه: ۱ OS/شبکه+سرور؛ ۲ MessageConverter در Spring؛ ۳ Security Filter؛ ۴ JDBC/JPA؛ ۵ Logging؛ ۶ JVM/GC.

---

## ۱.۷ جمع‌بندی

بک‌اند جاوا «یک فریم‌ورک» نیست؛ پشته است. وقتی چرخهٔ حیات هر لایه را جدا ببینید، جادو از بین می‌رود و عیب‌یابی منظم می‌شود.

فصل بعد همان پشته را روی **یک Request واقعی از Socket تا Response** پیاده می‌کند.

---

[فهرست](00-README.md) | [بعدی →](02-request-lifecycle-socket-to-response.md)
