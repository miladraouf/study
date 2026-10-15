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

# ۸. آناتومی فرمان: PATH، Builtin و Executable

**هدف یادگیری:** خط فرمان را مثل CMD تجزیه کنید؛ Builtin را از فایل خارجی جدا کنید؛ و نقش `PATH` و `PATHEXT` را در پیدا کردن برنامه بفهمید.

**پیش‌نیاز:** [فصل ۷ — Console و Shellها](07-windows-console-cmd-powershell-and-terminal.md)

**خروجی پایان فصل:** برای یک خط مثل `ping -n 1 8.8.8.8` می‌گویید کدام توکن نام فرمان است، کدام آرگومان است، و فایل از کجا پیدا می‌شود.

**قبلی:** [فصل ۷](07-windows-console-cmd-powershell-and-terminal.md) | **بعدی:** [فصل ۹ — چرخهٔ عمر Process](09-process-lifecycle-stdio-and-exit-codes.md)

---

## ۸.۱ یک خط، چند قطعه

مثال:

```text
ping -n 1 8.8.8.8
```

بعد از Enter، `cmd.exe` تقریباً این کارها را می‌کند:

1. خط را می‌خواند (از Console Host)؛
2. نقل‌قول و کاراکترهای خاص را تفسیر می‌کند؛
3. Redirect و Pipe را جدا می‌کند اگر باشند؛
4. اولین توکن را به‌عنوان نام فرمان می‌گیرد: `ping`؛
5. بقیه آرگومان‌اند: `-n`, `1`, `8.8.8.8`؛
6. تصمیم: Builtin است یا باید فایل را پیدا کند؟
7. اگر فایل: Process بساز (فصل ۹).

شما «یک جمله» می‌بینید. Shell «لیست توکن + عملگر» می‌بیند.

---

## ۸.۲ Builtin در برابر External

**Builtin** را خود `cmd.exe` اجرا می‌کند؛ فایل جدا ساخته نمی‌شود (معمولاً).

نمونه‌های Builtin مهم:

| فرمان | کار |
|--------|-----|
| `cd` / `chdir` | عوض کردن پوشهٔ جاری همین Process |
| `dir` | فهرست فایل |
| `echo` | چاپ متن |
| `set` | متغیر محیطی همین CMD |
| `type` | چاپ محتوای فایل متنی |
| `cls` | پاک کردن صفحه |
| `call` | صدا زدن Script و برگشت |
| `exit` | خروج از CMD |
| `if` / `for` | کنترل جریان زبان CMD |

**External** یک فایل است، معمولاً `.exe`:

| فرمان | فایل تقریبی |
|--------|-------------|
| `ping` | `C:\Windows\System32\ping.exe` |
| `ipconfig` | `C:\Windows\System32\ipconfig.exe` |
| `notepad` | `C:\Windows\System32\notepad.exe` |
| `curl` | `C:\Windows\System32\curl.exe` (ویندوزهای جدید) |

چرا این فرق حیاتی است؟

- `cd` اگر External بود، پوشهٔ جاری **فرزند** عوض می‌شد و پدر (CMD) همان‌جا می‌ماند. چون Builtin است، حالت خود Shell عوض می‌شود.
- `set MYVAR=1` فقط در همین پنجرهٔ CMD زنده است، مگر به‌صورت پایدار در سیستم تعریف شود.

تشخیص سریع:

```text
where cd
where ping
```

`where ping` مسیر فایل می‌دهد. برای Builtin، `where` ممکن است چیزی ندهد یا پیام خاص بدهد؛ `help cd` هم نشان می‌دهد که بخشی از CMD است.

---

## ۸.۳ PATH: نقشهٔ گشتن دنبال برنامه

اگر بنویسید `ping` نه `C:\Windows\System32\ping.exe`، Shell باید بگردد.

متغیر **`PATH`** لیست پوشه‌هاست جداشده با `;`.

```text
echo %PATH%
```

الگوریتم ساده‌شدهٔ جست‌وجو برای نام بدون پسوند:

1. اول پوشهٔ جاری (رفتار کلاسیک CMD برای Executable)؛
2. بعد هر پوشه در `PATH` به ترتیب؛
3. در هر پوشه، پسوندهای `PATHEXT` را امتحان کن.

```text
echo %PATHEXT%
```

نمونهٔ رایج:

```text
.COM;.EXE;.BAT;.CMD;.VBS;.JS;.MSC
```

پس `ping` ممکن است `ping.com` را قبل از `ping.exe` پیدا کند اگر هر دو باشند. این ترتیب از نظر امنیتی مهم است: فایل جعلی در پوشهٔ جاری می‌تواند به‌جای ابزار سیستم اجرا شود. از پوشهٔ دانلود ناشناس فرمان نزنید.

دیدن مسیر دقیق:

```text
where ping
```

اگر چند خط آمد، معمولاً اولی همان است که اجرا می‌شود.

---

## ۸.۴ فرمان با مسیر کامل

```text
C:\Windows\System32\ping.exe -n 1 127.0.0.1
```

اینجا جست‌وجوی `PATH` لازم نیست. نقل‌قول وقتی Path فاصله دارد اجباری است:

```text
"C:\Program Files\Git\cmd\git.exe" version
```

بدون نقل‌قول، CMD ممکن است `C:\Program` را فرمان بپندارد.

---

## ۸.۵ آرگومان، سوییچ، جداکننده

قرارداد رایج ویندوز:

- سوییچ با `/` یا `-`: `ping -n 1` یا بعضی ابزارها `/?`؛
- فاصله توکن را جدا می‌کند؛
- نقل‌قول `"` فاصلهٔ داخل یک آرگومان را حفظ می‌کند.

`ping` آرگومان را خودش تفسیر می‌کند نه CMD. CMD فقط رشته‌ها را تحویل می‌دهد. اگر `ping` را غلط صدا بزنید، خطای Usage از خود `ping.exe` است.

---

## ۸.۶ Redirect و Pipe قبل از اجرای برنامه

CMD عملگرهای خط را مال خودش می‌داند:

| عملگر | معنی |
|--------|------|
| `>` | Stdout را به فایل بنویس (بازنویسی) |
| `>>` | به انتهای فایل اضافه کن |
| `<` | Stdin را از فایل بخوان |
| `2>` | Stderr را به فایل |
| `|` | Stdout یکی را به Stdin بعدی |

مثال:

```text
dir > listing.txt
ipconfig | findstr IPv4
```

در دومی دو Process ساخته می‌شود: `ipconfig.exe` و `findstr.exe`. Pipe را Kernel با Pipe Object پیاده می‌کند — [فصل ۹](09-process-lifecycle-stdio-and-exit-codes.md).

این عملگرها جزء آرگومان `dir` نیستند. Shell آن‌ها را جدا می‌کند. برای همین:

```text
echo hello > file.txt
```

فایل شامل `hello` است نه `hello > file.txt` (با جزئیات فاصله).

---

## ۸.۷ متغیر محیطی

```text
echo %USERNAME%
echo %TEMP%
set P
```

`set P` متغیرهایی که با P شروع می‌شوند را لیست می‌کند.

وقتی CMD یک External را شروع می‌کند، یک **کپی** از محیط را به فرزند می‌دهد. فرزند اگر متغیر عوض کند، پدر معمولاً نمی‌بیند. برعکس، `set` در پدر روی فرمان بعدی همان پنجره اثر دارد.

---

## ۸.۸ فایل Batch

اگر فایلی `hello.cmd` بسازید:

```text
@echo off
echo hello from batch
```

و در همان پوشه `hello` بزنید، CMD آن را مثل Script می‌خواند (با توجه به `PATHEXT`). `@echo off` خود فرمان‌ها را چاپ نمی‌کند.

Batch همان زبان CMD است که از فایل می‌آید نه از Keyboard. مسیر اجرا شبیه است: Parse خط‌به‌خط.

---

## ۸.۹ پیام `'x' is not recognized`

```text
'foobarbaz' is not recognized as an internal or external command,
operable program or batch file.
```

یعنی:

- Builtin نیست؛
- در پوشهٔ جاری با پسوندهای PATHEXT پیدا نشد؛
- در هیچ خانهٔ PATH پیدا نشد.

علل رایج: Typo، برنامه نصب است ولی PATH به‌روز نشده (پنجرهٔ CMD را ببندید و باز کنید)، یا اصلاً نصب نشده.

---

## ۸.۱۰ آزمایش‌های پیشنهادی

```text
where ping
where notepad
cd /d %WINDIR%\System32
dir ping.exe
ping -n 1 127.0.0.1
```

`cd /d` درایو را هم عوض می‌کند. بعد از دیدن `ping.exe` در `dir`، حس «فرمان = فایل» باید قطعی شود.

---

## ۸.۱۱ دام رایج

- **«همهٔ فرمان‌ها فایل‌اند.»** `cd` معمولاً نیست.
- **«PATH خراب است پس ویندوز خراب است.»** فقط جست‌وجوی نام کوتاه می‌شکند؛ مسیر کامل هنوز کار می‌کند.
- **«اولین برنامه در PATH همیشه امن است.»** ترتیب PATH یک سطح اعتماد است.
- **نقل‌قول را فراموش کردن در Path دارای فاصله.**

---

## ۸.۱۲ پل به Process

وقتی فایل پیدا شد، نوبت ساختن موجود زنده است: فضای حافظه، Handleهای Stdio، و کد خروج. فصل بعد همان لحظه است.
