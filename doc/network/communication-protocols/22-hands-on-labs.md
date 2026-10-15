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

# ۲۲. آزمایش‌های دست‌به‌کیبورد

**هدف یادگیری:** مفاهیم فصل‌های قبل را با مشاهدهٔ واقعی روی ماشین خودتان محکم کنید.

**پیش‌نیاز:** فصل‌های ۱ تا ۲۱ (حداقل تا ۱۰ برای لاب‌های اول؛ ۱۵ برای لاب gRPC)

**خروجی پایان فصل:** چند آزمایش انجام‌شده با یادداشت شخصی از خروجی‌ها داشته باشید.

**قبلی:** [QUIC و HTTP/3](21-quic-http3-and-modern-stacks.md) | **بعدی:** [واژه‌نامه و چک‌لیست](23-glossary-and-checklists.md)

---

> فرمان‌ها برای ویندوز با PowerShell نوشته شده‌اند؛ معادل لینوکس در پرانتز آمده است. هدف مشاهده است نه محیط Production.

## لاب ۱ — از نام تا Port

**هدف:** تفکیک DNS و Transport.

```powershell
Resolve-DnsName example.com
Test-NetConnection example.com -Port 443
```

(`dig example.com +short` و `nc -vz example.com 443`)

**بپرسید:** اگر DNS موفق و Port ناموفق باشد، مشکل در کدام لایه است؟

## لاب ۲ — دیدن HTTP خام

```powershell
curl.exe -v https://example.com/ -o NUL
```

در خروجی پیدا کنید: DNS/Connect، TLS، خط Status، Headerهای مهم.

**بپرسید:** چند Round-trip قبل از اولین بایت محتوا حس می‌شود؟

## لاب ۳ — Keep-Alive در برابر اتصال تازه

دو بار پشت‌سرهم با یک Client که اتصال را نگه می‌دارد درخواست بزنید، بعد با اجبار اتصال تازه مقایسه کنید (مثلاً فلگهای `curl` مرتبط با تازه‌سازی اتصال).

**بپرسید:** کدام بخش زمان حذف شد: DNS، TCP، TLS، یا App؟

## لاب ۴ — مرز Message روی TCP (فکری/کدی)

در زبان دلخواه دو رشته را پشت‌سرهم روی یک Socket بنویسید و در سمت دیگر با Buffer کوچک بخوانید.

**بپرسید:** آیا تعداد `read` با تعداد `write` یکی شد؟ اگر نه، Framing را چطور اضافه می‌کنید؟

## لاب ۵ — شبیه‌سازی Timeout لایه‌ای

یک سرویس محلی با تأخیر مصنوعی (Sleep) و Client با Timeout کوتاه بسازید.

**بپرسید:** Client خطا داد؛ آیا کار Server همچنان ادامه یافت؟ برای Cancel واقعی چه لازم است؟

## لاب ۶ — gRPC Unary حداقلی

با یک `.proto` خیلی کوچک سرویس `SayHello` بسازید (راهنمای رسمی زبان خودتان). با `grpcurl` یا Client تولیدشده صدا بزنید.

**بپرسید:** روی سیم هنوز HTTP/2 است؟ چطور در Proxy لاگش را می‌بینید؟

## لاب ۷ — WebSocket Echo

یک سرور Echo ساده و یک Client مرورگر/CLI که پیام بفرستد و بگیرد.

**بپرسید:** بعد از Idle طولانی چه می‌شود؟ آیا Ping لازم شد؟

## لاب ۸ — مشاهدهٔ اتصال‌ها

حین لاب‌های قبل:

```powershell
Get-NetTCPConnection -RemotePort 443 | Select-Object -First 20
```

(`ss -tn` روی لینوکس)

**بپرسید:** چند اتصال به یک Host دارید؟ با HTTP/2 چه انتظاری دارید؟

## لاب ۹ — تصمیم معماری روی کاغذ

برای این سه سناریو پشته پیشنهاد دهید و دلیل بنویسید:

1. اپ فروشگاهی عمومی
2. سرویس امتیازدهی داخلی بین شش میکروسرویس
3. ۱۰٬۰۰۰ سنسور دمای کارخانه

با [فصل ۲۰](20-choosing-protocol-decision-framework.md) مقایسه کنید.

## لاب ۱۰ — عیب‌یابی لایه‌ای ساختگی

از یک همکار بخواهید یکی از این‌ها را خراب کند (یا خودتان شبیه‌سازی کنید): DNS غلط، Port بسته‌، Certificate منقضی، Status 503. شما فقط با چک‌لیست فصل ۱۰ پیدا کنید.

---

## نحوهٔ ثبت نتایج

برای هر لاب سه خط بنویسید:

1. چه دیدم؟
2. با کدام مفهوم فصل Match شد؟
3. یک اشتباه احتمالی در تفسیر خروجی؟

**قبلی:** [QUIC و HTTP/3](21-quic-http3-and-modern-stacks.md) | **بعدی:** [واژه‌نامه و چک‌لیست](23-glossary-and-checklists.md)
