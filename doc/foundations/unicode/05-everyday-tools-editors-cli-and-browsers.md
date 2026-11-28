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

# ابزارهای روزمره: ویرایشگر، CLI و مرورگر

**هدف یادگیری:** Encoding فایل سفارش مشتری ۴۲ را در ویرایشگر، خط فرمان و مرورگر ببینید و تفسیر را از ذخیره جدا کنید.

**پیش‌نیاز:** [UTF-16، UTF-32 و BOM](04-utf-16-utf-32-and-bom.md).

**خروجی پایان فصل:** می‌توانید Encoding را در VS Code یا Cursor، PowerShell و Python صریح کنید، بایت‌ها را با `Format-Hex` ببینید، و Charset صفحه را از Header و `meta` حدس بزنید.

---

**قبلی:** [UTF-16، UTF-32 و BOM](04-utf-16-utf-32-and-bom.md) | **بعدی:** [متن فارسی و عربی: RTL، Shaping و اتصال حروف](06-persian-arabic-rtl-shaping-and-joining.md)

## وقتی `order.json` در ویرایشگر باز می‌شود

فایل `order.json` روی دیسک همان UTF-8 بدون BOM فصل قبل است: `customerId` برابر ۴۲، `customerName` برابر «سارا محمدی»، و یک فنجان چای. دانستن الگو روی کاغذ کافی نیست، چون ابزار روزمره Encoding (رمزگذاری) را پنهان می‌کند تا وقتی نام مشتری به‌هم بریزد. در پایین پنجرهٔ VS Code یا Cursor نوار وضعیت معمولاً `UTF-8` یا `UTF-8 with BOM` را نشان می‌دهد و کلیک روی آن دو فرمان جدا می‌آورد. Reopen with Encoding (بازگشایی با رمزگذاری) بایت‌های فعلی را با Encoding دیگری تفسیر می‌کند و محتوا را روی دیسک عوض نمی‌کند. Save with Encoding (ذخیره با رمزگذاری) متن فعلی را با Encoding جدید می‌نویسد و بایت‌های فایل عوض می‌شوند.

اگر همین JSON را به‌اشتباه با Western (Windows 1252) باز کنید، «سارا محمدی» به Mojibake (متن به‌هم‌ریخته) تبدیل می‌شود، در حالی که بایت‌های `D8` و `D9` هنوز سر جایشان‌اند. Reopen with Encoding به UTF-8 تفسیر درست را برمی‌گرداند، به شرطی که هنوز Save نزده باشید. قاعده این است که اول با Reopen رمزگذاری درست را پیدا کنید و بعد، اگر واقعاً باید تبدیل شود، Save with Encoding بزنید. ذخیرهٔ کورکورانه روی تفسیر اشتباه داده را یک لایه خراب‌تر می‌کند، چون بایت غلط به‌عنوان متن «درست» دوباره نوشته می‌شود.

برای فایل‌های جدید، `files.encoding` و در صورت نیاز `files.autoGuessEncoding` را بررسی کنید. پیش‌فرض این مجموعه UTF-8 بدون BOM است، مگر ابزار مقصد صریحاً BOM (نشانهٔ ترتیب بایت) بخواهد. Notepad کلاسیک ویندوز اغلب UTF-8 را با BOM یعنی `EF BB BF` ذخیره می‌کرد تا ANSI را از UTF-8 اشتباه نگیرد، و نسخه‌های جدیدتر UTF-8 را بهتر می‌فهمند. همان سه بایت در ابتدای JSON برای shebang لینوکس یا پارسر حساس مشکل‌ساز است و در CSV یا لاگ ستون یا کلید اول را خراب نشان می‌دهد. اگر Notepad نام را درست نشان دهد و برنامهٔ دیگر خراب بخواند، اول وجود BOM را با Hex بسنجید، و در Save As رمزگذاری را صریحاً `UTF-8` یا `UTF-8 with BOM` انتخاب کنید و همان را در تیم استاندارد کنید.

## خواندن نام از PowerShell، Python و کنسول

`Get-Content` بدون `-Encoding` ممکن است به Code Page (صفحهٔ کد) سیستم وابسته باشد، پس برای `order.json` همیشه رمزگذاری را بنویسید. `Get-Content -Path .\order.json -Encoding utf8` نام را متن می‌خواند و `Set-Content -Path .\out.txt -Value "سارا محمدی" -Encoding utf8` همان رشته را می‌نویسد. در PowerShell Core جدیدتر `utf8` معمولاً بدون BOM است و در Windows PowerShell قدیمی‌تر رفتار BOM ممکن است فرق کند؛ اگر مطمئن نیستید خروجی را با `Format-Hex` بسنجید. بایت خام را هم می‌توان با `[System.IO.File]::ReadAllBytes(".\order.json")` و قالب `'{0:X2}'` دید، پیش از آنکه حدس بزنید فایل خراب است.

در Python 3، `open` بدون `encoding=` روی ویندوز ممکن است به Encoding محلی سیستم بچسبد و روی ماشین همکار جور دیگری رفتار کند. خواندن را با `open("order.json", "r", encoding="utf-8")` و نوشتن را با `encoding="utf-8"` و `newline="\n"` صریح کنید تا «سارا محمدی» همان UTF-8 بماند. برای بایت، حالت `"rb"` و `raw.hex(" ")` و سپس `raw.decode("utf-8")` لایهٔ دیسک را از لایهٔ متن جدا می‌کند. اگر رمزگذاری غلط باشد، `decode` ممکن است `UnicodeDecodeError` بدهد یا با `errors="replace"` نویسهٔ جایگزینی `U+FFFD` بسازد؛ جزئیات تعمیر در [Mojibake و تبدیل فایل](07-mojibake-detection-and-file-conversion.md) است.

کنسول لایهٔ سوم است و فرمان `chcp` صفحهٔ کد فعال را نشان می‌دهد و `chcp 65001` یعنی UTF-8. اگر نام فارسی در CMD به‌هم بریزد ولی Hex فایل درست باشد، مشکل اغلب نمایش کنسول است نه Encoding روی دیسک، و فونت کنسول هم باید Glyph (شکل دیده‌شده) فارسی داشته باشد. سه لایه را قاطی نکنید: رمزگذاری فایل روی دیسک، رمزگذاری خواندن در برنامه، و Code Page به‌علاوهٔ فونت ترمینال. خراب بودن لایهٔ سوم به‌معنی خراب بودن JSON سفارش نیست، حتی اگر چشم در همان پنجره «سارا» را نخواند.

```powershell
Get-Content -Path .\order.json -Encoding utf8
Format-Hex -Path .\order.json
chcp 65001
```

```python
with open("order.json", "r", encoding="utf-8") as f:
    text = f.read()
with open("order.json", "rb") as f:
    raw = f.read()
print(raw.hex(" "))
print(raw.decode("utf-8"))
```

نوشتن را هم صریح نگه دارید تا نام از حافظه به دیسک همان UTF-8 بماند. `Set-Content` با `-Encoding utf8` و `open(..., "w", encoding="utf-8", newline="\n")` هر دو «سارا محمدی» را می‌نویسند، ولی BOM خروجی را باید با Hex تأیید کنید چون Windows PowerShell قدیمی ممکن است `EF BB BF` بگذارد. اگر بعد از نوشتن، ویرایشگر نوار را `UTF-8 with BOM` نشان داد و پارسر JSON کلید اول را نخواند، همان سه بایت اول مقصر است نه حروف نام. این همان مرزی است که فصل قبل بین امضای فایل و متن منطقی کشید.

## مرورگر وقتی همان نام را صفحه نشان می‌دهد

اگر پنل سفارش همان `customerName` را در HTML نشان دهد، `<meta charset="utf-8">` باید نزدیک ابتدای `<head>` باشد. مرورگر Encoding را با اولویت تقریبی از این منابع حدس می‌زند: اول Header (سرآیند) HTTP مثل `Content-Type: text/html; charset=utf-8`، بعد BOM ابتدای سند، بعد `<meta charset>` یا `http-equiv`، و در آخر حدس اکتشافی که غیرقابل‌اتکاست. View Page Source و جستجوی `charset` اعلام صفحه را نشان می‌دهد و DevTools در Network و Response Headers مقدار `Content-Type` را. اگر صفحه Mojibake دارد ولی Source بایت درست است، Charset (مجموعهٔ نویسه‌ها) اعلام‌شده با بایت‌ها نمی‌خواند، و عوض کردن فقط `meta` بدون Header، یا برعکس، رفتار مرورگرها را یکسان نمی‌کند.

```html
<head>
  <meta charset="utf-8">
</head>
```

قبل از هر تبدیل، بایت خام را ببینید. `Format-Hex -Path .\order.json` برای «س» باید `D8 B3` را نشان دهد، معادل Code Point `U+0633`. اگر فایل با BOM از نوع UTF-8 شروع شود، سه بایت اول `EF BB BF` است. در محیط شبیه Unix همان کار را `xxd order.json | head` یا `od -An -tx1 order.json` می‌کند. پیشوند `EF BB BF` یعنی UTF-8 با BOM، `FF FE` یعنی UTF-16 LE با BOM، و `FE FF` یعنی UTF-16 BE با BOM. دیدن `D8` و `D9` در متن فارسی UTF-8 طبیعی است و نشانهٔ حروف عربی و فارسی است، نه خرابی نام.

## چک روزانه روی همین سفارش

پیش از ویرایش فایل ناشناس، Encoding نوار وضعیت را بخوانید و اگر نام عجیب است اول Reopen کنید و فوراً Save نکنید. در اسکریپت‌ها همیشه `encoding=` یا `-Encoding` را بنویسید و خروجی را یک‌بار با `Format-Hex` یا `xxd` روی نمونهٔ کوچک تأیید کنید. برای تیم، استاندارد UTF-8 بدون BOM را مکتوب کنید و استثنای ابزار قدیمی را نام ببرید. در وب، Header و `<meta charset="utf-8">` را هم‌راستا کنید. پیش از تبدیل دسته‌ای فایل Production، Backup بگیرید؛ مسیر تعمیر در [فصل تشخیص Mojibake](07-mojibake-detection-and-file-conversion.md) است.

دام‌های همین مسیر روی سفارش تکرار می‌شوند. ذخیره با Encoding اشتباه پس از Reopen نادرست داده را دو لایه خراب می‌کند. اتکا به پیش‌فرض `open()` روی ویندوز روی ماشین دیگر رفتار را عوض می‌کند. فرض اینکه کنسول خراب است پس فایل خراب است، لایه‌ها را قاطی می‌کند. نادیده گرفتن BOM در ابتدای CSV یا JSON باعث می‌شود پارسر ستون یا کلید اول را اشتباه بخواند، حتی اگر مقدار `customerName` از نظر چشم درست باشد.

تمرین را روی همین نام ببندید. «سارا محمدی» را با Python به‌صورت UTF-8 بنویسید و Hex را با جدول ذهنی UTF-8 فصل ۳ بسنجید. همان فایل را در VS Code با Windows-1252 فقط Reopen کنید، Mojibake را ببینید، و بدون Save اشتباه به UTF-8 برگردید. یک HTML مینیمال با و بدون `<meta charset="utf-8">` بسازید و تفاوت نمایش فارسی را در مرورگر آزمایش کنید. با `chcp` صفحهٔ کد فعلی را بنویسید و پس از `chcp 65001` همان `Get-Content` را تکرار کنید و نتیجه را یادداشت کنید.

ابزار روزمره پنج نقطهٔ کنترل دارد: نوار وضعیت ویرایشگر، `-Encoding` در CLI (خط فرمان)، `encoding=` در Python، Code Page کنسول، و Charset مرورگر. بایت خام را ببینید، تفسیر را از ذخیره‌سازی جدا کنید، و پیش‌فرض سیستم را صریح کنید. اگر بعد از UTF-8 درست هنوز نام برعکس یا جدا جدا دیده می‌شود، مشکل Encoding نیست و فصل بعد دربارهٔ RTL و Shaping است.

```json
{
  "customerId": 42,
  "customerName": "سارا محمدی",
  "item": "چای",
  "cup": 1
}
```

نوار وضعیت، رمزگذاری صریح در PowerShell و Python، صفحهٔ کد کنسول، و Charset اعلام‌شدهٔ صفحه پنج جایی‌اند که نام داخل این JSON یا درست می‌ماند یا Mojibake می‌شود. اول Reopen کنید و بعد Save. بایت «س» در UTF-8 همان `D8 B3` است و `EF BB BF` فقط امضای BOM است. لایهٔ نمایش کنسول را با لایهٔ فایل یکی نگیرید. گام بعد این است که همان نامِ سالم چرا گاهی جدا، برعکس، یا با ی و ک اشتباه دیده می‌شود، در [متن فارسی و عربی](06-persian-arabic-rtl-shaping-and-joining.md).
