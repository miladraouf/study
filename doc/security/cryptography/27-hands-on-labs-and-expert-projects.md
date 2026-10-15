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

# ۲۷. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** با ابزارها و کتابخانه‌های استاندارد، مهارت‌های دفاعی رمزنگاری را دست‌به‌کیبورد تمرین کنید: بازرسی Certificate، Encrypt/Decrypt با AEAD، Hash رمز عبور با Argon2، و Verify صحیح JWT — سپس یک Threat Model + طرح Crypto برای API نمونه طراحی کنید.

**پیش‌نیاز:** فصل‌های ۱–۲۶ به‌ویژه [۹](09-password-hashing-bcrypt-argon2.md)، [۱۵](15-pki-certificates-and-trust-chains.md)، [۱۶](16-tls-how-https-actually-works.md)، [۱۷](17-aead-authenticated-encryption.md)، [۱۸](18-jwt-tokens-and-crypto-pitfalls.md)، [۲۲](22-side-channels-and-constant-time-basics.md)، [۲۳](23-protocol-design-principles.md).

**خروجی پایان فصل:** حداقل پنج Lab را کامل کرده‌اید و یک سند طراحی برای API نمونه دارید که در Review با [فصل ۲۸](28-reference-glossary-and-checklists.md) قابل چک است.

**قبلی:** [فصل ۲۶ — HSM و TPM](26-hsm-tpm-and-hardware-roots-of-trust.md) | **بعدی:** [فصل ۲۸ — واژه‌نامه و چک‌لیست](28-reference-glossary-and-checklists.md)

---

## ۲۷.۰ قوانین ایمنی Lab

این آزمایشگاه‌ها **دفاعی** هستند:

- فقط روی ماشین/کلید/Certificate خودتان یا محیط آموزشی که مالک آنید کار کنید؛
- هیچ Cracking رمز، CTF استخراج کلید، اسکن غیرمجاز، یا دور زدن سیستم دیگران انجام ندهید؛
- هدف: استفادهٔ درست از Library و تشخیص پیکربندی ضعیف در سیستم خودتان.

---

## Lab ۱ — بازرسی Certificate با OpenSSL

**هدف:** فیلدهای یک Certificate را بخوانید و Trust را ذهنی ردگیری کنید.

### گام‌ها

1. Certificate یک سایت متعلق به خودتان، Staging، یا فایل `.pem` آموزشی را آماده کنید.
2. اجرا کنید:

```bash
openssl x509 -in cert.pem -noout -subject -issuer -dates -ext subjectAltName
openssl x509 -in cert.pem -noout -text
```

3. برای اتصال TLS به Host خودتان (جایگزین کنید):

```bash
openssl s_client -connect your-host.example:443 -servername your-host.example </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates
```

### چه چیزی را یادداشت کنید

- Subject و SAN با Hostی که می‌زنید می‌خواند؟
- Not Before / Not After هنوز معتبر است؟
- Issuer کیست؟ آیا زنجیره تا Root شناخته‌شده می‌رسد؟
- Signature Algorithm چیست (مثلاً sha256WithRSAEncryption)؟

### معیار موفقیت

می‌توانید بگویید این Cert برای چه هویت‌هایی صادر شده و چه زمانی Expire می‌شود — بدون ابزار GUI.

---

## Lab ۲ — Encrypt / Decrypt با AES-GCM (Python `cryptography`)

**هدف:** AEAD درست با Nonce یکتا و AAD.

```bash
pip install cryptography
```

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = AESGCM.generate_key(bit_length=256)
aesgcm = AESGCM(key)
nonce = os.urandom(12)  # unique per encryption with this key
aad = b"tenant:42|v1"
plaintext = b"credit-card-placeholder-not-real"

ciphertext = aesgcm.encrypt(nonce, plaintext, aad)
recovered = aesgcm.decrypt(nonce, ciphertext, aad)
assert recovered == plaintext

# Persist: version | key_id | nonce | ciphertext (never lose nonce)
blob = b"v1|" + nonce + b"|" + ciphertext
print("blob_len", len(blob))
```

### تمرین دفاعی

- عمداً یک بایت Ciphertext را تغییر دهید و Confirm کنید `decrypt` خطا می‌دهد (Tamper Detection).
- AAD را عوض کنید و ببینید Verify شکست می‌خورد — یعنی Context Binding کار می‌کند.
- **Nonce را دوباره برای پیام دیگر با همان کلید استفاده نکنید.**

### معیار موفقیت

Round-trip موفق؛ دستکاری تشخیص داده می‌شود؛ فرمت ذخیره‌سازی شامل نسخه و Nonce است.

---

## Lab ۳ — معادل ذهنی / اسکچ Java (AES-GCM)

اگر Stack شما Java است، همان Lab را با API استاندارد پیاده کنید (نام کلاس‌ها بسته به نسخه فرق می‌کند؛ الگو مهم است):

```java
// Pseudocode / sketch — use your JDK's AES-GCM APIs
// key = 32 bytes from KMS or SecureRandom
// iv = 12 bytes unique
// Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
// c.init(Cipher.ENCRYPT_MODE, keySpec, new GCMParameterSpec(128, iv));
// c.updateAAD(aad);
// byte[] ct = c.doFinal(plaintext);
```

### معیار موفقیت

می‌دانید IV، Tag Length، و AAD کجا ست می‌شوند و کلید از کجا می‌آید (نه Hard-code در Source).

---

## Lab ۴ — Password Hash با Argon2

**هدف:** ذخیرهٔ Verify-friendly بدون نگه داشتن Plaintext Password.

```bash
pip install argon2-cffi
```

```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()  # defaults are reasonable starting point
hash_str = ph.hash("correct horse battery staple")

# store hash_str only
try:
    ph.verify(hash_str, "correct horse battery staple")
    print("verify ok")
except VerifyMismatchError:
    print("verify failed")

if ph.check_needs_rehash(hash_str):
    print("rehash on next login with stronger params")
```

### تمرین دفاعی

- رمز غلط بدهید؛ فقط `VerifyMismatchError` ببینید — پیام یکسان به Client بدهید.
- پارامترها را از مستند Library برای Production بخوانید (Memory/Time/Parallelism) و در Runbook بنویسید.
- هرگز SHA-256 alone برای Password در این Lab جایگزین نکنید.

### معیار موفقیت

Hash ذخیره می‌شود؛ Verify درست/غلط کار می‌کند؛ ایدهٔ Rehash هنگام Login را می‌فهمید.

---

## Lab ۵ — HMAC وب‌هوک + Constant-Time Compare

**هدف:** اتصال [فصل ۸](08-mac-hmac-and-integrity-with-key.md) و [۲۲](22-side-channels-and-constant-time-basics.md).

```python
import hmac
import hashlib
import time

SECRET = b"dev-only-secret-change-me"

def sign(body: bytes, ts: str) -> str:
    msg = ts.encode() + b"." + body
    return hmac.new(SECRET, msg, hashlib.sha256).hexdigest()

def verify(body: bytes, ts: str, provided_hex: str, max_skew_sec: int = 300) -> bool:
    now = int(time.time())
    if abs(now - int(ts)) > max_skew_sec:
        return False
    expected = sign(body, ts)
    return hmac.compare_digest(expected, provided_hex)

body = b'{"event":"ping"}'
ts = str(int(time.time()))
sig = sign(body, ts)
assert verify(body, ts, sig)
assert not verify(body, ts, "00" * 32)
```

### معیار موفقیت

از `compare_digest` استفاده کرده‌اید؛ Timestamp برای Replay Window دارید؛ Secret فقط در env/فایل خارج از Git است (در تمرین واقعی).

---

## Lab ۶ — JWT: Verify صحیح (نه Decode alone)

**هدف:** دام `alg=none` و قبول کورکورانهٔ Header را تمرین دفاعی کنید.

```bash
pip install PyJWT cryptography
```

ساخت کلید آزمایشی و Token (فقط روی ماشین خودتان):

```python
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key = private_key.public_key()

token = jwt.encode(
    {"sub": "user-1", "role": "reader"},
    private_key,
    algorithm="RS256",
)

# GOOD: enforce algorithms allow-list
claims = jwt.decode(token, public_key, algorithms=["RS256"])
assert claims["sub"] == "user-1"

# BAD pattern to avoid in apps:
# jwt.decode(token, options={"verify_signature": False})
```

### تمرین دفاعی

- لیست `algorithms` را فقط به آنچه سرور انتظار دارد محدود کنید.
- `exp` / `iss` / `aud` را در Decode واقعی فعال کنید (`options` و پارامترهای PyJWT).
- عمداً Token را با الگوریتم دیگر Sign نکنید تا ببینید Reject می‌شود وقتی Allow-list سخت است.

### معیار موفقیت

Token فقط با Verify امضا و Allow-list الگوریتم پذیرفته می‌شود؛ مسیر بدون Verify را در کد Production نمی‌گذارید.

---

## Lab ۷ — تولید و بازرسی CSR / Self-Signed آموزشی

**هدف:** چرخهٔ کلید نامتقارن را برای PKI داخلی حس کنید (فقط Lab؛ برای Prod از CA معتبر/سازمانی استفاده کنید).

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out lab-key.pem
openssl req -new -key lab-key.pem -out lab.csr -subj "/CN=lab.local"
openssl x509 -req -in lab.csr -signkey lab-key.pem -days 7 -out lab-cert.pem
openssl x509 -in lab-cert.pem -noout -subject -dates
```

کلید را بعد از Lab از Disk پاک کنید یا در پوشهٔ موقت بگذارید؛ Commit نکنید.

### معیار موفقیت

CSR و Cert آموزشی ساخته‌اید و فیلدها را با Lab ۱ می‌خوانید.

---

## Lab ۸ — چک‌لیست خواندن پیکربندی TLS سرویس خودتان

روی Staging خودتان (نه هدف غیرمجاز):

1. نسخهٔ حداقل TLS را در Config پیدا کنید (مثلاً 1.2+).
2. Cipher Suiteهای ضعیف را از Allow-list حذف‌شده ببینید.
3. Certificate Chain کامل است (Leaf + Intermediate)؟
4. HSTS یا Redirect HTTP→HTTPS در لبه فعال است؟
5. نتیجه را با [۱۶](16-tls-how-https-actually-works.md) و [۲۳](23-protocol-design-principles.md) تطبیق دهید.

### معیار موفقیت

یک صفحهٔ یادداشت «وضعیت TLS Staging» با فاصله تا حالت مطلوب دارید.

---

## ۲۷.۱ پروژه‌های Expert (دفاعی)

### پروژه A — Threat Model + Crypto برای API نمونه

API فرضی: «سرویس پروفایل» با Login رمز عبور، دریافت Token، خواندن/نوشتن فیلدهای PII، و Webhook به سیستم Billing.

**تحویل‌دادنی‌ها (سند Markdown یک‌صفحه‌ای تا سه صفحه):**

1. دارایی‌ها: Password، PII، Token، کلید HMAC وب‌هوک، Backup.
2. دشمنان: شبکهٔ عمومی، Insider Read-only روی DB، دزدی Token از Client.
3. کنترل‌ها:
   - Transit: TLS؛
   - Password: Argon2id؛
   - Token: JWT RS256 + `exp` + Allow-list؛
   - PII at Rest: AES-GCM + `key_id` از KMS؛
   - Webhook: HMAC + Timestamp + `compare_digest`؛
   - Fail Closed روی Verify.
4. آنچه عمداً خارج از دامنه است (مثلاً حفاظت در برابر Root روی Host → نیاز احتمالی به HSM).
5. نقشهٔ Versioning برای Blob رمزشده و طرح Rotation.

از چک‌لیست [۲۳](23-protocol-design-principles.md) و [۲۸](28-reference-glossary-and-checklists.md) برای Self-Review استفاده کنید.

### پروژه B — Inventory آمادگی PQC

جدول بسازید: هر استفاده از RSA/ECDH/ECDSA در سیستم فرضی یا واقعی خودتان؛ عمر حساسیت داده؛ آیا Hybrid TLS در Stack شما ممکن است؛ مالک مهاجرت کیست. ارجاع: [۲۴](24-post-quantum-cryptography-intro.md).

### پروژه C — تصمیم HSM در برابر KMS

برای سه کلید (Root CA داخلی، Data Key اپلیکیشن، Disk Encryption لپ‌تاپ Dev) با جدول [۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md) تصمیم بگیرید و یک پاراگراف توجیه بنویسید.

### پروژه D — Code Review دفاعی

یک PR فرضی (یا کد قدیمی خودتان) را با چک‌لیست زیر Review کنید و یافته‌ها را لیست کنید:

- `==` روی Token؟
- `verify_signature: False`؟
- Nonce ثابت؟
- Secret در Git؟
- CBC بدون MAC؟
- پیام خطای Auth Enumeration؟

---

## ۲۷.۲ ترتیب پیشنهادی انجام

```text
Lab1 Cert → Lab7 CSR → Lab8 TLS config
Lab2/3 AEAD → Lab5 HMAC
Lab4 Argon2 → Lab6 JWT
پروژه A (سند طراحی) → B/C/D به اختیار
```

## ۲۷.۳ جمع‌بندی

مهارت Expert در این مجموعه یعنی **ترکیب درست ابزارهای استاندارد و مستند کردن Threat Model**، نه شکستن سیستم‌ها. بعد از Labها، مرجع فشردهٔ [فصل ۲۸](28-reference-glossary-and-checklists.md) را کنار دست بگذارید.

---

**قبلی:** [فصل ۲۶ — HSM و TPM](26-hsm-tpm-and-hardware-roots-of-trust.md) | **بعدی:** [فصل ۲۸ — واژه‌نامه و چک‌لیست](28-reference-glossary-and-checklists.md)
