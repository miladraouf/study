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

# ۲۸. مرجع فشرده، واژه‌نامه و چک‌لیست

**هدف یادگیری:** یک صفحهٔ مرور برای کار روزمره؛ نه جایگزین فصل‌های عمیق.

**پیش‌نیاز:** هیچ‌کدام برای «نگاه کردن»؛ برای «فهمیدن» کل مجموعه.

**خروجی پایان فصل:** چک‌لیست عیب‌یابی و واژه‌نامهٔ فشرده کنار CMD.

**قبلی:** [فصل ۲۷](27-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)

---

## ۲۸.۱ مسیر یک فرمان External (نسخهٔ جیبی)

1. کلید → Console Host → رشته؛
2. Enter → Parser `cmd.exe` (Redirect/Pipe/`%VAR%`)؛
3. Builtin؟ اگر بله، در همین Process؛
4. وگرنه PATH + PATHEXT + پوشهٔ جاری؛
5. `CreateProcess` / `NtCreateUserProcess`؛
6. Loader PE و DLL؛
7. `main` و Syscall؛
8. Stdout/Stderr به Console یا فایل یا Pipe؛
9. Exit Code → `%ERRORLEVEL%` → Prompt.

جزئیات: [فصل ۲۱](21-full-path-of-a-cmd-command.md).

---

## ۲۸.۲ مسیر یک Packet خروجی (نسخهٔ جیبی)

برنامه → Socket/ICMP API → tcpip.sys → Routing → ARP/ND → NDIS → NIC → Switch → Gateway/NAT → ISP → … → مقصد.

برگشت معکوس تا Socket. جزئیات: [فصل ۲۲](22-full-path-of-a-packet.md) و [۲۳](23-internet-architecture-isp-bgp-and-cdn.md).

---

## ۲۸.۳ فرمان‌های مرجع CMD این دوره

| فرمان | کار |
|--------|-----|
| `help` | فهرست Builtin |
| `cd /d path` | پوشه + درایو |
| `dir` | فهرست |
| `echo` | چاپ / Redirect تست |
| `where name` | مسیر Executable |
| `set` | محیط |
| `tasklist` | Process |
| `ipconfig /all` | NIC، IP، MAC، DNS، DHCP |
| `arp -a` | Cache IP→MAC |
| `route print` | جدول Routing |
| `ping -n 4 host` | ICMP |
| `tracert -d host` | Hop |
| `nslookup host` | DNS |
| `curl -I url` | HTTP(S) Header |
| `netstat -ano` | Socketهای این ماشین |
| `chcp` | Code Page کنسول |

کمک اختصاصی بسیاری از ابزارها: `command /?`

---

## ۲۸.۴ چک‌لیست «اینترنت ندارم»

1. وای‌فای/کابل Connected؟
2. `ipconfig` — APIPA؟
3. `ping 127.0.0.1`
4. `ping` Gateway
5. `ping` IP عمومی
6. `nslookup example.com`
7. `curl -I https://example.com`
8. VPN/Proxy؟
9. گزارش لایه‌ای به IT اگر ماشین سازمانی است.

کامل: [فصل ۲۵](25-troubleshooting-commands-and-networks.md).

---

## ۲۸.۵ چک‌لیست «فرمان کار نمی‌کند»

1. CMD است یا PowerShell/WSL؟
2. Typo
3. `where`
4. پنجره را بعد از نصب برنامه باز-بسته کردید تا PATH بیاید؟
5. Permission / فایل قفل
6. آرگومان و `/?`
7. `%ERRORLEVEL%`

---

## ۲۸.۶ واژه‌نامهٔ فشرده

| واژه | معنی یک‌خطی |
|------|----------------|
| AS | شبکهٔ مستقل در اینترنت با سیاست Routing خودش |
| ARP | ترجمهٔ IPv4 به MAC روی LAN |
| BGP | Routing بین ASها |
| Builtin | فرمان داخل خود Shell |
| CDN | محتوای نزدیک کاربر |
| CIDR | نوشتن Mask با `/24` و مشابه |
| Console Host | پنجره و ورودی/خروجی متنی |
| DHCP | تحویل خودکار IP/Mask/Gateway/DNS |
| DNS | نام به Record (اغلب IP) |
| Encapsulation | پاکت‌درپاکت لایه‌ها |
| Exit Code | عدد پایان Process |
| Frame | بسته در لایهٔ لینک |
| Gateway | Next Hop پیش‌فرض به شبکه‌های دیگر |
| Handle | شناسهٔ شیء Kernel در Process |
| HTTP | Request/Response وب |
| ICMP | پیام کنترل/تشخیص کنار IP؛ پایهٔ ping |
| Kernel | هستهٔ OS در CPU privileged |
| MAC | آدرس کارت روی لینک |
| NAT | نگاشت آدرس/پورت خصوصی به عمومی |
| NIC | سخت‌افزار شبکه |
| Packet | تکهٔ داده با Header شبکه |
| PATH | لیست پوشهٔ جست‌وجوی Executable |
| PATHEXT | پسوندهای قابل اجرا هنگام جست‌وجو |
| PE | قالب Executable ویندوز |
| Port | آدرس برنامه روی Transport |
| Process | برنامهٔ در حال اجرا |
| Prompt | نشانهٔ آمادگی Shell |
| Redirect | وصل Stdio به فایل |
| Shell | مفسر فرمان |
| Socket | API اتصال شبکه برای Process |
| Subnet | مرز «محلی در برابر غیرمحلی» در IP |
| Syscall | ورود رسمی User به Kernel |
| TCP | Transport اتصال‌گرا |
| TLS | رمز و اصالت روی کانال (HTTPS) |
| TTL | سقف Hop در IP |
| UDP | Transport بدون اتصال |
| UEFI | Firmware بوت مدرن |
| Virtual Memory | آدرس برنامه ≠ الزاماً آدرس RAM |
| Winsock | API شبکهٔ ویندوز |

---

## ۲۸.۷ پاسخ خودآزمایی فصل ۲۷

1. `cd` باید حالت **همین** Process را عوض کند؛ فرزند جدا بی‌فایده است.
2. لیست پسوندهایی که به نام بدون پسوند چسبانده می‌شود (`.EXE`، `.CMD`، …).
3. کمبود IPv4 عمومی؛ چند دستگاه پشت یک آدرس.
4. TCP.
5. صفحاتی از حافظهٔ Process که اکنون در RAM ساکن‌اند.

---

## ۲۸.۸ اشتباهات ماندگار (لیست نهایی)

- CMD = ویندوز؛
- ping = سلامت کل اینترنت؛
- Wi-Fi = اینترنت؛
- IP = نام دامنه؛
- MAC جهانی در تمام Hopها ثابت است؛
- پنجرهٔ سیاه = PowerShell = CMD؛
- دیدن متن روی صفحه = موفقیت Exit Code؛
- قفل HTTPS = سایت بی‌خطر؛
- Admin همیشه راه‌حل.

---

## ۲۸.۹ نقشهٔ برگشت به فصل عمیق

| اگر این گنگ است | برو به |
|------------------|--------|
| لایه چیست | [۱](01-prerequisites-and-layer-model.md) |
| Bit / فایل | [۳](03-bits-bytes-and-digital-data.md) |
| CPU و RAM | [۴](04-cpu-ram-storage-and-bus.md) |
| OS | [۵](05-operating-system-kernel-process-and-files.md) |
| کلید | [۶](06-from-keypress-to-console.md) |
| PATH | [۸](08-command-anatomy-path-builtins-and-executables.md) |
| Process | [۹](09-process-lifecycle-stdio-and-exit-codes.md) |
| Packet | [۱۲](12-network-mental-model-packets-and-layers.md) |
| LAN | [۱۳](13-lan-mac-switch-arp-and-nic.md) |
| IP | [۱۴](14-ip-subnet-dhcp-and-gateway.md) |
| DNS | [۱۵](15-dns-from-name-to-address.md) |
| TCP/NAT | [۱۶](16-tcp-udp-ports-sockets-and-nat.md) |
| وب | [۱۷](17-http-https-and-opening-a-website.md) |
| داستان کامل سطح میانی | [۱۸](18-end-to-end-ping-curl-and-cmd.md) |
| Syscall | [۱۹](19-cpu-interrupts-and-syscalls.md) |
| حافظه | [۲۰](20-virtual-memory-and-process-address-space.md) |
| فرمان در Kernel | [۲۱](21-full-path-of-a-cmd-command.md) |
| Packet در Kernel | [۲۲](22-full-path-of-a-packet.md) |
| اینترنت | [۲۳](23-internet-architecture-isp-bgp-and-cdn.md) |
| امنیت | [۲۴](24-security-privileges-firewall-and-trust.md) |

---

## ۲۸.۱۰ جمع‌بندی مجموعه

کامپیوتر ماشین Instruction و Bit است. سیستم‌عامل مرز و زمان‌بندی است. CMD یک Process است که متن را به Builtin یا PE تبدیل می‌کند. شبکه Packet را Hop به Hop با آدرس لایهٔ ۲ و ۳ می‌برد. اینترنت ASهایی است که با BGP به هم می‌رسند. وقتی فرمانی می‌زنید، هرگز یک لایه تنها کار نمی‌کند — هنر شما نام بردن لایه‌ای است که امروز شکسته است.

بازگشت به [فهرست](00-README.md).
