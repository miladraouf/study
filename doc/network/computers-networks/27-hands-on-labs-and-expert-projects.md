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

# ۲۷. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مسیر صفر تا Expert را با کار روی ماشین خودتان تثبیت کنید؛ هر Lab یک خروجی قابل‌مشاهده دارد نه فقط «خواندم».

**پیش‌نیاز:** تا Lab ۵ فصل‌های ۱–۱۸؛ Labهای Expert تا فصل ۲۶. شبکهٔ مجاز خودتان.

**خروجی پایان فصل:** پوشهٔ یادداشت آزمایش‌ها با برگه‌های پرشده؛ حداقل یک روایت نوشته‌شده از مسیر یک فرمان شبکه.

**قبلی:** [فصل ۲۶](26-linux-macos-comparison-and-virtualization.md) | **بعدی:** [فصل ۲۸ — مرجع و واژه‌نامه](28-reference-glossary-and-checklists.md)

---

## ۲۷.۱ قواعد ایمنی Lab

- هیچ `del` / `format` / تغییر Firewall سراسری روی ماشین کاری بدون Backup.
- Scan و Capture فقط ترافیک و میزبان خودتان.
- اگر سازمان سیاست دارد، Lab شبکه را به Loopback و سایت‌های عمومی harmless مثل `example.com` محدود کنید.
- یادداشت: فرمان، خروجی خلاصه، لایه، تاریخ.

پوشهٔ پیشنهادی:

```text
%USERPROFILE%\Desktop\cmd-lab
```

```text
cd /d %USERPROFILE%\Desktop
mkdir cmd-lab
cd cmd-lab
```

---

## Lab 1 — Shell و Builtin (سطح Foundations / Daily)

**هدف:** فرق پنجره، Shell، Builtin، External.

1. CMD را باز کنید؛ Prompt را رونوشت کنید.
2. `echo %COMSPEC%` و `ver`.
3. `where ping` و `where cd`.
4. `cd` بدون آرگومان؛ سپس `cd cmd-lab` اگر آنجا هستید.
5. در PowerShell جدا `echo %COMSPEC%` را بزنید و فرق را بنویسید.

**قبول:** بتوانید بگویید کدام فرمان فایل است.

---

## Lab 2 — Process و Stdio

1. `tasklist /FI "IMAGENAME eq cmd.exe"`
2. در همان CMD: `ping -n 20 127.0.0.1`
3. همزمان پنجرهٔ دوم: `tasklist /FI "IMAGENAME eq ping.exe"`
4. بعد از اتمام دوباره tasklist برای ping.
5. `echo hello > hello.txt` سپس `type hello.txt` سپس `dir hello.txt`
6. `ipconfig | findstr /i IPv4`

**قبول:** توضیح پدر/فرزند و Pipe در دو جمله.

---

## Lab 3 — برگهٔ شبکهٔ محلی

از [فصل ۱۱](11-everyday-commands-and-first-experiments.md) جدول را کامل کنید:

- hostname، whoami، IPv4، Mask، Gateway، MAC (`ipconfig /all`)، DNS Server؛
- `arp -a` بعد از ping Gateway؛
- `ping -n 2 127.0.0.1`؛
- `ping -n 2` به Gateway.

**قبول:** تشخیص خصوصی بودن IP و نوشتن Next Hop.

---

## Lab 4 — DNS در برابر IP

1. `nslookup example.com` — IP را یادداشت کنید (ممکن است چند تا باشد).
2. `ping -n 1 example.com`
3. `ping -n 1` به یکی از IPها.
4. `nslookup this-should-not-exist-abc123.invalid`

**قبول:** جملهٔ «شکست نام با شکست ICMP فرق دارد».

---

## Lab 5 — وب بدون مرورگر

1. `curl -I https://example.com`
2. Status و `server` یا `content-type` را بنویسید.
3. اگر `ping example.com` Timeout شد ولی curl 200 داد، یک پاراگراف تفسیر ICMP.

**قبول:** HTTP Status را از TCP جدا کرده‌اید.

---

## Lab 6 — Redirect و ERRORLEVEL

```text
ping -n 1 127.0.0.1 > ping-ok.txt
echo %ERRORLEVEL%
ping -n 1 203.0.113.1 > ping-maybe.txt
echo %ERRORLEVEL%
dir ping-ok.txt
```

`203.0.113.1` ممکن است Timeout شود (بازهٔ مستندسازی). مقدار ERRORLEVEL را مقایسه کنید.

**قبول:** اتوماسیون باید به کد خروج نگاه کند.

---

## Lab 7 — مسیر Hop (میانی)

```text
tracert -d -h 12 8.8.8.8
```

Hop 1 را با Gateway خود تطبیق دهید. اگر همه `*` است، در یادداشت بنویسید «ICMP Time Exceeded فیلتر؛ نتیجه قطعی نیست».

---

## Lab 8 — روایت Expert فرمان (الزامی برای سطح Expert)

روی کاغذ یا فایل `story-ping.md` در cmd-lab:

فرمان: `ping -n 1 example.com`

حداقل ۱۵ مرحله از [فصل ۱۸](18-end-to-end-ping-curl-and-cmd.md) و [۲۱](21-full-path-of-a-cmd-command.md) و [۲۲](22-full-path-of-a-packet.md) با نام لایه. یک مرحله را عمداً «اگر این بشکند کاربر چه می‌بیند» بنویسید.

**قبول:** هیچ مرحله‌ای «CMD خودش Packet می‌سازد» نداشته باشد.

---

## Lab 9 — Capture اختیاری (ماشین خودتان)

اگر Wireshark یا `pktmon` را مجاز نصب می‌کنید:

1. Capture روی Interface فعال؛
2. در CMD: `ping -n 2 127.0.0.1` (ممکن است روی Adapter فیزیکی دیده نشود — Loopback جدا است)؛
3. سپس `ping -n 2` به Gateway و فیلتر `icmp`؛
4. `curl -I https://example.com` و فیلتر TLS/TCP 443.

**قبول:** SYN را در اتصال وب پیدا کرده‌اید. اگر نصب ابزار ممنوع است، Lab را Skip کنید و همان روایت را عمیق‌تر بنویسید.

---

## Lab 10 — پروژهٔ Expert: Runbook شخصی

یک فایل `runbook-offline.md` بنویسید با درخت فصل ۲۵ که **اعداد واقعی ماشین شما** در مثال‌ها آمده (Gateway خودتان، نه 192.168.1.1 کتابی اگر مال شما نیست).

بخش دوم: «اگر فردا DNS خراب شد» سه فرمان اول.

این پروژه جایگزین امتحان پایان دوره است.

---

## ۲۷.۲ پروژهٔ اختیاری پیشرفته

- مقایسهٔ `curl -I` از ویندوز CMD و از WSL به همان URL (اگر WSL دارید): Header و زمان.
- روی یک VM آزمایشی جدا (نه Host کاری): DHCP release/renew و مشاهدهٔ APIPA — فقط VM.

پروژهٔ «اسکنر شبکه»، «کرک وای‌فای»، یا «Bypass فیلتر» پذیرفته نیست.

---

## ۲۷.۳ خودآزمایی سریع

بدون نگاه به کتاب:

1. چرا `cd` فایل جدا نیست؟
2. PATHEXT چیست؟
3. NAT چه مشکلی از IPv4 را پنهان می‌کند؟
4. سه-way Handshake مال کدام پروتکل است؟
5. Working Set یعنی چه؟

جواب‌ها در [فصل ۲۸](28-reference-glossary-and-checklists.md) و فصل‌های ۸، ۱۶، ۲۰.

---

## ۲۷.۴ بعد از Labها

اگر همهٔ Labهای ۱–۸ را انجام دادید، مجموعه را «تمام‌شده» حساب کنید. فصل ۲۸ برای مرور و کار روزمره کنار دست بماند.
