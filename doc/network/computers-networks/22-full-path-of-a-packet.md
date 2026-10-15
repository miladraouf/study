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

# ۲۲. مسیر کامل یک Packet روی ماشین شما

**هدف یادگیری:** از `send`/`ping` تا سیم و مسیر برگشت را داخل ویندوز دنبال کنید؛ جایی که NAT و Routing تصمیم می‌گیرند را نشان بگذارید؛ و Capture را فقط برای ترافیک خودتان معنا کنید.

**پیش‌نیاز:** [فصل ۱۳](13-lan-mac-switch-arp-and-nic.md) تا [۱۶](16-tcp-udp-ports-sockets-and-nat.md)، [فصل ۱۹](19-cpu-interrupts-and-syscalls.md)، [فصل ۲۱](21-full-path-of-a-cmd-command.md)

**خروجی پایان فصل:** برای یک TCP SYN خروجی، زنجیرهٔ Winsock → TCPIP.sys → NDIS → NIC را نام می‌برید و Hop اول را از Hopهای اینترنت جدا می‌کنید.

**قبلی:** [فصل ۲۱](21-full-path-of-a-cmd-command.md) | **بعدی:** [فصل ۲۳ — معماری اینترنت](23-internet-architecture-isp-bgp-and-cdn.md)

---

## ۲۲.۱ مرز این فصل

اینجا **داخل یک میزبان ویندوز + Hop اول LAN** است. سیاست بین ISPها در فصل ۲۳ است. هیچ دستورالعملی برای Packet injection خصمانه، Spoof، یا Exploit پشته نیست.

---

## ۲۲.۲ از برنامه تا Kernel

برای `curl` (TCP):

1. `socket(AF_INET, SOCK_STREAM, IPPROTO_TCP)` شیء Socket در Kernel می‌سازد؛
2. `connect` به `IP:443` یعنی «Handshake را شروع کن»؛
3. Winsock (`ws2_32`) از طریق AFD.sys (رانندهٔ Ancillary Function) به پشتهٔ TCP/IP ویندوز می‌رسد؛
4. **tcpip.sys** (و ماژول‌های همراه) بخش Transport و Network را پیاده می‌کند.

برای `ping`، برنامه از API ICMP/IPv4 Raw-مانند استفاده می‌کند؛ باز هم به همان پشتهٔ IP می‌رسد نه به CMD.

Checksum و Segmentation ممکن است به NIC Offload شود. در Capture نرم‌افزاری گاهی Checksum «غلط» دیده می‌شود چون NIC هنوز پر نکرده — دام معروف Wireshark.

---

## ۲۲.۳ Routing lookup روی میزبان

قبل از ساخت Frame، Kernel جدول Routing را می‌پرسد ([فصل ۱۴](14-ip-subnet-dhcp-and-gateway.md)):

- کدام Interface؟
- Next Hop کیست؟ (خود مقصد اگر On-link، وگرنه Gateway)
- آیا VPN Metric بهتری دارد؟

Weak Host / Strong Host و چند NIC موضوع پیشرفته است: بسته ممکن است از Interfaceای برود که IP مبدأ مال آن نباشد، بسته به تنظیم. عیب‌یابی عجیب چندآداپتری از اینجا است.

TTL در IP خروجی مقدار اولیه (اغلب ۱۲۸ ویندوز) می‌گیرد. هر Router کم می‌کند.

---

## ۲۲.۴ Neighbor: ARP/ND

اگر Next Hop On-link است و L2 Ethernet/Wi-Fi:

- IPv4: ARP Cache؛ در miss، Request Broadcast و Wait؛
- IPv6: Neighbor Discovery.

بدون جواب Neighbor، `connect` ممکن است آویزان بماند یا Destination Unreachable بگیرید. این شکست **قبل از اینترنت** است.

---

## ۲۲.۵ NDIS و Driver

**NDIS** لایهٔ میان پشتهٔ IP و Driver کارت است. Filter Driverها (آنتی‌ویروس، VPN، ابزار Capture) می‌توانند اینجا قلاب شوند. اگر VPN دارید، Packet ممکن است به‌جای NIC فیزیکی به Adapter مجازی برود و آنجا تونل شود.

Driver صف Transmit را به DMA NIC می‌سپارد. از اینجا بیت روی رسانه است.

Wi-Fi: قبل از Frame داده، Association و رمز لینک (WPA) لازم است. Driver و سرویس WLAN این را مدیریت می‌کنند. مدل IP عوض نمی‌شود.

---

## ۲۲.۶ Hop اول و NAT

Switch اگر لازم باشد Frame را به پورت روتر می‌فرستد. روتر:

1. Frame را باز می‌کند، IP را می‌خواند؛
2. اگر مقصد LAN دیگر خودش باشد Forward محلی؛
3. اگر WAN: NAT روی IPv4 خانگی، سپس Routing به ISP؛
4. Frame جدید با MAC/PPP/Ethernet WAN.

ICMP و UDP/TCP در جدول NAT متفاوت‌اند. UDP DNS کوتاه‌عمر است. TCP تا پایان اتصال.

---

## ۲۲.۷ مسیر ورود (Receive)

برعکس:

1. NIC DMA به بافر، Interrupt؛
2. DPC؛ NDIS Indicate Receive؛
3. tcpip.sys: IP متعلق به ماست؟ Checksum؟ Fragment؟
4. دیمالتی‌پلکس Port → Socket متعلق به `curl`؛
5. Thread `curl` از Wait بیدار می‌شود؛ داده به User کپی می‌شود.

Firewall ویندوز (WFP) در نقاط مختلف این مسیر می‌تواند Drop کند. پیام برای کاربر اغلب Timeout است نه «فایروال من بود» مگر Log را ببینید.

---

## ۲۲.۸ Fragment و MTU

اگر Packet بزرگ‌تر از MTU مسیر باشد، IPv4 ممکن است Fragment شود (کمتر در اینترنت مدرن) یا ICMP Need Fragment برگردد و پشته Size را کم کند (PMTU). علائم: بعضی سایت‌ها باز نمی‌شوند مگر VPN/MTU. تشخیص عمیق با Capture روی ماشین خودتان.

---

## ۲۲.۹ دیدن ترافیک خودتان

**Wireshark** یا `pktmon` ویندوز: فقط روی Interface خودتان و شبکهٔ مجاز.

فیلتر مفهومی برای آزمایش `curl` به example.com (IP را از nslookup خودتان بگذارید):

```text
host example.com
```

یا `tcp.port == 443`. باید SYN، SYN-ACK، ACK، سپس TLS Client Hello ببینید.

برای `ping`: `icmp`.

هدف: تطبیق داستان این فصل با بایت واقعی. تحلیل ترافیک دیگران بدون اجازه غیرمجاز است.

---

## ۲۲.۱۰ اگر Packet اینجا بمیرد

| نقطهٔ مرگ | نشانهٔ کاربر |
|-----------|----------------|
| Routing/VPN غلط | وصل به جای غلط یا هیچ |
| ARP fail | مقصد محلی/Gateway بی‌جواب |
| WFP drop | Timeout / Permission |
| NIC down | Media disconnected در ipconfig |
| NAT روتر | خروجی می‌رود ولی سرویس ورودی نمی‌آید |
| بعد از ISP | فصل ۲۳ |

---

## ۲۲.۱۱ دام رایج

- **دیدن Checksum error در Capture و نتیجهٔ خرابی قطعی.**
- **فرض اینکه Wireshark همان بایت روی سیم بعد از Offload است.**
- **یکی دانستن Adapter مجازی VPN با کابل فیزیکی.**

---

## ۲۲.۱۲ پل به اینترنت

وقتی بسته از NAT خانه خارج شد، وارد شبکه‌ای می‌شود که هیچ Kernel ویندوز شما آن را زمان‌بندی نمی‌کند: ISP، IXP، BGP، CDN. فصل بعد آن دنیای بیرون است.
