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

# ۱۷. آزمایشگاه عملی، واژه‌نامه و چک‌لیست‌های روزمره

**هدف یادگیری:** مهارت فصل‌های ۵–۸ را با تمرین تثبیت کنید و یک مرجع جیبی برای لحظهٔ حادثه داشته باشید.

**پیش‌نیاز:** ترجیحاً کل مجموعه؛ حداقل فصل‌های ۵ تا ۸ و ۱۳.

**خروجی پایان فصل:** سه آزمایش را انجام داده‌اید و چک‌لیست شکار را بدون نگاه به متن اجرا می‌کنید.

---

## ۱. آزمایشگاه

### آزمایش A — NPE ساده

کد:

```java
public class LabA {
    static String trim(String s) { return s.trim(); }
    public static void main(String[] args) {
        trim(null);
    }
}
```

کارها:

1. اجرا کنید و Trace را در ترمینال ببینید.
2. نوع، پیام، فایل:خط را بنویسید.
3. بدون Debugger بگویید کدام آرگومان null بوده.

### آزمایش B — زنجیرهٔ Cause

```java
public class LabB {
    static void low() throws Exception {
        throw new java.sql.SQLException("Duplicate entry '1' for key 'uk'");
    }
    static void mid() {
        try { low(); }
        catch (Exception e) {
            throw new IllegalStateException("persist failed", e);
        }
    }
    public static void main(String[] args) {
        try { mid(); }
        catch (Exception e) {
            e.printStackTrace();
        }
    }
}
```

کارها:

1. آخرین `Caused by` را علامت بزنید.
2. جملهٔ تشخیص یک‌خطی بنویسید.
3. عمداً Cause را از سازنده حذف کنید، دوباره اجرا کنید، تفاوت را ببینید.

### آزمایش C — شکار در نویز

خروجی زیر را در یک فایل بگذارید (با چند خط INFO جعلی قبل و بعد) و الگوریتم فصل ۷ را اجرا کنید:

```text
INFO started
INFO handling request traceId=t-9
ERROR com.acme.web.ApiException: save failed
	at com.acme.web.OrderController.create(OrderController.java:30)
	at org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1)
Caused by: java.lang.IllegalArgumentException: amount must be positive
	at com.acme.order.Money.requirePositive(Money.java:12)
	at com.acme.order.OrderService.place(OrderService.java:22)
	... 20 more
INFO request done
```

پاسخ مورد انتظار: Root = IAE amount؛ فایل اول `Money.java:12` یا Caller در `OrderService.place`؛ Controller فقط Context ورود.

### آزمایش D (اختیاری) — Retry Flood

یک حلقهٔ ۳ باره با catch و `printStackTrace` روی همان خطا بسازید؛ تمرین کنید فقط یک بلوک را برای تحلیل نگه دارید.

---

## ۲. واژه‌نامه فشرده

| واژه | معنی |
|------|------|
| Exception | سیگنال شکست قابل‌گزارش در Call Stack |
| Stack Trace | فهرست فریم‌های فراخوانی تا نقطهٔ پرتاب |
| Frame | یک خط `at Class.method(file:line)` |
| Root Cause | عمیق‌ترین/آخرین علت meaningfully در زنجیره |
| Cause / `Caused by` | Exception درونی که Wrap شده |
| Suppressed | خطای جانبی الصاق‌شده (اغلب TWR) |
| Wrapping | پرتاب نوع جدید با نگه داشتن Cause |
| Swallowing | گرفتن خطا بدون لاگ/پرتاب مجدد مفید |
| Uncaught | هیچ catch مناسبی در Thread نبوده |
| Correlation Id | شناسهٔ همبستگی برای فیلتر یک Request |
| Flood | تکرار زیاد یک خطا در لاگ |
| Cascade | خطاهای ثانویه بعد از یک شکست اولیه |
| Checked / Unchecked | اجباری بودن handle در کامپایلر |
| MDC | Context لاگ Thread-local |

---

## ۳. چک‌لیست جیبی شکار در ترمینال

1. بازه / `traceId` را محدود کن.
2. آخرین بلوک Trace مرتبط را جدا کن.
3. نوع + پیام بیرونی را فقط برچسب بزن.
4. به **آخرین** `Caused by` برو.
5. اولین فریم پکیج خودت را از بالا علامت بزن.
6. جملهٔ تشخیص یک‌خطی بنویس.
7. تکرار Retry را یکی کن.
8. فایل:خط را در IDE باز کن.
9. اگر Async است: نام Thread و Cause داخل `CompletionException` را چک کن.
10. تازه Breakpoint بگذار.

---

## ۴. چک‌لیست کد قبل از Merge

- [ ] Cause در Wrap حفظ شده؟
- [ ] لاگ با `log.error("...", e)` نه فقط message؟
- [ ] Trace کامل فقط در مرز نهایی؟
- [ ] Exception برای مسیر داغ عادی استفاده نشده؟
- [ ] به کلاینت Stack/SQL خام نمی‌دهیم؟
- [ ] MDC در Threadهای فرزند propagate می‌شود؟

---

## ۵. مسیر مرور سریع بر اساس نیاز

| نیاز | فصل‌ها |
|------|--------|
| همین الان ترمینال شلوغ است | ۷، ۸، ۶، ۱۳ |
| نمی‌فهمم Cause چیست | ۵، ۶ |
| پروژه Spring / DB | ۸، ۱۱، ۹ |
| دارم Exception طراحی می‌کنم | ۱۰، ۱۲، ۱۴ |
| خطای پس‌زمینه گم می‌شود | ۱۵ |
| لاگ ERROR منفجر شده | ۱۳، ۱۶ |

---

## ۶. جمع‌بندی مجموعه

مسلط شدن به Exception یعنی مسلط شدن به **خواندن نقشهٔ شکست**: نوع، پیام، Cause، فریم Application، و مقاومت در برابر نویز. از آزمایش‌ها برای ساختن عضلهٔ اسکن استفاده کنید؛ چک‌لیست را کنار ترمینال بگذارید.

---

**قبلی:** [۱۶. هزینه](16-exception-cost-fillinstacktrace-performance.md) · **بازگشت به فهرست:** [00-README](00-README.md)
