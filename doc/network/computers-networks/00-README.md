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

# راهنمای کامپیوتر، شبکه و اینترنت؛ از صفر تا سطح Expert

این مجموعه توضیح می‌دهد **کامپیوتر واقعاً چیست**، **شبکه و اینترنت چطور داده را جابه‌جا می‌کنند**، و دقیق‌تر از همه: **وقتی در CMD (خط فرمان ویندوز) یک دستور می‌زنید، چه لایه‌هایی از سخت‌افزار تا Kernel (هستهٔ سیستم‌عامل) و تا کابل/وای‌فای درگیر می‌شوند.**

نخ اصلی یادگیری یک داستان تکراری است:

> کلید را فشار می‌دهید → کاراکتر به Shell (پوسته) می‌رسد → فرمان Parse (تجزیه) می‌شود → Process (فرایند) ساخته می‌شود → در صورت نیاز Packet (بسته) روی شبکه می‌رود → پاسخ برمی‌گردد → Exit Code (کد خروج) دیده می‌شود.

هر فصل همین داستان را یک لایه عمیق‌تر می‌کند؛ نه اینکه موضوع‌های پراکنده پشت سر هم چیده شوند.

> کامپیوتر «جادو» نیست. ماشین حالت است: بیت ذخیره می‌کند، طبق Clock (ساعت) دستور CPU اجرا می‌کند، و سیستم‌عامل منابع را بین Programها تقسیم می‌کند. شبکه هم جادو نیست: آدرس می‌دهد، بسته می‌فرستد، و توافق می‌کند اگر بسته گم شد چه کند.

## ۱. این مجموعه برای کیست

- کسی که تا امروز فقط با ماوس و مرورگر کار کرده و می‌خواهد بفهمد پشت پرده چه می‌گذرد؛
- کسی که CMD را باز کرده، `ping` یا `ipconfig` زده، ولی مدل ذهنی لایه به لایه ندارد؛
- Developer یا Sysadmin تازه‌کار که می‌خواهد خطای فرمان، DNS، TCP و Permission را درست بخواند؛
- کسی که می‌خواهد به سطح Expert برسد: Syscall، Virtual Memory، مسیر کامل Packet، معماری اینترنت، و عیب‌یابی روشمند.

پیش‌نیاز ورود: سواد خواندن، دسترسی به یک کامپیوتر ویندوز (ترجیحاً ۱۰ یا ۱۱)، و کنجکاوی. ریاضی پیشرفته لازم نیست؛ Binary در حد جمع و توان ۲ کافی است.

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل لایه‌ای کامپیوتر: سخت‌افزار، Firmware، سیستم‌عامل، Process، فایل، فرمان؛
- CPU، RAM، Storage، Bus، Interrupt، Syscall در حد فهم عملی و سپس داخلی؛
- CMD به‌عنوان Shell اصلی تمرین؛ مقایسه با PowerShell، Windows Terminal و Bash؛
- آناتومی فرمان: Builtin در برابر Executable، `PATH`، `PATHEXT`، Argument، Redirect، Pipe؛
- چرخهٔ عمر Process، Stdin/Stdout/Stderr، Exit Code؛
- Filesystem ویندوز، پوشهٔ جاری، Drive Letter، Permission در حد لازم برای فرمان؛
- مدل شبکه: Packet، MAC، IP، Port، Socket، NAT، DNS، TCP/UDP، HTTP/HTTPS؛
- مسیر انتهابه‌انتها برای `ping`، `nslookup`، `curl` و باز کردن یک Website؛
- معماری اینترنت در سطح ISP، Routing، BGP، CDN (بدون جزئیات اپراتوری محرمانه)؛
- امنیت دفاعی: User Account Control، Firewall، Trust در TLS، اصل حداقل دسترسی؛
- عیب‌یابی روشمند فرمان و شبکه؛ مقایسه با Linux/macOS؛ Virtualization در حد مدل ذهنی؛
- آزمایشگاه عملی و مرجع فشرده.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- برنامه‌نویسی کامل یک زبان (C، Python، C#)؛ فقط تا جایی که اجرای Program را روشن کند؛
- الکترونیک دیجیتال در حد طراحی مدار و VHDL؛
- آموزش کامل Unicode و Encoding (به [مجموعهٔ Unicode](../../foundations/unicode/00-README.md) رجوع کنید)؛
- آموزش کامل SSH (به [مجموعهٔ SSH](../ssh/00-README.md)) و Docker (به [مجموعهٔ Docker](../../devops/docker/00-README.md))؛
- مدیریت سازمانی Active Directory، طراحی کامل Datacenter، و پیکربندی BGP در ISP؛
- نوشتن Exploit، Malware، Bypass امنیت، شنود غیرمجاز، یا هر دستورالعمل حمله.

تمرین‌ها فقط روی ماشین خودتان، شبکهٔ مجاز خودتان، و سرویس‌های عمومی که برای تست طراحی شده‌اند (مثل `example.com`) انجام می‌شوند.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها و مدل لایه‌ای](01-prerequisites-and-layer-model.md)
2. [کامپیوتر چیست: سخت‌افزار، نرم‌افزار و مدل ون‌نیومن](02-what-is-a-computer.md)
3. [Bit، Byte و دادهٔ دیجیتال](03-bits-bytes-and-digital-data.md)
4. [CPU، RAM، Storage و Bus](04-cpu-ram-storage-and-bus.md)
5. [سیستم‌عامل: Kernel، Process، فایل و User](05-operating-system-kernel-process-and-files.md)
6. [از فشار کلید تا کاراکتر روی Console](06-from-keypress-to-console.md)

خروجی این سطح: می‌توانید یک کامپیوتر را به‌صورت لایه‌لایه توصیف کنید، تفاوت CPU و RAM و Disk را بگویید، نقش سیستم‌عامل را از «برنامهٔ کاربردی» جدا کنید، و مسیر ورود یک کلید تا صفحه را نام ببرید.

### سطح دوم: Daily Use (کاربری روزمرهٔ فرمان)

7. [Console، CMD، PowerShell و Windows Terminal](07-windows-console-cmd-powershell-and-terminal.md)
8. [آناتومی فرمان: PATH، Builtin و Executable](08-command-anatomy-path-builtins-and-executables.md)
9. [چرخهٔ عمر Process، Stdio و Exit Code](09-process-lifecycle-stdio-and-exit-codes.md)
10. [Filesystem، پوشهٔ جاری و Permission](10-filesystem-cwd-and-permissions.md)
11. [فرمان‌های روزمره و اولین آزمایش‌ها](11-everyday-commands-and-first-experiments.md)

خروجی این سطح: یک فرمان را آگاهانه می‌نویسید، می‌فهمید Builtin است یا فایل `.exe`، خروجی و خطا را از هم جدا می‌کنید، و با `dir`، `cd`، `ipconfig` و `ping` روی ماشین خودتان آزمایش می‌کنید.

### سطح سوم: Intermediate (شبکه در عمل)

12. [مدل ذهنی شبکه: Packet و لایه‌ها](12-network-mental-model-packets-and-layers.md)
13. [شبکهٔ محلی: NIC، MAC، Switch و ARP](13-lan-mac-switch-arp-and-nic.md)
14. [IP، Subnet، DHCP و Gateway](14-ip-subnet-dhcp-and-gateway.md)
15. [DNS: از نام تا آدرس](15-dns-from-name-to-address.md)
16. [TCP، UDP، Port، Socket و NAT](16-tcp-udp-ports-sockets-and-nat.md)
17. [HTTP، HTTPS و باز کردن یک Website](17-http-https-and-opening-a-website.md)
18. [مسیر انتهابه‌انتها: از CMD تا `ping` و `curl`](18-end-to-end-ping-curl-and-cmd.md)

خروجی این سطح: برای «سایت باز نمی‌شود» می‌گویید مشکل DNS است، TCP است، HTTP است یا Routing؛ و مسیر یک `ping` / `curl` را روی کاغذ می‌کشید.

### سطح چهارم: Advanced و Expert

19. [CPU داخلی، Interrupt و Syscall](19-cpu-interrupts-and-syscalls.md)
20. [حافظهٔ مجازی و فضای آدرس Process](20-virtual-memory-and-process-address-space.md)
21. [مسیر کامل یک فرمان CMD تا Kernel](21-full-path-of-a-cmd-command.md)
22. [مسیر کامل یک Packet روی ماشین شما](22-full-path-of-a-packet.md)
23. [معماری اینترنت: ISP، Routing، BGP و CDN](23-internet-architecture-isp-bgp-and-cdn.md)
24. [امنیت دفاعی: Privilege، Firewall و Trust](24-security-privileges-firewall-and-trust.md)
25. [عیب‌یابی فرمان و شبکه](25-troubleshooting-commands-and-networks.md)
26. [مقایسه با Linux/macOS و مدل Virtualization](26-linux-macos-comparison-and-virtualization.md)
27. [آزمایشگاه عملی و پروژه‌های Expert](27-hands-on-labs-and-expert-projects.md)
28. [مرجع فشرده، واژه‌نامه و چک‌لیست](28-reference-glossary-and-checklists.md)

خروجی این سطح: مسیر یک فرمان را از Scan Code تا `NtCreateUserProcess` و مسیر یک Packet را از Socket تا NIC توضیح می‌دهید؛ عیب را لایه‌به‌لایه جدا می‌کنید؛ و یک Lab عملی را کامل اجرا می‌کنید.

## ۴. چطور بخوانید

1. فصل‌ها را به ترتیب بخوانید؛ جهش از فصل ۲ به ۱۸ معمولاً گیج می‌کند چون واژگان انباشته می‌شوند.
2. هر جا فرمان آمده، همان را در CMD خودتان بزنید؛ خواندن تنها کافی نیست.
3. وقتی متن می‌گوید «لایه»، به [فصل ۱](01-prerequisites-and-layer-model.md) برگردید؛ وقتی می‌گوید «Process»، به [فصل ۵](05-operating-system-kernel-process-and-files.md) و [فصل ۹](09-process-lifecycle-stdio-and-exit-codes.md).
4. تمرین‌های خطرناک (حذف فایل، تغییر Firewall سراسری، دستکاری Routing) را روی ماشین اصلی بدون Snapshot انجام ندهید.
5. اگر Encoding و متن فارسی/عربی برایتان گنگ شد، همان‌جا به مجموعهٔ Unicode بروید؛ اینجا فقط تا حد «بایت در برابر کاراکتر» لازم است.

## ۵. خروجی مورد انتظار کل مجموعه

پس از اتمام مسیر می‌توانید:

- به یک فرد غیرفنی، در پنج دقیقه، بگویید کامپیوتر و اینترنت «چطور» کار می‌کنند بدون اینکه غلط بگویید؛
- یک فرمان CMD را خط‌به‌خط شرح دهید: Parse، جست‌وجوی PATH، ساخت Process، I/O، Exit Code؛
- یک مشکل شبکه را با مدل لایه جدا کنید (فیزیکی، LAN، IP، DNS، Transport، Application)؛
- تفاوت CMD، PowerShell و Bash را از روی نقش‌شان بگویید نه از روی رنگ پنجره؛
- برای عیب‌یابی، به‌جای حدس، یک ترتیب آزمایش داشته باشید.

شروع پیشنهادی: [فصل ۱ — پیش‌نیازها و مدل لایه‌ای](01-prerequisites-and-layer-model.md).
