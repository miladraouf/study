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

# ۵. TCP: جریان قابل‌اطمینان

**هدف یادگیری:** بفهمید TCP چگونه یک جریان بایتی مرتب و قابل‌اطمینان روی شبکهٔ غیرقابل‌اطمینان می‌سازد.

**پیش‌نیاز:** [فصل ۴ — UDP](04-udp-datagrams.md)

**خروجی پایان فصل:** Handshake، Stream، ACK و بستن اتصال را شهودی توضیح دهید.

**قبلی:** [UDP](04-udp-datagrams.md) | **بعدی:** [TCP در برابر UDP](06-tcp-vs-udp-when-to-use.md)

---

## ۵.۱ ایدهٔ مرکزی

TCP (Transmission Control Protocol) به برنامه یک **Byte Stream** می‌دهد: انگار دو لوله به هم وصل شده‌اند و بایت‌ها به‌ترتیب می‌رسند. زیر پوست، شبکه Packetها را گم می‌کند و جابه‌جا می‌کند؛ TCP این را جبران می‌کند.

> استعاره: تماس تلفنی — اول خط را برقرار می‌کنید، بعد حرف می‌زنید، آخر قطع می‌کنید.

## ۵.۲ Three-Way Handshake

قبل از انتقال داده، دو طرف روی یک Connection توافق می‌کنند:

```text
Client → Server : SYN
Server → Client : SYN-ACK
Client → Server : ACK
  (حالا Connected)
```

هدف:

- هر دو طرف آماده باشند؛
- شمارهٔ ترتیب اولیه هماهنگ شود؛
- Connection جعلیِ خیلی ساده سخت‌تر شود (کامل نیست، ولی بهتر از هیچ است).

اگر Handshake شکست بخورد (Port بسته، Firewall، مسیر قطع)، برنامه معمولاً Timeout یا Connection Refused می‌بیند — نه «دادهٔ نصفه».

## ۵.۳ Reliability چگونه کار می‌کند؟ (شهودی)

TCP از ترکیب این ایده‌ها استفاده می‌کند:

1. **Sequence Number:** هر بایت (منطقاً) شماره دارد.
2. **ACK:** گیرنده می‌گوید تا کجا را درست گرفته است.
3. **Retransmission:** اگر ACK نیاید، فرستنده دوباره می‌فرستد.
4. **Reorder Buffer:** اگر Packetها جابه‌جا برسند، قبل از تحویل به برنامه مرتب می‌شوند.

نتیجه برای برنامه: `read` معمولاً جریان مرتب می‌دهد؛ شما Packet شماره ۳ را جدا نمی‌بینید مگر با ابزار سطح پایین.

## ۵.۴ Stream است، Message نیست

دام خیلی رایج:

```text
Sender نوشت: "HELLO" سپس "WORLD"
Receiver ممکن است بخواند: "HELLOWORLD"
  یا "HEL" سپس "LOWORLD"
  یا هر تکه‌بندی دیگر
```

TCP مرز پیام Application را حفظ نمی‌کند. اگر به Message نیاز دارید، خودتان Framming بگذارید (طول پیشوند، Delimiter، یا پروتکل بالاتر مثل HTTP/gRPC).

## ۵.۵ Flow Control در یک نگاه

گیرنده Buffer محدود دارد. TCP با Window به فرستنده می‌گوید چقدر می‌تواند بفرستد بدون اینکه گیرنده غرق شود. این با Congestion Control فرق دارد:

- **Flow Control:** مراقبت از گیرندهٔ مقابل.
- **Congestion Control:** مراقبت از شبکهٔ میانی.

جزئیات عمیق‌تر در [فصل ۱۱](11-tcp-internals-flow-congestion.md).

## ۵.۶ بستن اتصال

بستن تمیز معمولاً چهار مرحله‌ای است (هر جهت Stream جداگانه بسته می‌شود):

```text
A → B : FIN
B → A : ACK
B → A : FIN
A → B : ACK
```

حالت‌هایی مثل `TIME_WAIT` بعد از بستن ظاهر می‌شوند تا Duplicateهای دیررس مشکل نسازند. در سرورهای پُراتصال، فهم این حالت برای عیب‌یابی Port Exhaustion مفید است.

## ۵.۷ موارد استفادهٔ طبیعی

| حوزه | چرا TCP؟ |
|------|----------|
| وب (HTTP/1–2)، APIها | نیاز به دادهٔ کامل و مرتب |
| انتقال فایل / دیتابیس | از دست رفتن بایت غیرقابل‌قبول است |
| SSH | جریان تعاملی قابل‌اطمینان |
| gRPC کلاسیک | روی HTTP/2 روی TCP |

## ۵.۸ هزینهٔ Reliability

TCP رایگان نیست:

- Handshake حداقل یک RTT اضافه قبل از داده (بدون در نظر گرفتن TLS)؛
- Retransmit در شبکهٔLossی باعث افزایش Latency می‌شود؛
- Head-of-Line Blocking در خود TCP: یک Packet گم‌شده می‌تواند تحویل بایت‌های بعدی به برنامه را معطل کند.

به همین دلایل HTTP/3/QUIC مسیر دیگری رفتند ([فصل ۲۱](21-quic-http3-and-modern-stacks.md)).

## ۵.۹ جمع‌بندی

- TCP جریان بایتی مرتب و قابل‌اطمینان با اتصال است.
- Handshake، ACK، Retransmit و Window ستون‌های رفتارش هستند.
- مرز Message را حفظ نمی‌کند؛ Application باید Framing کند.
- برای اکثر APIها و انتقال مطمئن، انتخاب پیش‌فرض درست است.

**تمرین فکری:** اگر دو JSON پشت سر هم روی یک TCP Socket بنویسید، آیا گیرنده حتماً دو `recv` جدا برای دو JSON می‌گیرد؟ چرا؟

**قبلی:** [UDP](04-udp-datagrams.md) | **بعدی:** [TCP در برابر UDP](06-tcp-vs-udp-when-to-use.md)
