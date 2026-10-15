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

# وب و HTTP: Data URI و Basic Authentication

این فصل Base64 را در مرورگر و HTTP نشان می‌دهد: **Data URI**، **HTTP Basic Authentication**، جاسازی باینری در JSON و محدودیت‌های واقعی وب.

**پیش‌نیاز فصل:** [فصل ۵](05-cli-and-language-apis.md) و [فصل ۷](07-rfc4648-mime-pem-and-url-safe.md).

**خروجی پایان فصل:** یک Data URI می‌سازید، قالب Basic Auth را می‌خوانید، و می‌دانید چرا این‌ها محرمانگی نیستند.

---

**قبلی:** [RFC و گونه‌ها](07-rfc4648-mime-pem-and-url-safe.md) | **بعدی:** [JWT، PEM و Kubernetes](09-jwt-pem-k8s-and-real-world-formats.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [چرا وب به Base64 نیاز دارد](#۲-چرا-وب-به-base64-نیاز-دارد)
3. [Data URI](#۳-data-uri)
4. [HTTP Basic Authentication](#۴-http-basic-authentication)
5. [JSON و XML](#۵-json-و-xml)
6. [HTML، CSS و SVG](#۶-html-css-و-svg)
7. [محدودیت اندازه و کارایی](#۷-محدودیت-اندازه-و-کارایی)
8. [Headerهای دیگر HTTP](#۸-headerهای-دیگر-http)
9. [مثال‌های عملی](#۹-مثالهای-عملی)
10. [خطاهای رایج](#۱۰-خطاهای-رایج)
11. [تمرین](#۱۱-تمرین)
12. [جمع‌بندی](#۱۲-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- ساختار `data:[media-type];base64,...` را بسازید و بخوانید؛
- Header `Authorization: Basic` را به جفت کاربر/رمز برگردانید — و بگویید چرا HTTPS اجباری است؛
- بایت را داخل JSON با Base64 جاسازی کنید؛
- Trade-off حجم Data URI در برابر درخواست فایل جدا را ارزیابی کنید.

## ۲. چرا وب به Base64 نیاز دارد

HTTP و HTML متن‌محور طراحی شده‌اند. جاهایی که بایت خام مستقیم جا نمی‌شود:

- مقدار بعضی Headerها؛
- ویژگی `src` در HTML وقتی فایل جدا نمی‌خواهید؛
- بدنهٔ JSON که فقط متن UTF-8 مجاز است؛
- CSS `url()`.

جایگزین Base64 در وب گاهی خود فایل باینری روی URL جدا (تصویر معمولی) یا `multipart/form-data` است. Base64 وقتی انتخاب می‌شود که باید **همان سند متنی** داده را حمل کند.

## ۳. Data URI

قالب RFC 2397:

```text
data:[<media type>][;base64],<data>
```

مثال کوچک ASCII بدون Base64 (درصدی/خام):

```text
data:text/plain,Hello
```

مثال با Base64:

```text
data:text/plain;base64,SGVsbG8=
```

تصویر:

```text
data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB...
```

نکته‌ها:

- `;base64` باید قبل از کاما باشد؛ بدون آن، داده Percent-encoded فرض می‌شود نه Base64.
- Media Type (نوع رسانه) را درست بنویسید: `image/png`، `image/jpeg`، `image/svg+xml`، `application/pdf`.
- Alphabet معمولاً استاندارد است، نه url-safe. بعضی مرورگرها url-safe را هم می‌پذیرند؛ به آن تکیه نکنید.
- Whitespace در بخش داده گاهی مجاز است؛ برای تولید خودتان تک‌خط بسازید.

ساخت در Python:

```python
import base64, pathlib

png = pathlib.Path("dot.png").read_bytes()
uri = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
```

در HTML:

```html
<img alt="dot" src="data:image/png;base64,iVBORw0KGgo...">
```

کاربرد خوب: آیکون خیلی کوچک، ایمیل HTML، نمونهٔ واحدفایلی.

کاربرد بد: گالری تصاویر بزرگ؛ حجم صفحه و نبود Cache جدا برای هر تصویر.

## ۴. HTTP Basic Authentication

طبق RFC 7617، کلاینت Header زیر را می‌فرستد:

```http
Authorization: Basic <base64>
```

`<base64>` استاندارد است از بایت‌های این رشته:

```text
userid:password
```

جداکننده **اولین** `:` است. نام کاربری نباید `:` داشته باشد؛ رمز عبور می‌تواند داشته باشد.

مثال آموزشی با مقادیر ساختگی:

```text
user:pass  → UTF-8 بایت → Base64 → dXNlcjpwYXNz
```

```http
Authorization: Basic dXNlcjpwYXNz
```

Decode در Python برای فهم قالب (روی دادهٔ آزمایشی خودتان):

```python
import base64
print(base64.b64decode("dXNlcjpwYXNz").decode("utf-8"))
```

آنچه این طرح **نمی‌دهد**:

- محرمانگی: هر hop که Header را ببیند، با Decode به رمز می‌رسد؛
- تمامیت و ضد تکرار؛
- محافظت در HTTP ساده (بدون TLS).

پس Basic Auth فقط روی **HTTPS** و معمولاً برای سناریوهای محدود (API داخلی، ابزار، prototype) قابل دفاع است. جایگزین مدرن: Bearer Token، OAuth، Session Cookie با پرچم‌های امن — خارج از دامنهٔ این مجموعه، اما مرز را بدانید.

Charset پیش‌فرض تاریخی ASCII بود؛ RFC 7617 `UTF-8` را مجاز می‌کند. دو طرف باید توافق کنند. رمز فارسی بدون UTF-8 توافق‌شده خراب می‌شود.

هرگز Basic Auth واقعی را در مستند، Screenshot یا Log عمومی نگذارید. مقادیر این فصل ساختگی‌اند.

## ۵. JSON و XML

JSON رشته را متن UTF-8 می‌داند. بایت تصویر یا Protobuf باید Encode شود:

```json
{
  "filename": "dot.png",
  "content_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+X89QAAAAASUVORK5CYII="
}
```

قرارداد خوب API:

- نام فیلد نوع Encoding را بگوید: `content_base64` نه `content` مبهم؛
- در مستند API: استاندارد، بدون wrap، UTF-8 برای متن؛
- برای دادهٔ خیلی بزرگ: URL دانلود، نه Base64 داخل JSON.

XML مشابه است؛ بعضی طرح‌ها `xs:base64Binary` دارند. نویسه‌های کنترل در XML ممنوع‌اند؛ Base64 راه عبور باینری است.

YAML در Kubernetes همین ایده را با فیلد `data` دارد؛ فصل ۹.

## ۶. HTML، CSS و SVG

CSS:

```css
.icon {
  background-image: url("data:image/svg+xml;base64,PHN2Zy...");
}
```

برای SVG گاهی Data URI **بدون** Base64 و با Percent-encoding خواناتر و کمی کوچک‌تر است، چون SVG خودش متن است. Base64 وقتی SVG نویسه‌های آزاردهنده در URL دارد ساده‌تر است.

در HTML ایمیل، بسیاری از کلاینت‌ها تصویر را به‌صورت CID یا Base64 پیوست می‌کنند نه URL خارجی.

## ۷. محدودیت اندازه و کارایی

- انبساط ۳۳٪ یعنی دانلود بیشتر روی CPU و شبکه؛
- مرورگرها برای طول Data URI سقف دارند (متفاوت؛ گاهی حدود ده‌ها تا صدها کیلوبایت در کلاینت‌های قدیمی، در مدرن‌ها بیشتر)؛
- Data URI معمولاً جدا Cache نمی‌شود؛ با HTML/CSS یکی می‌آید؛
- Decode در JS برای چند مگابایت، Main Thread را بند می‌آورد مگر Worker.

قانون سرانگشتی: آیکون زیر چند کیلوبایت → Data URI محتمل. تصویر محصول → فایل جدا با Cache.

## ۸. Headerهای دیگر HTTP

علاوه بر `Authorization`:

- بعضی APIهای قدیمی توکن را Base64 داخل Header سفارشی می‌گذارند؛
- Cookie مقدار متنی می‌خواهد؛ بایت خام باید Encode شود (اغلب Percent یا Base64url)؛
- `WWW-Authenticate: Basic realm="..."` چالش سرور است، نه خود رمز.

Headerها محدودیت طول دارند (سرور و پروکسی). توکن خیلی طولانی Base64شده ممکن است `431 Request Header Fields Too Large` بسازد.

## ۹. مثال‌های عملی

ساخت Data URI تک‌پیکسل PNG در Python و نوشتن HTML آزمایشی:

```python
import base64, pathlib

png_hex = (
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4"
    "890000000d4944415478da6360000002000154a24f5d0000000049454e44ae426082"
)
png = bytes.fromhex(png_hex)
uri = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
html = f'<img alt="1x1" src="{uri}">'
pathlib.Path("data-uri-demo.html").write_text(html, encoding="utf-8")
```

فایل را در مرورگر باز کنید؛ یک پیکسل باید دیده شود (یا حداقل درخواست شبکه برای تصویر جدا نرود).

خواندن Data URI موجود:

```python
def split_data_uri(uri: str):
    header, data = uri.split(",", 1)
    is_b64 = ";base64" in header.lower()
    media = header[5:].split(";")[0] or "text/plain"
    return media, is_b64, data
```

Basic Auth ساختگی با UTF-8:

```python
import base64
token = base64.b64encode("demo:secret".encode("utf-8")).decode("ascii")
print("Authorization: Basic", token)
```

این مقدار را به سرور واقعی Production نفرستید؛ فقط قالب را تمرین کنید.

## ۱۰. خطاهای رایج

- **فراموش کردن `;base64` در Data URI:** مرورگر داده را متن خام/درصدی می‌خواند و تصویر خراب است.
- **Media Type غلط:** PNG با `image/jpeg` گاهی نمایش می‌شود و گاهی نه؛ ابزارها گیج می‌شوند.
- **Basic Auth روی HTTP ساده:** معادل فرستادن رمز روی کارت پستال است.
- **Log کردن Header Authorization:** حتی روی HTTPS، Log سمت سرور راز را نگه می‌دارد.
- **جاسازی فایل ۱۰ مگابایتی در JSON:** حافظه، لاگ و Gateway را اذیت می‌کند.
- **استفاده از url-safe در Data URI بدون آزمایش مرورگر.**

## ۱۱. تمرین

1. یک فایل SVG خیلی کوچک بسازید؛ یک‌بار Percent-encoding در Data URI و یک‌بار Base64؛ حجم و خوانایی را مقایسه کنید.
2. Data URI فصل را در HTML بگذارید و در Network tab مرورگر مطمئن شوید درخواست جدا برای تصویر نیست.
3. `dXNlcjpwYXNz` را Decode کنید و ساختار `user:pass` را توضیح دهید.
4. یک JSON با فیلد Base64 بنویسید؛ در کلاینت Decode و SHA-256 با فایل اصل مقایسه کنید.
5. بنویسید چرا Basic Auth حتی با Base64 «رمزنگاری» نیست؛ یک جمله برای همکار غیر فنی.

## ۱۲. جمع‌بندی

در وب، Base64 پل بایت به سند متنی است: Data URI تصویر را داخل HTML/CSS می‌گذارد، Basic Auth جفت هویت را داخل Header می‌گذارد، JSON باینری را رشته می‌کند. هیچ‌کدام کلید ندارند. HTTPS، اندازه، Cache و نام‌گذاری فیلد تصمیم‌های مهندسی جدا هستند. قالب‌های JWT و PEM همین ایده را در لایهٔ هویت و گواهی ادامه می‌دهند.

**قبلی:** [RFC و گونه‌ها](07-rfc4648-mime-pem-and-url-safe.md) | **بعدی:** [JWT، PEM و Kubernetes](09-jwt-pem-k8s-and-real-world-formats.md)
