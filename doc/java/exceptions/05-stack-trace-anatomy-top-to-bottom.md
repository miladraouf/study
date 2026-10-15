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

# ۵. آناتومی Stack Trace: از بالا به پایین چه می‌خوانیم

**هدف یادگیری:** یک Stack Trace را مثل نقشه بخوانید: خط اول نوع و پیام، فریم‌های بالا نقطهٔ پرتاب، فریم‌های پایین نزدیک ورود درخواست.

**پیش‌نیاز:** [فصل ۴](04-first-contact-printing-and-logging.md)

**خروجی پایان فصل:** روی یک Trace نمونه، در کمتر از ۳۰ ثانیه نوع، پیام، فایل و خط مشکوک Application را مشخص می‌کنید.

---

## ۱. یک نمونهٔ کامل با برچسب

```text
java.lang.NullPointerException: Cannot invoke "String.trim()" because "name" is null
	at com.example.order.OrderService.normalize(OrderService.java:47)
	at com.example.order.OrderService.place(OrderService.java:22)
	at com.example.web.OrderController.create(OrderController.java:35)
	at java.base/jdk.internal.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at org.springframework.web.servlet.FrameworkServlet.service(FrameworkServlet.java:885)
	at org.apache.catalina.core.StandardWrapperValve.invoke(StandardWrapperValve.java:167)
```

خواندن لایه به لایه:

| بخش | معنی |
|-----|------|
| `java.lang.NullPointerException` | **نوع** Exception |
| `Cannot invoke "String.trim()" because "name" is null` | **پیام** (از JDK 14+ برای NPE خیلی گویاتر است) |
| خط اولِ `at ...` | **نقطهٔ پرتاب** (جایی که JVM Exception را ساخته/پرتاب کرده) |
| خطوط بعدی `at ...` | Callerها؛ هر چه پایین‌تر، به ورودی برنامه نزدیک‌تر |
| پکیجهای `org.springframework` / `org.apache` | Framework / Container — معمولاً مقصر منطقی نیستند |

## ۲. جهت خواندن: بالا = محل حادثه، پایین = مسیر ورود

بسیاری از تازه‌کارها Trace را از پایین شروع می‌کنند چون «شبیه Call Stack ذهنی‌شان است». در جاوا:

1. **اول خط نوع + پیام** را بخوانید.
2. **اولین فریم‌های Application** را از **بالا** پیدا کنید (فصل ۸).
3. در صورت نیاز پایین بروید تا بفهمید درخواست از کدام Endpoint آمده.

قانون طلایی:

> اولین فریم متعلق به کد شما (نزدیک بالای Trace) معمولاً جایی است که باید فایل را باز کنید — مگر Cause بگوید علت پایین‌تر/درونی‌تر است.

## ۳. اجزای هر خط `at`

```text
at com.example.order.OrderService.normalize(OrderService.java:47)
   |------- package+class -------| |method| |--- file ---| |line|
```

حالت‌های خاص:

| شکل | معنی |
|-----|------|
| `(OrderService.java:47)` | سورس و شماره خط معلوم |
| `(Native Method)` | متد Native؛ داخل JVM/OS |
| `(Unknown Source)` | بدون Debug Info در Class File |
| `(Lambda$.java:12)` / `$$FastClass` | Lambda یا Proxy؛ گاهی خوانایی کمتر |

اگر شماره خط دیدید، در IDE با Ctrl+Click / Navigate بروید همان خط.

## ۴. ترتیب پیشنهادی اسکن یک بلوک (بدون Cause)

```text
① نوع Exception را بلند بخوانید (NPE؟ IAE؟ SQL?)
② پیام را بخوانید؛ واژه‌های کلیدی: null، timeout، duplicate، permission
③ از بالا فریم‌ها را بروید تا به پکیج خودتان برسید
④ همان فایل:خط را باز کنید
⑤ اگر منطق آنجا واضح نبود، یک یا دو فریم Application بالاتر/پایین‌تر را ببینید
⑥ فریم‌های Framework را فعلاً نادیده بگیرید
```

## ۵. مثال کارشده

فرض Trace بالا. فکر شما باید این باشد:

1. نوع: NPE روی `name` هنگام `trim`.
2. پرتاب در `OrderService.normalize:47` — **اول این فایل را باز کن**.
3. فراخوان از `place:22` و `OrderController.create:35` — مسیر درخواست مشخص است.
4. Spring/Catalina را برای علت NPE باز نکن.

سؤال بعدی Debug: `name` از کجا `null` آمده؟ احتمالاً Body درخواست یا Mapping فیلد.

## ۶. دام‌ها

- **باز کردن اولین خط `at` اگر مال JDK باشد:** مثلاً NPE داخل `HashMap.get` — یک فریم پایین‌تر Application را ببینید که چه کلیدی فرستاده.
- **فرض اینکه پایین Trace «مهم‌تر» است:** پایین فقط Context ورود است.
- **نادیده گرفتن پیام:** در JDK جدید پیام NPE نصف مسیر را می‌گوید.

## ۷. تمرین

این Trace را برچسب بزنید (نوع، پیام، اولین فریم Application، Endpoint احتمالی):

```text
java.lang.IllegalArgumentException: amount must be positive
	at com.shop.payment.Money.requirePositive(Money.java:18)
	at com.shop.payment.PaymentService.charge(PaymentService.java:40)
	at com.shop.api.PaymentController.post(PaymentController.java:29)
	at org.springframework.web.method.support.InvocableHandlerMethod.doInvoke(...)
```

پاسخ مورد انتظار: IAE؛ پیام amount؛ باز کردن `Money.java:18` یا Caller در `PaymentService` که مقدار منفی فرستاده؛ Endpoint از `PaymentController.post`.

## ۸. جمع‌بندی

Stack Trace نقشه است نه دیوار متن. نوع → پیام → اولین فریم کد شما از بالا.

---

**قبلی:** [۴. اولین تماس](04-first-contact-printing-and-logging.md) · **بعدی:** [۶. Cause و Suppressed](06-caused-by-suppressed-and-more-lines.md)
