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

# ۱۷. HTTP، HTTPS و باز کردن یک Website

**هدف یادگیری:** URL را تکه کنید؛ تفاوت HTTP و HTTPS را در لایهٔ Trust بفهمید؛ و مسیر کلی مرورگر را از کلیک تا پیکسل، بدون افسانه، شرح دهید.

**پیش‌نیاز:** [فصل ۱۶ — TCP و NAT](16-tcp-udp-ports-sockets-and-nat.md)

**خروجی پایان فصل:** برای `https://example.com/` می‌گویید Scheme، Host، Path، Port پیش‌فرض چیست؛ Status Code را از وصل نشدن TCP جدا می‌کنید؛ و نقش Certificate را در حد اعتماد می‌گویید.

**قبلی:** [فصل ۱۶](16-tcp-udp-ports-sockets-and-nat.md) | **بعدی:** [فصل ۱۸ — مسیر ping و curl](18-end-to-end-ping-curl-and-cmd.md)

---

## ۱۷.۱ URL یک آدرس Application است

مثال:

```text
https://example.com:443/index.html
```

| قطعه | معنی |
|------|------|
| `https` | Scheme: پروتکل + پیش‌فرض امنیت و پورت |
| `example.com` | Host برای DNS |
| `443` | Port؛ در HTTPS معمولاً حذف‌شده چون پیش‌فرض است |
| `/index.html` | Path روی Server |

مرورگر Host را Resolve می‌کند نه کل URL را. Path داخل HTTP Request بعد از اتصال می‌رود.

---

## ۱۷.۲ HTTP پیام متنی/باینری روی TCP

**HTTP** قرارداد Request/Response است.

Request حداقلی مفهومی:

```text
GET / HTTP/1.1
Host: example.com
```

Response:

```text
HTTP/1.1 200 OK
Content-Type: text/html
...
```

متدهای رایج: `GET` (خواندن)، `POST` (ارسال بدنه). این دوره API طراحی نمی‌کند؛ فقط می‌فهمید مرورگر GET می‌زند.

HTTP/2 و HTTP/3 جزئیات Framing و UDP/QUIC دارند. مدل ذهنی شما: **هنوز Request و Response است**؛ حمل‌کننده عوض می‌شود. برای CMD، `curl -I` اغلب HTTP/1.1 یا 2 نشان می‌دهد.

---

## ۱۷.۳ Status Code را با شبکه قاطی نکنید

| کد | معنی لایهٔ Application |
|----|------------------------|
| 200 | موفق |
| 301/302 | Redirect به URL دیگر |
| 404 | منبع نیست |
| 500 | خطای سرور |

اگر صفحه 404 شد، TCP و TLS موفق بوده‌اند. «سایت نیست» غلط است؛ «این Path نیست» درست‌تر است.

اگر اصلاً Status نیاید: DNS، TCP، TLS، یا قطع مسیر — قبل از HTTP.

---

## ۱۷.۴ HTTPS = HTTP روی TLS

**TLS** کانال را رمز و تا حدی اصالت Server را با Certificate چک می‌کند:

1. TCP وصل می‌شود؛
2. Handshake TLS: نسخه، Cipher، Certificate؛
3. کلاینت زنجیره را تا یک **CA** مورد اعتماد سیستم/مرورگر می‌سنجد؛
4. نام Certificate باید با Host بخواند؛
5. کلید جلسه ساخته می‌شود؛ HTTP داخل رمز می‌رود.

قفل مرورگر یعنی «تا این سرور (طبق اعتماد CA) رمز شده» نه «سایت اخلاقی یا خالی از فیشینگ است». فیشینگ هم می‌تواند HTTPS داشته باشد.

جزئیات تهدید در [فصل ۲۴](24-security-privileges-firewall-and-trust.md). ساخت Certificate جعلی و Bypass عمداً آموزش داده نمی‌شود.

---

## ۱۷.۵ مسیر مرورگر از کلیک تا صفحه

1. کاربر URL یا لینک را می‌زند.
2. اگر Scheme نبود، مرورگر حدس می‌زند (اغلب HTTPS).
3. DNS برای Host.
4. اتصال TCP (یا QUIC برای HTTP/3) به IP:Port.
5. TLS اگر HTTPS.
6. HTTP Request؛ شاید چند ده Request برای CSS، تصویر، Script.
7. رندر HTML؛ اجرای JavaScript؛ کشیدن پیکسل.

CMD با `curl` فقط قدم‌های ۳–۶ را برای یک URL می‌بیند؛ رندر ندارد.

---

## ۱۷.۶ Cookie، Session، Cache (حد لازم)

Server ممکن است `Set-Cookie` بفرستد تا درخواست بعدی هویت جلسه داشته باشد. Cache مرورگر ممکن است اصلاً به شبکه نرود. برای آزمایش «رفتار شبکه»، در مرورگر Hard Refresh یا از `curl` استفاده کنید که Cache مرورگر ندارد.

---

## ۱۷.۷ CDN و اینکه IP «همان شرکت» نیست

`example.com` ممکن است از لبهٔ CDN نزدیک شما سرو شود. IP مال Cloudflare/Akamai باشد نه دفتر اصلی سایت. از نظر شما فرقی در مدل ندارد: باز هم DNS → TCP → TLS → HTTP. معماری در [فصل ۲۳](23-internet-architecture-isp-bgp-and-cdn.md).

---

## ۱۷.۸ آزمایش با curl

```text
curl -I https://example.com
```

به دنبال:

```text
HTTP/1.1 200 OK
```

یا `HTTP/2 200`. Headerهایی مثل `server`، `content-type`.

مقایسه:

```text
curl -I http://example.com
```

ممکن است 301 به HTTPS بدهد. این موفقیت لایهٔ HTTP است روی پورت ۸۰.

اگر Certificate مشکل داشته باشد `curl` خطا می‌دهد و صفحه در مرورگر هشدار. آن خطا لایهٔ TLS است.

---

## ۱۷.۹ دام رایج

- **HTTP را با HTML یکی دانستن.** HTML محتواست؛ HTTP حمل‌کننده است.
- **قفل سبز را تضمین امنیت کامل دانستن.**
- **Timeout را 404 دانستن.**
- **یک Request دانستن کل صفحه.** یک صفحهٔ مدرن ده‌ها اتصال/درخواست است.

---

## ۱۷.۱۰ پل به جمع‌بندی میانی

حالا قطعه‌ها را دارید. فصل بعد همان سؤال اول شما را با دو فرمان جمع می‌کند: از Enter در CMD تا ICMP، و از Enter تا HTTPS.
