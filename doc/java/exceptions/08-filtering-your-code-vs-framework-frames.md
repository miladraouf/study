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

# ۸. فیلتر ذهنی: کد من در برابر Framework و Library

**هدف یادگیری:** فریم‌های Stack را در چند سطل ذهنی بریزید تا ۹۰٪ خطوط را عمداً نادیده بگیرید و روی ۱۰٪ مفید تمرکز کنید.

**پیش‌نیاز:** [فصل ۷](07-hunting-in-noisy-terminal-logs.md)

**خروجی پایان فصل:** روی یک Trace اسپرینگی، سه فریم Application را علامت می‌زنید و بقیه را به‌عنوان نویز کنار می‌گذارید.

---

## ۱. چهار سطل فریم

| سطل | مثال پکیج | رفتار شما |
|-----|-----------|-----------|
| **A — Application** | `com.yourcompany...`، گاهی `com.example...` | اولویت باز کردن |
| **B — Library دامنه** | درایور DB، کلاینت HTTP، Kafka client | وقتی Root Cause آنجاست بخوانید |
| **C — Framework** | `org.springframework...`، `jakarta.servlet...` | معمولاً نویز مسیر |
| **D — JDK / Container** | `java.base/...`، `org.apache.catalina...`، `jdk.internal.reflect...` | تقریباً همیشه نادیده |

هدف: چشم فقط روی سطل A قفل شود؛ B را وقتی پیام Root Cause به آن اشاره دارد بخوانید.

## ۲. الگوهای پکیج که باید «رد» کنید (تا وقتی فرضیه ندارید)

- `org.springframework.*`
- `org.apache.catalina.*` / `tomcat.*`
- `org.hibernate.*` / `org.apache.ibatis.*` (جز برای فهم SQL لایه)
- `net.sf.cglib.*` / `javassist` / `bytebuddy`
- `jdk.internal.reflect` / `sun.reflect` / `java.lang.reflect`
- `$$EnhancerBySpringCGLIB$$` / `$$SpringCGLIB$$` / `$Proxy`

این‌ها می‌گویند «از چه مسیری آمده»؛ به‌ندرت «چرا منطقاً غلط بوده».

## ۳. چطور اولین فریم Application را انتخاب کنیم؟

از **بالای** Trace (یا بالای آخرین Cause) به پایین:

1. اولین خط `at` با پکیج شما → نامزد اصلی.
2. اگر آن خط فقط یک Mapper/Util یک‌خطی است، Caller بعدی Application را هم ببینید.
3. اگر هیچ فریم Application نیست → خطا داخل Library یا فیلتر سراسری؛ پیام و تنظیمات را جدی بگیرید.

## ۴. مثال علامت‌گذاری

```text
org.springframework.web.util.NestedServletException: Request processing failed
	at org.springframework.web.servlet.FrameworkServlet.processRequest(...)          ← C نادیده
Caused by: java.lang.NullPointerException
	at com.acme.order.PricingService.discount(PricingService.java:33)               ← A ★ باز کن
	at com.acme.order.OrderService.place(OrderService.java:51)                      ← A مسیر
	at com.acme.web.OrderController.create(OrderController.java:28)                 ← A ورود API
	at jdk.proxy2.$Proxy158.create(...)                                             ← D نادیده
	at org.springframework.web.method.support.InvocableHandlerMethod.doInvoke(...) ← C نادیده
```

جملهٔ تشخیص: NPE در `PricingService.discount:33` هنگام ایجاد سفارش از `OrderController`.

## ۵. وقتی مقصر «ظاهراً» Framework است

نشانه‌ها:

- پیام: misconfiguration، `NoSuchBeanDefinition`، Mapping تکراری؛
- فریم Application اصلاً در Trace نیست؛
- خطا هنگام Startup نه هنگام Request.

آن وقت فریم‌های Spring معنی‌دار می‌شوند — اما باز هم پیام و Cause را اول بخوانید، نه صد خط Valve.

## ۶. Proxy و کلاس تولیدشده

اگر دیدید:

```text
at com.acme.order.OrderService$$SpringCGLIB$$0.place(...)
```

همان `OrderService` شماست که Proxy شده (Transaction، Cache، …). فایل سورس همان کلاس را باز کنید؛ شماره خط معمولاً به متد واقعی نزدیک است.

## ۷. جدول تصمیم یک‌نگاهی

| چه می‌بینید | چه کار کنید |
|-------------|-------------|
| چند فریم `com.acme` | بالاترینِ meaningful در Cause درست |
| فقط Spring + JDK | Config / Binding / Filter |
| Root در درایور MySQL | SQL، Schema، Constraint؛ بعد Repo شما |
| فقط `$Proxy` | یک فریم پایین/بالا برای اینترفیس واقعی |

## ۸. تمرین

در Trace زیر فقط خطوطی که باید باز شوند را فهرست کنید:

```text
java.lang.IllegalStateException: cannot cancel
	at com.acme.order.Order.cancel(Order.java:80)
	at com.acme.order.OrderService.cancel(OrderService.java:120)
	at com.acme.web.OrderController.cancel(OrderController.java:66)
	at org.springframework.web...
	at org.apache.catalina...
```

پاسخ: `Order.cancel:80` اول؛ سپس در صورت نیاز `OrderService.cancel` برای Context فراخوانی.

## ۹. جمع‌بندی

خواندن Trace یعنی فیلتر کردن. پکیج خودتان ستاره است؛ Framework معمولاً صحنه است نه قاتل. جزئیات نویز اسپرینگ در فصل ۱۱.

---

**قبلی:** [۷. شکار در لاگ](07-hunting-in-noisy-terminal-logs.md) · **بعدی:** [۹. کاتالوگ Exceptionهای رایج](09-common-jdk-exceptions-catalog.md)
