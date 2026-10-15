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

# ۱۶. TCP، UDP، Port، Socket و NAT

**هدف یادگیری:** Port را به‌عنوان آدرس برنامه روی یک ماشین بفهمید؛ TCP را از UDP جدا کنید؛ Socket را رابط برنامه با Kernel بدانید؛ و NAT خانه را توضیح دهید بدون افسانه.

**پیش‌نیاز:** [فصل ۱۵ — DNS](15-dns-from-name-to-address.md)

**خروجی پایان فصل:** می‌گویید چرا `https://example.com` یعنی IP به‌علاوهٔ پورت ۴۴۳؛ تفاوت Handshake TCP با `ping` را می‌گویید؛ و چرا از اینترنت مستقیم به لپ‌تاپ خانگی وصل شدن معمولاً شکست می‌خورد.

**قبلی:** [فصل ۱۵](15-dns-from-name-to-address.md) | **بعدی:** [فصل ۱۷ — HTTP و HTTPS](17-http-https-and-opening-a-website.md)

---

## ۱۶.۱ IP ماشین را می‌گوید، Port برنامه را

روی یک IP همزمان مرورگر، بازی، و `cmd` ممکن است شبکه بخواهند. **Port** عدد ۱۶ بیتی است (۰–۶۵۵۳۵) که multiplex می‌کند.

قراردادهای معروف **Well-known**:

| Port | سرویس رایج |
|------|-------------|
| ۲۲ | SSH |
| ۵۳ | DNS |
| ۸۰ | HTTP |
| ۴۴۳ | HTTPS |
| ۱۲۳ | NTP زمان |

Client معمولاً یک **Ephemeral Port** تصادفی بالا می‌گیرد (مثلاً ۵۰۰۰۰) و به پورت معروف Server وصل می‌شود.

جفت شناسایی یک گفت‌وگوی TCP:

```text
(IP مبدأ, Port مبدأ, IP مقصد, Port مقصد)
```

---

## ۱۶.۲ UDP در برابر TCP

**UDP**: دیتاگرام مستقل. Header کوچک. تضمین تحویل و ترتیب ندارد. DNS کلاسیک روی UDP/۵۳ است (اگر جواب بزرگ باشد TCP). مناسب وقتی تأخیر مهم‌تر از بازارسال لایهٔ Transport است.

**TCP**: جریان بایت اتصال‌گرا.

1. **Three-way Handshake:** SYN، SYN-ACK، ACK؛
2. داده با Sequence Number؛
3. Ack و در صورت گم شدن، ارسال مجدد؛
4. کنترل Congestion تا لینک را خفه نکند؛
5. پایان با FIN/ACK یا RST.

`ping` از TCP استفاده نمی‌کند. سایت باز کردن معمولاً TCP (و روی آن TLS) است. برای همین ICMP مسدود می‌تواند با وب سالم هم‌زمان باشد.

عمق Handshake در [فصل ۲۲](22-full-path-of-a-packet.md) و [فصل ۲۳](23-internet-architecture-isp-bgp-and-cdn.md) از زاویهٔ مسیر؛ خود TCP در همین فصل برای مدل ذهنی کافی است و در عیب‌یابی [فصل ۲۵](25-troubleshooting-commands-and-networks.md) برمی‌گردد.

---

## ۱۶.۳ Socket

**Socket** شیء API است: «این برنامه می‌خواهد با این پروتکل به این آدرس حرف بزند.» روی ویندوز، Winsock این را به Kernel می‌سپارد.

`curl` یک Socket TCP به `example.com:443` باز می‌کند. `nslookup` غالباً Socket UDP به Resolver:53. شما در CMD Socket را نمی‌سازید؛ برنامه می‌سازد.

```text
netstat -ano | findstr LISTENING
```

لیست برنامه‌هایی که روی ماشین شما منتظر اتصال‌اند. PID انتهای خط با Task Manager قابل تطبیق است. این فرمان برای دیدن وضعیت **ماشین خودتان** است نه برای حمله به دیگران.

---

## ۱۶.۴ NAT: چرا خانه یک IP عمومی دارد و ده دستگاه

ISP معمولاً یک IPv4 عمومی به مودم/روتر می‌دهد. دستگاه‌های داخل `192.168.x.x`اند. **NAT** (به‌ویژه NAPT) روی روتر:

- خروجی: IP خصوصی + Port داخلی را به IP عمومی + Port عمومی نگاشت می‌کند؛
- پاسخ که برگشت، با جدول NAT به دستگاه درست برمی‌گردد.

نتیجه:

- شما می‌توانید به سرور وب وصل شوید؛
- اتصال ناخواسته از بیرون به لپ‌تاپ شما معمولاً به NAT می‌خورد و Drop می‌شود مگر Port Forward آگاهانه؛
- دو دستگاه داخلی با Portهای متفاوت برای روتر قابل تفکیک‌اند.

**CGNAT** یعنی حتی IP «عمومی» مودم هم پشت NAT اپراتور است. Forward خانگی آن‌وقت سخت‌تر می‌شود.

IPv6 اغلب NAT لازم ندارد چون آدرس زیاد است؛ Firewall همچنان باید باشد.

---

## ۱۶.۵ Firewall در همین لایه

ویندوز Defender Firewall و فایروال روتر بر اساس جهت (Inbound/Outbound)، Protocol و Port تصمیم می‌گیرند. یک `curl` خروجی HTTPS معمولاً اجازه دارد. یک Server روی پورت ۸۰ روی لپ‌تاپ ممکن است Inbound Block باشد.

پیام «connection timed out» می‌تواند NAT، Firewall، یا مسیر مرده باشد. «connection refused» معمولاً یعنی بسته رسیده ولی کسی روی آن پورت Listen نمی‌کند — لایهٔ برنامه.

---

## ۱۶.۶ ICMP یادآوری

ICMP Echo برای `ping` است. TTL و Destination Unreachable هم ICMPاند. خیلی از شبکه‌ها ICMP را محدود می‌کنند. ابزار تشخیص است نه کانال وب.

---

## ۱۶.۷ آزمایش امن روی ماشین خودتان

```text
curl -I --connect-timeout 5 https://example.com
netstat -an | findstr 443
```

هنگام `curl` ممکن است یک خط `ESTABLISHED` به `:443` ببینید. بعد از اتمام، می‌رود.

Loopback TCP (اگر Python یا ابزار مشابه ندارید لازم نیست Server راه بیندازید). هدف حس Port است نه ساخت سرویس.

---

## ۱۶.۸ دام رایج

- **«پورت باز یعنی هک شده.»** مرورگر شما هم به ۴۴۳ وصل می‌شود؛ Client بودن با Server بودن فرق دارد.
- **Port را با PID یکی دانستن.**
- **بستن همهٔ Outbound و تعجب از اینکه DNS/وب مرد.**
- **Port Forward بدون Firewall روی دستگاه داخلی.** خطرناک است؛ در این دوره انجام ندهید مگر بدانید چه سرویسی و روی چه شبکهٔ آزمایشی.

---

## ۱۶.۹ پل به وب

لایهٔ Application محبوب شما HTTP است که روی TCP (و TLS) سوار می‌شود. باز کردن سایت یعنی DNS + TCP + TLS + HTTP — فصل بعد هر تکه را جدا می‌کند.
