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

# ۱. پیش‌نیازها: فایل، File Descriptor و مدل بایت از دید OS

**هدف یادگیری:** بفهمید از دید سیستم‌عامل «فایل» چیست، File Descriptor / Handle چه نقشی دارد، و چرا هر خواندن/نوشتن جاوا در نهایت به Syscall و توالی بایت ختم می‌شود.

**پیش‌نیاز:** آشنایی روزمره با ترمینال و مفهوم برنامهٔ در حال اجرا. دانش عمیق OS لازم نیست؛ این فصل همان لایه را می‌سازد.

**خروجی پایان فصل:** بتوانید بگویید Process چگونه به فایل وصل می‌شود، `stdin`/`stdout`/`stderr` چه هستند، Blocking Read یعنی چه، و چرا APIهای `java.io` / `java.nio` فقط Wrapper روی همان قرارداد OS‌اند.

---

## ۱.۱ فایل از دید OS — نه فقط «نام روی دیسک»

از دید سیستم‌عامل، **File (فایل)** یک منبع بایت‌محور است که با یک مسیر یا شناسه قابل ارجاع است. ممکن است روی Disk باشد، یا چیز دیگری که همان قرارداد را رعایت می‌کند:

| منبع | معنی عملی |
|------|-----------|
| Regular File | بایت‌های ذخیره‌شده روی فایل‌سیستم |
| Directory | فهرست نام‌ها و Metadata (خودش «متن برنامه» نیست) |
| Pipe / FIFO | صف بایت بین Processها |
| Socket | Endpoint شبکه با جریان بایت |
| Device Node | دستگاهی که مثل فایل باز می‌شود (مثلاً Console) |

نکتهٔ کلیدی: برنامه معمولاً با **نام مسیر** کار نمی‌کند؛ بعد از `open`، با یک عدد صحیح کوچک به نام **File Descriptor (توصیف‌گر فایل)** حرف می‌زند. روی Windows مفهوم نزدیک **Handle** است؛ در جاوا هر دو پشت همان API پنهان می‌شوند.

## ۱.۲ File Descriptor و جدول بازها

هر Process یک جدول از Descriptorهای باز دارد:

```
FD 0  →  stdin   (ورودی استاندارد)
FD 1  →  stdout  (خروجی استاندارد)
FD 2  →  stderr  (خطای استاندارد)
FD 3+ →  فایل‌ها، Socketها، Pipeها، ...
```

وقتی در جاوا می‌نویسید:

```java
try (InputStream in = new FileInputStream("data.bin")) {
    int b = in.read(); // ممکن است به read(2) یا معادل OS منجر شود
}
```

تقریباً این اتفاق می‌افتد:

1. JVM از OS می‌خواهد فایل را باز کند → یک FD/Handle می‌گیرد.
2. هر `read`/`write` به Syscall (فراخوانی سیستم) ترجمه می‌شود — مگر داده از Buffer کاربر/کتابخانه تأمین شود.
3. در `close`، Descriptor آزاد می‌شود؛ اگر فراموش شود، **Resource Leak (نشت منبع)** می‌سازید.

سقف تعداد FD باز محدود است (`ulimit -n` روی Unix، محدودیت Handle روی Windows). سروری که هزاران فایل/Socket بدون `close` باز کند، با خطای «Too many open files» می‌میرد — نه لزوماً با `OutOfMemoryError`.

## ۱.۳ stdin، stdout، stderr

سه Descriptor اول تقریباً همیشه از قبل بازند:

- **`System.in`** → معمولاً FD 0؛ ورودی کیبورد یا Pipe ورودی.
- **`System.out`** → معمولاً FD 1؛ خروجی عادی برنامه.
- **`System.err`** → معمولاً FD 2؛ پیام خطا/لاگ که از stdout جدا می‌ماند تا با Redirect قاطی نشود.

```java
System.out.println("ok");           // به stdout
System.err.println("something bad"); // به stderr
int c = System.in.read();           // یک بایت از stdin (Blocking)
```

در Shell می‌توانید Redirect کنید: `java App < in.txt > out.txt 2> err.txt`. برنامه همان API را می‌بیند؛ OS جریان‌ها را جابه‌جا کرده است.

## ۱.۴ همه چیز در نهایت توالی بایت است

دیسک، شبکه و Pipe «کاراکتر فارسی» نمی‌فهمند؛ **Byte Sequence (توالی بایت)** جابه‌جا می‌کنند — اعداد ۰ تا ۲۵۵.

- فایل متنی UTF-8 همان بایت‌هاست که انسان به‌عنوان متن تفسیر می‌کند.
- تصویر PNG، کلاس `.class`، و Payload شبکه همگی بایت‌اند.
- مرز «متن در برابر باینری» قرارداد لایهٔ بالاتر است، نه ویژگی فیزیکی فایل.

```java
byte[] header = { (byte) 0x89, 0x50, 0x4E, 0x47 }; // شروع PNG
Files.write(Path.of("x.png"), header); // هنوز فقط بایت نوشته‌اید
```

فصل ۳ توضیح می‌دهد چگونه `Charset` بایت را به `char`/`String` وصل می‌کند. اینجا کافی است بدانید: **لایهٔ OS بایت است.**

## ۱.۵ Blocking Read — چرا برنامه «گیر» می‌کند؟

بیشتر `read`های کلاسیک **Blocking (مسدودکننده)** هستند:

1. برنامه درخواست می‌کند: «تا N بایت بده».
2. اگر داده آماده نباشد (مثلاً هنوز کسی در Pipe ننوشته، یا دیسک کند است)، Thread فراخواننده **منتظر می‌ماند**.
3. وقتی داده رسید یا EOF شد، کنترل برمی‌گردد.

```java
int n = inputStream.read(buf); // ممکن است Thread را متوقف کند
if (n == -1) {
    // EOF: طرف مقابل بسته یا پایان فایل
}
```

مدل Non-blocking و Selector در فصل‌های پیشرفته می‌آید؛ فعلاً بدانید Blocking یعنی «Thread منتظر IO است، نه لزوماً مشغول CPU». برای همین Thread Pool شلوغ با IO سنگین می‌تواند تمام شود.

## ۱.۶ Page Cache در یک نگاه

وقتی فایل را می‌خوانید، OS معمولاً صفحات را در **Page Cache (کش صفحهٔ هسته)** نگه می‌دارد:

```
[برنامه جاوا] ←→ [Buffer کاربر/JVM] ←→ [Syscall] ←→ [Page Cache] ←→ [دیسک]
```

پیامدهای عملی:

- خواندن مجدد همان فایل اغلب سریع‌تر است (از RAM، نه دیسک).
- `write` ممکن است فقط به Cache برود؛ برای دوام واقعی گاهی `force`/`fsync` لازم است (جزئیات در فصل‌های `FileChannel` و Performance).
- اندازه‌گیری «سرعت دیسک» بدون در نظر گرفتن Cache گمراه‌کننده است.

Java IO این لایه را دور نمی‌زند؛ روی آن سوار است.

## ۱.۷ چرا جاوا IO فقط Wrapper است؟

کلاس‌هایی مثل `FileInputStream`، `FileChannel` یا `Files.readAllBytes`:

- قرارداد سطح‌بالا (Exception جاوا، Buffer جاوا، Charset) می‌دهند؛
- در Native Code به `open`/`read`/`write`/`close` (یا Win32 معادل) می‌رسند؛
- Semantics مثل EOF با `-1`، Blocking، و محدودیت FD را از OS به ارث می‌برند.

پس وقتی می‌پرسید «چرا `close` مهم است؟» جواب فقط «چون جاوا گفته» نیست — چون **Descriptor سیستم‌عامل** باید آزاد شود. وقتی می‌پرسید «چرا کند است؟» ممکن است مشکل Buffer کوچک، Syscall زیاد، یا Cache miss باشد — نه فقط «انتخاب کلاس اشتباه».

## ۱.۸ دام‌های رایج این لایه

- فرض اینکه «فایل» همیشه روی دیسک است؛ Socket و Pipe هم File Descriptor می‌گیرند.
- باز کردن مکرر بدون بستن → اتمام سهمیهٔ FD.
- تفسیر بایت به‌عنوان متن بدون Charset (موضوع فصل ۳).
- فکر کردن که `available()` یعنی «کل اندازهٔ فایل» (در فصل ۶ رد می‌شود).
- اندازه‌گیری Performance بدون گرم‌کردن Page Cache.

## ۱.۹ چک‌لیست پیش‌نیاز

- [ ] می‌دانم بعد از `open`، کار با FD/Handle است نه فقط با مسیر.
- [ ] نقش `stdin`/`stdout`/`stderr` را بلدم.
- [ ] می‌پذیرم لایهٔ OS توالی بایت است.
- [ ] Blocking Read را از «کار CPU» جدا می‌کنم.
- [ ] Page Cache را در مدل ذهنی Performance جا داده‌ام.
- [ ] API جاوا را Wrapper روی Syscall می‌بینم، نه جادوی جدا.

---

**قبلی:** [فهرست مجموعه](00-README.md)  
**بعدی:** [۲. نقشهٔ پکیج‌ها: `java.io` در برابر `java.nio` و زیرپکیج‌ها](02-package-map-io-vs-nio.md)
