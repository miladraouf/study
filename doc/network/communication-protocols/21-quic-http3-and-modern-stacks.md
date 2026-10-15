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

# ۲۱. QUIC، HTTP/3 و پشته‌های مدرن

**هدف یادگیری:** بفهمید چرا نسل بعد حمل روی UDP/QUIC آمده و چه چیزی برای معماری شما عوض (یا عوض نمی‌شود).

**پیش‌نیاز:** [فصل ۱۱ — HOL در TCP](11-tcp-internals-flow-congestion.md)، [فصل ۱۲ — HTTP/2](12-http2-multiplexing.md)، [فصل ۲۰ — چارچوب تصمیم](20-choosing-protocol-decision-framework.md)

**خروجی پایان فصل:** تفاوت HTTP/2-on-TCP و HTTP/3-on-QUIC را برای Latency و Loss توضیح دهید.

**قبلی:** [چارچوب تصمیم](20-choosing-protocol-decision-framework.md) | **بعدی:** [آزمایش‌ها](22-hands-on-labs.md)

---

## ۲۱.۱ انگیزه: TCP همه جا عالی نیست

TCP عالی و بالغ است، اما:

- Handshake + TLS جدا هزینهٔ Round-trip دارد؛
- Head-of-Line Blocking در سطح TCP همهٔ Streamهای HTTP/2 را معطل می‌کند وقتی یک Packet گم شود؛
- تغییر شبکه (Wi-Fi → Cellular) معمولاً Connection را می‌شکند.

QUIC برای پاسخ به این دردها طراحی شد و HTTP/3 روی آن سوار است.

## ۲۱.۲ QUIC چیست؟

QUIC یک پروتکل حمل مدرن است که:

- روی **UDP** پیاده می‌شود؛
- **رمزنگاری را تقریباً توکار** دارد (نزدیک به TLS 1.3)؛
- Streamهای مستقل دارد تا Loss یک Stream بقیه را کمتر بخواباند؛
- Connection ID دارد تا جابه‌جایی IP/Path بهتر تحمل شود.

پس «UDP بودن» به معنی «غیرقابل‌اطمینان بودن HTTP/3» نیست؛ Reliability در خود QUIC ساخته شده است.

```text
HTTP/3
  → QUIC (reliable streams + crypto)
    → UDP
      → IP
```

## ۲۱.۳ HTTP/3 نسبت به HTTP/2

از دید Application، خیلی از مفاهیم HTTP همان است (Method، Status، Header معنایی). تفاوت اصلی حمل است:

| موضوع | HTTP/2 | HTTP/3 |
|-------|--------|--------|
| زیرساخت | TCP + TLS | QUIC روی UDP |
| HOL ناشی از Loss در حمل | آسیب‌پذیرتر | بهتر ایزوله روی Stream |
| راه‌اندازی | TCP + TLS RTTها | اغلب ادغام‌شده و سریع‌تر در عمل |
| پشتیبانی میانی | بسیار فراگیر | در حال گسترش؛ بعضی شبکه‌ها UDP/443 را اذیت می‌کنند |

## ۲۱.۴ پیامد برای gRPC و سرویس‌ها

اکوسیستم در حال افزودن مسیرهای HTTP/3/QUIC است، ولی در بسیاری محیط‌های سازمانی هنوز HTTP/2 روی TCP استاندارد عملیاتی است. تصمیم Expert:

- لبهٔ عمومی وب/CDN: HTTP/3 را جدی بگیرید اگر Provider پشتیبانی می‌کند؛
- داخلی: فقط وقتی ابزار، Proxy و Observability آماده‌اند مهاجرت کنید؛
- همیشه Fallback به TCP/HTTP/2 در شبکه‌های محدودکنندهٔ UDP داشته باشید.

## ۲۱.۵ پشته‌های مدرن دیگر (نقشه)

| پشته | جای ذهنی |
|------|----------|
| Service Mesh (Envoy و مشابه) | mTLS، Retry، LB L7 برای gRPC/HTTP |
| gRPC + xDS | کشف سرویس و پیکربندی پویا |
| WebTransport / HTTP/3 مبتنی | جایگزین‌های نوین برای سناریوهای وب Realtime |
| eBPF Networking | مشاهده و سیاست در لایهٔ پایین‌تر زیرساخت |

لازم نیست همه را الان پیاده کنید؛ بدانید پروتکل Application تنها تکه نیست — Control Plane اطرافش هم هست.

## ۲۱.۶ دام: «QUIC = همیشه سریع‌تر»

نه لزوماً. روی شبکهٔ پایدار با Connection گرم، تفاوت ممکن است کوچک باشد. سود بزرگ‌تر معمولاً در:

- اتصال اول؛
- شبکه‌های Lossی موبایل؛
- موازی‌سازی زیر Loss؛

دیده می‌شود. اندازه بگیرید.

## ۲۱.۷ جمع‌بندی

- QUIC حمل قابل‌اطمینان و رمزشده روی UDP است؛ پایهٔ HTTP/3.
- مشکل HOLِ TCP و هزینهٔ راه‌اندازی را هدف گرفته است.
- مهاجرت نیازمند پشتیبانی مسیر میانی و Fallback است.
- Expert بودن یعنی پشته را end-to-end ببینید نه فقط یک اسم مد روز.

**تمرین فکری:** اگر ۱۰٪ کاربران پشت شبکه‌ای هستند که UDP/443 را drop می‌کند، استراتژی انتشار HTTP/3 شما چیست؟

**قبلی:** [چارچوب تصمیم](20-choosing-protocol-decision-framework.md) | **بعدی:** [آزمایش‌ها](22-hands-on-labs.md)
