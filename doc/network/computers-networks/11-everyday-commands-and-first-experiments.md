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

# ۱۱. فرمان‌های روزمره و اولین آزمایش‌ها

**هدف یادگیری:** مجموعهٔ کوچکی از فرمان‌ها را روی ماشین خودتان اجرا کنید و هر کدام را در مدل لایه‌ای فصل ۱ جا بدهید.

**پیش‌نیاز:** [فصل ۱۰ — Filesystem](10-filesystem-cwd-and-permissions.md)

**خروجی پایان فصل:** یک برگهٔ آزمایش دارید: هویت ماشین، آدرس محلی، و یک `ping` موفق به Loopback و در صورت امکان به Gateway.

**قبلی:** [فصل ۱۰](10-filesystem-cwd-and-permissions.md) | **بعدی:** [فصل ۱۲ — مدل ذهنی شبکه](12-network-mental-model-packets-and-layers.md)

---

## ۱۱.۱ قرارداد آزمایش

- پنجرهٔ CMD غیر Admin.
- فرمان‌ها را یکی‌یکی بزنید و خروجی را بخوانید، نه کپی چشم‌بستهٔ همه.
- اگر شبکهٔ سازمانی دارید، `ping` به اینترنت ممکن است ICMP را Block کند؛ این شکست لایهٔ سیاست است نه لزوماً «اینترنت قطع».

---

## ۱۱.۲ هویت و سیستم

```text
hostname
whoami
ver
echo %USERPROFILE%
```

| فرمان | لایهٔ اصلی | چه می‌آموزید |
|--------|------------|--------------|
| `hostname` | سیستم‌عامل / هویت ماشین | نام کامپیوتر در LAN |
| `whoami` | User | با چه حسابی فرمان می‌زنید |
| `ver` | سیستم‌عامل | نسخهٔ ویندوز |
| `%USERPROFILE%` | Filesystem | خانهٔ User |

---

## ۱۱.۳ زمان و تقویم (ساده)

```text
echo %DATE% %TIME%
```

این Builtin از ساعت سیستم می‌خواند. ساعت غلط، TLS و Log را بعداً آزار می‌دهد — یادداشت ذهنی کافی است.

---

## ۱۱.۴ `ipconfig`: عکس فوری لایهٔ IP محلی

```text
ipconfig
```

بدون آرگومان، برای هر NIC فعال معمولاً می‌بینید:

- IPv4 Address؛
- Subnet Mask؛
- Default Gateway.

```text
ipconfig /all
```

جزئیات بیشتر: MAC Address، DHCP، DNS Server. معنی عمیق هر فیلد در فصل‌های ۱۳–۱۵ است. الان فقط سه چیز را یادداشت کنید:

1. آیا Adapter وای‌فای است یا Ethernet؟
2. آدرس `192.168.x.x` یا `10.x.x.x` دارید؟ (معمولاً خصوصی پشت NAT)
3. Default Gateway چیست؟

`ipconfig` برنامهٔ External است: `where ipconfig`.

---

## ۱۱.۵ `ping`: آیا آن طرف جواب ICMP می‌دهد؟

Loopback — همیشه به خود ماشین:

```text
ping -n 4 127.0.0.1
```

اگر این شکست بخورد، مشکل اینترنت نیست؛ پشتهٔ TCP/IP محلی یا سیاست Firewall عجیب است.

سپس Gateway که از `ipconfig` نوشتید (مثال؛ مال خودتان را بگذارید):

```text
ping -n 4 192.168.1.1
```

اگر Gateway جواب داد، حداقل تا Router خانه مسیر لایهٔ ۳ زنده است.

سپس یک آدرس عمومی معروف:

```text
ping -n 4 8.8.8.8
```

و با نام:

```text
ping -n 4 example.com
```

تفسیر خیلی مهم:

| نتیجه | معنی محتمل |
|--------|------------|
| Loopback OK، Gateway نه | کابل/وای‌فای، Driver، یا Router خاموش |
| Gateway OK، `8.8.8.8` نه | WAN، ISP، یا Block بودن ICMP در مسیر |
| IP عمومی OK، نام نه | DNS |
| همه Request timed out | ممکن است ICMP مسدود باشد درحالی‌که HTTPS کار می‌کند |

`ping` برابر «اینترنت سالم است» نیست. فقط ICMP Echo است. عمق در [فصل ۱۸](18-end-to-end-ping-curl-and-cmd.md).

---

## ۱۱.۶ `nslookup`: فقط DNS

```text
nslookup example.com
```

خروجی باید IP بدهد. اگر Timeout به DNS Server خورد، از `ipconfig /all` ببینید DNS چیست. جزئیات در [فصل ۱۵](15-dns-from-name-to-address.md).

---

## ۱۱.۷ `tracert`: hopهای مسیر

```text
tracert -d -h 8 example.com
```

`-d` یعنی IP را به نام ترجمه نکن (سریع‌تر). `-h 8` سقف hop. هر خط یک Router در مسیر است — یا ستاره اگر ICMP Time Exceeded فیلتر شده.

در شبکهٔ شرکت ممکن است بی‌فایده یا ممنوع باشد. اگر کند یا پر از `*` بود، وحشت نکنید.

---

## ۱۱.۸ `curl`: یک درخواست وب بدون مرورگر

روی ویندوزهای جدید:

```text
curl -I https://example.com
```

`-I` فقط Header. اگر Status `HTTP/1.1 200` یا `HTTP/2 200` دیدید، TCP+TLS+HTTP تا آن سرور کار کرده — حتی اگر `ping` به همان نام Timeout شود.

اگر `curl` شناسایی نشد، یا PATH قدیمی است یا ویندوز خیلی قدیمی. جایگزین موقت: مرورگر. هدف آموزشی این است که Web ≠ ping.

---

## ۱۱.۹ ترکیب با Pipe

```text
ipconfig | findstr /i "IPv4 Gateway"
```

`findstr` External است. این خط دو Process است ([فصل ۹](09-process-lifecycle-stdio-and-exit-codes.md)).

---

## ۱۱.۱۰ برگهٔ نتایج (پر کنید)

بعد از آزمایش، جایی برای خودتان بنویسید:

1. hostname: …
2. IPv4 من: …
3. Gateway: …
4. `ping 127.0.0.1`: موفق / شکست
5. `ping` به Gateway: …
6. `ping 8.8.8.8`: …
7. `nslookup example.com`: …
8. `curl -I https://example.com`: …

از فصل ۱۲ به بعد، هر شکست را به یک لایه نسبت می‌دهید.

---

## ۱۱.۱۱ فرمان‌هایی که عمداً اینجا نیست

- `netsh` برای بازنویسی Firewall؛
- `route delete`؛
- `format`، `diskpart`؛
- Scan شبکهٔ دیگران با ابزار تهاجمی.

عیب‌یابی دفاعی روی ماشین خودتان در [فصل ۲۵](25-troubleshooting-commands-and-networks.md) روشمند می‌شود.

---

## ۱۱.۱۲ دام رایج

- **نتیجهٔ یک `ping` را به کل اینترنت تعمیم دادن.**
- **آدرس نمونهٔ کتاب (`192.168.1.1`) را زدن درحالی‌که Gateway شما `192.168.0.1` است.**
- **`findstr` را با الگوی غلط زدن و فکر کردن که IP ندارید.** خروجی خالی یعنی الگو match نشده، نه لزوماً نبود Adapter.

---

## ۱۱.۱۳ پایان سطح Daily Use

تا اینجا می‌توانید فرمان را Parse کنید، Process را حس کنید، و چند ابزار را اجرا کنید. برای فهمیدن معنی IP و Packet باید مدل شبکه ساخته شود — شروع سطح میانی.
