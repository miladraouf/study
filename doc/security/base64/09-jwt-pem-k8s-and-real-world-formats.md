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

# JWT، گواهی PEM، Kubernetes و قالب‌های واقعی

این فصل Base64 را در قالب‌هایی نشان می‌دهد که هر روز در Production دیده می‌شوند: **JWT**، **PEM**، **Kubernetes Secret**، و اشاره‌ای به Git و ابزارهای مشابه.

**پیش‌نیاز فصل:** [فصل ۷](07-rfc4648-mime-pem-and-url-safe.md) و [فصل ۸](08-web-http-data-uri-and-basic-auth.md).

**خروجی پایان فصل:** Header و Payload یک JWT آزمایشی را می‌خوانید، بدنهٔ PEM را جدا می‌کنید، و Secret کوبرنتیز را رمز نمی‌پندارید.

---

**قبلی:** [وب و HTTP](08-web-http-data-uri-and-basic-auth.md) | **بعدی:** [اشتباهات تعامل‌پذیری](10-interop-mistakes-charset-and-padding.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [JWT: سه بخش، دو Encoding، یک امضا](#۲-jwt-سه-بخش-دو-encoding-یک-امضا)
3. [خواندن Header و Payload](#۳-خواندن-header-و-payload)
4. [PEM و گواهی](#۴-pem-و-گواهی)
5. [Kubernetes Secret](#۵-kubernetes-secret)
6. [Git، Docker و فایل‌های `.env` اشتباه](#۶-git-docker-و-فایلهای-env-اشتباه)
7. [جدول قالب‌ها](#۷-جدول-قالبها)
8. [مثال‌های عملی](#۸-مثالهای-عملی)
9. [خطاهای رایج](#۹-خطاهای-رایج)
10. [تمرین](#۱۰-تمرین)
11. [جمع‌بندی](#۱۱-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- سه قسمت JWT را جدا کنید و بگویید کدام Base64url است و کدام Cryptography؛
- BEGIN/END را از بدنهٔ Base64 جدا کنید؛
- YAML فیلد `data` کوبرنتیز را Decode کنید و سطح حفاظت را توصیف کنید؛
- در Code Review، «Secret Base64شده» را از Secret رمزشده تشخیص دهید.

## ۲. JWT: سه بخش، دو Encoding، یک امضا

**JWT (JSON Web Token)** طبق RFC 7519 معمولاً این شکل را دارد:

```text
header.payload.signature
```

هر بخش با `.` جدا می‌شود.

- **Header** و **Payload**: JSON هستند، سپس **Base64url بدون Padding**.
- **Signature**: خروجی عملیات رمزنگاری (HMAC یا امضای نامتقارن) است که آن هم Base64url شده تا متنی شود.

پس JWT «توکن Base64» نیست. JWT JSON + امضا است که برای حمل در HTTP با Base64url بسته‌بندی شده.

نمونهٔ ساختاری (مقادیر ساختگی آموزشی):

```text
eyJhbGciOiJub25lIn0.eyJ1c2VyIjoiZGVtbyJ9.
```

خواندن Header/Payload برای اشکال‌زدایی مجاز و رایج است؛ ساختن Signature جعلی یا دور زدن تأیید امضا موضوع این مجموعه نیست و نباید در سیستم واقعی انجام شود.

امنیت JWT از **تأیید Signature با کلید درست** می‌آید، نه از ناخوانا بودن. Payload برای هر کسی که Token را دارد خواناست — مگر JWE که Encryption جداگانه است و خارج از دامنهٔ جزئی این فصل.

## ۳. خواندن Header و Payload

الگو:

1. روی `.` split کنید؛ باید سه بخش باشد (JWT فشردهٔ رایج).
2. بخش ۰ و ۱ را Base64url Decode کنید.
3. بایت را UTF-8 فرض کنید و JSON پارس کنید.
4. بخش ۲ را به‌عنوان بایت امضا بگذارید؛ بدون کلید، «درست بودن» آن را ادعا نکنید.

Python:

```python
import base64, json

def b64url_decode(s: str) -> bytes:
    s += "=" * ((4 - len(s) % 4) % 4)
    return base64.urlsafe_b64decode(s.encode("ascii"))

def peek_jwt(token: str):
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("expected three parts")
    header = json.loads(b64url_decode(parts[0]))
    payload = json.loads(b64url_decode(parts[1]))
    return header, payload, parts[2]
```

آنچه معمولاً در Header می‌بینید: `alg`، `typ`. آنچه در Payload می‌بینید: `sub`، `exp`، `iat`، ادعاهای سفارشی.

نکتهٔ امنیتی دفاعی:

- `exp` را در کلاینت به‌تنهایی منبع اعتماد نکنید؛ سرور باید Signature و زمان را بررسی کند؛
- وجود فیلد در Payload یعنی ادعا، نه حقیقت، تا وقتی امضا معتبر است؛
- Token را در Log و URL query نگذارید.

اگر Decode بخش اول با `+/` انجام شود، اغلب خطا می‌گیرید چون JWT `-` و `_` دارد.

## ۴. PEM و گواهی

PEM لایهٔ متن روی DER (بایت ASN.1) است:

```text
JSON/متن نیست؛ بایت DER → Base64 استاندارد با خطوط ۶۴ → Header
```

خواندن بدنه:

```python
import base64, pathlib, re

pem = pathlib.Path("sample.crt").read_text(encoding="ascii")
blocks = re.findall(
    r"-----BEGIN ([A-Z0-9 ]+)-----([^-]+)-----END \1-----",
    pem,
)
for label, body in blocks:
    der = base64.b64decode(body.encode("ascii"), validate=True)
    print(label, len(der), "bytes")
```

`openssl x509 -in sample.crt -inform PEM -noout -subject` همان DER را برای انسان ترجمه می‌کند. OpenSSL Decode Base64 را پنهان انجام می‌دهد.

انواع Label رایج:

| Label | معمولاً چیست |
|---|---|
| `CERTIFICATE` | گواهی X.509 |
| `CERTIFICATE REQUEST` | CSR |
| `PRIVATE KEY` | کلید PKCS#8 |
| `RSA PRIVATE KEY` | کلید PKCS#1 |
| `PUBLIC KEY` | کلید عمومی |

Private Key فایل PEM اگر بدون Encryption داخلی (Passphrase) باشد، فقط Base64 روی بایت کلید است. هر کسی فایل را دارد، کلید را دارد. Encryption کلید با Passphrase لایهٔ جدا داخل DER/PEM است، نه خود Base64.

## ۵. Kubernetes Secret

مانیفست رایج:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: demo
type: Opaque
data:
  username: ZGVtbw==
  password: c2VjcmV0
```

مقادیر فیلد `data` **Base64 استاندارد** هستند. `kubectl apply` آن‌ها را به‌صورت بایت در API ذخیره می‌کند.

```python
import base64
print(base64.b64decode("ZGVtbw=="))      # b'demo'
print(base64.b64decode("c2VjcmV0"))      # b'secret'
```

`stringData` در مانیفست متن خام می‌پذیرد و API هنگام ذخیره Base64 می‌کند. نتیجه یکی است.

سطح حفاظت واقعی:

- بدون Encryption at Rest تنظیم‌شده در API Server، داده در etcd به‌شکل قابل Decode است؛
- RBAC مشخص می‌کند چه کسی Secret را `get` کند؛ هر `get` مقدار را می‌دهد؛
- Manifest را در Git گذاشتن یعنی راز را در Git گذاشتن، ولو Base64.

کوبرنتیز جدیدتر Encryption at Rest را دارد؛ آن یک پیکربندی جدا است. دیدن `data: c2VjcmV0` به‌تنهایی یعنی Encoding، نه «Secret رمزشده».

برای انسان، `kubectl get secret demo -o yaml` همان Base64 را نشان می‌دهد. Decode آموزشی:

```bash
kubectl get secret demo -o jsonpath="{.data.username}" | python -c "import sys,base64; print(base64.b64decode(sys.stdin.read()).decode())"
```

این فرمان را فقط روی Secret آزمایشی در خوشهٔ غیرتولیدی اجرا کنید.

## ۶. Git، Docker و فایل‌های `.env` اشتباه

الگوهای تکراری:

- گذاشتن `PRIVATE KEY` PEM در مخزن «چون متن است»؛
- نوشتن `.env` با `PASSWORD=c2VjcmV0` و تصور پنهان‌سازی؛
- Build-arg داکر که Token Base64شده را در لایهٔ Image می‌پزد؛ `docker history` آن را نشان می‌دهد؛
- GitHub Action که Secret را Echo می‌کند؛ GitHub ممکن است ماسک کند، Base64 معادل ماسک نیست.

`git` خودش برای محتوای باینری نیازی به Base64 ندارد؛ Git بایت را ذخیره می‌کند. Base64 وقتی وارد Git می‌شود که انسان یا ابزار متنی‌اش کرده باشد.

## ۷. جدول قالب‌ها

| قالب | Alphabet | Padding | Wrap | آیا راز است؟ |
|---|---|---|---|---|
| JWT header/payload | url-safe | خیر | خیر | خیر؛ ادعاهای خوانا |
| JWT signature | url-safe | خیر | خیر | بایت MAC/امضا؛ هنوز Encoding |
| PEM | استاندارد | بله | ۶۴ | بستگی به Label و Passphrase |
| K8s `data` | استاندارد | بله | خیر | Encoding؛ حفاظت از RBAC/etcd |
| Data URI | استاندارد | بله | خیر | معمولاً خیر |
| Basic Auth | استاندارد | بله | خیر | راز در متن Encodeشده |

## ۸. مثال‌های عملی

JWT آموزشی خودساخته **بدون امضای واقعی** فقط برای تمرین Decode (سه بخش با بخش سوم خالی یا ساختگی). در Production چنین توکنی را نپذیرید.

ساخت Payload و Header برای دیدن Encode:

```python
import base64, json

def b64url(obj) -> str:
    raw = json.dumps(obj, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")

header = b64url({"alg": "none", "typ": "JWT"})
payload = b64url({"user": "demo", "role": "reader"})
print(f"{header}.{payload}.")
```

`alg: none` را به‌عنوان قالب آموزشی می‌بینید، نه به‌عنوان روش احراز هویت. سرور باید الگوریتم را از فهرست مجاز سمت سرور بخواند، نه کورکورانه از Header.

Decode Secret YAML بدون خوشه:

```python
import base64
values = {"username": "ZGVtbw==", "password": "c2VjcmV0"}
for k, v in values.items():
    print(k, base64.b64decode(v).decode("utf-8"))
```

## ۹. خطاهای رایج

- **«JWT رمز شده چون شبیه چرت است»:** Header را Decode کنید؛ JSON خوانا می‌بینید.
- **پارس JWT با split روی `.` و Decode استاندارد.**
- **کپی PEM شامل خط BEGIN داخل تابع Decode.**
- **Commit کردن Secret کوبرنتیز با این توجیه که Base64 است.**
- **مقایسهٔ دو JWT با چشم:** Signature عوض می‌شود حتی اگر Payload یکی باشد و کلید فرق کند؛ برای مقایسهٔ ادعاها Payload را Decode کنید نه رشتهٔ کامل.

## ۱۰. تمرین

1. یک JWT نمونه از محیط آزمایش (یا ساختهٔ خودتان) بردارید؛ Header را Decode و `alg` را بخوانید.
2. Payload را بخوانید؛ سه ادعا را نام ببرید و بگویید بدون تأیید Signature کدام را نباید باور کرد.
3. یک فایل PEM آزمایشی باز کنید؛ تعداد خطوط بدنه و طول هر خط را بشمارید.
4. YAML Secret ساختگی بنویسید؛ مقادیر را Decode کنید.
5. در یک Code Review فرضی، سه نشانه بنویسید که نویسنده Encoding را با Encryption عوضی گرفته است.

## ۱۱. جمع‌بندی

قالب‌های واقعی Base64 را داخل قرارداد بزرگ‌تری می‌گذارند: JWT برای JSON و امضا، PEM برای DER، Kubernetes برای بایت در YAML. در هر سه، خوانا نبودن ظاهری فریب است. اول پروفایل Encode را تشخیص دهید، بعد بپرسید کدام لایه — اگر لایه‌ای هست — واقعاً رمزنگاری یا کنترل دسترسی می‌دهد.

**قبلی:** [وب و HTTP](08-web-http-data-uri-and-basic-auth.md) | **بعدی:** [اشتباهات تعامل‌پذیری](10-interop-mistakes-charset-and-padding.md)
