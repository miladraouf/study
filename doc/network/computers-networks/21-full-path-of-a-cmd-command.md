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

# ۲۱. مسیر کامل یک فرمان CMD تا Kernel

**هدف یادگیری:** زنجیرهٔ واقعی (آموزشی اما دقیق) از Enter تا خروج Process را با نام مؤلفه‌های ویندوز بگویید؛ Builtin را از External در همین زنجیره جدا کنید؛ و نقطهٔ ورود PE را بشناسید.

**پیش‌نیاز:** [فصل ۸](08-command-anatomy-path-builtins-and-executables.md)، [فصل ۹](09-process-lifecycle-stdio-and-exit-codes.md)، [فصل ۱۹](19-cpu-interrupts-and-syscalls.md)، [فصل ۲۰](20-virtual-memory-and-process-address-space.md)

**خروجی پایان فصل:** برای `ping -n 1 127.0.0.1` و برای `cd \Temp` دو نمودار جعبه‌ای متفاوت می‌کشید که یکی `NtCreateUserProcess` دارد و دیگری ندارد.

**قبلی:** [فصل ۲۰](20-virtual-memory-and-process-address-space.md) | **بعدی:** [فصل ۲۲ — مسیر کامل Packet](22-full-path-of-a-packet.md)

---

## ۲۱.۱ بازیگران

| بازیگر | نقش در این مسیر |
|--------|------------------|
| Keyboard / USB | Scan Code |
| Kernel input stack | رویداد کلید |
| Console Host (`conhost` یا OpenConsole) | بافر خط، Echo، رسم |
| `cmd.exe` | Parser زبان CMD، Builtin، فراخوانی CreateProcess |
| Win32 | `CreateProcessW` و Handleهای Stdio |
| NT Kernel | Object Process/Thread، Token، Job |
| Image Loader | PE، Import DLL، TLS، Entry Point |
| برنامهٔ فرزند | `main` / `wmain` و سپس Syscallهای کاری |
| CSRSS / ConDrv | اتصال Console در معماری ویندوز |

نسخه به نسخه نام درایور Console عوض شده؛ مدل «Host جدا از Shell» پایدار است.

---

## ۲۱.۲ فاز ۰: خط آماده است

[فصل ۶](06-from-keypress-to-console.md) را تکرار نمی‌کنیم. خروجی آن فاز: یک رشته در بافر، سپس Enter به‌عنوان «خط کامل».

Host رشته را از طریق API کنسول به `cmd.exe` می‌دهد. `cmd.exe` در یک حلقه:

```text
خواندن خط → اجرا → چاپ Prompt
```

این حلقه خودش یک Thread User-mode است که بیشتر وقت در Wait روی ورودی است.

---

## ۲۱.۳ فاز ۱: Parser زبان CMD

Parser تاریخی و پر از مورد خاص است. ترتیب مفهومی:

1. گسترش `%VAR%` (و برای بعضی حالت‌ها `!VAR!` اگر Delayed Expansion روشن باشد)؛
2. جدا کردن Pipe و `&` و `&&` و `||` و پرانتز بلوک؛
3. Redirect را از آرگومان جدا کردن؛
4. نقل‌قول `"`؛
5. تشخیص فرمان اول.

تلهٔ Expert: escaping در CMD با `^` و قواعد نقل‌قول با بقیهٔ Shellها فرق دارد. یک فاصله یا `"` غلط کل معنا را عوض می‌کند. این باگ شما نیست؛ زبان همین است.

اگر خط `rem` یا خالی باشد، اجرا تقریباً هیچ است.

---

## ۲۱.۴ فاز ۲الف: Builtin

برای `cd /d C:\Temp`:

1. جدول فرمان داخلی match می‌شود؛
2. `cmd.exe` در همان Process، Current Directory را عوض می‌کند (Win32 `SetCurrentDirectory` → Syscall NT)؛
3. اگر شکست: پیام و `ERRORLEVEL` غیرصفر؛
4. Prompt بعدی Path جدید را از همان Process می‌خواند.

هیچ PE جدیدی نیست. Token همان Token پنجره است؛ اگر ACL پوشه اجازه ندهد، Kernel رد می‌کند.

`dir` هم در CMD Builtin است: خودش Filesystem را با `FindFirstFile` و دوستان می‌خواند و متن قالب‌بندی می‌کند.

---

## ۲۱.۵ فاز ۲ب: جست‌وجوی فایل خارجی

الگوریتم عملی (ساده‌سازی مستند رفتار CMD):

1. اگر نام شامل `\` باشد، Path نسبی/مطلق است؛ PATHEXT روی آخرین جزء اعمال می‌شود مگر پسوند داده شده باشد؛
2. وگرنه: پوشهٔ جاری، سپس هر عنصر PATH؛
3. برای هر پوشه، ترکیب نام + هر پسوند PATHEXT تا فایل موجود پیدا شود؛
4. App Paths در Registry (کلید `App Paths`) برای بعضی نام‌ها مثل `notepad.exe` مسیر اضافه می‌دهد — CMD/Shell گاهی از آن بهره می‌گیرد؛ Explorer بیشتر.

اگر `.bat`/`.cmd` پیدا شد: `cmd.exe` یک نمونهٔ تو در تو یا `call` منطقی برای خواندن فایل راه می‌اندازد نه لزوماً PE خارجی دیگر.

اگر `.exe` بود: برو فاز ۳.

---

## ۲۱.۶ فاز ۳: CreateProcess و اشیاء NT

`CreateProcessW` تقریباً این کارها را هماهنگ می‌کند:

1. باز کردن فایل Image با Permission Execute؛
2. ساخت Process Object با Token (معمولاً ارث از پدر؛ UAC می‌تواند فیلتر شده باشد)؛
3. ساخت فضای آدرس و نگاشت Image؛
4. ساخت Thread اولیه؛
5. تنظیم Stdin/Stdout/Stderr: ارث از CMD، یا فایل Redirect، یا انتهای Pipe؛
6. اعلام به زیرسیستم Console اگر Inherit Console باشد؛
7. Resume Thread مگر Create Suspended.

روی نسخه‌های جدید، مسیر بومی‌تر **`NtCreateUserProcess`** خیلی از این مراحل را یکجا در Kernel جمع می‌کند. Win32 همان چهرهٔ پایدار برای برنامه‌نویس است.

اگر Image نامعتبر باشد (نه PE، معماری غلط ARM روی x64 بدون ترجمه، یا Blocked by SmartScreen Policy)، خطا قبل از `main` است. پیام CMD ممکن است عمومی باشد.

---

## ۲۱.۷ فاز ۴: Loader و ورود به برنامه

PE ساختار دارد: DOS stub، NT Headers، Sectionها `.text` `.rdata` `.data`، جدول Import.

Loader:

1. Sectionها را VirtualAlloc/Map می‌کند با Protect مناسب (RX برای کد)؛
2. Relocate اگر پایه عوض شده باشد (ASLR)؛
3. DLLهای Import را بازگشتی بار می‌کند؛
4. TLS Callback در صورت وجود؛
5. پرش به Entry: معمولاً CRT (`mainCRTStartup`) که آرگومان را از Command Line ویندوز می‌سازد و `main` را صدا می‌زند.

Command Line یک رشته است. `ping` خودش با `CommandLineToArgv` یا معادل CRT توکن می‌کند. CMD قبلاً Redirect را خورده؛ `ping` علامت `>` را نمی‌بیند اگر Shell جدا کرده باشد.

---

## ۲۱.۸ فاز ۵: کار برنامه و برگشت

`ping` Socket/ICMP را باز می‌کند — این از اینجا به [فصل ۲۲](22-full-path-of-a-packet.md) می‌رود.

در پایان: `ExitProcess` → Threadها تمام، Handleها بسته، Exit Status به پدر. CMD `GetExitCodeProcess` می‌کند و `ERRORLEVEL` را به‌روز می‌کند.

اگر فرزند GUI باشد (`notepad`) و بدون `start`، CMD تا بستن Notepad منتظر می‌ماند. با `start` صبر نمی‌کند.

---

## ۲۱.۹ Redirect و Pipe در همین مدل

```text
ping -n 1 127.0.0.1 > out.txt
```

قبل از CreateProcess، CMD فایل `out.txt` را با `CreateFile` باز می‌کند و Handle را به‌عنوان Stdout فرزند Set می‌کند. Console آن خروجی را نمی‌بیند.

```text
ipconfig | findstr IPv4
```

CMD یک Anonymous Pipe می‌سازد. Stdout `ipconfig` = نوشتن Pipe؛ Stdin `findstr` = خواندن. دو CreateProcess. اگر `findstr` زود بمیرد، نوشتن Pipe ممکن است ERROR_BROKEN_PIPE بدهد.

---

## ۲۱.۱۰ امنیت در مسیر اجرا

- Token فرزند معمولاً همان User است؛
- Mandatory Integrity Control ممکن است نوشتن به اشیاء بالاتر را ببندد؛
- Mark-of-the-Web روی فایل دانلودشده SmartScreen را حساس می‌کند؛
- PATH hijack: فایل `ping.exe` جعلی در پوشهٔ جاری اگر سیاست جست‌وجو اجازه دهد.

این‌ها را برای دفاع بشناسید. ساخت Payload خارج از دامنه است. [فصل ۲۴](24-security-privileges-firewall-and-trust.md).

---

## ۲۱.۱۱ ابزار مشاهدهٔ دفاعی

Sysinternals **Process Monitor** (منبع Microsoft): فیلتر Process Name `cmd.exe` و `ping.exe`؛ عملیات Process Create، Load Image، TCP/UDP در صورت شبکه.

این ابزار روی ماشین خودتان برای فهم است. دور زدن کنترل سازمانی با آن ممنوع است.

---

## ۲۱.۱۲ جمع‌بندی یک خطی

> Enter → Parser CMD → (Builtin در همین Process | پیدا کردن Image → NtCreateUserProcess → Loader → main → Syscall کار → Exit) → ERRORLEVEL → Prompt.

اگر این خط را با جزئیات فازها شرح دهید، سؤال «وقتی دستور می‌زنم چه می‌شود؟» را در سطح Expert پاسخ داده‌اید. نیمهٔ شبکه‌اش فصل بعد است.
