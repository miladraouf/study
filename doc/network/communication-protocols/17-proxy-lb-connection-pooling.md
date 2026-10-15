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

# ۱۷. Proxy، Load Balancer و Connection Pool

**هدف یادگیری:** مسیر واقعی ترافیک بین Client و سرویس را طراحی کنید و هزینهٔ اتصال را مدیریت کنید.

**پیش‌نیاز:** [فصل ۱۲ — HTTP/2](12-http2-multiplexing.md)، [فصل ۱۵ — gRPC](15-grpc-and-protobuf.md)، [فصل ۱۱ — داخل TCP](11-tcp-internals-flow-congestion.md)

**خروجی پایان فصل:** تفاوت L4/L7، TLS Termination و نقش Pool را در یک دیاگرام ذهنی بکشید.

**قبلی:** [Messaging](16-messaging-mqtt-amqp-overview.md) | **بعدی:** [امنیت](18-security-threats-and-hardening.md)

---

## ۱۷.۱ چرا وسط راه کسی هست؟

به‌ندرت Client مستقیم به یک Process تنها وصل می‌شود. معمولاً:

```text
Client → CDN/WAF → Load Balancer / Gateway → Service instances
                 ↘ گاهی Sidecar / Mesh
```

دلایل: مقیاس، امنیت، Certificate مرکزی، Routing، Observability، Canary.

## ۱۷.۲ Reverse Proxy در برابر Forward Proxy

| نوع | برای کی کار می‌کند؟ | مثال ذهنی |
|-----|---------------------|-----------|
| Forward Proxy | از طرف Client به بیرون | Proxy شرکتی خروج اینترنت |
| Reverse Proxy | از طرف Server به ورودی | nginx/Envoy جلوی سرویس شما |

در معماری Backend بیشتر با Reverse Proxy و Gateway سروکار دارید.

## ۱۷.۳ Load Balancer: L4 در برابر L7

| لایه | تصمیم بر اساس | مناسب برای |
|------|----------------|------------|
| L4 | IP/Port/TCP-UDP | عبور خام، عملکرد ساده، TLS پاس‌ترو |
| L7 | HTTP Path/Header/gRPC method | Routing هوشمند، Auth لبه، Canary |

gRPC اغلب به LB/Proxy سازگار با HTTP/2 نیاز دارد. اگر L7 درست HTTP/2 را end-to-end نگه ندارد، Streamها می‌شکنند.

## ۱۷.۴ TLS Termination و الگوها

1. **Terminate در LB:** Client→LB رمز؛ LB→App داخل شبکهٔ خصوصی Plain یا دوباره رمز.
2. **Passthrough:** LB فقط TCP را رد می‌کند؛ App Certificate دارد.
3. **Re-encrypt:** Terminate در لبه، دوباره TLS تا App (امن‌تر برای Zero Trust).

انتخاب به مدل تهدید و راحتی عملیات Certificate بستگی دارد.

## ۱۷.۵ Connection Pooling

باز کردن TCP+TLS برای هر Request گران است. Pool یعنی Client (یا Proxy) چند اتصال گرم نگه می‌دارد و Requestها را روی آن‌ها سوار می‌کند.

فواید:

- کاهش Handshake؛
- استفادهٔ بهتر از HTTP/2 Multiplexing؛
- فشار کمتر روی TIME_WAIT و Ephemeral Ports.

مراقب:

- اتصال مرده در Pool (نیاز به Health/Eviction)؛
- Idle Timeout میانی کوتاه‌تر از Keepalive شما؛
- اندازهٔ Pool بیش از حد → فشار روی Server.

## ۱۷.۶ Sticky Session و State

اگر WebSocket یا Session درون‌حافظه‌ای دارید، LB ممکن است نیاز به Stickiness داشته باشد — یا بهتر State را بیرون ببرید (Redis/Pub-Sub) تا هر Instance بتواند سرو کند.

## ۱۷.۷ الگوی Gateway برای gRPC/REST

رایج در سازمان‌ها:

```text
External REST/JSON → API Gateway → Internal gRPC
```

Gateway ترجمه، Auth، Rate Limit و نسخه‌دهی لبه را متمرکز می‌کند؛ سرویس‌های داخلی قرارداد تایپی قوی می‌مانند.

## ۱۷.۸ جمع‌بندی

- Proxy/LB مسیر، امنیت و مقیاس را شکل می‌دهند نه فقط «پخش بار».
- L4 و L7 قابلیت و پیچیدگی متفاوت دارند.
- Pool هزینهٔ اتصال را سرشکن می‌کند؛ Timeoutها را هماهنگ کنید.
- برای gRPC، پشتیبانی HTTP/2 در کل مسیر واجب است.

**تمرین فکری:** اگر Idle Timeout لبه‌ ۶۰s و Keepalive اپ ۳۰۰s باشد، چه خطای متناوبی می‌بینید و چطور درستش می‌کنید؟

**قبلی:** [Messaging](16-messaging-mqtt-amqp-overview.md) | **بعدی:** [امنیت](18-security-threats-and-hardening.md)
