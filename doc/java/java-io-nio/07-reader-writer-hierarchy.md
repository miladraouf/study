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

# ۷. سلسله‌مراتب Reader و Writer

**هدف یادگیری:** سلسله‌مراتب کاراکتری `Reader` / `Writer` را بشناسید، تفاوتش با Stream بایتی را بگویید، و برای متن با Charset (کدگذاری) صریح و Buffering درست انتخاب کنید.

**پیش‌نیاز:** [فصل ۶ — سلسله‌مراتب InputStream و OutputStream](06-inputstream-outputstream-hierarchy.md)؛ مفهوم Charset از [فصل ۳](03-bytes-vs-characters-and-charset.md).

**خروجی پایان فصل:** برای فایل متنی، `BufferedReader`/`BufferedWriter` یا Bridgeهای `InputStreamReader`/`OutputStreamWriter` را با Charset صریح می‌نویسید؛ می‌دانید `FileReader`/`FileWriter` قدیمی چه دامی دارند و `lines()` را کجا به کار ببرید.

---

## ۷.۱ Reader/Writer در برابر Stream

| لایه | واحد | مثال |
|------|------|------|
| بایت | `byte` | `InputStream` / `OutputStream` |
| کاراکتر | `char` (UTF-16 در جاوا) | `Reader` / `Writer` |

`Reader` و `Writer` برای **متن** طراحی شده‌اند. زیر پوست، هنوز بایت از دیسک/شبکه می‌آید؛ Charset بین بایت و `char` می‌نشیند. اگر داده تصویر، ZIP یا پروتکل باینری است، به Stream/Channel بروید — نه Reader.

```java
// اشتباه رایج: فایل باینری را با Reader خواندن
try (Reader r = new FileReader("image.png")) { /* فساد داده */ }
```

## ۷.۲ FileReader و FileWriter — دام Charset

نسخه‌های قدیمی `FileReader`/`FileWriter` از **Charset پیش‌فرض JVM** استفاده می‌کردند (روی Windows قدیمی اغلب یک Code Page محلی). نتیجه: فایلی که روی یک ماشین UTF-8 است روی ماشین دیگر خرابه خوانده می‌شود.

از جاوا ۱۱ سازنده‌هایی با `Charset` اضافه شد؛ باز هم در کد جدید ترجیح با Bridge صریح است:

```java
Path path = Path.of("notes.txt");
try (Reader r = Files.newBufferedReader(path, StandardCharsets.UTF_8);
     Writer w = Files.newBufferedWriter(path.resolveSibling("out.txt"),
             StandardCharsets.UTF_8)) {
    // ...
}
```

اگر مجبور به `FileReader` هستید، حداقل Charset را بدهید:

```java
try (Reader r = new FileReader("a.txt", StandardCharsets.UTF_8)) {
    int ch;
    while ((ch = r.read()) != -1) {
        // یک char در هر بار — معمولاً کند؛ Buffer کنید
    }
}
```

## ۷.۳ InputStreamReader و OutputStreamWriter (Bridge)

این دو کلاس **پل** بین بایت و کاراکترند: یک `InputStream`/`OutputStream` می‌گیرند و با Charset Decode/Encode می‌کنند.

```java
try (InputStream in = new FileInputStream("data.txt");
     Reader r = new InputStreamReader(in, StandardCharsets.UTF_8);
     BufferedReader br = new BufferedReader(r)) {
    String line;
    while ((line = br.readLine()) != null) {
        System.out.println(line);
    }
}
```

نوشتن:

```java
try (OutputStream out = new FileOutputStream("out.txt");
     Writer w = new OutputStreamWriter(out, StandardCharsets.UTF_8);
     BufferedWriter bw = new BufferedWriter(w)) {
    bw.write("سلام، دنیا");
    bw.newLine();
}
```

قانون: **Charset را همیشه صریح بنویسید** (`UTF_8`، نه تکیه به Default).

## ۷.۴ BufferedReader و BufferedWriter

خواندن کاراکتربه‌کاراکتر بدون Buffer یعنی Syscall (فراخوانی سیستم) زیاد. `BufferedReader` یک بافر داخلی دارد و `readLine()` برای متن خط‌به‌خط ایده‌آل است.

```java
try (BufferedReader br = new BufferedReader(
        new InputStreamReader(
                new FileInputStream("log.txt"), StandardCharsets.UTF_8),
        8192)) { // اندازه بافر اختیاری
    String line;
    while ((line = br.readLine()) != null) {
        process(line);
    }
}
```

`BufferedWriter` قبل از بستن یا `flush` ممکن است داده را نگه دارد؛ در `try-with-resources` با بستن درست، Flush انجام می‌شود — ولی اگر بلافاصله طرف دیگر باید ببیند، `flush()` بزنید.

## ۷.۵ CharArrayReader / CharArrayWriter و StringReader / StringWriter

برای کار روی متن در حافظه (تست، Template، Parsing بدون فایل):

```java
String src = "line1\nline2\n";
try (BufferedReader br = new BufferedReader(new StringReader(src))) {
    assert "line1".equals(br.readLine());
}

CharArrayWriter caw = new CharArrayWriter();
caw.write("buffer-me");
char[] chars = caw.toCharArray();

StringWriter sw = new StringWriter();
sw.write("جمع‌آوری خروجی");
String result = sw.toString();
```

کاربرد رایج: Capture خروجی یک متد که `Writer` می‌گیرد، بدون لمس دیسک.

## ۷.۶ PrintWriter

`PrintWriter` متدهای `print` / `println` / `printf` دارد و Exception را به‌صورت پیش‌فرض **قورت می‌دهد** (باید `checkError()` بزنید). برای لاگ و خروجی متنی راحت است؛ برای پروتکل حساس به خطا، مراقب باشید.

```java
try (PrintWriter pw = new PrintWriter(
        new OutputStreamWriter(
                new FileOutputStream("report.txt"), StandardCharsets.UTF_8),
        true)) { // autoFlush روی println
    pw.println("header");
    pw.printf(Locale.ROOT, "count=%d%n", 42);
}
```

مقایسهٔ عمیق‌تر با `PrintStream` در [فصل ۹](09-buffering-filters-and-printing.md).

## ۷.۷ `lines()` و Stream API

از جاوا ۸، `BufferedReader.lines()` یک `Stream<String>` می‌دهد:

```java
try (BufferedReader br = Files.newBufferedReader(Path.of("big.txt"),
        StandardCharsets.UTF_8)) {
    long errors = br.lines()
            .filter(l -> l.contains("ERROR"))
            .count();
}
```

نکته‌ها:

- Stream را باید با بستن Reader تمام کنید؛ معمولاً همان `try-with-resources` روی Reader کافی است.
- برای فایل خیلی بزرگ، `lines()` هنوز خط‌به‌خط می‌خواند — کل فایل را در حافظه نمی‌ریزد مگر Collect کنید.
- از جاوا ۱۱: `Files.readString` / `writeString` برای فایل‌های کوچک مناسب‌اند ([فصل ۱۰](10-nio2-path-and-files-everyday.md)).

## ۷.۸ چه وقت کدام را انتخاب کنیم؟

| سناریو | انتخاب پیشنهادی |
|--------|------------------|
| فایل متنی روزمره | `Files.newBufferedReader/Writer` + UTF-8 |
| بایت‌استریم از شبکه + متن | `InputStreamReader` / `OutputStreamWriter` + Buffer |
| خروجی فرمت‌دار / لاگ | `PrintWriter` (با آگاهی از خطا) |
| تست واحد بدون فایل | `StringReader` / `StringWriter` |
| داده باینری | Stream / Channel — نه Reader |
| فایل کوچک یک‌جا | `Files.readString` / `writeString` |

## ۷.۹ دام‌های رایج

- استفاده از `FileReader` بدون Charset روی محیط‌های چندزبانه.
- فراموش کردن `BufferedReader` و خواندن `read()` تکی روی فایل بزرگ.
- فرض اینکه `readLine()` جداکنندهٔ خط را برمی‌گرداند — برنمی‌گرداند.
- بستن فقط `BufferedReader` و فرض اینکه Stream زیرین بسته نمی‌شود — در زنجیرهٔ استاندارد، بستن بیرونی معمولاً درونی را می‌بندد؛ خودتان زنجیره را با try-with-resources بسازید.
- Encoding اشتباه: فایل UTF-8 را با `ISO_8859_1` خواندن → mojibake (متن به‌هم‌ریخته).

---

**قبلی:** [۶. سلسله‌مراتب InputStream و OutputStream](06-inputstream-outputstream-hierarchy.md)  
**بعدی:** [۸. API کلاسیک File و محدودیت‌هایش](08-classic-file-api-and-limits.md)
