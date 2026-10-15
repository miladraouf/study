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

# ۴. اولین تماس عملی: چاپ، لاگ و تفاوت printStackTrace با Logger

**هدف یادگیری:** بفهمید Exception چطور به ترمینال می‌رسد و چرا شکل لاگ در IDE، Spring Boot و `System.err` فرق می‌کند.

**پیش‌نیاز:** [فصل ۳](03-language-tools-try-catch-finally-twr.md)

**خروجی پایان فصل:** یک Exception را هم با `printStackTrace` و هم با Logger ثبت می‌کنید و می‌دانید در Production کدام درست است.

---

## ۱. Uncaught: وقتی کسی catch نمی‌کند

اگر Exception از تمام `catch`ها رد شود:

- برای Thread اصلی: JVM معمولاً Trace را روی `System.err` چاپ می‌کند و برنامه تمام می‌شود؛
- برای Thread پس‌زمینه: به `UncaughtExceptionHandler` می‌رود (پیش‌فرض: چاپ روی err).

شکل تقریبی:

```text
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.length()" because "s" is null
	at com.example.Demo.main(Demo.java:12)
```

عبارت `Exception in thread "..."` یعنی Uncaught بوده؛ هنوز هم همان قوانین خواندن Trace اعمال می‌شود.

## ۲. e.printStackTrace()

```java
} catch (Exception e) {
    e.printStackTrace(); // معمولاً به System.err
}
```

مزیت: سریع در تمرین کنسولی.  
مشکل در سرویس واقعی:

- با STDOUT قاطی می‌شود؛
- Timestamp / Correlation Id ندارد؛
- سطح Log (ERROR/WARN) ندارد؛
- Aggregation (جمع‌آوری لاگ) سخت می‌شود.

## ۳. Logger درست

با SLF4J:

```java
} catch (Exception e) {
    log.error("Failed to place order orderId={}", orderId, e);
}
```

نکتهٔ حیاتی: **خودِ Exception را به‌عنوان آخرین آرگومان** بدهید تا Stack Trace به لاگ وصل شود. اگر فقط `e.getMessage()` بنویسید، نقشهٔ مسیر را دور ریخته‌اید.

اشتباه رایج:

```java
log.error("failed: " + e);           // فقط toString؛ بدون frames
log.error("failed: {}", e.getMessage()); // بدتر؛ بدون نوع کامل و Trace
```

## ۴. toString در برابر پیام در برابر Trace کامل

| فراخوانی | چه می‌دهد |
|----------|-----------|
| `e.getMessage()` | فقط پیام (ممکن است `null` باشد) |
| `e.toString()` | `ClassName: message` |
| `log.error("...", e)` | پیام + کل Stack + Causeها |

برای شکار مشکل در ترمینال، همیشه به **بلوک کامل Trace** نیاز دارید؛ یک خط پیام کافی نیست.

## ۵. چرا گاهی «یک عالمه لاگ» می‌بینید؟

دلایل رایج:

1. یک درخواست → یک Exception → Trace پنجاه‌خطی (طبیعی است).
2. Framework همان خطا را چند بار لاگ می‌کند (Filter + Advice + ErrorController).
3. Retry پنج‌باره → پنج Trace یکسان.
4. چند Thread همزمان fail می‌شوند.
5. Cause زنجیره‌ای → چند بخش `Caused by` که شبیه تکرار به نظر می‌رسد.

فصل ۷ ترتیب اسکن را برای این نویز مشخص می‌کند.

## ۶. تمرین دست‌به‌کیبورد

```java
public class Boom {
    public static void main(String[] args) {
        try {
            String s = null;
            System.out.println(s.length());
        } catch (Exception e) {
            System.out.println("--- getMessage ---");
            System.out.println(e.getMessage());
            System.out.println("--- toString ---");
            System.out.println(e.toString());
            System.out.println("--- printStackTrace ---");
            e.printStackTrace();
        }
    }
}
```

خروجی سه بخش را با هم مقایسه کنید؛ ببینید بدون Trace چقدر اطلاعات کم دارید.

## ۷. جمع‌بندی

ترمینال فقط کانال نمایش است. کیفیت اطلاعات به این بستگی دارد که Exception با Trace کامل لاگ شده باشد. از اینجا به بعد فرض می‌کنیم یک بلوک Trace کامل جلوی شماست.

---

**قبلی:** [۳. ابزار زبان](03-language-tools-try-catch-finally-twr.md) · **بعدی:** [۵. آناتومی Stack Trace](05-stack-trace-anatomy-top-to-bottom.md)
