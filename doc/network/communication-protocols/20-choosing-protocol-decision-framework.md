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

# ۲۰. چارچوب تصمیم: کدام پروتکل؟

**هدف یادگیری:** برای یک نیاز معماری، پشتهٔ ارتباطی را با دلیل و محدودیت‌های واقعی انتخاب کنید.

**پیش‌نیاز:** فصل‌های ۱۴ تا ۱۹؛ مرور [فصل ۶](06-tcp-vs-udp-when-to-use.md)

**خروجی پایان فصل:** یک درخت تصمیم کوتاه و چند الگوی مرجع آمادهٔ استفاده داشته باشید.

**قبلی:** [کارایی](19-performance-latency-throughput.md) | **بعدی:** [QUIC و HTTP/3](21-quic-http3-and-modern-stacks.md)

---

## ۲۰.۱ اول نیاز را بنویسید نه اسم پروتکل را

قبل از «بگذار gRPC»، این‌ها را یک‌خطی کنید:

1. چه کسی Client است؟ (مرورگر، موبایل، سرویس داخلی، IoT)
2. همگام است یا ناهمگام؟
3. از دست رفتن داده قابل‌تحمل است؟
4. نیاز به Streaming / Realtime دارید؟
5. تیم عملیات چه چیزی را بلداست پشتیبانی کند؟
6. از چه Firewall/Proxyهایی عبور می‌کنید؟

## ۲۰.۲ درخت تصمیم فشرده

```text
نیاز به پاسخ فوری برای Caller؟
  خیر → Messaging (صف / Pub-Sub / MQTT بر اساس اکوسیستم)
  بله →
    Client = مرورگر عمومی؟
      بله → HTTPS + REST/JSON (Realtime؟ → WebSocket/SSE)
      خیر →
        سرویس‌به‌سرویس با Schema قوی و Streaming؟
          بله → gRPC (+TLS، ترجیحاً HTTP/2 end-to-end)
          خیر → HTTPS REST یا JSON-RPC ساده هم کافی است
    رسانهٔ Realtime با تحمل Loss؟
      بله → پشتهٔ UDP-based تخصصی (نه UDP خام بی‌برنامه)
```

## ۲۰.۳ الگوهای مرجع آماده

### الف) API محصول برای موبایل و وب

`HTTPS + REST/JSON` (+ OpenAPI)، Auth توکنی، Gateway، گاهی SSE برای اعلان یک‌طرفه.

### ب) میکروسرویس‌های داخلی

`gRPC + Protobuf + mTLS`، Observability با Metadata، Retry کنترل‌شده، LB سازگار با HTTP/2.

### ج) کار طولانی بعد از پذیرش

`HTTP قبول درخواست` → `صف` → Worker؛ وضعیت با Polling یا Push.

### د) چت/همکاری زنده در مرورگر

`wss:// WebSocket` پشت LB با Sticky یا Backplane Pub/Sub.

### ه) سنسورهای زیاد

`MQTT + TLS` به Broker؛ از Broker به سیستم‌های داخلی با پل.

## ۲۰.۴ تصمیم‌هایی که معمولاً اشتباه‌اند

| تصمیم | مشکل |
|-------|------|
| UDP برای API پرداخت | Reliability و اکوسیستم ضعیف برای این دامنه |
| gRPC مستقیم به مرورگر بدون پل | اصطکاک Client و Proxy |
| WebSocket برای همهٔ CRUDها | State و مقیاس بیهوده |
| یک اتصال جدید per Request در سرویس شلوغ | مرگ با Handshake و TIME_WAIT |
| نادیده گرفتن Idle Timeout میانی | خطاهای متناوب مرموز |

## ۲۰.۵ ماتریس سریع یادآوری

| نیاز | گزینهٔ پیش‌فرض |
|------|----------------|
| CRUD عمومی | HTTP/JSON |
| RPC داخلی تایپی | gRPC |
| Push دوطرفه مرورگر | WebSocket |
| Fan-out ناهمزمان | Pub/Sub / صف |
| IoT سبک | MQTT |
| حداکثر صحت بایت | TCP (یا QUIC) |
| تازگی > کامل بودن فریم | UDP / Realtime stack |

## ۲۰.۶ جمع‌بندی

- انتخاب پروتکل تابع Client، همزمانی، ضمانت داده و عملیات است.
- ترکیب‌ها طبیعی‌اند: REST بیرون، gRPC داخل، صف برای کار سنگین.
- ساده‌ترین پشته‌ای که نیاز را می‌پوشاند معمولاً برنده است.

**تمرین فکری:** برای «مارکت‌پلیس + اعلان لحظهٔ قیمت + تصفیه‌حساب»، سه پروتکل/سبک مختلف در سه بخش معماری نام ببرید و مرزشان را بکشید.

**قبلی:** [کارایی](19-performance-latency-throughput.md) | **بعدی:** [QUIC و HTTP/3](21-quic-http3-and-modern-stacks.md)
