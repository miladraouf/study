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

# ۹. چرخهٔ عمر Process، Stdio و Exit Code

**هدف یادگیری:** از `CreateProcess` تا پایان برنامه را دنبال کنید؛ Stdin/Stdout/Stderr را بشناسید؛ و Exit Code را به‌عنوان نتیجهٔ قابل‌اتکا بخوانید نه فقط متن روی صفحه.

**پیش‌نیاز:** [فصل ۸ — آناتومی فرمان](08-command-anatomy-path-builtins-and-executables.md)

**خروجی پایان فصل:** می‌گویید چرا `ping` یک Process جدا از CMD است؛ Pipe یعنی چه؛ و `%ERRORLEVEL%` بعد از موفقیت و شکست چه عددی می‌شود.

**قبلی:** [فصل ۸](08-command-anatomy-path-builtins-and-executables.md) | **بعدی:** [فصل ۱۰ — Filesystem](10-filesystem-cwd-and-permissions.md)

---

## ۹.۱ لحظهٔ ساخت Process

برای فرمان External، `cmd.exe` از API ویندوز تقریباً معادل **`CreateProcess`** استفاده می‌کند. Kernel (با NtCreateUserProcess در لایه‌های جدیدتر) این‌ها را می‌سازد:

- یک PID جدید؛
- فضای آدرس Virtual Memory برای برنامه ([فصل ۲۰](20-virtual-memory-and-process-address-space.md))؛
- حداقل یک Thread که از نقطهٔ ورود PE شروع به اجرا می‌کند؛
- جدول Handle: فایل‌های باز، رویدادها، و سه جریان استاندارد.

Loader فایل PE (`MZ` header) را می‌خواند، DLLهای وابسته مثل `KERNEL32.dll` را Map می‌کند، و CPU را به کد شروع برنامه می‌سپارد.

جزئیات PE در [فصل ۲۱](21-full-path-of-a-cmd-command.md). اینجا مدل کاربر کافی است: **فرمان خارجی = فرزند CMD.**

CMD معمولاً **منتظر** می‌ماند تا فرزند تمام شود (مگر `start`). برای همین Prompt بعد از `ping` برمی‌گردد نه همزمان با شروع `ping`.

---

## ۹.۲ رابطهٔ پدر و فرزند

```text
cmd.exe
  └── ping.exe
```

- فرزند محیط را از پدر کپی می‌کند (پوشهٔ جاری، متغیرها)؛
- اگر فرزند Crash کند، پدر معمولاً زنده می‌ماند و Prompt می‌دهد؛
- بستن پنجره معمولاً به هر دو سیگنال پایان می‌دهد.

`start notepad` فرزند را جدا می‌کند و Prompt سریع برمی‌گردد؛ Notepad مستقل می‌ماند.

---

## ۹.۳ سه جریان استاندارد

هر Process در دنیای متنی سه Handle پیش‌فرض دارد:

| نام | شمارهٔ کلاسیک | جهت | استفاده |
|-----|----------------|------|---------|
| Stdin | 0 | ورودی | Keyboard یا Pipe یا فایل |
| Stdout | 1 | خروجی | متن معمولی نتیجه |
| Stderr | 2 | خروجی خطا | پیام تشخیصی |

برنامهٔ خوش‌رفتار نتیجه را روی Stdout و خطا را روی Stderr می‌نویسد تا بتوانید جدا Redirect کنید:

```text
ping -n 1 127.0.0.1 > out.txt 2> err.txt
```

اگر برنامه‌ای هر دو را قاطی روی Stdout بنویسد، جدا کردن سخت می‌شود. خیلی از ابزارهای قدیمی ویندوز این قرارداد را کامل رعایت نمی‌کنند.

`echo` Builtin روی Stdout می‌نویسد. اگر Host زنده باشد، متن را می‌بینید.

---

## ۹.۴ Pipe: خروجی یکی، ورودی دیگری

```text
ipconfig | findstr IPv4
```

مدل:

```text
ipconfig.exe  --Stdout-->  [Pipe Kernel]  --Stdin-->  findstr.exe
cmd.exe منتظر هر دو می‌ماند
```

`findstr` Keyboard نمی‌خواند؛ از Pipe می‌خواند. این ترکیب ابزارهای کوچک، فلسفهٔ Unix است که در CMD هم موجود است — با محدودیت Encoding و باینری.

اگر سمت راست نباشد یا فرمان غلط باشد، خطا از همان مرحلهٔ «پیدا کردن فرمان» فصل ۸ است.

---

## ۹.۵ Exit Code (کد خروج)

وقتی Process تمام می‌شود یک عدد صحیح به پدر برمی‌گردد. قرارداد رایج:

- `0` یعنی موفقیت؛
- غیرصفر یعنی نوعی شکست.

در CMD:

```text
ping -n 1 127.0.0.1
echo %ERRORLEVEL%
```

روی Loopback معمولاً `0`.

```text
ping -n 1 203.0.113.1
echo %ERRORLEVEL%
```

اگر آن آدرس پاسخ ندهد، غیرصفر می‌گیرید (مقدار دقیق به نسخه و نوع شکست بستگی دارد). `203.0.113.0/24` بازهٔ مستندسازی است؛ ممکن است در شبکهٔ شما Timeout شود.

استفاده در Script:

```text
ping -n 1 127.0.0.1 >nul
if errorlevel 1 (
  echo ping failed
) else (
  echo ping ok
)
```

`>nul` خروجی را دور می‌ریزد. توجه: `if errorlevel 1` یعنی «بزرگ‌تر یا مساوی ۱» در زبان CMD — یکی از تله‌های تاریخی.

متن روی صفحه برای انسان است. **اتوماسیون باید Exit Code را چک کند** چون متن ترجمه و Encoding عوض می‌شود.

---

## ۹.۶ `Ctrl+C` و پایان غیرعادی

`Ctrl+C` یک Control Event به Process گروه Console می‌فرستد. برنامه می‌تواند Handler داشته باشد و تمیز خارج شود، یا فوری بمیرد.

اگر برنامه Hang کرد:

- `Ctrl+C` را چند بار؛
- یا Task Manager → End task روی همان `.exe` نه روی کل Terminal مگر لازم باشد.

کشتن از بیرون هم Exit می‌سازد، ولی کد ممکن است غیرصفر یا نامشخص باشد.

---

## ۹.۷ Handle یعنی چه

**Handle** شمارهٔ رسمی یک شیء Kernel در جدول Process است: فایل باز، Socket، رویداد. برنامه با Handle می‌خواند/می‌نویسد؛ با آدرس فیزیکی Disk کار نمی‌کند.

وقتی Process می‌میرد، Kernel Handleهای باقی‌مانده را می‌بندد. فایل نیمه‌نوشته ممکن است ناقص بماند اگر برنامه Flush نکرده باشد.

---

## ۹.۸ مشاهدهٔ زنده

پنجرهٔ CMD را باز بگذارید و در پنجرهٔ دیگر:

```text
tasklist /FI "IMAGENAME eq cmd.exe"
```

سپس در اولی `ping -n 30 127.0.0.1` را اجرا کنید و همزمان:

```text
tasklist /FI "IMAGENAME eq ping.exe"
```

تا وقتی ping زنده است ردیف دارد. بعد از اتمام، ردیف می‌رود. این بهترین آزمایش حس «فرمان = Process موقت» است.

---

## ۹.۹ Builtin و Process

`cd` Process جدید نمی‌سازد. `dir` در CMD Builtin است و باز هم Process جدید نیست. مصرف CPU همان `cmd.exe` است.

پس جملهٔ دقیق‌تر:

> هر خط Enterخورده لزوماً Process جدید نیست؛ فقط فرمان External معمولاً هست.

---

## ۹.۱۰ دام رایج

- **«اگر خروجی دیدم موفق بوده.»** برنامه ممکن است خطا را چاپ کند و باز Exit صفر بدهد یا برعکس.
- **`ERRORLEVEL` را بعد از `echo` چک کردن.** بعضی فرمان‌ها خود `ERRORLEVEL` را عوض می‌کنند. بلافاصله بعد از فرمان هدف چک کنید.
- **فرض اینکه Pipe ترتیب خط‌به‌خط تضمینی با بافر بزرگ همیشه بی‌درنگ است.** بافر می‌تواند خروجی را دیر نشان بدهد.

---

## ۹.۱۱ پل به فایل

خیلی از فرمان‌ها کارشان خواندن و نوشتن فایل است نه شبکه. پوشهٔ جاری، درایو، و Permission تعیین می‌کنند آن I/O موفق می‌شود یا نه — فصل بعد.
