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

# ۱۸. امنیت کانال و سخت‌سازی دفاعی

**هدف یادگیری:** تهدیدهای رایج روی مسیر ارتباطی را بشناسید و کنترل‌های دفاعی عملی بگذارید — بدون ورود به بهره‌برداری تهاجمی.

**پیش‌نیاز:** [فصل ۹ — TLS](09-tls-and-https.md)، [فصل ۱۷ — Proxy و LB](17-proxy-lb-connection-pooling.md)

**خروجی پایان فصل:** یک چک‌لیست حداقل امنیتی برای سرویس شبکه‌ای داشته باشید.

**قبلی:** [Proxy و LB](17-proxy-lb-connection-pooling.md) | **بعدی:** [کارایی](19-performance-latency-throughput.md)

---

## ۱۸.۱ مدل تهدید ساده برای کانال

| تهدید | ایده | کنترل دفاعی رایج |
|-------|------|------------------|
| Eavesdropping | شنود محتوا | TLS اجباری |
| Tampering | تغییر میانی پیام | TLS (Integrity) |
| Spoofing هویت سرور | جا زدن سرویس | Certificate معتبر + Pinning در موارد خاص |
| Spoofing کلاینت | جا زدن Caller | Auth قوی، mTLS بین سرویس‌ها |
| Replay | تکرار پیام معتبر | Nonce/Timestamp، Idempotency Key |
| Abuse / DoS حجمی | اشباع منابع | Rate Limit، WAF، Quota، Auto-scale با سقف |

تمرکز این فصل دفاعی و معماری است.

## ۱۸.۲ حداقل‌های TLS در Production

- فقط HTTPS/`wss`/gRPC روی TLS به بیرون؛
- نسخه‌های قدیمی پروتکل را ببندید (مسیر مدرن: TLS 1.2+ با اولویت 1.3)؛
- Certificate خودکار و تمدید (مثلاً ACME) یا مدیریت متمرکز؛
- HSTS برای وب عمومی وقتی آماده هستید؛
- از Certificate خودامضا در Clientهای واقعی بدون کانال توزیع اعتماد پرهیز کنید.

## ۱۸.۳ mTLS بین سرویس‌ها

در شبکهٔ داخلی «قابل‌اعتماد فرض‌کردن IP» ضعیف است. mTLS هویت دو طرف را رمزنگاری‌شده ثابت می‌کند و با Service Mesh رایج شده است.

مکمل‌ها: Authorization مبتنی بر هویت سرویس، نه فقط داشتن شبکهٔ VPC.

## ۱۸.۴ احراز هویت Application

TLS کانال را امن می‌کند؛ هنوز باید بدانید Caller کیست:

- Token (JWT/Opaque) در Header/Metadata؛
- API Key برای Partnerهای ساده (با محدودیت و چرخش)؛
- OAuth2/OIDC برای کاربر انسانی و اپ‌ها.

اصل: Token را در URL نگذارید؛ لاگ Headerهای حساس را ماسک کنید.

## ۱۸.۵ سطح حملهٔ پروتکل‌محور (آگاهی دفاعی)

- **ورودی را Validate کنید** — صرف‌نظر از TCP یا UDP.
- **اندازهٔ پیام را سقف بگذارید** تا Memory Exhaustion سخت شود.
- **Timeout و Limit همزمانی** برای جلوگیری از خسته شدن Thread/FD.
- روی UDP به‌ویژه Rate Limit و ضد-سوءاستفاده در لبه لازم است.
- جزئیات پیاده‌سازی Exploit موضوع این آموزش نیست؛ هدف کاهش سطح حمله است.

## ۱۸.۶ امنیت در Proxy و لبه

- WAF برای الگوهای وب رایج؛
- جدا کردن شبکهٔ عمومی و خصوصی؛
- حداقل Privilege در Security Group: فقط Port لازم؛
- لاگ دسترسی لبه با Correlation Id؛
- جلوگیری از Open Proxy شدن تصادفی.

## ۱۸.۷ چک‌لیست فشرده قبل از Release

- [ ] بیرون فقط روی TLS
- [ ] Certificate معتبر برای نام درست
- [ ] Authz روی همهٔ Endpointهای حساس
- [ ] Rate Limit روی لبه
- [ ] سقف اندازهٔ Body/Message
- [ ] Timeoutها صریح
- [ ] اسرار در Image/Repo نیستند
- [ ] بین سرویس‌های حساس mTLS یا معادل قوی
- [ ] Dependency و Cipher Suite به‌روز

## ۱۸.۸ جمع‌بندی

- اول کانال را رمز کنید؛ بعد هویت و مجوز را صریح کنید.
- mTLS و Gateway سیاست را به زیرساخت نزدیک می‌کنند.
- محدودیت منابع بخشی از امنیت است نه فقط بهینه‌سازی.
- دفاع لایه‌لایه؛ هیچ کنترل تکی کافی نیست.

**تمرین فکری:** سرویس داخلی فقط با IP Allowlist محافظت شده. سه سناریو بنویسید که این کنترل کافی نباشد و برای هر کدام یک کنترل مکمل بگذارید.

**قبلی:** [Proxy و LB](17-proxy-lb-connection-pooling.md) | **بعدی:** [کارایی](19-performance-latency-throughput.md)
