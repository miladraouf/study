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

# ۲۵. عیب‌یابی فرمان و شبکه

**هدف یادگیری:** یک روش ثابت لایه به لایه برای شکست فرمان و شکست «اینترنت» داشته باشید؛ پیام خطا را ترجمه کنید؛ و بدانید کی کافی است و کی باید به Admin سیستم مراجعه کنید.

**پیش‌نیاز:** تقریباً کل مجموعه تا [فصل ۲۴](24-security-privileges-firewall-and-trust.md)؛ حداقل [۱۱](11-everyday-commands-and-first-experiments.md) و [۱۸](18-end-to-end-ping-curl-and-cmd.md)

**خروجی پایان فصل:** برای سه سناریو (فرمان ناشناخته، سایت باز نمی‌شود، ping می‌شود curl نه) یک فهرست آزمایش مرتب می‌نویسید و اجرا می‌کنید.

**قبلی:** [فصل ۲۴](24-security-privileges-firewall-and-trust.md) | **بعدی:** [فصل ۲۶ — Linux و Virtualization](26-linux-macos-comparison-and-virtualization.md)

---

## ۲۵.۱ قانون طلایی

> یک متغیر را عوض کنید، نتیجه را بنویسید، لایه را نام ببرید. سه کار همزمان نکنید.

تعویض همزمان DNS و کابل و VPN یعنی دیگر نمی‌دانید چه چیزی را درست کرد.

---

## ۲۵.۲ درخت شکست فرمان (بدون شبکه)

1. آیا اصلاً CMD است؟ Prompt بدون `PS`.
2. پیام `not recognized` → املا، PATH، پنجرهٔ کهنه بعد از نصب برنامه، PATHEXT.
3. `Access is denied` → ACL، فایل قفل، نیاز به Elevation واقعی نه حدس.
4. فرمان هست ولی Usage چاپ می‌شود → آرگومان؛ مستند `/?` یا `command /?`.
5. هیچ خروجی و Prompt برنمی‌گردد → شاید منتظر Stdin است؛ `Ctrl+C`.
6. Exit Code را همان لحظه `echo %ERRORLEVEL%`.

`where نام` اولین چک External است.

---

## ۲۵.۳ درخت شکست شبکه (از پایین)

روی ماشین **خودتان**:

| # | آزمایش | اگر شکست | لایه |
|---|--------|----------|------|
| ۱ | لینک: کابل/وای‌فای Connected | وصل شوید | Physical/Link |
| ۲ | `ipconfig` آدرس غیر APIPA | `/renew` فقط روی شبکهٔ خود؛ DHCP | IP محلی |
| ۳ | `ping -n 2 127.0.0.1` | پشتهٔ محلی/فایروال عجیب | Host |
| ۴ | `ping` Gateway | کابل، ARP، روتر خاموش | LAN |
| ۵ | `ping` یک IP عمومی | WAN، ISP، ICMP block | Internet ICMP |
| ۶ | `nslookup example.com` | Resolver، پورت ۵۳ | DNS |
| ۷ | `curl -I https://example.com` | TCP/TLS/HTTP/Proxy | Application |

اگر ۵ شکست و ۷ موفق: ICMP فیلتر است؛ «اینترنت» ممکن است زنده باشد.

اگر ۶ شکست و IP عمومی در ۵ موفق: فقط نام.

اگر ۷ Timeout و ۵ موفق: پورت ۴۴۳، TLS، Proxy، SNI، یا فیلتر Application.

---

## ۲۵.۴ Proxy و سازمان

در شرکت، وب بدون Proxy مرده است و `curl` مستقیم Timeout می‌شود. مرورگر Proxy دارد، CMD ندارد مگر `HTTP_PROXY` یا `netsh winhttp`.

علامت: Chrome کار می‌کند، `curl` نه. این لایهٔ سیاست است. تنظیم را از IT بپرسید؛ Bypass غیرمجاز Proxy سازمان نکنید.

---

## ۲۵.۵ VPN

با VPN:

- `ipconfig` Adapter جدید؛
- `route print` ممکن است `0.0.0.0` را به تونل بدهد؛
- Split tunnel یعنی بعضی IPها مستقیم می‌روند.

عیب‌یابی: یک‌بار بدون VPN (اگر سیاست اجازه می‌دهد) مقایسه کنید. دو حالت را قاطی نکنید.

---

## ۲۵.۶ ترجمهٔ پیام‌های رایج

| پیام / نشانه | ترجمه |
|--------------|--------|
| Media disconnected | لینک لایهٔ ۱/۲ |
| DHCP / 169.254 | DHCP |
| Request timed out | جایی Drop یا بی‌جواب؛ لایه نامشخص بدون بقیهٔ تست |
| Destination host unreachable | Routing محلی/Gateway |
| Could not find host | DNS |
| Connection refused | به میزبان رسید؛ پورت بسته یا سرویس نیست |
| Connection timed out | فیلتر یا مسیر یا سرویس خاموش بی‌RST |
| SSL certificate problem | TLS Trust |
| 404 | HTTP؛ شبکه تا App سالم |

---

## ۲۵.۷ کندی

لایه جدا کنید:

- CPU/Disk در Task Manager → مشکل محلی؛
- RTT بالای `ping` به Gateway → وای‌فای/رادیو؛
- RTT خوب به Gateway، بد به مقصد → WAN/سرور؛
- DNS کند: `nslookup` زمان‌دار حس می‌دهد؛
- صفحه سنگین: HTTP زیاد، نه ICMP.

Speedtest بازاری لایهٔ App است؛ با `ping` یکی نیست.

---

## ۲۵.۸ چه وقت دست بردارید

اگر:

- ماشین سازمانی با سیاست قفل است؛
- به روتر هسته دسترسی ندارید؛
- شک به بدافزار با نشانهٔ جدی (Process ناشناس پایدار، Disable شدن Security) —

به Admin/IT با **گزارش لایه‌ای** مراجعه کنید: «Loopback و Gateway OK است، DNS Timeout به 192.168.1.1». این گزارش از «اینترنت ندارم» ده‌برابر مفیدتر است.

---

## ۲۵.۹ چیزهایی که عیب‌یابی نیستند

- اسکن پورت گسترده روی رنج شرکت یا اینترنت؛
- Brute force روی روتر همسایه؛
- خاموش کردن همهٔ کنترل‌های امنیتی «برای تست» روی ماشین کاری و رها کردن.

Lab در [فصل ۲۷](27-hands-on-labs-and-expert-projects.md) روی محیط کنترل‌شده است.

---

## ۲۵.۱۰ دام رایج

- **اولین نتیجهٔ گوگل را به‌صورت Registry Delete اجرا کردن.**
- **Flushdns به‌عنوان اولین و تنها اقدام برای کابل قطع.**
- **مقایسه نکردن مرورگر با curl.**

---

## ۲۵.۱۱ پل به دنیای غیر ویندوز

همان لایه‌ها روی Linux با `bash` و `ip` برقرار است. واژگان عوض می‌شود نه فیزیک. فصل بعد ترجمه می‌کند تا مستندات سرور شما را نترساند.
