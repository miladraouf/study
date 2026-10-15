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

# ۱۵. gRPC و Protocol Buffers

**هدف یادگیری:** gRPC را روی پشتهٔ HTTP/2 + Protobuf جای دهید و چهار الگوی ارتباطی‌اش را بشناسید.

**پیش‌نیاز:** [فصل ۱۴ — REST در برابر RPC](14-rpc-vs-rest.md)، [فصل ۱۲ — HTTP/2](12-http2-multiplexing.md)، [فصل ۹ — TLS](09-tls-and-https.md)

**خروجی پایان فصل:** بگویید gRPC چیست، روی چه چیزی سوار است، و کی به Gateway نیاز دارید.

**قبلی:** [REST در برابر RPC](14-rpc-vs-rest.md) | **بعدی:** [Messaging](16-messaging-mqtt-amqp-overview.md)

---

## ۱۵.۱ gRPC در یک جمله

gRPC یک چارچوب RPC مدرن است که معمولاً:

- قرارداد را با **Protocol Buffers (Protobuf)** تعریف می‌کند؛
- حمل را روی **HTTP/2** (و در مسیرهای جدیدتر گاهی HTTP/3) انجام می‌دهد؛
- از Stub تولیدشده در زبان‌های مختلف برای Call استفاده می‌کند.

```text
[.proto قرارداد]
   → codegen → Client Stub / Server Skeleton
   → فراخوانی متد مثل تابع محلی
   → روی سیم: Protobuf روی HTTP/2 (+TLS)
```

## ۱۵.۲ Protobuf چه می‌آورد؟

Protobuf یک IDL + فرمت باینری سریال‌سازی است:

- Schema صریح (`message`, `service`, `rpc`)؛
- حجم کمتر و Parse سریع‌تر از JSON معمولی؛
- تولید کد چندزبانه؛
- قواعد تکامل فیلد (شمارهٔ فیلد پایدار بماند).

نمونهٔ مینیمال مفهومی:

```protobuf
syntax = "proto3";

service OrderService {
  rpc GetOrder (GetOrderRequest) returns (Order);
  rpc WatchOrders (WatchRequest) returns (stream OrderEvent);
}

message GetOrderRequest {
  string order_id = 1;
}

message Order {
  string order_id = 1;
  string status = 2;
}
```

## ۱۵.۳ چهار الگوی RPC در gRPC

| الگو | شکل | کاربرد |
|------|-----|--------|
| Unary | یک درخواست → یک پاسخ | شبیه تابع معمولی / جایگزین خیلی از RESTها |
| Server streaming | یک درخواست → جریان پاسخ | فید رویداد، صفحهٔ بزرگ |
| Client streaming | جریان درخواست → یک پاسخ | آپلود تکه‌تکه، تجمیع |
| Bidirectional streaming | جریان دوطرفه | گفتگوی تعاملی طولانی |

این الگوها روی Streamهای HTTP/2 سوار می‌شوند.

## ۱۵.۴ مفاهیم عملیاتی مهم

- **Deadline / Timeout:** Client مهلت می‌دهد؛ لغو در زنجیره منتشر می‌شود.
- **Metadata:** شبیه Headerها برای Auth و Tracing.
- **Status Codes:** مجموعهٔ غنی‌تر از فقط HTTP (مثلاً `NOT_FOUND`, `UNAVAILABLE`, `DEADLINE_EXCEEDED`).
- **Load balancing و Retry:** اغلب با کمک Proxy/Mesh (Envoy/Linkerd) و سیاست‌های Client.
- **Reflection / grpcurl:** برای Debug به‌جای `curl` خام.

## ۱۵.۵ امنیت

در Production تقریباً همیشه TLS. بین سرویس‌ها mTLS رایج است. توکن‌های Auth معمولاً در Metadata می‌آیند — همان اصول امنیتی API، با جای متفاوت برای Header.

## ۱۵.۶ مرورگر و لبهٔ عمومی

مرورگر به‌طور بومی gRPC کامل را مثل Backend حرف نمی‌زند. گزینه‌ها:

- **gRPC-Web** با Proxy پشتیبانی‌کننده؛
- **API Gateway** که REST/JSON بیرونی را به gRPC داخلی ترجمه کند؛
- نگه داشتن REST برای لبه و gRPC برای داخلی.

## ۱۵.۷ دام‌ها و محدودیت‌ها

- همهٔ Proxyهای HTTP «gRPC-friendly» نیستند؛ تنظیم HTTP/2 end-to-end مهم است.
- پیام خیلی بزرگ را بدون Streaming یا Chunking نفرستید.
- سازگاری Schema را جدی بگیرید؛ شمارهٔ فیلد را عوض نکنید.
- لاگ انسانی روی سیم سخت‌تر از JSON است — Observability سطح اپ را قوی کنید.
- برای فایل عمومی وب یا Cache CDN، REST اغلب طبیعی‌تر می‌ماند.

## ۱۵.۸ جمع‌بندی

- gRPC = RPC با قرارداد Protobuf روی HTTP/2.
- جایگزین TCP نیست؛ مصرف‌کنندهٔ پشتهٔ پایین‌تر است.
- Streaming و Typing قوی نقطهٔ قوت اصلی‌اند.
- برای لبهٔ مرورگر معمولاً به پل نیاز دارید.

**تمرین فکری:** یک سرویس `WatchOrders` دوطرفه طراحی کنید؛ کدام الگوی gRPC را انتخاب می‌کنید و Deadline را چطور می‌گذارید؟

**قبلی:** [REST در برابر RPC](14-rpc-vs-rest.md) | **بعدی:** [Messaging](16-messaging-mqtt-amqp-overview.md)
