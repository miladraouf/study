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

# ۲۶. مقایسه با Linux/macOS و مدل Virtualization

**هدف یادگیری:** همان مدل لایه را روی Unix-like و روی VM/Container سوار کنید؛ جدول ترجمهٔ فرمان داشته باشید؛ و بفهمید Hypervisor چه لایه‌ای اضافه می‌کند.

**پیش‌نیاز:** [فصل ۵](05-operating-system-kernel-process-and-files.md)، [فصل ۷](07-windows-console-cmd-powershell-and-terminal.md)، [فصل ۲۲](22-full-path-of-a-packet.md)

**خروجی پایان فصل:** برای `dir` معادل `ls` را می‌گویید بدون اینکه فکر کنید سیستم‌عامل عوض شده فیزیک Packet عوض شده؛ و فرق VM با Container را در یک جملهٔ دقیق می‌نویسید.

**قبلی:** [فصل ۲۵](25-troubleshooting-commands-and-networks.md) | **بعدی:** [فصل ۲۷ — آزمایشگاه](27-hands-on-labs-and-expert-projects.md)

---

## ۲۶.۱ همان کامپیوتر، API دیگر

Linux و macOS هم Von Neumann + Kernel + User Process + TCP/IP هستند. فرق در:

- Shell پیش‌فرض: Bash/Zsh نه CMD؛
- Path با `/` و ریشهٔ واحد به‌جای Drive Letter؛
- Syscall جدول دیگر؛ روی Linux `strace`، روی ویندوز Sysmon/Process Monitor؛
- فایل Permission مدل User/Group/Other و capability؛ ACL هم می‌تواند باشد.

WSL یعنی یک لایهٔ سازگاری/ماشین سبک لینوکس روی ویندوز. فرمان داخل WSL باینری لینوکس است. با CMD قاطی نکنید.

---

## ۲۶.۲ جدول ترجمهٔ روزمره

| کار | CMD / ویندوز | Linux (معمول) |
|-----|----------------|---------------|
| فهرست فایل | `dir` | `ls -l` |
| پوشهٔ جاری | `cd` (چاپ با `cd`) | `pwd` |
| عوض کردن پوشه | `cd /d path` | `cd path` |
| متغیر | `echo %PATH%` | `echo $PATH` |
| پیدا کردن فرمان | `where ping` | `which ping` |
| IP محلی | `ipconfig` | `ip addr` |
| Ping | `ping -n 4 host` | `ping -c 4 host` |
| مسیر Hop | `tracert` | `traceroute` |
| DNS | `nslookup` | `dig` / `nslookup` |
| HTTP سرآیند | `curl -I` | همان |
| Processها | `tasklist` | `ps` / `top` |
| کپی | `copy` | `cp` |

macOS به Linux نزدیک‌تر از CMD است؛ `ifconfig` هنوز روی مک دیده می‌شود، Linux جدید `ip` را ترجیح می‌دهد.

---

## ۲۶.۳ Fork/Exec در برابر CreateProcess

Unix غالباً: `fork` (کپی Process) سپس `exec` (جایگزینی Image). ویندوز: CreateProcess مستقیم Image جدید. نتیجه برای کاربر Shell شبیه است: فرزند اجرا می‌شود. جزئیات Handle و سیگنال فرق دارد.

`Ctrl+C` روی Unix سیگنال SIGINT است. گروه Process و Job Control قوی‌تر از CMD کلاسیک است.

---

## ۲۶.۴ Virtual Machine

**Hypervisor** سخت‌افزار را طوری شبیه‌سازی/تقسیم می‌کند که چند OS مهمان فکر کنند CPU و NIC مال خودشان است.

- Type 1: روی فلز (Hyper-V Server، ESXi)؛
- Type 2: روی OS میزبان (VirtualBox روی ویندوز).

از نظر مدل این دوره: داخل VM یک کامپیوتر کامل با فصل‌های ۲–۲۲ دارید. NIC مهمان اغلب مجازی است و به Switch مجازی میزبان وصل می‌شود؛ بعد به NIC فیزیکی.

تأخیر و Offload ممکن است فرق کند؛ Protocol همان IP است.

---

## ۲۶.۵ Container

**Container** (مثلاً Docker) معمولاً Kernel را با میزبان شریک می‌شود و Processها را با Namespace و Cgroup جدا می‌کند. ماشین کامل نیست.

- سبک‌تر از VM؛
- جداسازی ضعیف‌تر از VM در برابر حمله به Kernel مشترک؛
- شبکه اغلب Bridge مجازی و NAT.

آموزش کامل Docker در [مجموعهٔ Docker](../../devops/docker/00-README.md). اینجا فقط: **Container = Processهای جداشده، VM = OS جدا.**

---

## ۲۶.۶ Cloud

«یک VM در ابر» همان فصل ۲۳ است: NIC مجازی، Security Group به‌جای Firewall خانه، IP عمومی یا فقط خصوصی. `ping` به Instance ممکن است در Cloud Block باشد درحالی‌که SSH روی ۲۲ باز است — همان درس ICMP ≠ سرویس.

---

## ۲۶.۷ کی کدام را یاد بگیرید

- این مجموعه را تا آخر با CMD ویندوز تمام کنید؛
- اگر سرور لینوکس دارید، جدول ترجمه را کنار ترمینال بگذارید و همان درخت عیب‌یابی فصل ۲۵ را با `ip`/`dig` تکرار کنید؛
- SSH برای ورود امن به سرور: [مجموعهٔ SSH](../ssh/00-README.md).

---

## ۲۶.۸ دام رایج

- **کپی کردن فرمان لینوکس داخل CMD و نتیجه گرفتن که شبکه خراب است.**
- **فکر کردن که Docker شبکه را «دور می‌زند».** باز هم Packet و NAT.
- **VM را با «امنیت کامل» یکی دانستن.** پیکربندی غلط Share پوشه یعنی پل به میزبان.

---

## ۲۶.۹ پایان سطح مفهومی

نظریه تا معماری اینترنت و مجازی‌سازی رسید. بدون آزمایشگاه، ادعای Expert توخالی است. فصل بعد تمرین‌های مرتب است.
