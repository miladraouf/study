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

# ۱۰. ابزار روزمره و اشتباهات رایج

**هدف یادگیری:** عیب شبکه/پروتکل را لایه به لایه با ابزار ساده جدا کنید و دام‌های ذهنی رایج را بشناسید.

**پیش‌نیاز:** فصل‌های [۰۲](02-osi-and-tcpip-layers.md) تا [۰۹](09-tls-and-https.md)

**خروجی پایان فصل:** یک چک‌لیست عیب‌یابی عملی از DNS تا Application داشته باشید.

**قبلی:** [TLS و HTTPS](09-tls-and-https.md) | **بعدی:** [داخل TCP](11-tcp-internals-flow-congestion.md)

---

## ۱۰.۱ اصل: فرض را لایه به لایه ابطال کنید

ترتیب پیشنهادی وقتی «سرویس بالا نمی‌آید»:

```text
1) DNS: نام Resolve می‌شود؟
2) Network: به IP می‌رسم؟ (مسیر/Firewall عمومی)
3) Transport: Port باز است؟ TCP Connect موفق است؟
4) TLS: Handshake و Certificate OK است؟
5) Application: HTTP Status / gRPC Code چه می‌گوید؟
```

پرش مستقیم به عوض کردن کد Application وقتی هنوز Connect برقرار نشده، وقت‌تلف‌کن است.

## ۱۰.۲ جعبه ابزار حداقلی

### ویندوز (PowerShell)

```powershell
Resolve-DnsName example.com
Test-NetConnection example.com -Port 443
curl.exe -v https://example.com/
```

### عمومی / لینوکس‌مانند

```bash
dig example.com +short
# یا: nslookup example.com
nc -vz example.com 443
curl -v https://example.com/
```

### مشاهدهٔ اتصال‌ها

- `netstat -ano` / `Get-NetTCPConnection`
- `ss -tulpn` (لینوکس)

### عمیق‌تر (اختیاری)

- Wireshark / tcpdump برای دیدن Handshake و Retransmit
- مرورگر DevTools → تب Network برای HTTP

## ۱۰.۳ جدول نشانه → احتمال

| مشاهده | معنای محتمل |
|--------|-------------|
| NXDOMAIN | نام غلط / Record نیست |
| Resolve OK، Connect timeout | Firewall، Security Group، مسیر، سرویس Listen نیست |
| Connection refused | چیزی روی آن Port گوش نمی‌دهد |
| TLS certificate error | نام، انقضا، CA، ساعت سیستم |
| HTTP 502/504 | Proxy به Upstream نرسیده / Timeout |
| HTTP 401/403 | هویت/مجوز Application |
| خیلی کند فقط از یک شبکه | DNS یا مسیر یا فیلترینگ میانی |

## ۱۰.۴ اشتباهات رایج ذهن و پیکربندی

1. **«ping کار نمی‌کند پس شبکه مرده»** — خیلی Firewallها ICMP را می‌بندند؛ TCP/443 ممکن است سالم باشد.
2. **Listen فقط روی localhost** — از بیرون دیده نمی‌شود.
3. **Hardcode کردن IP** — با تغییر DNS/سرویس می‌شکند.
4. **فراموش کردن TLS Termination** — Client به HTTPS می‌زند، Upstream فقط HTTP روی شبکهٔ داخلی؛ Proxy باید درست تنظیم شود.
5. **فرض مرز Message روی TCP** — دو `write` ≠ دو `read` کامل.
6. **Retry کور روی POST غیرIdempotent** — دوبار شارژ/سفارش.
7. **یکی دانستن Latency و Bandwidth** — لینک پهن می‌تواند همچنان RTT بالا داشته باشد.
8. **بستن چشم روی Timeouts** — هر لایه Timeout خود را دارد (DNS، TCP، TLS، HTTP، App).

## ۱۰.۵ حداقل لاگ مفید

برای سرویس خودتان این‌ها را در Correlation یک Request نگه دارید:

- نام مقصد و IP Resolve‌شده؛
- زمان DNS / Connect / TLS / First Byte؛
- Status نهایی و کد خطای کتابخانه؛
- آیا Retry شد یا نه.

بدون Timing شکسته، «کندی» فقط حس است.

## ۱۰.۶ جمع‌بندی

- عیب‌یابی لایه‌ای سریع‌تر از حدس تصادفی است.
- چند ابزار ساده برای ۸۰٪ مشکلات کافی‌اند.
- بیشتر Incidentها ترکیبی از DNS، Firewall، Certificate و Timeout هستند نه «جادوی پروتکل».

**تمرین عملی:** یک URL داخلی یا عمومی را از مرحلهٔ DNS تا HTTP با زمان‌گیری دستی طی کنید و بگویید کدام مرحله بیشترین سهم را داشت.

**قبلی:** [TLS و HTTPS](09-tls-and-https.md) | **بعدی:** [داخل TCP](11-tcp-internals-flow-congestion.md)
