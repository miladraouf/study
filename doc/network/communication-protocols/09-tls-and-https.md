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

# ۹. TLS و HTTPS

**هدف یادگیری:** نقش TLS در امن‌کردن کانال را بفهمید و HTTPS را به‌عنوان HTTP روی TLS جای دهید.

**پیش‌نیاز:** [فصل ۸ — HTTP](08-http-request-response.md)، آشنایی با TCP از [فصل ۵](05-tcp-reliable-streams.md)

**خروجی پایان فصل:** بتوانید بگویید TLS چه چیزی را محافظت می‌کند و Certificate تقریباً چه کار می‌کند.

**قبلی:** [HTTP](08-http-request-response.md) | **بعدی:** [ابزار و اشتباهات](10-everyday-tools-and-mistakes.md)

---

## ۹.۱ مشکل: سیم قابل‌شنود است

روی شبکهٔ عمومی، هر Hop می‌تواند ترافیک Plaintext را بخواند یا دستکاری کند. HTTP خام روی Port 80 محرمانگی ندارد.

نیازهای امنیتی کانال:

1. **Confidentiality:** شنودگر متن را نفهمد.
2. **Integrity:** تغییر میانی گیر کند.
3. **Authentication:** با سرور واقعی حرف بزنید نه مهاجم.

TLS (Transport Layer Security) برای همین است. HTTPS یعنی HTTP روی TLS (معمولاً Port 443).

## ۹.۲ جای TLS در پشته

```text
HTTP / gRPC / سایر Application
        ↑
       TLS
        ↑
   TCP (یا QUIC که رمزنگاری را در خود دارد)
```

برنامه بعد از Handshake TLS، انگار روی یک لولهٔ رمزشده می‌نویسد.

## ۹.۳ Handshake به زبان ساده

بدون ریاضیات سنگین:

1. Client به Server وصل می‌شود (TCP).
2. روی TLS توافق نسخه و Cipher می‌کنند.
3. Server Certificate ارائه می‌دهد (هویت + کلید عمومی مرتبط).
4. Client زنجیرهٔ اعتماد را تا CA (Certificate Authority) بررسی می‌کند.
5. کلیدهای نشست ساخته می‌شوند؛ از این به بعد ترافیک رمز است.

TLSهای مدرن (مثل 1.3) این مسیر را کوتاه‌تر و امن‌تر کرده‌اند. جزئیات ریاضی لازم نیست تا به‌درستی از آن استفاده کنید.

## ۹.۴ Certificate یعنی چه؟

Certificate سندی دیجیتالی است که می‌گوید: «این کلید عمومی متعلق به `api.example.com` است» و توسط CA امضا شده.

Client بررسی می‌کند:

- نام دامنه Match باشد؛
- تاریخ اعتبار نگذشته باشد؛
- امضا تا یک Root مورد اعتماد سیستم برسد؛
- (در حالت‌های پیشرفته) Revocation.

خطاهای رایج کاربر نهایی (`NET::ERR_CERT_...`) معمولاً از همین چک‌هاست: ساعت سیستم غلط، Certificate منقضی، نام اشتباه، یا CA خصوصیِ نصب‌نشده.

## ۹.۵ آنچه TLS حل نمی‌کند

- باگ Authorization داخل Application؛
- XSS/CSRF و منطق کسب‌وکار؛
- سروری که بعد از رمزگشایی داده را ناامن لاگ می‌کند؛
- Endpoint اشتباهی که Certificate معتبر برای همان نام دارد ولی سرویس جعلی شماست (اگر DNS یا کاربر فریب بخورد).

TLS کانال را امن می‌کند، برنامه را جادویی امن نمی‌کند.

## ۹.۶ mTLS (اشاره)

در میکروسرویس گاهی علاوه بر هویت Server، Client هم Certificate ارائه می‌دهد: Mutual TLS. برای Zero Trust داخلی رایج است. جزئیات عملیاتی در [فصل ۱۸](18-security-threats-and-hardening.md).

## ۹.۷ هزینهٔ عملکردی

- Handshake اولیه Latency اضافه می‌کند (با Session Resumption کمتر می‌شود)؛
- رمزنگاری CPU مصرف می‌کند (امروز معمولاً قابل‌قبول و اغلب سخت‌افزاری تسریع‌شده)؛
- برای APIهای کوتاه‌عمر پرتعداد، نگه داشتن Connection/Session مهم است.

با HTTP/2 و Keep-Alive هزینه سرشکن می‌شود.

## ۹.۸ جمع‌بندی

- HTTPS = HTTP + TLS روی کانال امن.
- Certificate هویت Server را به نام دامنه گره می‌زند.
- TLS محرمانگی و یکپارچگی کانال می‌دهد؛ منطق برنامه جداست.
- بیشتر «سایت ناامن» یا خطای قفل مرورگر، ریشه در Certificate/زنجیرهٔ اعتماد دارد.

**تمرین عملی:** روی یک سایت `https` در DevTools ببینید پروتکل TLS چه نسخه‌ای است و Certificate برای کدام Subject صادر شده.

**قبلی:** [HTTP](08-http-request-response.md) | **بعدی:** [ابزار و اشتباهات](10-everyday-tools-and-mistakes.md)
