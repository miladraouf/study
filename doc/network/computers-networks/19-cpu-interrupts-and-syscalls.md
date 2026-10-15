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

# ۱۹. CPU داخلی، Interrupt و Syscall

**هدف یادگیری:** حلقهٔ Fetch-Decode-Execute را به Interrupt و تعویض User/Kernel وصل کنید؛ Syscall را مسیر قانونی ورود به Kernel ببینید؛ و Scheduler را دلیل «چند برنامه همزمان» بدانید.

**پیش‌نیاز:** [فصل ۴](04-cpu-ram-storage-and-bus.md)، [فصل ۵](05-operating-system-kernel-process-and-files.md)، [فصل ۱۸](18-end-to-end-ping-curl-and-cmd.md)

**خروجی پایان فصل:** می‌گویید چرا `ping` نمی‌تواند رجیستر NIC را مستقیم بنویسد؛ Interrupt با Syscall چه فرقی دارد؛ و Context Switch چیست.

**قبلی:** [فصل ۱۸](18-end-to-end-ping-curl-and-cmd.md) | **بعدی:** [فصل ۲۰ — حافظهٔ مجازی](20-virtual-memory-and-process-address-space.md)

---

## ۱۹.۱ حلقهٔ اجرای Instruction

هر Core تقریباً این حلقه را تکرار می‌کند:

1. **Fetch:** Instruction از آدرس RIP/EIP (روی x86-64) از Cache/RAM؛
2. **Decode:** این بیت‌ها چه عملی‌اند؛
3. **Execute:** ALU، خواندن/نوشتن حافظه، پرش؛
4. به‌روز کردن شمارندهٔ برنامه.

Pipeline و اجرای خارج از ترتیب و چند Instruction در هر Clock جزئیات میکرو معماری‌اند. برای مدل سیستم: CPU همیشه در حال اجرای **یک** جریان Instruction در هر Thread سخت‌افزاری است مگر متوقف شود.

دو Thread سخت‌افزاری روی یک Core (SMT/Hyper-Threading) یعنی دو Context همزمان با منابع مشترک؛ سیستم‌عامل آن‌ها را Logical Processor می‌بیند.

---

## ۱۹.۲ User Mode و Ring

روی x86، **Ring 0** تقریباً Kernel است، **Ring 3** برنامه‌های معمولی. Instruction حساس (بار کردن جدول صفحه، حرف زدن با I/O خام) در Ring 3 Trap می‌شود.

پس `ping.exe` اگر دستور ممنوع بزند، Exception می‌گیرد نه کنترل NIC. این سخت‌افزار است نه «تعارف نرم‌افزاری».

---

## ۱۹.۳ Interrupt: سخت‌افزار حرف می‌زند

وقتی NIC بسته گرفت یا Keyboard کلید دید، کنترلر **IRQ** می‌دهد. CPU:

1. کار جاری را ذخیره می‌کند (تقریباً)؛
2. به ISR/Kernel می‌رود (با اولویت IRQL در ویندوز)؛
3. حداقل کار فوری: Acknowledge، صف کردن DPC برای بقیه؛
4. برمی‌گردد.

ویندوز کار سنگین را در DPC/Thread تأخیری می‌کند تا ISR کوتاه بماند. شما در سطح Expert کافی است بدانید: **ورود ناهمزمان از سخت‌افزار** Interrupt است؛ برنامه آن را انتخاب نمی‌کند.

Exception (تقسیم بر صفر، Page Fault) شبیه Interrupt نرم‌افزاری است: CPU خودش Handler را صدا می‌زند.

---

## ۱۹.۴ Syscall: برنامه با اجازه حرف می‌زند

برنامه وقتی فایل/شبکه/زمان می‌خواهد، Instruction خاصی مثل `syscall` (x64) می‌زند با شمارهٔ سرویس در رجیستر. Kernel:

1. شماره را می‌سنجد؛
2. آرگومان را از فضای User کپی/چک می‌کند (Probe)؛
3. Policy (Permission، Quota) را اعمال می‌کند؛
4. کار را انجام می‌دهد یا صف می‌کند؛
5. به User Mode برمی‌گردد با Status.

روی ویندوز لایهٔ عمومی Win32 (`CreateFileW`, `WinSock`) در `kernel32`/`ws2_32` است؛ زیر آن اغلب `ntdll` و سپس سرویس NT. کاربر CMD Win32 را می‌بیند؛ Kernel NT Object را.

مثال مفهومی برای خواندن فایل:

```text
cmd.exe / ping.exe
  → ReadFile (Win32)
    → NtReadFile (syscall)
      → I/O Manager → Filesystem → Disk Driver → سخت‌افزار
```

ساخت Process: `CreateProcessW` → چند Nt* از جمله ایجاد Process/Thread و نگاشت Image.

لیست کامل شمارهٔ Syscall پایدار نیست (بین نسخه‌های ویندوز عوض می‌شود). حفظ عدد بیهوده است؛ مدل پایدار است.

---

## ۱۹.۵ Blocking در برابر Non-blocking

خیلی از Syscallها **Blocking**اند: Thread تا اتمام I/O می‌خوابد. Scheduler Core را به Thread دیگر می‌دهد. برای همین `ping` منتظر Reply می‌ماند و CPU لزوماً ۱۰۰٪ نمی‌سوزد — در حالت Wait است.

Overlapped I/O و IOCP مدل غیرمسدود برای سرورهاست. `ping` ساده معمولاً blocking است.

---

## ۱۹.۶ Scheduler و Context Switch

**Scheduler** تصمیم می‌گیرد کدام Thread روی کدام Core Ready است. اولویت، Quantum، و بیداری از Wait نقش دارند.

**Context Switch**: ذخیرهٔ رجیستر Thread قبلی، بار کردن بعدی، عوض کردن فضای آدرس اگر Process عوض شود (CR3 روی x86). هزینه دارد. هزاران Switch در ثانیه عادی است.

وقتی ده تب Chrome و یک CMD باز است، توهم همزمانی از همین است: برش‌های زمانی خیلی کوچک.

---

## ۱۹.۷ DMA دوباره، حالا دقیق‌تر

NIC با Descriptor Ring در RAM کار می‌کند. Driver بافر می‌دهد. سخت‌افزار بسته را در بافر می‌نویسد، Interrupt می‌دهد. CPU هر بایت Packet را کپی نمی‌کند مگر مراحل بعدی پشته. Offload (Checksum، TSO) کار را روی NIC می‌گذارد. مسیر کامل Packet: [فصل ۲۲](22-full-path-of-a-packet.md).

---

## ۱۹.۸ مشاهدهٔ محدود روی ماشین واقعی

- Task Manager → Logical processors؛
- Resource Monitor → CPU → ستون Average Wait؛
- Sysinternals Process Explorer (ابزار رسمی Microsoft) برای دیدن Thread و Stack — نصب از منبع معتبر.

ساخت Tool حمله یا Hide کردن Process خارج از دامنه است.

در CMD خام، Syscall را مستقیم نمی‌بینید. حس عملی: فرمان سریع CPU-bound نیست مگر حلقه؛ بیشتر وقت I/O Wait است.

---

## ۱۹.۹ دام رایج

- **Interrupt را Crash دانستن.**
- **«Kernel همیشه روی Core صفر است.»** خیر.
- **Syscall را با Win32 API یکی دانستن.** API کتابخانه است؛ Syscall مرز CPU است.
- **Busy-wait را با Wait واقعی یکی دانستن.** حلقهٔ `ping` در کد ممکن است Sleep/Wait باشد نه چرخیدن خالی.

---

## ۱۹.۱۰ پل به حافظه

هر Syscall و هر Instruction حافظه با **آدرس مجازی** کار می‌کند نه لزوماً آدرس فیزیکی RAM. بدون این مدل، «چرا Processها قاطی نمی‌شوند» ناقص می‌ماند.
