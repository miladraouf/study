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

# ۲۰. حافظهٔ مجازی و فضای آدرس Process

**هدف یادگیری:** Virtual Address را از Physical جدا کنید؛ Page Fault را رویداد عادی بدانید؛ و فضای آدرس `cmd.exe` را در حد بخش‌های PE، Heap، Stack و نگاشت فایل توصیف کنید.

**پیش‌نیاز:** [فصل ۱۹ — Interrupt و Syscall](19-cpu-interrupts-and-syscalls.md)

**خروجی پایان فصل:** می‌گویید چرا دو Process می‌توانند هر دو آدرس `0x7FF...` را ببینند بدون تصادم فیزیکی؛ Commit در برابر RAM آزاد چیست؛ و وقتی RAM کم است Disk درگیر می‌شود.

**قبلی:** [فصل ۱۹](19-cpu-interrupts-and-syscalls.md) | **بعدی:** [فصل ۲۱ — مسیر کامل فرمان CMD](21-full-path-of-a-cmd-command.md)

---

## ۲۰.۱ دروغ مفید: «برنامه همهٔ RAM را می‌بیند»

برنامه آدرس‌های مجازی می‌بیند. MMU روی CPU با **Page Table** آن‌ها را به Frame فیزیکی ترجمه می‌کند. Kernel این جدول را پر می‌کند. برنامهٔ Ring 3 جدول را مستقیم عوض نمی‌کند.

فایده:

- جداسازی: Process A نمی‌تواند حافظهٔ B را بخواند مگر مکانیزم رسمی (مثلاً Debug با اجازه)؛
- هر Process فضای خصوصی تقریباً خالی و پیوسته حس می‌کند؛
- فایل می‌تواند Map شود بدون کپی کامل به RAM.

روی ویندوز ۶۴ بیتی فضای User خیلی بزرگ است؛ عملاً با Commit Limit و RAM+Pagefile محدود می‌شوید نه با ۴ گیگابایت تاریخی ۳۲ بیت.

---

## ۲۰.۲ Page و Page Fault

حافظه صفحه‌صفحه است (اغلب ۴ KB؛ صفحات بزرگ‌تر Huge/Large Page هم هست). دسترسی به صفحه‌ای که در RAM نیست یا اجازه ندارد **Page Fault** می‌سازد.

انواع آموزشی:

| نوع | معنی |
|-----|------|
| Demand-zero / اولین لمس | صفحه تازه؛ Kernel صفر می‌دهد |
| فایل Mapped | از Disk/SSD می‌خواند (مثلاً کد `ping.exe`) |
| Soft fault | صفحه در RAM هست ولی در Working Set این Process نبود |
| Hard fault | باید از Disk بیاید — کند |
| Access violation | اجازه نیست؛ معمولاً Crash برنامه |

پس Fault لزوماً خطا نیست؛ مکانیزم بارگذاری است. Task Manager ستون Page Faults را بدون این متن غلط تفسیر می‌کند.

---

## ۲۰.۳ Working Set، Commit، Pagefile

- **Working Set:** صفحات همین حالا در RAM برای این Process؛
- **Commit:** وعدهٔ سیستم که این حافظه در صورت لمس جایی (RAM یا Pagefile) خواهد داشت؛
- **Pagefile:** فایل روی Disk برای پس‌دادن صفحات نه فوری لازم.

پر شدن Commit یعنی تخصیص جدید شکست می‌خورد حتی اگر «هنوز کمی RAM خالی» به چشم بیاید. پر شدن RAM یعنی Hard Fault زیاد و حس هنگ.

---

## ۲۰.۴ نقشهٔ نوعی فضای `ping.exe`

بدون عدد دقیق نسخه به نسخه:

1. **PE Image:** کد و دادهٔ فقط‌خواندنی `ping.exe`؛
2. **DLLها:** `ntdll.dll`, `kernel32.dll`, `ws2_32.dll`, ... که بین Processها با Copy-on-Write به‌اشتراک صفحهٔ کد می‌رسند؛
3. **Heap:** تخصیص پویا؛
4. **Stack** هر Thread: متغیر محلی و آدرس برگشت؛
5. **PEB/TEB:** بلوک‌های متادیتای NT؛
6. بافرهای Winsock.

Loader این نقشه را هنگام `CreateProcess` می‌سازد. جزئیات اجرا در [فصل ۲۱](21-full-path-of-a-cmd-command.md).

ASLR آدرس پایه را تصادفی می‌کند تا حملهٔ حدس آدرس سخت‌تر شود. شما در CMD لازم نیست آدرس را بدانید.

---

## ۲۰.۵ فایل Executable روی Disk و Demand Paging

کل `ping.exe` در لحظهٔ صفر به RAM کپی نمی‌شود. صفحات کد وقتی CPU به آن Instruction می‌رسد Fault می‌گیرند و از فایل خوانده می‌شوند. برای برنامهٔ کوچک سریع است. برای برنامهٔ عظیم، اولین اجرا «گرم شدن» دارد.

---

## ۲۰.۶ اشتراک و Copy-on-Write

صفحهٔ کد DLL فقط‌خواندنی بین Processها مشترک است. اگر برنامه‌ای (نادرست) بخواهد آنجا بنویسد، COW یک کپی خصوصی می‌سازد یا Access Violation.

این برای صرفه‌جویی RAM حیاتی است: پنجاه Process همه `kernel32` را جدا بار نمی‌کنند.

---

## ۲۰.۷ مشاهده

Task Manager → Details → ستون‌های Memory (فعال کردن از Right-click): Working set، Commit size.

برای حس سیستم:

```text
systeminfo | findstr /i "memory virtual"
```

اگر ویندوز انگلیسی است فیلدهای Total/Available Physical Memory را در `systeminfo` ببینید.

از دستکاری Pagefile بدون نیاز واقعی بپرهیزید.

---

## ۲۰.۸ رابطه با فرمان CMD

- `dir` روی پوشهٔ بزرگ: بافر در Heap `cmd.exe` + Cache Filesystem در Kernel؛
- `ping`: بافر کوچک + صف Packet در Kernel Nonpaged pool؛
- Out of memory هنگام Compile بزرگ: Commit؛ ربطی به «CMD پر شده» ندارد مگر همان Process باشد.

---

## ۲۰.۹ دام رایج

- **Working Set را با «نشت حتمی» برابر دانستن.** Cache عمداً RAM را برای سرعت پر می‌کند و در فشار پس می‌دهد.
- **خاموش کردن Pagefile برای «سرعت».** در کمبود حافظه سیستم ممکن است بدتر Crash کند.
- **فکر کردن که آدرس مجازی را می‌توان به چیپ RAM چسباند بدون Kernel.**

---

## ۲۰.۱۰ پل به مسیر کامل فرمان

حالا CPU Mode، Syscall و فضای آدرس را دارید. می‌توان مسیر Enter تا اجرای PE را با واژگان دقیق گفت — فصل بعد همان سؤال محوری دوره در سطح Expert است.
