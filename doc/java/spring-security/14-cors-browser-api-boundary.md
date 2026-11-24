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

# ۱۴. CORS (اشتراک منبع بین مبدأها) در مرز مرورگر و API

**هدف یادگیری:** تشخیص دهید CORS سیاست مرورگر است، Preflight (پیش‌پرواز) کجای SecurityFilterChain قطع می‌شود، و پیکربندی را طوری بنویسید که مبدأ مجاز، روش، هدر و Cookie با هم جور باشند.

**پیش‌نیاز:** جای `CorsFilter` در [فصل ۳](03-securityfilterchain-from-request-view.md) و تفاوت آن با CSRF در [فصل ۱۳](13-csrf-when-and-token-lifecycle.md). مبدأ و پورت در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** یک `CorsConfigurationSource` برای مبدأ مشخص می‌نویسید، آن را به `http.cors` وصل می‌کنید، و توضیح می‌دهید چرا `*` با Credential جمع نمی‌شود.

---

## ۱۴.۱ مرورگر سؤال می‌کند، سرور فقط جواب می‌دهد

Same-Origin (همان مبدأ) یعنی scheme، میزبان و پورت یکی باشند. `https://app.example.com` و `https://api.example.com` دو مبدأ هستند. اسکریپت مبدأ اول اگر به API درخواست بفرستد، مرورگر پاسخ را به اسکریپت نمی‌دهد مگر سرور با Headerهای CORS اجازه بدهد.

این اجازه، Authentication نیست. هر کلاینت غیرمرورگر (curl، سرویس دیگر) Header را نادیده می‌گیرد و اگر API باز باشد همان داده را می‌گیرد. CORS را به‌جای `authenticated()` نگذارید.

```text
اسکریپت در https://app.example.com
  → fetch به https://api.example.com/api/orders
  → اگر درخواست «ساده» نباشد: اول OPTIONS (پیش‌پرواز)
  → CorsFilter هدر Allow-Origin / Allow-Methods / Allow-Headers را می‌گذارد
  → اگر مبدأ مجاز نباشد: مرورگر پاسخ واقعی را دور می‌ریزد
  → درخواست واقعی بعد از اجازه، وارد بقیهٔ Chain (هویت و مجوز) می‌شود
```

سرور بدون این فیلتر هم ممکن است ۲۰۰ بدهد. در ابزار شبکه ۲۰۰ را می‌بینید و در صفحه خطا می‌بینید. خطا مال مرورگر است که بدنه را به اسکریپت نداده است.

---

## ۱۴.۲ پیش‌پرواز باید قبل از CSRF و ورود تمام شود

پیش‌پرواز روش OPTIONS است، بدنهٔ کسب‌وکار ندارد، و معمولاً Cookie یا Authorization را با همان شکل درخواست اصلی نمی‌فرستد. اگر این OPTIONS به `authenticated()` یا به کمبود توکن CSRF بخورد، مرورگر اجازه را نمی‌گیرد و POST اصلی هرگز فرستاده نمی‌شود.

در Chain استاندارد، `CorsFilter` زود است؛ قبل از CSRF و قبل از فیلترهای ورود (فصل ۳). شرطش این است که CORS را **داخل** `HttpSecurity` روشن کرده باشید، نه فقط در MVC.

```java
http.cors(Customizer.withDefaults());
```

این خط به دنبال یک Bean از نوع `CorsConfigurationSource` می‌گردد. `WebMvcConfigurer#addCorsMappings` فقط وقتی به درخواست می‌رسد که DispatcherServlet اجرا شود. درخواست محافظت‌شده ممکن است همان‌جا در Security رد شود و به MVC نرسد. برای API پشت Chain، منبع پیکربندی را Bean امنیتی بگذارید. MVC را اگر برای مسیر عمومی لازم است هماهنگ نگه دارید تا دو سیاست متضاد نداشته باشید.

---

## ۱۴.۳ پیکربندی مبدأ، روش و Credential

```java
@Bean
CorsConfigurationSource corsConfigurationSource() {
    CorsConfiguration config = new CorsConfiguration();
    config.setAllowedOriginPatterns(List.of("https://app.example.com"));
    config.setAllowedMethods(List.of("GET", "POST", "PUT", "DELETE", "OPTIONS"));
    config.setAllowedHeaders(List.of("Authorization", "Content-Type", "X-CSRF-TOKEN"));
    config.setAllowCredentials(true);
    config.setMaxAge(Duration.ofHours(1));
    UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
    source.registerCorsConfiguration("/api/**", config);
    return source;
}
```

`allowCredentials(true)` یعنی مرورگر اجازه دارد Cookie یا Authorization را روی این درخواست بگذارد و پاسخ را به اسکریپت بدهد. در این حالت مبدأ باید مشخص باشد. `allowedOrigins("*")` همراه Credential از طرف مرورگر رد می‌شود. الگو (`allowedOriginPatterns`) برای زیردامنهٔ کنترل‌شده است، نه برای باز کردن همهٔ دنیا.

| هدر پاسخ | نقش |
|----------|-----|
| `Access-Control-Allow-Origin` | مبدأ مجاز؛ با Credential باید همان مبدأ درخواست باشد، نه ستاره |
| `Access-Control-Allow-Methods` | روش‌هایی که پیش‌پرواز مجاز کرده |
| `Access-Control-Allow-Headers` | هدرهایی که اسکریپت حق دارد بفرستد |
| `Access-Control-Allow-Credentials` | اجازهٔ Cookie و Authorization |
| `Vary: Origin` | کش پروکسی پاسخ یک مبدأ را به مبدأ دیگر ندهد |

`maxAge` فقط نتیجهٔ پیش‌پرواز را در مرورگر کش می‌کند. تغییر سیاست تا انقضای همان کش در کلاینت دیده نمی‌شود.

---

## ۱۴.۴ چه هدرهایی را عمداً نام ببرید؟

`Content-Type: application/json` درخواست را از حالت «ساده» خارج می‌کند و پیش‌پرواز می‌سازد. `Authorization` و `X-CSRF-TOKEN` هم باید در `AllowedHeaders` باشند وگرنه مرورگر قبل از رسیدن به سرورِ شما (در پیش‌پرواز) تسلیم می‌شود.

هدر سفارشی هر چه کمتر، سطح تماس مرورگر کوچک‌تر است. اگر فرانت `X-Trace-Id` می‌فرستد، همان را هم نام ببرید. `allowedHeaders("*")` در توسعه راحت است و در محصول یعنی هر هدر تازه‌ای که یک کتابخانه اضافه کند بی‌صدا مجاز است. فهرست را با قرارداد واقعی فرانت یکی کنید.

اگر Cookie نشست بین دو مبدأ ردوبدل می‌شود، علاوه بر CORS باید CSRF فصل ۱۳ زنده باشد. اگر فقط Bearer دارید، Credential مرورگر ممکن است هنوز true باشد چون Header Authorization برای مرورگر «credentialed» است؛ CSRF در آن حالت الزام جداگانه‌ای ندارد به شرطی که Cookie هویت نباشد.

---

## ۱۴.۵ محیط محلی و مبدأهای متعدد

`http://localhost:3000` و `http://localhost:5173` دو مبدأند. هر محیط (محلی، آزمایش، محصول) فهرست خودش را از تنظیمات بخواند، نه یک `*` ثابت در کد. مبدأ را از روی Header درخواست، بازتابِ کور نکنید: اگر `Origin` هر چه بود را در `Allow-Origin` کپی کنید، همان سیاست باز است با شکل مودبانه.

ابزار غیرمرورگر CORS نمی‌خواهد. باز کردن مبدأ برای «کار کردن Postman» بی‌اثر و گمراه‌کننده است. Postman اگر ۴۰۱ می‌گیرد مشکل هویت است.

پراکسی توسعه که فرانت و API را روی یک مبدأ مجازی جمع می‌کند، CORS را از مسیر روزمره حذف می‌کند. این راحت است و قایع محصول را پنهان می‌کند. حداقل یک محیط شبیه محصول با دو مبدأ واقعی داشته باشید.

---

## ۱۴.۶ دام‌های رایج

- فقط MVC CORS و ۴۰۱ روی OPTIONS.
- ستاره همراه `allowCredentials(true)` و خطای مرورگر که در لاگ سرور نیست.
- فراموش کردن `Vary: Origin` پشت کش.
- فرض اینکه CORS جلوی curl از اینترنت را می‌گیرد.
- خاموش کردن CSRF چون «CORS را بسته‌ایم». فرم همان سایت اصلاً پیش‌پرواز CORS نیست.

---

## ۱۴.۷ آزمایش فکری

فرانت روی `https://app.example.com` سه تماس به API روی میزبان دیگر می‌زند. سیاست شما فقط همین مبدأ، روش POST و هدر `Content-Type` و `Authorization` را مجاز کرده و Credential روشن است.

1. OPTIONS با `Origin` همان فرانت و `Access-Control-Request-Method: POST`.
2. POST با JSON و Bearer بعد از پیش‌پرواز موفق، رمز غلط.
3. POST از `https://evil.example.com` با همان JSON.

مرورگر و سرور هر کدام چه می‌کنند؟

پاسخ نمونه: ۱ `CorsFilter` اجازه را برمی‌گرداند و Controller اجرا نمی‌شود. ۲ درخواست واقعی به Chain امنیت می‌رسد و ۴۰۱ هویت است؛ CORS اگر مبدأ درست باشد پاسخ ۴۰۱ را هم به اسکریپت نشان می‌دهد. ۳ سرور شاید هنوز ۴۰۱ بدهد، ولی مرورگر بدنه را به اسکریپت آن مبدأ نمی‌دهد. مورد ۳ را با curl اشتباه تفسیر نکنید؛ curl مبدأ مرورگر نیست.

---

## ۱۴.۸ جمع‌بندی

CORS اجازهٔ دیدن پاسخ به اسکریپت یک مبدأ دیگر است. پیش‌پرواز باید در `CorsFilter` داخل Chain جواب بگیرد، قبل از CSRF و ورود. مبدأ با Credential مشخص است و این مکانیزم جای Authentication را نمی‌گیرد.

مبدأ و پورت در مدل HTTP [java-backend](../java-backend/00-README.md) است و ترتیب Filter نسبت به DispatcherServlet در [spring-boot](../spring-boot/00-README.md). فصل بعد هویت را به‌جای Session، در Claims یک JWT می‌گذارد.

---

[← قبلی](13-csrf-when-and-token-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](15-jwt-issue-validate-and-claims.md)
