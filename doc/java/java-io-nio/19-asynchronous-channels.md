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

# ۱۹. Asynchronous Channelها (AIO)

**هدف یادگیری:** مدل Asynchronous I/O (ورودی/خروجی ناهم‌زمان) در `java.nio.channels` را بفهمید؛ `AsynchronousFileChannel` و `AsynchronousSocketChannel` را با `CompletionHandler` و `Future` به کار ببرید؛ و بدانید AIO کجا از Selector و Blocking IO بهتر است و کجا نیست.

**پیش‌نیاز:** [فصل ۱۸ — Non-blocking و Selector](18-nonblocking-selector.md)، Buffer در [فصل ۱۴](14-bytebuffer-and-typed-buffers.md)، و بستن منابع در [فصل ۵](05-exceptions-try-with-resources-and-closing.md).

**خروجی پایان فصل:** یک خواندن Asynchronous از فایل با هر دو سبک `Future` و `CompletionHandler` می‌نویسید؛ تفاوت Thread Pool Group، Selector و Blocking را روی کاغذ مقایسه می‌کنید؛ و برای سناریوی «هزاران عملیات فایل هم‌زمان» در برابر «چند Socket پرترافیک» انتخاب درست می‌کنید.

**قبلی:** [فصل ۱۸](18-nonblocking-selector.md) | **بعدی:** [فصل ۲۰ — WatchService و Attribute](20-watchservice-attributes-atomic-ops.md)

---

## ۱۹.۱ مدل ذهنی AIO

در Blocking IO، Thread فراخواننده تا اتمام خواندن/نوشتن منتظر می‌ماند. در Non-blocking + Selector، یک یا چند Thread رویداد Ready بودن Channel را Poll می‌کنند. در **AIO (Asynchronous I/O)**:

1. عملیات را شروع می‌کنید (`read` / `write` / `connect` / `accept`).
2. بلافاصله کنترل به برنامه برمی‌گردد.
3. وقتی کار تمام شد، یا `Future` کامل می‌شود، یا `CompletionHandler` صدا زده می‌شود.

پشت صحنه، JVM و سیستم‌عامل (مثلاً IOCP در Windows، یا مکانیزم‌های مشابه روی سایر پلتفرم‌ها) کار را در Threadهای داخلی پیش می‌برند. شما Threadهای Application را برای انتظار IO قفل نمی‌کنید.

> AIO «جادوی مقیاس بی‌نهایت» نیست؛ هزینهٔ Callback، مدیریت Buffer، و پیچیدگی Lifecycle دارد. انتخاب بر اساس الگوی بار است نه مد روز.

---

## ۱۹.۲ AsynchronousFileChannel

`AsynchronousFileChannel` برای فایل‌هایی است که می‌خواهید چند عملیات هم‌پوشان انجام دهید بدون اینکه هر خواندن یک Thread را بلوکه کند.

```java
Path path = Path.of("data.bin");
try (AsynchronousFileChannel ch = AsynchronousFileChannel.open(
        path, StandardOpenOption.READ)) {
    ByteBuffer buf = ByteBuffer.allocate(8192);
    Future<Integer> fut = ch.read(buf, 0L);
    int n = fut.get(); // بلوکه می‌شود تا نتیجه بیاید
    buf.flip();
    System.out.println("bytes=" + n);
}
```

نکته‌ها:

- موقعیت خواندن/نوشتن با **position** صریح است (مثل `RandomAccessFile` / `FileChannel` موقعیتی)، نه یک Cursor مشترک ساده.
- چند `read`/`write` هم‌زمان روی Positionهای مختلف مجاز است؛ هماهنگی روی یک ناحیهٔ مشترک با شماست.
- Channel را با `try-with-resources` ببندید تا Handle آزاد شود.

---

## ۱۹.۳ CompletionHandler در برابر Future

دو سبک تکمیل:

| سبک | رفتار | مناسب برای |
|------|--------|------------|
| `Future<V>` | شروع عملیات → بعداً `get()` یا Poll | کد خطی، آزمایش، وقتی می‌توانید در نقطهٔ مشخص منتظر بمانید |
| `CompletionHandler<V,A>` | Callback روی `completed` / `failed` | Pipeline رویدادمحور، زنجیرهٔ عملیات بدون Thread منتظر |

```java
Path path = Path.of("data.bin");
AsynchronousFileChannel ch = AsynchronousFileChannel.open(path, StandardOpenOption.READ);
ByteBuffer buf = ByteBuffer.allocate(4096);

ch.read(buf, 0L, buf, new CompletionHandler<Integer, ByteBuffer>() {
    @Override
    public void completed(Integer result, ByteBuffer attachment) {
        attachment.flip();
        System.out.println("read=" + result);
        try { ch.close(); } catch (IOException e) { /* log */ }
    }

    @Override
    public void failed(Throwable exc, ByteBuffer attachment) {
        exc.printStackTrace();
        try { ch.close(); } catch (IOException e) { /* log */ }
    }
});
```

دام مهم: اگر داخل `completed` کار CPUسنگین یا Blocking IO سنگین بگذارید، Threadهای داخلی Group را اشباع می‌کنید و کل AIO کند می‌شود. کار سنگین را به Executor خودتان Offload کنید.

---

## ۱۹.۴ AsynchronousSocketChannel و Server

برای شبکه:

- `AsynchronousServerSocketChannel` — `accept`
- `AsynchronousSocketChannel` — `connect`، `read`، `write`

```java
AsynchronousServerSocketChannel server =
        AsynchronousServerSocketChannel.open().bind(new InetSocketAddress(9090));

server.accept(null, new CompletionHandler<AsynchronousSocketChannel, Void>() {
    @Override
    public void completed(AsynchronousSocketChannel client, Void att) {
        server.accept(null, this); // قبول اتصال بعدی
        ByteBuffer buf = ByteBuffer.allocate(1024);
        client.read(buf, buf, new CompletionHandler<Integer, ByteBuffer>() {
            @Override
            public void completed(Integer n, ByteBuffer b) {
                if (n < 0) {
                    try { client.close(); } catch (IOException ignored) {}
                    return;
                }
                b.flip();
                client.write(b, b, this); // echo ساده؛ در عمل Handler جدا بنویسید
            }
            @Override
            public void failed(Throwable exc, ByteBuffer b) {
                try { client.close(); } catch (IOException ignored) {}
            }
        });
    }
    @Override
    public void failed(Throwable exc, Void att) {
        exc.printStackTrace();
    }
});
```

زنجیرهٔ Callback برای پروتکل واقعی سریع پیچیده می‌شود (State Machine). بسیاری تیم‌ها برای سرور شبکهٔ پرترافیک به Selector یا Framework (Netty و مشابه) متمایل می‌شوند؛ AIO Socket در جاوا وجود دارد ولی «پیش‌فرض صنعتی» برای همهٔ سناریوها نیست.

---

## ۱۹.۵ Thread Pool و AsynchronousChannelGroup

عملیات Asynchronous روی یک **AsynchronousChannelGroup** (گروه Channel ناهم‌زمان) اجرا می‌شوند که به یک `ExecutorService` وصل است.

```java
ExecutorService pool = Executors.newFixedThreadPool(4);
AsynchronousChannelGroup group =
        AsynchronousChannelGroup.withThreadPool(pool);

AsynchronousSocketChannel socket =
        AsynchronousSocketChannel.open(group);
```

- Group پیش‌فرض JVM برای وقتی است که Group صریح نسازید.
- اندازهٔ Pool را با تعداد عملیات هم‌زمان و کار داخل Callback تنظیم کنید؛ خیلی کوچک → صف طولانی؛ خیلی بزرگ → Context Switch.
- هنگام Shutdown: Channelها را ببندید، سپس Group / Executor را با ترتیب درست خاموش کنید تا کار در حال اجرا Hang نکند.

---

## ۱۹.۶ مقایسه: Blocking، Selector، AIO

| معیار | Blocking Stream/Channel | Selector + Non-blocking | AIO |
|--------|-------------------------|-------------------------|-----|
| مدل | یک Thread به‌ازای انتظار | یک Loop روی Ready Events | شروع و Callback/Future |
| پیچیدگی کد | کم | متوسط تا بالا | بالا (Callback hell) |
| فایل چندعملیاتی | Thread زیاد یا صف | Selector روی فایل معمولی مثل Socket نیست | نقطهٔ قوت نسبی |
| سرور هزاران Socket | ضعیف (مگر Thread Pool محدود) | کلاسیک و بالغ | ممکن؛ اغلب Framework ارجح |
| کنترل دقیق | ساده | خوب با SelectionKey | وابسته به Handler و Group |

**چه وقت AIO کمک می‌کند:**

- تعداد زیاد عملیات فایل هم‌زمان (خواندن تکه‌های مختلف، Pipeline پردازش) بدون اشغال یک Thread به‌ازای هر عملیات.
- وقتی می‌خواهید API Future/Callback یکدست با بقیهٔ کد Asynchronous داشته باشید.

**چه وقت معمولاً نه:**

- کپی سادهٔ یک فایل → `Files.copy` یا `FileChannel.transferTo` ساده‌تر و اغلب کافی است.
- سرور شبکهٔ پیچیده → Selector یا Framework اختصاصی معمولاً اکوسیستم و الگوی بالغ‌تری دارد.
- بار کم و کد خطی → Blocking + `try-with-resources` خواناتر است.

---

## ۱۹.۷ دام‌ها و اشتباهات رایج

- فراموش کردن بستن Channel بعد از آخرین Callback → leak Handle.
- استفاده از یک `ByteBuffer` مشترک بین چند عملیات هم‌زمان بدون همگام‌سازی.
- فراخوانی `Future.get()` بلافاصله بعد از شروع روی همان Thread حساس → عملاً دوباره Blocking می‌شوید؛ فایدهٔ AIO از بین می‌رود مگر عمداً بخواهید.
- فرض اینکه ترتیب تکمیل Callbackها همان ترتیب شروع است — لزوماً نیست.
- کار Blocking داخل Handler روی Threadهای Group.
- نادیده گرفتن تفاوت رفتار پلتفرم (جزئیات پیاده‌سازی AIO بین OSها فرق دارد).

---

## ۱۹.۸ جمع‌بندی انتخاب

1. روزمره و ساده → Stream / `Files` / Blocking Channel.
2. هزاران اتصال شبکه با کنترل دقیق → Selector (فصل ۱۸) یا Framework.
3. عملیات فایل ناهم‌زمان زیاد → `AsynchronousFileChannel` را جدی در نظر بگیرید.
4. همیشه Buffer، بستن منبع، و اندازهٔ Group را صریح طراحی کنید.

---

**قبلی:** [۱۸. Non-blocking و Selector](18-nonblocking-selector.md)  
**بعدی:** [۲۰. WatchService، Attribute و عملیات اتمیک](20-watchservice-attributes-atomic-ops.md)
