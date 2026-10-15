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

# ۱۹. Latency، Throughput و کارایی

**هدف یادگیری:** گلوگاه را بین شبکه، پروتکل و منطق برنامه تفکیک کنید و با اندازه‌گیری حرف بزنید.

**پیش‌نیاز:** [فصل ۱۱ — داخل TCP](11-tcp-internals-flow-congestion.md)، [فصل ۱۷ — Proxy و LB](17-proxy-lb-connection-pooling.md)

**خروجی پایان فصل:** برای یک API کند بگویید کدام متریک را اول ببینید و چه اهرم‌هایی دارید.

**قبلی:** [امنیت](18-security-threats-and-hardening.md) | **بعدی:** [چارچوب تصمیم](20-choosing-protocol-decision-framework.md)

---

## ۱۹.۱ دو متریک که قاطی می‌شوند

| متریک | معنی | مثال |
|-------|------|------|
| Latency | زمان یک عملیات | پینگ منطقی Request تا Response |
| Throughput | کار در واحد زمان | RPS، MB/s |

لینک با Bandwidth بالا می‌تواند Latency بد داشته باشد (فاصلهٔ جغرافیایی). بهینه‌سازی یکی لزوماً دیگری را درست نمی‌کند.

## ۱۹.۲ بودجهٔ تأخیر یک Request

یک فراخوانی HTTPS معمولی ممکن است شامل شود:

```text
DNS + TCP Handshake + TLS Handshake + Server Think Time + Transfer + Proxy hops
```

با Keep-Alive / Session Resumption / Connection گرم، بخش‌های اول سرشکن می‌شوند. برای APIهای پرتکرار، **گرم نگه‌داشتن اتصال** اغلب بهتر از عوض کردن الگوریتم JSON است.

## ۱۹.۳ چه وقتی پروتکل مقصر است؟

نشانه‌ها:

- زمان Connect/TLS بخش بزرگی از کل است → Pool، HTTP/2، کمتر کردن اتصال تازه؛
- Payload بزرگ و متنی → فشرده‌سازی، Protobuf، Pagination؛
- Chatty API (۲۰ Round-trip برای یک صفحه) → تجمیع Endpoint یا Streaming؛
- Loss و Retransmit در مسیر → مشکل شبکه/Wi-Fi نه کد کسب‌وکار.

## ۱۹.۴ چه وقتی برنامه مقصر است؟

- زمان تا First Byte بالا حتی روی Connection گرم؛
- وابستگی زنجیره‌ای به سرویس‌های بعدی (Fan-out همزمان نشده)؛
- قفل، Query کند، Serialization سنگین روی CPU.

ابزار: Tracing توزیع‌شده با Spanهای DNS/Connect/App.

## ۱۹.۵ اهرم‌های بهینه‌سازی مرتبط با پروتکل

1. Keep-Alive و Pool اندازهٔ درست
2. HTTP/2 یا HTTP/3 برای موازی‌سازی بهتر
3. فشرده‌سازی Body وقتی CPU ارزان‌تر از شبکه است
4. انتخاب منطقه/AZ نزدیک‌تر (کاهش RTT)
5. کاهش تعداد Round-tripهای منطقی
6. Deadline و Cancel تا کار بیهوده ادامه نیابد
7. Backpressure به‌جای صف بی‌نهایت در حافظه

## ۱۹.۶ Retry، Timeout و طوفان

Retry بدون:

- Budget کلی؛
- Jitter/Backoff؛
- تشخیص خطاهای Idempotent-safe؛

می‌تواند Outage را بدتر کند. Timeout کوتاه‌تر از Upstream بدون Cancel = بار زامبی.

## ۱۹.۷ ظرفیت و FD / حافظهٔ اتصال

هر اتصال منابع می‌گیرد. WebSocket و gRPC Stream طولانی را با حد اتصال، Memory و Fairness طراحی کنید. Throughput خام شبکه تنها سقف نیست؛ سقف Process هم هست.

## ۱۹.۸ جمع‌بندی

- Latency و Throughput را جدا اندازه بگیرید.
- بودجهٔ تأخیر را به DNS/TCP/TLS/App بشکنید.
- اول اتصال را گرم و Chatty بودن را کم کنید؛ بعد میکروبهینه کنید.
- Retry بخشی از کارایی و پایداری است اگر کنترل‌شده باشد.

**تمرین عملی:** یک Endpoint را با و بدون Connection مجدد بنچمارک ذهنی/عملی کنید؛ اختلاف Handshake را حدس بزنید و بعد اندازه بگیرید.

**قبلی:** [امنیت](18-security-threats-and-hardening.md) | **بعدی:** [چارچوب تصمیم](20-choosing-protocol-decision-framework.md)
