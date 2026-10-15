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

# ۱۵. DNS: از نام تا آدرس

**هدف یادگیری:** DNS را به‌عنوان دفترچهٔ تلفن توزیع‌شده ببینید؛ مسیر Resolve را از Cache محلی تا Root/TLD حس کنید؛ و تفاوت شکست DNS با شکست TCP را بگویید.

**پیش‌نیاز:** [فصل ۱۴ — IP و DHCP](14-ip-subnet-dhcp-and-gateway.md)

**خروجی پایان فصل:** با `nslookup` یک نام را Resolve می‌کنید؛ می‌دانید Resolver کیست؛ و می‌گویید چرا `ping 8.8.8.8` موفق و `ping example.com` ناموفق می‌تواند باشد.

**قبلی:** [فصل ۱۴](14-ip-subnet-dhcp-and-gateway.md) | **بعدی:** [فصل ۱۶ — TCP، UDP، NAT](16-tcp-udp-ports-sockets-and-nat.md)

---

## ۱۵.۱ چرا نام لازم است

IP عوض می‌شود، انسان نام را بهتر به خاطر می‌سپارد، و یک نام می‌تواند به چند IP (Load Balancing) یا به CDN نزدیک شما نقشه شود.

**DNS** (سامانهٔ نام دامنه) پرسش می‌کند: برای این **QName** و این **Type**، مقدار چیست؟

انواع Record پرکاربرد:

| Type | معنی |
|------|------|
| A | IPv4 |
| AAAA | IPv6 |
| CNAME | اسم مستعار به نام دیگر |
| MX | سرور ایمیل |
| NS | Name Server این Zone |
| TXT | متن؛ اغلب برای سیاست ایمیل و تأیید مالکیت |

مرورگر برای وب معمولاً A و AAAA می‌خواهد.

---

## ۱۵.۲ نقش‌ها

| نقش | کیست |
|-----|------|
| Stub Resolver | کتابخانه روی ماشین شما (ویندوز) |
| Recursive Resolver | معمولاً DNS Server که در `ipconfig /all` می‌بینید: روتر، ISP، یا `1.1.1.1` |
| Authoritative Server | منبع حقیقت برای یک Zone مثل `example.com` |

ماشین شما معمولاً Recursion کامل را خودش تا Root نمی‌رود؛ از Resolver می‌پرسد و او بقیه را انجام می‌دهد.

---

## ۱۵.۳ مسیر Resolve ساده‌شده

برای `www.example.com` اگر Cache خالی باشد:

1. برنامه (`ping`، Chrome) از سیستم‌عامل می‌پرسد.
2. ویندوز Cache DNS خودش را چک می‌کند.
3. اگر نبود، به Resolver (مثلاً `192.168.1.1` یا DNS ISP) UDP/TCP پورت ۵۳ می‌فرستد.
4. Resolver اگر نداند، از Root می‌پرسد: `.` → «برو به NS مربوط به `com`.»
5. از TLD `com` می‌پرسد: «NS برای `example.com` کیست؟»
6. از Authoritative می‌پرسد: Record A چیست؟
7. جواب Cache می‌شود و به شما برمی‌گردد.

TTL می‌گوید این جواب تا کی معتبر است. CDN ممکن است TTL کوتاه بدهد.

---

## ۱۵.۴ مشاهده روی ویندوز

```text
nslookup example.com
```

خط `Server:` همان Resolver است. بعد آدرس(ها).

پرسش نوع خاص:

```text
nslookup -type=AAAA example.com
```

Cache محلی:

```text
ipconfig /displaydns
```

خروجی خیلی شلوغ است. پاک کردن Cache (روی ماشین خودتان، وقتی عیب‌یابی نام کهنه است):

```text
ipconfig /flushdns
```

فایل **Hosts** در `C:\Windows\System32\drivers\etc\hosts` قبل از DNS می‌تواند نام را به IP بچسباند. ویرایش آن نیاز به Admin دارد و اگر غلط باشد یک سایت «عجیب» می‌شود. بدون دلیل دست نزنید.

---

## ۱۵.۵ `ping` نام را Resolve می‌کند

```text
ping example.com
```

اول DNS، بعد ICMP به IP. اگر نوشت `could not find host` مشکل نام است نه لزوماً ICMP.

```text
ping 93.184.216.34
```

DNS در کار نیست (IP فعلی `example.com` ممکن است عوض شده باشد؛ عدد را از nslookup خودتان بردارید).

---

## ۱۵.۶ DoH و DoT (اشاره)

مرورگرها ممکن است DNS را روی HTTPS (DoH) بفرستند و Resolver سیستم را دور بزنند. آن‌وقت `nslookup` یک چیز می‌گوید و Chrome چیز دیگر. در عیب‌یابی، بپرسید «کدام برنامه Resolve می‌کند؟»

جزئیات امنیتی Trust در [فصل ۲۴](24-security-privileges-firewall-and-trust.md).

---

## ۱۵.۷ شکست‌های رایج DNS

| نشانه | معنی محتمل |
|--------|------------|
| nslookup Timeout | به Resolver یا پورت ۵۳ نمی‌رسید |
| Server fails | Resolver زنده است ولی بالادست مشکل دارد |
| NXDOMAIN | این نام واقعاً وجود ندارد (یا Typo) |
| جواب قدیمی غلط | Cache؛ TTL؛ Hosts |
| فقط بعضی نام‌ها | Split DNS سازمانی؛ یا سانسور/فیلتر |

سانسور و فیلتر را از نظر فنی «DNS دروغ می‌گوید یا Timeout می‌شود» می‌بینیم؛ دور زدن آن موضوع این دوره نیست.

---

## ۱۵.۸ آزمایش

1. `nslookup example.com` — IP را بنویسید.
2. همان IP را `ping -n 1` کنید.
3. `nslookup this-name-should-not-exist-xyz.invalid` — باید NXDOMAIN یا مشابه ببینید.
4. DNS Server را در خروجی با `ipconfig /all` تطبیق دهید.

---

## ۱۵.۹ دام رایج

- **DNS را با جست‌وجوی گوگل یکی دانستن.** گوگل بعد از DNS می‌آید.
- **یک Resolver خراب را با «کل اینترنت مرده» توصیف کردن.** عوض کردن DNS در Adapter (با آگاهی) گاهی فقط لایهٔ نام را درست می‌کند.
- **اعتماد به IP حفظ‌شده از سال قبل برای CDN.** IPها می‌میرند.

---

## ۱۵.۱۰ پل به Transport

حالا IP مقصد را دارید. هنوز باید توافق کنید روی کدام **Port** و با TCP یا UDP. همچنین خانهٔ شما احتمالاً NAT دارد. فصل بعد همان لایه است.
