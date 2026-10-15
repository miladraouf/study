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

# ۷. Console، CMD، PowerShell و Windows Terminal

**هدف یادگیری:** پنجره، Host و Shell را از هم جدا کنید؛ بدانید کی CMD مناسب است و کی PowerShell؛ و Windows Terminal را با «cmd.exe بودن» اشتباه نگیرید.

**پیش‌نیاز:** [فصل ۶ — از کلید تا Console](06-from-keypress-to-console.md)

**خروجی پایان فصل:** می‌توانید CMD را آگاهانه باز کنید، بگویید Prompt مال کیست، و یک فرمان را هم در CMD و هم در PowerShell با انتظار درست اجرا کنید.

**قبلی:** [فصل ۶](06-from-keypress-to-console.md) | **بعدی:** [فصل ۸ — آناتومی فرمان](08-command-anatomy-path-builtins-and-executables.md)

---

## ۷.۱ سه چیز که مردم با هم قاطی می‌کنند

| نام | چیست | مثال |
|-----|------|------|
| Terminal / Console Host | برنامهٔ نمایش و ورودی متن | Windows Terminal، `conhost.exe` |
| Shell | برنامهٔ تفسیر فرمان | `cmd.exe`، `powershell.exe`، `bash` |
| فرمان / Program | کاری که Shell راه می‌اندازد | `ping.exe`، Builtin `cd` |

Windows Terminal فقط یک پنجرهٔ مدرن با Tab است. داخل یک Tab ممکن است CMD باشد، داخل Tab دیگر PowerShell. رنگ و فونت را Terminal تعیین می‌کند؛ معنی `dir` را Shell.

CMD.EXE از دههٔ ۹۰ نسل `COMMAND.COM` داس را ادامه داده؛ هنوز روی ویندوز زنده است چون Scriptهای قدیمی، مستندات، و عادت ادمین‌ها به آن وابسته‌اند.

---

## ۷.۲ CMD چیست و چه نیست

**CMD** یک Shell متنی با زبان خودش است: `if`, `for`, `set`, `call`, و قواعد عجیب نقل‌قول.

توانایی‌ها:

- اجرای Builtin و Executable؛
- Redirect و Pipe؛
- فایل `.bat` / `.cmd` به‌عنوان Script.

ضعف‌ها:

- کار با Object (شیء) ندارد؛ خروجی تقریباً همیشه متن خام است؛
- Encoding و نقل‌قول دردسر تاریخی دارند؛
- برای اتوماسیون پیچیده، PowerShell معمولاً مناسب‌تر است.

این دوره CMD را محور می‌کند چون سؤال شما «وقتی دستور در cmd می‌زنم چه می‌شود» است، نه چون CMD بهترین Shell سال ۲۰۲۶ است.

---

## ۷.۳ PowerShell در یک پاراگراف

**PowerShell** Shell دیگری است روی .NET. فرمان‌ها اغلب **Cmdlet** هستند مثل `Get-ChildItem`. خروجی Object است نه فقط متن.

تله:

```text
dir
```

در CMD معمولاً Builtin است. در PowerShell `dir` Alias به `Get-ChildItem` است. ظاهر شبیه، معنا و خروجی متفاوت.

```text
cd C:\Windows
```

در هر دو جابه‌جا می‌شوید، ولی جزئیات متغیرها و خطا فرق دارد.

قانون عملی این مجموعه: اگر Prompt شبیه `PS C:\...>` بود، شما در PowerShell هستید. اگر `C:\...>` بدون `PS`، احتمالاً CMD.

---

## ۷.۴ Prompt چه می‌گوید

مثال CMD:

```text
C:\Users\Maria>
```

- درایو و پوشهٔ جاری؛
- آمادهٔ فرمان.

مثال Admin:

```text
C:\Windows\System32>
```

Admin بودن را از عنوان پنجره (`Administrator: Command Prompt`) مطمئن‌تر می‌فهمید تا از Path.

دیدن نسخه:

```text
ver
echo %COMSPEC%
```

`COMSPEC` معمولاً مسیر `cmd.exe` است. این متغیر به برنامه‌ها می‌گوید «Shell فرمان کیست».

---

## ۷.۵ چگونه CMD را صریح باز کنیم

روش‌های رایج:

1. منوی Start → `cmd` → Enter؛
2. در Windows Terminal، فلش کوچک کنار Tab جدید → Command Prompt؛
3. در Explorer، در نوار آدرس `cmd` سپس Enter — CMD در همان پوشه باز می‌شود؛
4. `Win+R` → `cmd`.

برای این دوره، یک پنجرهٔ غیر Admin کافی است مگر فصل صریحاً خلاف بگوید.

---

## ۷.۶ Windows Terminal در برابر کنسول قدیمی

کنسول قدیمی (`conhost`) محدودیت کپی/پیست، Tab، و Unicode داشت. Windows Terminal:

- چند Tab و چند Shell؛
- GPU برای رندر متن؛
- پروفایل جدا برای CMD و PowerShell و WSL.

مدل اجرای فرمان عوض نمی‌شود. فقط Host عوض می‌شود. مسیر Kernel و `CreateProcess` همان است که در [فصل ۹](09-process-lifecycle-stdio-and-exit-codes.md) می‌آید.

---

## ۷.۷ WSL و Git Bash (اشاره)

روی خیلی از ماشین‌های Developer، `bash` داخل WSL یا Git Bash هم هست. آن‌ها Shell لینوکسی یا شبیه‌سازی POSIXاند. فرمان `ls` آنجا Builtin/برنامهٔ لینوکس است نه `dir` ویندوز.

اگر در Terminal به اشتباه وارد Ubuntu WSL شدید، `ping` ممکن است باینری لینوکس باشد. برای تمرین این مجموعه در CMD بمانید. مقایسهٔ کامل: [فصل ۲۶](26-linux-macos-comparison-and-virtualization.md).

---

## ۷.۸ آزمایش تشخیص محیط

همین خط‌ها را بزنید و نتیجه را تفسیر کنید:

```text
echo %COMSPEC%
echo %PSModulePath%
where cmd
where ping
```

در CMD، `%COMSPEC%` مسیر cmd را می‌دهد. `%PSModulePath%` ممکن است خالی یا بی‌ربط باشد. `where ping` نشان می‌دهد `ping.exe` کجاست — پیش‌نمایش [فصل ۸](08-command-anatomy-path-builtins-and-executables.md).

اگر همین‌ها را در PowerShell بزنید، `%COMSPEC%` ممکن است لفظی چاپ شود چون متغیر محیطی آنجا `$env:ComSpec` است. همین تفاوت یعنی «Shell زبان دارد».

---

## ۷.۹ کی از کدام استفاده کنیم

| کار | پیشنهاد |
|-----|---------|
| دنبال کردن این دوره | CMD |
| Script قدیمی `.bat` | CMD |
| پرس‌وجوی سیستم، JSON، حلقه روی Object | PowerShell |
| کار روزمره روی سرور لینوکس | Bash/SSH |
| فقط دیدن خروجی `ping` / `ipconfig` | هر Shell؛ Executable یکی است |

`ping.exe` را هم CMD راه می‌اندازد هم PowerShell. فرق در Parse خط قبل از اجراست.

---

## ۷.۱۰ دام رایج

- **«پنجرهٔ آبی/سیاه یعنی نوع فرمان فرق دارد.»** رنگ Theme است.
- **«PowerShell همان CMD پیشرفته است.»** زبان و مدل داده عوض شده؛ سازگاری ۱۰۰٪ نیست.
- **«Terminal را بستم پس Process پس‌زمینه حتماً مرد.»** معمولاً بله، ولی برنامه‌ای که با `start` جدا شده ممکن است بماند.

---

## ۷.۱۱ پل به آناتومی فرمان

حالا می‌دانید متن را کدام برنامه می‌گیرد. سؤال بعدی: از لحظهٔ Enter تا پیدا شدن `ping.exe` یا Builtin `cd` دقیقاً چه تصمیم‌هایی گرفته می‌شود.
