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

# فصل ۵: ابزارهای روزمره؛ ویرایشگر، CLI و مرورگر

دانستن UTF-8 روی کاغذ کافی نیست. در کار روزانه باید Encoding (رمزگذاری) فایل را در ویرایشگر ببینید، با CLI (خط فرمان) درست بخوانید، و در مرورگر Charset (مجموعهٔ نویسه‌ها) صفحه را تشخیص دهید. این فصل همان مهارت‌های عملی را می‌سازد.

**پیش‌نیاز:** [فصل ۴ — UTF-16، UTF-32 و BOM](04-utf-16-utf-32-and-bom.md)

**خروجی پایان فصل:** می‌توانید Encoding یک فایل را در VS Code/Cursor، PowerShell و Python مشخص کنید؛ بایت‌ها را با `Format-Hex` ببینید؛ و یک چک‌لیست روزانه برای جلوگیری از Mojibake (متن به‌هم‌ریخته) اجرا کنید.

**قبلی:** [فصل ۴](04-utf-16-utf-32-and-bom.md) · **بعدی:** [فصل ۶](06-persian-arabic-rtl-shaping-and-joining.md)

## فهرست مطالب

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [نوار وضعیت Encoding در VS Code و Cursor](#نوار-وضعیت-encoding-در-vs-code-و-cursor)
3. [Notepad و BOM](#notepad-و-bom)
4. [PowerShell و Python](#powershell-و-python)
5. [کنسول ویندوز و `chcp`](#کنسول-ویندوز-و-chcp)
6. [مرورگر، View Source و meta charset](#مرورگر-view-source-و-meta-charset)
7. [بازرسی بایت‌ها](#بازرسی-بایت‌ها)
8. [چک‌لیست کار روزانه](#چک‌لیست-کار-روزانه)
9. [خطاهای رایج](#خطاهای-رایج)
10. [تمرین](#تمرین)
11. [جمع‌بندی](#جمع‌بندی)

## اهداف یادگیری

- Encoding فعلی فایل را در ویرایشگر بخوانید و عمداً عوض کنید.
- تفاوت «Reopen with Encoding» و «Save with Encoding» را بگویید.
- فایل را با Encoding صریح در PowerShell و Python باز کنید.
- نقش BOM (نشانهٔ ترتیب بایت) و Code Page (صفحهٔ کد) کنسول را بشناسید.
- Charset صفحهٔ وب را از HTML و Header حدس بزنید.
- بایت خام را قبل از حدس Encoding ببینید.

## نوار وضعیت Encoding در VS Code و Cursor

در پایین پنجرهٔ VS Code یا Cursor، معمولاً Encoding فایل (مثلاً `UTF-8` یا `UTF-8 with BOM`) دیده می‌شود. روی آن کلیک کنید تا دو فرمان مهم ظاهر شود:

| فرمان | معنی |
|-------|------|
| **Reopen with Encoding** | بایت‌های فعلی را با Encoding دیگری *تفسیر* کن؛ محتوا را عوض نکن. |
| **Save with Encoding** | متن فعلی را با Encoding جدید *بنویس*؛ بایت‌های روی دیسک عوض می‌شوند. |

مثال عملی:

1. فایلی با متن «سلام» که واقعاً UTF-8 است باز کنید.
2. اگر به‌اشتباه آن را با `Western (Windows 1252)` باز کنید، Mojibake می‌بینید.
3. با **Reopen with Encoding → UTF-8** تفسیر درست را برگردانید — بدون ذخیرهٔ خراب.
4. اگر واقعاً می‌خواهید فایل را به UTF-8 تبدیل کنید، پس از تفسیر درست، **Save with Encoding → UTF-8** بزنید.

> قاعده: اول با **Reopen** Encoding درست را پیدا کنید؛ بعد با **Save** تبدیل کنید. ذخیرهٔ کورکورانه روی Encoding اشتباه، داده را خراب‌تر می‌کند.

برای فایل‌های جدید در VS Code، تنظیم `files.encoding` و در صورت نیاز `files.autoGuessEncoding` را بررسی کنید؛ پیش‌فرض پیشنهادی این مجموعه UTF-8 بدون BOM است مگر ابزار مقصد BOM بخواهد.

## Notepad و BOM

Notepad کلاسیک ویندوز اغلب فایل‌های UTF-8 را با BOM (`EF BB BF`) ذخیره می‌کرد تا بین ANSI و UTF-8 اشتباه نکند. نسخه‌های جدیدتر UTF-8 را بهتر پشتیبانی می‌کنند؛ بااین‌حال:

- BOM در ابتدای فایل برای برخی اسکریپت‌ها (مثل shebang در لینوکس یا پارسرهای حساس) مشکل‌ساز است.
- فایل‌های CSV و لاگ گاهی با BOM باز می‌شوند و ستون اول «خراب» به‌نظر می‌رسد.
- اگر Notepad متن فارسی را درست نشان می‌دهد ولی برنامهٔ دیگر خراب می‌خواند، اول وجود BOM را با ابزار Hex بررسی کنید.

در Notepad جدید: هنگام Save As، Encoding را صریحاً `UTF-8` یا `UTF-8 with BOM` انتخاب کنید و همان را در تیم استاندارد کنید.

## PowerShell و Python

### PowerShell

`Get-Content` بدون `-Encoding` ممکن است به Code Page سیستم وابسته باشد. همیشه Encoding را صریح بنویسید:

```powershell
Get-Content -Path .\hello.txt -Encoding utf8
Set-Content -Path .\out.txt -Value "سلام" -Encoding utf8
```

در نسخه‌های جدیدتر PowerShell Core، `utf8` معمولاً بدون BOM است؛ در Windows PowerShell قدیمی‌تر، رفتار BOM ممکن است متفاوت باشد. اگر مطمئن نیستید، بایت‌ها را با `Format-Hex` چک کنید.

خواندن بایت خام:

```powershell
[System.IO.File]::ReadAllBytes(".\hello.txt") |
  ForEach-Object { '{0:X2}' -f $_ }
```

### Python

در Python 3، `open` بدون `encoding=` روی ویندوز ممکن است به Encoding محلی سیستم وابسته باشد. همیشه بنویسید:

```python
with open("hello.txt", "r", encoding="utf-8") as f:
    text = f.read()

with open("out.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write("سلام\n")
```

برای بایت‌ها:

```python
with open("hello.txt", "rb") as f:
    raw = f.read()
print(raw.hex(" "))
print(raw.decode("utf-8"))
```

اگر Encoding اشتباه باشد، `decode` ممکن است `UnicodeDecodeError` بدهد یا با `errors="replace"` نویسهٔ جایگزینی `U+FFFD` بسازد — جزئیات در [فصل ۷](07-mojibake-detection-and-file-conversion.md).

## کنسول ویندوز و `chcp`

فرمان `chcp` Code Page فعال کنسول را نشان می‌دهد:

```text
chcp
chcp 65001
```

`65001` یعنی UTF-8. اگر خروجی فارسی در CMD به‌هم می‌ریزد ولی فایل روی دیسک درست است، مشکل اغلب نمایش کنسول است نه Encoding فایل. فونت کنسول هم باید Glyph (شکل دیده‌شده) فارسی داشته باشد.

تفاوت لایه‌ها را جدا نگه دارید:

1. Encoding فایل روی دیسک؛
2. Encoding خواندن در برنامه؛
3. Code Page / فونت ترمینال برای نمایش.

خراب بودن لایهٔ ۳ به‌معنی خراب بودن فایل نیست.

## مرورگر، View Source و meta charset

در HTML مدرن:

```html
<meta charset="utf-8">
```

باید نزدیک ابتدای `<head>` باشد. مرورگر Encoding را از این منابع (به‌ترتیب تقریبی اولویت) حدس می‌زند:

1. Header HTTP مثل `Content-Type: text/html; charset=utf-8`
2. BOM در ابتدای سند
3. `<meta charset="...">` یا `http-equiv`
4. حدس اکتشافی (غیرقابل‌اتکا)

برای بازرسی:

- **View Page Source** و جستجوی `charset`؛
- DevTools → Network → Response Headers برای `Content-Type`؛
- اگر صفحه Mojibake دارد ولی Source درست است، احتمالاً Charset اعلام‌شده با بایت‌ها نمی‌خواند.

## بازرسی بایت‌ها

قبل از هر تبدیل، بایت خام را ببینید.

PowerShell:

```powershell
Format-Hex -Path .\hello.txt
```

نمونهٔ انتظار برای «س» در UTF-8: بایت‌های `D8 B3` (معادل Code Point `U+0633`).

اگر فایل با BOM UTF-8 شروع شود: `EF BB BF` در ابتدای خروجی.

در محیط‌های شبیه Unix:

```bash
xxd hello.txt | head
# یا
od -An -tx1 hello.txt
```

چک سریع ذهنی:

| الگو در ابتدای فایل | احتمال |
|---------------------|--------|
| `EF BB BF` | UTF-8 با BOM |
| `FF FE` | UTF-16 LE با BOM |
| `FE FF` | UTF-16 BE با BOM |
| `D8`/`D9` در متن فارسی UTF-8 | طبیعی برای حروف عربی/فارسی |

## چک‌لیست کار روزانه

1. قبل از ویرایش فایل ناشناس، Encoding نوار وضعیت را بخوانید.
2. اگر متن عجیب است، **اول Reopen** کنید؛ فوراً Save نکنید.
3. در اسکریپت‌ها همیشه `encoding=` / `-Encoding` را بنویسید.
4. خروجی را یک‌بار با `Format-Hex` یا `xxd` روی نمونهٔ کوچک تأیید کنید.
5. برای تیم: استاندارد «UTF-8 بدون BOM» را مکتوب کنید؛ استثناها (ابزار قدیمی) را نام ببرید.
6. در وب: هم Header و هم `<meta charset="utf-8">` را هم‌راستا کنید.
7. قبل از تبدیل دسته‌ای فایل‌های Production، Backup بگیرید ([فصل ۷](07-mojibake-detection-and-file-conversion.md)).

## خطاهای رایج

- ذخیره با Encoding اشتباه پس از Reopen نادرست → داده دو لایه خراب می‌شود.
- اتکا به پیش‌فرض `open()` روی ویندوز → روی ماشین دیگر رفتار عوض می‌شود.
- فرض اینکه «کنسول خراب است پس فایل خراب است» → لایه‌ها قاطی می‌شوند.
- نادیده گرفتن BOM در ابتدای CSV/JSON → پارسر ستون یا کلید اول را اشتباه می‌خواند.
- تغییر Charset فقط در meta بدون Header (یا برعکس) → مرورگرها رفتار یکسان ندارند.

## تمرین

1. فایلی با محتوای `سلام` بسازید و با Python به‌صورت UTF-8 ذخیره کنید؛ با `Format-Hex` بایت‌ها را با جدول ذهنی UTF-8 فصل ۳ مقایسه کنید.
2. همان فایل را در VS Code با Windows-1252 باز کنید (Reopen)، Mojibake را ببینید، سپس با UTF-8 دوباره Reopen کنید — بدون Save اشتباه.
3. یک HTML مینیمال با و بدون `<meta charset="utf-8">` بسازید و در مرورگر تفاوت نمایش فارسی را آزمایش کنید.
4. با `chcp` Code Page فعلی را بنویسید؛ پس از `chcp 65001` همان `Get-Content` را تکرار و نتیجه را یادداشت کنید.

## جمع‌بندی

ابزار روزمره Encoding را پنهان می‌کنند تا وقتی که خراب شود. نوار وضعیت ویرایشگر، `-Encoding` در CLI، `encoding=` در Python، Code Page کنسول، و Charset مرورگر پنج نقطهٔ کنترل شما هستند. بایت خام را ببینید؛ تفسیر را از ذخیره‌سازی جدا کنید؛ پیش‌فرض‌های سیستم را صریح کنید.

**قبلی:** [فصل ۴ — UTF-16، UTF-32 و BOM](04-utf-16-utf-32-and-bom.md)

**بعدی:** [فصل ۶ — متن فارسی و عربی: RTL، Shaping و اتصال حروف](06-persian-arabic-rtl-shaping-and-joining.md)
