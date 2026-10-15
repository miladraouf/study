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

# ۱۰. Filesystem، پوشهٔ جاری و Permission

**هدف یادگیری:** Path ویندوز را درست بخوانید؛ Current Directory را از محل نصب برنامه جدا کنید؛ و خطای Access Denied را در لایهٔ اجازه ببینید نه به‌عنوان «CMD خراب است».

**پیش‌نیاز:** [فصل ۹ — Process و Stdio](09-process-lifecycle-stdio-and-exit-codes.md)

**خروجی پایان فصل:** با `cd` و `dir` در درایو خودتان جابه‌جا می‌شوید؛ می‌دانید `.` و `..` چیست؛ و می‌گویید چرا نوشتن در `C:\Windows\System32` معمولاً شکست می‌خورد.

**قبلی:** [فصل ۹](09-process-lifecycle-stdio-and-exit-codes.md) | **بعدی:** [فصل ۱۱ — فرمان‌های روزمره](11-everyday-commands-and-first-experiments.md)

---

## ۱۰.۱ Disk، Volume، پوشه، فایل

سخت‌افزار یک SSD/HDD است. روی آن **Partition** (افراز) و **Volume** با Filesystem (معمولاً NTFS) می‌نشیند. ویندوز Volume را با **Drive Letter** نشان می‌دهد: `C:`، `D:`.

درخت:

```text
C:\
  Windows\
    System32\cmd.exe
  Users\
    YourName\
      Desktop\
      Documents\
```

`\` جداکنندهٔ Path در ویندوز است. `/` را بعضی ابزارها می‌پذیرند؛ CMD کلاسیک بیشتر `\`.

---

## ۱۰.۲ Absolute در برابر Relative

**Absolute Path** از ریشهٔ درایو شروع می‌شود:

```text
C:\Windows\System32\ping.exe
```

**Relative Path** از پوشهٔ جاری Process است. اگر جاری `C:\Users\Maria` باشد:

```text
cd Desktop
```

می‌روید به `C:\Users\Maria\Desktop`.

نمادها:

| نماد | معنی |
|------|------|
| `.` | همین پوشه |
| `..` | پوشهٔ والد |
| `\` در ابتدای نسبی روی درایو جاری | ریشهٔ همان درایو، مثلاً `\Windows` |

---

## ۱۰.۳ پوشهٔ جاری متعلق به Process است

هر Process یک **Current Directory** دارد. Prompt CMD معمولاً همان را نشان می‌دهد.

```text
cd
cd /d D:\
cd %USERPROFILE%
```

`cd /d` هم درایو را عوض می‌کند. بدون `/d`، نوشتن `cd D:\data` ممکن است فقط درایو `D:` را «فعال» کند و پوشهٔ جاری `C:` را عوض نکند — تلهٔ معروف CMD.

دو پنجرهٔ CMD می‌توانند دو پوشهٔ جاری متفاوت داشته باشند.

فرزند External پوشهٔ جاری را از پدر به ارث می‌برد مگر خودش عوض کند. برای همین `dir` بدون آرگومان همان جایی را لیست می‌کند که Prompt نشان می‌دهد.

---

## ۱۰.۴ فرمان‌های حداقل فایل

| فرمان | کار | خطر |
|--------|-----|------|
| `dir` | فهرست | کم |
| `cd` | جابه‌جایی | کم |
| `type فایل` | چاپ متن | کم؛ فایل بزرگ صفحه را پر می‌کند |
| `mkdir` / `md` | ساخت پوشه | کم |
| `copy` | کپی | متوسط؛ مقصد را چک کنید |
| `move` | جابه‌جایی/تغییر نام | متوسط |
| `del` | حذف فایل | بالا |
| `rmdir` / `rd` | حذف پوشه | بالا |

تمرین پیشنهادی فقط داخل یک پوشهٔ آزمایشی روی Desktop:

```text
cd /d %USERPROFILE%\Desktop
mkdir cmd-lab
cd cmd-lab
echo sample> note.txt
dir
type note.txt
```

بعداً:

```text
cd ..
rmdir /s /q cmd-lab
```

`/s` بازگشتی است؛ `/q` بی‌سؤال. این را روی پوشهٔ سیستم نزنید.

---

## ۱۰.۵ NTFS Permission و UAC

NTFS برای هر فایل **ACL** (فهرست کنترل دسترسی) دارد: کدام User/Group اجازهٔ Read، Write، Execute، Delete دارد.

پیام:

```text
Access is denied.
```

یعنی Kernel درخواست I/O را رد کرده. علل رایج:

- پوشهٔ سیستم (`C:\Windows`) با User عادی؛
- فایل متعلق به Admin یا TrustedInstaller؛
- فایل باز و قفل‌شده توسط Process دیگر؛
- آنتی‌ویروس یا سیاست سازمان.

«Run as administrator» ACL را دور نمی‌زند؛ با هویت قوی‌تر امتحان می‌کند. باز هم TrustedInstaller ممکن است رد کند. این را با هک اشتباه نگیرید؛ طراحی است.

جزئیات امنیتی در [فصل ۲۴](24-security-privileges-firewall-and-trust.md).

---

## ۱۰.۶ فایل در حال استفاده

ویندوز برخلاف بعضی Unixها، حذف فایلی که Execute شده و قفل دارد را سخت‌تر می‌گیرد. اگر `del ping.exe` از System32 شکست خورد، هم Permission است هم اینکه سیستم به آن فایل وابسته است. هرگز روی فایل‌های سیستم آزمایش حذف نکنید.

---

## ۱۰.۷ شبکه به‌عنوان فایل: UNC

Path شبیه:

```text
\\server\share\folder\file.txt
```

**UNC** است: فایل روی ماشین دیگر، از طریق SMB. `dir \\...` ممکن است Credential بخواهد و کند باشد. از نظر CMD شبیه فایل محلی است؛ از نظر لایه، شبکه است — [فصل ۱۲](12-network-mental-model-packets-and-layers.md) به بعد.

---

## ۱۰.۸ فضای آزاد و نوع Filesystem

```text
cd /d C:\
dir
```

پایین خروجی `dir` مقدار آزاد را نشان می‌دهد.

```text
fsutil fsinfo volumeinfo C:
```

ممکن است Permission بخواهد. جایگزین GUI: This PC → Properties روی درایو.

اگر Disk پر باشد، حتی فرمان‌های بی‌ربط ممکن است عجیب شکست بخورند (نتوانند Temp بنویسند).

---

## ۱۰.۹ دام رایج

- **فرض اینکه Desktop همیشه `C:\Users\...\Desktop` است.** OneDrive مسیر را عوض می‌کند.
- **`cd C:\folder` وقتی روی `D:` هستید بدون `/d`.**
- **حذف با Wildcard `del *.*` در پوشهٔ غلط.**
- **کپی به‌جای Move و فکر کردن که منبع رفته.**

---

## ۱۰.۱۰ پل به آزمایش‌های روزمره

حالا ابزار دارید برای گشتن در ماشین خودتان. فصل بعد چند فرمان شبکه و سیستم را با همین عادت لایه به لایه اجرا می‌کنید — هنوز بدون عمق Packet.
