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

# ۱۸. مسیر انتهابه‌انتها: از CMD تا `ping` و `curl`

**هدف یادگیری:** دو داستان کامل را بدون جا انداختن لایه روایت کنید: اجرای `ping` و اجرای `curl`؛ این فصل جمع‌بندی سطح میانی است قبل از داخلی‌های Kernel.

**پیش‌نیاز:** فصل‌های ۷ تا ۱۷؛ مخصوصاً [۸](08-command-anatomy-path-builtins-and-executables.md)، [۹](09-process-lifecycle-stdio-and-exit-codes.md)، [۱۲](12-network-mental-model-packets-and-layers.md)، [۱۵](15-dns-from-name-to-address.md)، [۱۷](17-http-https-and-opening-a-website.md)

**خروجی پایان فصل:** روی کاغذ، از کلید Enter تا دیدن `Reply from` و از Enter تا `HTTP/1.1 200` را مرحله‌بندی می‌کنید و می‌گویید کدام مرحله هنوز «جعبهٔ سیاه Kernel» است.

**قبلی:** [فصل ۱۷](17-http-https-and-opening-a-website.md) | **بعدی:** [فصل ۱۹ — Interrupt و Syscall](19-cpu-interrupts-and-syscalls.md)

---

## ۱۸.۱ داستان ۱: `ping -n 1 example.com`

فرض: CMD باز است، Prompt آماده، شبکه خانگی معمولی.

### الف) تا شروع برنامه

1. کلیدها Scan Code می‌شوند؛ Host کاراکتر می‌سازد؛ خط کامل می‌شود ([فصل ۶](06-from-keypress-to-console.md)).
2. Enter: `cmd.exe` خط را Parse می‌کند. فرمان `ping`، آرگومان‌ها `-n`, `1`, `example.com`. Redirect نیست ([فصل ۸](08-command-anatomy-path-builtins-and-executables.md)).
3. `ping` Builtin نیست. جست‌وجوی PATH → `C:\Windows\System32\ping.exe`.
4. `CreateProcess`: فرزند `ping.exe`، Stdout به همان Console ([فصل ۹](09-process-lifecycle-stdio-and-exit-codes.md)). CMD منتظر می‌ماند.

### ب) داخل ping.exe

5. برنامه آرگومان را می‌خواند. `example.com` IP نیست → Resolve نام.
6. Stub Resolver ویندوز: Cache، سپس DNS به Resolver محلی، جواب A (و شاید AAAA). فرض می‌کنیم A می‌گیرد ([فصل ۱۵](15-dns-from-name-to-address.md)).
7. `ping` از Kernel می‌خواهد ICMP Echo به آن IP بفرستد (Raw/ICMP API؛ جزئیات Syscall در فصل ۱۹ و ۲۱).

### ج) خروج از ماشین

8. Kernel بستهٔ IP با Protocol ICMP می‌سازد. TTL مثلاً ۱۲۸.
9. جدول Routing: مقصد غیرمحلی → Gateway. ARP برای MAC روتر اگر لازم باشد ([فصل ۱۳](13-lan-mac-switch-arp-and-nic.md) و [۱۴](14-ip-subnet-dhcp-and-gateway.md)).
10. Frame Ethernet/Wi-Fi با MAC مقصد = روتر. NIC با DMA بیت را می‌گذارد.
11. روتر NAT (برای ICMP گاهی خاص‌تر از TCP است؛ در عمل Echo خانگی معمولاً کار می‌کند) و بسته را به ISP می‌دهد.
12. Hop به Hop تا شبکهٔ مقصد. هر Hop TTL را کم می‌کند. اگر TTL صفر شود، ICMP Time Exceeded برمی‌گردد — اساس `tracert`.
13. اگر فایروال مسیر ICMP را ببلعد، شما Timeout می‌بینید حتی اگر HTTPS همان IP زنده باشد.

### د) برگشت و نمایش

14. Echo Reply برمی‌گردد؛ NIC Interrupt؛ Kernel به `ping.exe` می‌گوید جواب آمد؛ RTT محاسبه می‌شود.
15. متن `Reply from ...` روی Stdout → Console Host → پیکسل.
16. `ping` با Exit Code خارج می‌شود. CMD مقدار را در `ERRORLEVEL` می‌گذارد و Prompt می‌دهد.

جعبهٔ سیاه باقی‌مانده برای سطح Advanced: Scheduler، IRQL، پشتهٔ NDIS، checksum offload. مدل شما بدون آن‌ها هم درست است.

---

## ۱۸.۲ داستان ۲: `curl -I https://example.com`

قدم‌های ۱–۴ شبیه است با این فرق که فایل `curl.exe` است و آرگومان URL.

سپس:

5. `curl` URL را Parse می‌کند: Scheme `https`، Host `example.com`، Path `/`، Port پیش‌فرض ۴۴۳.
6. DNS مثل بالا.
7. Socket TCP به `IP:443`. Kernel Handshake: SYN → SYN-ACK → ACK. اگر جایی Drop شود، `curl` بعد از Timeout خطا می‌دهد — **هنوز HTTP نیست**.
8. TLS Handshake و بررسی Certificate ([فصل ۱۷](17-http-https-and-opening-a-website.md)).
9. HTTP Request متد `HEAD` به‌خاطر `-I` (یا GET با Range بسته به نسخه؛ عملاً Header می‌خواهید).
10. Server Response با Status و Header.
11. `curl` Header را روی Stdout چاپ می‌کند، اتصال را می‌بندد (FIN/RST)، Exit Code صفر اگر سیاست `curl` موفقیت دانسته باشد.
12. Prompt برمی‌گردد.

NAT اینجا جدول برای جفت TCP شما می‌سازد و پاسخ را به لپ‌تاپ برمی‌گرداند. Firewall ویندوز Outbound ۴۴۳ را معمولاً اجازه می‌دهد.

---

## ۱۸.۳ جدول مقایسهٔ دو فرمان

| مرحله | ping | curl HTTPS |
|--------|------|------------|
| Parse در CMD | بله | بله |
| Process جدا | ping.exe | curl.exe |
| DNS اگر نام باشد | بله | بله |
| Transport | ICMP (کنار IP) | TCP + TLS |
| Port مقصد | ندارد (ICMP) | ۴۴۳ |
| موفقیت یعنی | Echo Reply | Handshake + HTTP Status (و سیاست curl) |
| شکست رایج گمراه‌کننده | ICMP Block | Certificate، Proxy، SNI |

---

## ۱۸.۴ داستان ۳ (کوتاه): `cd \Windows`

برای یادآوری که همه چیز شبکه نیست:

1. Parse؛ Builtin؛ Process جدید نیست.
2. Kernel `NtSetInformationProcess` / API تغییر پوشه (مفهومی) با Permission.
3. Prompt عوض می‌شود. Packet بیرون نمی‌رود.

اگر Access Denied، لایهٔ فایل است نه DNS.

---

## ۱۸.۵ آزمایش فکری اجباری

بنویسید اگر در مرحلهٔ N بشکند کاربر چه می‌بیند:

- PATH غلط برای `curl` → not recognized؛
- DNS NXDOMAIN → could not resolve؛
- TCP Timeout → failed to connect؛
- TLS بد → SSL/certificate error؛
- HTTP 503 → وصل شده ولی سرور ناخوش؛
- ICMP Block و وب OK → ping fail، curl 200.

اگر بتوانید این جدول را پر کنید، سطح Intermediate را پاس کرده‌اید.

---

## ۱۸.۶ چه چیزی عمداً نگفتیم

- فرمت دقیق PE و Loader؛
- این که کدام IRQL Handler NIC را اجرا می‌کند؛
- BGP بین ISPها؛
- Congestion Window عدد به عدد.

این‌ها Advanced/Expertاند. بدون آن‌ها هنوز «دروغ آموزشی» نگفته‌اید؛ فقط عمق سیلیکون باقی است.

---

## ۱۸.۷ دام رایج این فصل

- حفظ کردن داستان به‌صورت فهرست جادویی بدون اینکه بتوانید لایهٔ شکست را عوض کنید.
- فکر کردن که CMD ICMP می‌سازد.
- یکی دانستن Exit Code صفر با «اینترنت سالم».

---

## ۱۸.۸ ورود به Advanced

از اینجا به بعد همان داستان را با CPU Mode، Syscall، صفحهٔ حافظه، و مسیر دقیق Packet داخل ویندوز باز می‌کنیم. اگر مبانی شل شد، به فصل ۱ و ۱۲ برگردید نه اینکه فصل ۲۱ را حفظ کنید.
