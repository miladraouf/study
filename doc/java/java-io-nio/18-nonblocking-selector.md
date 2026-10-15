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

# ۱۸. Non-blocking I/O، SelectableChannel و Selector

Blocking IO یعنی Thread روی `read`/`accept` می‌خوابد. با هزاران اتصال همزمان، یک Thread per Connection گران است. مدل Selector اجازه می‌دهد یک (یا چند) Thread بفهمد کدام Channel آمادهٔ خواندن، نوشتن، Accept یا Connect است.

**هدف یادگیری:** `configureBlocking(false)`، `SelectionKey` و interestهای `OP_*`، اسکلت حلقهٔ `Selector.select` برای سرور، دلیل نامناسب بودن برای فایل معمولی، و الگوی Attachment را بیاموزید.

**پیش‌نیاز:** [فصل ۱۷ — Memory-Mapped File](17-memory-mapped-files.md) و آشنایی پایه‌ای با Socket از فصل‌های مبانی شبکهٔ ذهنی (Socket به‌عنوان Endpoint).

**خروجی پایان فصل:** اسکلت آموزشی یک Echo Server غیرمسدودکننده را می‌خوانید و می‌توانید جریان Register → Select → Handle را توضیح دهید؛ می‌دانید چرا `FileChannel` در این مدل نیست.

---

## ۱۸.۱ SelectableChannel و حالت غیرمسدود

`SocketChannel`، `ServerSocketChannel`، `DatagramChannel` (و Pipeها در برخی مسیرها) از `SelectableChannel` می‌آیند.

```java
ServerSocketChannel server = ServerSocketChannel.open();
server.bind(new InetSocketAddress(8080));
server.configureBlocking(false);

SocketChannel client = SocketChannel.open();
client.configureBlocking(false);
```

در حالت non-blocking:

- `read` ممکن است ۰ برگرداند (هنوز داده نیست) به‌جای خواب Thread؛
- `write` ممکن است صفر یا کمتر بنویسد؛
- `accept` ممکن است `null` بدهد؛
- `connect` ممکن است فوری تمام نشود → `finishConnect`.

## ۱۸.۲ SelectionKey و Operationها

| Interest | معنی تقریبی |
|----------|-------------|
| `OP_ACCEPT` | سرور آمادهٔ Accept اتصال جدید |
| `OP_CONNECT` | اتصال کلاینت تکمیل‌شدنی است |
| `OP_READ` | داده برای خواندن آماده است (یا EOF) |
| `OP_WRITE` | کانال احتمالاً می‌تواند بنویسد بدون بلاک طولانی |

هر Registration یک `SelectionKey` می‌سازد: رابطهٔ Channel ↔ Selector + interest set + ready set + attachment اختیاری.

```java
SelectionKey key = channel.register(selector, SelectionKey.OP_READ);
key.attach(new ClientState()); // حالت per-connection
ClientState st = (ClientState) key.attachment();
```

Interest را با `key.interestOps(...)` عوض کنید؛ مثلاً وقتی بافر خروجی پر است `OP_WRITE` را روشن کنید و بعد از خالی شدن خاموش.

## ۱۸.۳ اسکلت حلقهٔ سرور (آموزشی)

```java
try (Selector selector = Selector.open();
     ServerSocketChannel server = ServerSocketChannel.open()) {
    server.bind(new InetSocketAddress(8080));
    server.configureBlocking(false);
    server.register(selector, SelectionKey.OP_ACCEPT);

    ByteBuffer buf = ByteBuffer.allocate(1024);

    while (true) {
        selector.select(); // مسدود تا حداقل یک رویداد (یا wakeup)
        Iterator<SelectionKey> it = selector.selectedKeys().iterator();
        while (it.hasNext()) {
            SelectionKey key = it.next();
            it.remove(); // الزامی: وگرنه رویداد تکراری می‌ماند

            if (!key.isValid()) continue;

            if (key.isAcceptable()) {
                ServerSocketChannel ssc = (ServerSocketChannel) key.channel();
                SocketChannel sc = ssc.accept();
                if (sc != null) {
                    sc.configureBlocking(false);
                    sc.register(selector, SelectionKey.OP_READ, ByteBuffer.allocate(1024));
                }
            } else if (key.isReadable()) {
                SocketChannel sc = (SocketChannel) key.channel();
                ByteBuffer b = (ByteBuffer) key.attachment();
                int n = sc.read(b);
                if (n == -1) {
                    key.cancel();
                    sc.close();
                } else if (n > 0) {
                    b.flip();
                    sc.write(b); // آموزشی؛ در واقعیت ممکن است ناقص بنویسد → OP_WRITE
                    b.compact();
                }
            }
        }
    }
}
```

این اسکلت تولید نیست: خطای جزئی، نوشتن ناقص، پروتکل، Timeout، و امنیت ندارد. فقط جریان Selector را نشان می‌دهد.

## ۱۸.۴ چرا برای فایل معمولی نه؟

`FileChannel` در جاوا **قابل Select برای readiness خواندن/نوشتن فایل دیسک به سبک Socket نیست** (در مدل استاندارد NIO). فایل محلی معمولاً همیشه «آماده» فرض می‌شود از دید این API؛ Non-blocking Selector برای Multiplexing شبکه (و موارد مشابه) طراحی شده است. برای فایل بزرگ: Buffering، `transferTo`، Mapping، یا Asynchronous File Channel (فصل ۱۹) را ببینید — نه `Selector` روی فایل معمولی.

## ۱۸.۵ الگوی Attachment

به‌جای `Map<Channel, State>` بیرونی، حالت اتصال را به Key بچسبانید:

```java
final class ClientState {
    final ByteBuffer readBuf = ByteBuffer.allocate(4096);
    final ByteBuffer writeBuf = ByteBuffer.allocate(4096);
    // مرحلهٔ پروتکل، درخواست نیمه‌خوانده، و ...
}
```

مزیت: همراه Key در همان حلقه در دسترس است؛ مراقب باشید Attachment سنگین و بدون پاک‌سازی بعد از `cancel` نماند.

## ۱۸.۶ نکات عملی کوتاه

- همیشه `selectedKeys().remove` کنید.
- بعد از `cancel`، Channel را ببندید تا منبع آزاد شود.
- `select(timeout)` برای بیدار شدن دوره‌ای.
- یک Selector معمولاً با Threadهایی که همان Keyها را همزمان دستکاری می‌کنند حساس است؛ مدل رایج: یک Thread برای select + صف کار، یا طراحی دقیق‌تر.
- برای پروژهٔ واقعی اغلب از Netty/چارچوب بالاتر استفاده می‌شود؛ دانستن این لایه برای Debug و طراحی لازم است.

## ۱۸.۷ دام‌های رایج

1. **فراموش کردن `configureBlocking(false)` قبل از register.**
2. **حذف نکردن از `selectedKeys`.**
3. **فرض تکمیل `write` در یک فراخوانی.**
4. **ثبت `OP_WRITE` دائمی** → حلقهٔ شلوغ CPU (busy loop آماده‌نویسی).
5. **انتظار کار کردن Selector روی FileChannel مثل Socket.**

## ۱۸.۸ تمرین کوتاه

اسکلت بالا را اجرا کنید؛ با `curl` یا کلاینت TCP چند پیام بفرستید؛ سپس عمداً `it.remove()` را حذف کنید و رفتار را ببینید. یک `ClientState` به‌عنوان attachment اضافه کنید که تعداد بایت خوانده‌شده را بشمارد.

---

**قبلی:** [۱۷. Memory-Mapped File و MappedByteBuffer](17-memory-mapped-files.md)  
**بعدی:** [۱۹. Asynchronous Channelها (AIO)](19-asynchronous-channels.md)
