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

# ۸. Exception در مسیر Request

**هدف یادگیری:** ببینید Exception (استثنا) از نقطهٔ پرتاب تا Response خطا چه چرخه‌ای طی می‌کند؛ چه چیزی Rollback می‌شود؛ و چطور Stack Trace را در حضور Framework بخوانید.

**پیش‌نیاز:** فصل ۲. عمق مدل Exception → [exceptions](../exceptions/00-README.md).

**خروجی پایان فصل:** برای یک خطا در Service می‌گویید آیا Transaction Rollback می‌شود، کدام Advice/Filter ممکن است آن را ببیند، و چه Statusی منطقی است.

---

## ۸.۱ پرتاب تا Catch — چرخهٔ پایه

```text
throw داخل متد
  → باز شدن Stack Frameها تا یک catch مناسب
  → یا رسیدن به مرز Thread (uncaught)
```

در وب، Uncaught معمولاً به Error Handling سرور/فریم‌ورک می‌رسد نه به Crash کل JVM (مگر Errorهای مهلک).

---

## ۸.۲ مسیر در Spring MVC

سناریوی رایج:

```text
Controller/Service پرتاب می‌کند
  → DispatcherServlet خطا را می‌گیرد
  → @ExceptionHandler / @ControllerAdvice
  → ساخت ResponseEntity خطا (JSON)
  → Status مناسب (400/404/409/500)
```

اگر خطا در Filter قبل از Servlet رخ دهد، ممکن است به `@ControllerAdvice` نرسد و توسط مکانیزم خطای Container/Security مدیریت شود.

---

## ۸.۳ Checked در برابر Unchecked در بک‌اند

| نوع | رفتار عملی روزمره |
|-----|-------------------|
| Unchecked (`RuntimeException`) | رایج در دامنه؛ نیاز به declare ندارد |
| Checked | در APIهای قدیمی I/O؛ اغلب Wrap به Unchecked در مرز Service |

قرارداد تیم مهم‌تر از تعصب زبانی است: خطاهای کسب‌وکار قابل انتظار (مثلاً موجودی کافی نیست) بهتر است Type مشخص داشته باشند نه پیام رشته‌ای مبهم.

---

## ۸.۴ Exception و Transaction

با Spring:

- به‌طور پیش‌فرض، Runtime Exception از متد `@Transactional` → Rollback
- Checked Exception → معمولاً Commit مگر `rollbackFor` تنظیم شود

```java
@Transactional
public void pay(OrderId id) {
    // اگر RuntimeException پرتاب شود، تغییرات DB Rollback می‌شوند
}
```

چرخه: Proxy قبل از متد BEGIN می‌کند؛ بعد از Exception به‌جای Commit، Rollback و Recycle Connection.

جزئیات: [java-persistence](../java-persistence/00-README.md) و فصل ۲۰.

---

## ۸.۵ خواندن Stack Trace روی مسیر Request

از پایین به بالا (یا برعکس، بسته به عادت) قاب‌ها را جدا کنید:

1. قاب‌های کد شما (`...service...`, `...controller...`)
2. قاب‌های Spring Proxy / CGLIB
3. قاب‌های Servlet / Tomcat
4. Cause تو در تو (`Caused by`) — اغلب Root Cause اینجاست

نویز Framework را حذف ذهنی کنید؛ راهنما در [exceptions](../exceptions/00-README.md).

---

## ۸.۶ قرارداد خطای API

یک خطای خوب برای Client:

- Status معنادار
- کد خطای پایدار (نه فقط متن آزاد)
- بدون نشت جزئیات داخلی (SQL، مسیر فایل، Stack)

لاگ سمت سرور باید Correlation Id داشته باشد (فصل ۱۷) تا همان خطا در Log پیدا شود.

---

## ۸.۷ جمع‌بندی

Exception فقط «پرش از متد» نیست؛ روی Transaction، Connection، Security Context و شکل Response اثر می‌گذارد. همیشه بپرسید: **بعد از این throw، چه چیزی Rollback/Close/Clear می‌شود؟**

فصل بعد مسیر Source تا Artifact را می‌بندد تا بدانید آنچه در Production اجرا می‌شود از کجا آمده است.

---

[← قبلی](07-annotations-and-reflection-compile-to-runtime.md) | [فهرست](00-README.md) | [بعدی →](09-from-source-to-runnable-artifact.md)
