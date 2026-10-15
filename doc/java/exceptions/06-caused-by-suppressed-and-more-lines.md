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

# ۶. زنجیرهٔ Cause، Suppressed و «... N more»

**هدف یادگیری:** وقتی چند بلوک Exception پشت‌سرهم می‌بینید، Root Cause را از Wrapper تشخیص دهید و معنی `Suppressed` و `... N more` را بدانید.

**پیش‌نیاز:** [فصل ۵](05-stack-trace-anatomy-top-to-bottom.md)

**خروجی پایان فصل:** در یک Trace با سه سطح `Caused by`، می‌گویید کدام را اول باید فهمید و کدام فقط ترجمهٔ لایه است.

---

## ۱. Wrapper در برابر Root Cause

الگوی رایج در اپلیکیشن‌های واقعی:

```text
org.springframework.dao.DataIntegrityViolationException: could not execute statement
	at org.springframework.orm.jpa.vendor.HibernateJpaDialect...
	...
Caused by: org.hibernate.exception.ConstraintViolationException: could not execute statement
	at org.hibernate.exception.internal...
	...
Caused by: java.sql.SQLIntegrityConstraintViolationException: Duplicate entry '42' for key 'uk_order_code'
	at com.mysql.cj.jdbc.exceptions...
	...
```

خوانش درست:

| لایه | نقش |
|------|-----|
| بیرونی‌ترین (بالا) | ترجمهٔ Framework برای لایهٔ Application — «چه نوع خطای دامنه‌ای» |
| میانی | پل ORM |
| **آخرین `Caused by`** | **Root Cause** — اغلب دقیق‌ترین پیام (اینجا: Duplicate entry) |

قانون عملی تقریباً همیشه:

> اول **آخرین** `Caused by:` را بخوان؛ بعد برای Context به بالا برگرد.

استثنا: وقتی آخرین Cause یک NPE عمومی داخل Library است و پیام لایهٔ بالا اطلاعات دامنه دارد — هر دو را بخوانید، اما محل باگ را با فریم Application بیابید.

## ۲. چطور Cause ساخته می‌شود؟

```java
try {
    jdbc.insert(order);
} catch (SQLException e) {
    throw new OrderPersistenceException("cannot save order " + order.getId(), e);
}
```

آرگومان دوم (`e`) همان Cause است. اگر فراموش شود:

```java
throw new OrderPersistenceException("cannot save order"); // Cause گم شد!
```

در لاگ فقط پیام مبهم می‌ماند و Duplicate/Timeout دیده نمی‌شود.

## ۳. چند سطح — الگوریتم اسکن

```text
① کل بلوک را از اولین نام Exception تا قبل از لاگ بعدی جدا کنید
② همهٔ خطوطی که با Caused by: شروع می‌شوند را پیدا کنید
③ از آخرین Cause شروع کنید: نوع + پیام
④ فریم Application همان Cause (یا نزدیک‌ترین) را باز کنید
⑤ پیام لایه‌های بالاتر را فقط برای نام API/عملیات بخوانید
```

## ۴. `... N more`

```text
Caused by: java.sql.SQLException: ...
	at com.mysql.cj.jdbc...
	at com.example.repo.OrderRepo.save(OrderRepo.java:55)
	... 48 more
```

معنی: ۴۸ فریم بعدی **عیناً با انتهای Trace سطح بالاتر مشترک است** و برای کوتاهی تکرار نشده. این خطا نیست؛ فشرده‌سازی است.

پس «نقص اطلاعات» نیست — فریم‌های مشترک را از بلوک بالاتر بخوانید.

## ۵. Suppressed Exceptions

```text
java.io.IOException: read failed
	at ...
	Suppressed: java.io.IOException: close failed
		at ...
```

معمولاً از try-with-resources یا اضافه کردن دستی `addSuppressed`. Exception اصلی همان بالاست؛ Suppressed مشکل جانبی (مثلاً بستن منبع) است — نادیده نگیرید، ولی اولی را اولویت بدهید مگر Close باعث فساد State شده باشد.

## ۶. `ExceptionInInitializerError` و دوستان

گاهی خودِ نوع بیرونی گمراه‌کننده است:

```text
java.lang.ExceptionInInitializerError
Caused by: java.lang.IllegalStateException: missing env DB_URL
	at com.example.Config.<clinit>(Config.java:12)
```

Root Cause داخل Cause است؛ `<clinit>` یعنی هنگام لود استاتیک کلاس.

مشابه: `InvocationTargetException` در Reflection — همیشه Cause درونی را باز کنید.

## ۷. نمونهٔ تمرین

```text
com.example.api.ApiException: payment failed
	at com.example.api.PaymentFacade.pay(PaymentFacade.java:20)
	...
Caused by: java.util.concurrent.TimeoutException
	at com.example.bank.BankClient.transfer(BankClient.java:88)
	...
```

سؤال: اول کدام فایل؟  
پاسخ: `BankClient.transfer:88` (Timeout واقعی). سپس بپرسید چرا Facade آن را به `ApiException` ترجمه کرده و آیا Retry/Timeout درست تنظیم شده.

## ۸. جمع‌بندی

زنجیرهٔ Cause داستان کامل است. بیرونی = ترجمه؛ درونی = حقیقت. `... N more` تکرار حذف‌شده است؛ `Suppressed` خطاهای جانبی.

---

**قبلی:** [۵. آناتومی Trace](05-stack-trace-anatomy-top-to-bottom.md) · **بعدی:** [۷. شکار در لاگ شلوغ](07-hunting-in-noisy-terminal-logs.md)
