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

# ۱۲. Logging حرفه‌ای Exception: سطح، MDC و Correlation

**هدف یادگیری:** Exception را طوری لاگ کنید که خودتان (و همکارانتان) در ترمینال/سیستم متمرکز، سریع شکار کنید.

**پیش‌نیاز:** [فصل ۴](04-first-contact-printing-and-logging.md) و [فصل ۱۰](10-wrapping-rethrow-and-preserving-cause.md)

**خروجی پایان فصل:** یک مرز لاگ نهایی با Correlation Id طراحی می‌کنید و از لاگ تکراری لایه‌های میانی پرهیز می‌کنید.

---

## ۱. سطح لاگ مناسب

| سطح | برای Exception؟ |
|-----|------------------|
| ERROR | شکست عملیات کسب‌وکاری/سیستمی که نیاز به توجه دارد |
| WARN | Failure قابل‌انتظار که Handle شده (مثلاً Validation ورودی) — اغلب بدون Trace کامل یا با Trace کوتاه |
| INFO | معمولاً خود Exception نه؛ فقط نتیجه |
| DEBUG | جزئیات موقت هنگام توسعه |

قانون: برای Bug و شکست زیرساخت → ERROR + Exception object. برای ورودی بد کاربر → WARN با پیام واضح، نه لزوماً ۵۰ خط Framework.

## ۲. شکل درست فراخوانی

```java
log.error("payment failed orderId={} userId={}", orderId, userId, ex);
```

- Placeholder برای داده؛
- آخرین آرگومان Throwable؛
- شناسه‌های کسب‌وکاری در پیام — بعداً در grep طلایی‌اند.

## ۳. Correlation Id / Trace Id

بدون Id، در لاگ شلوغ نمی‌توانید مرز یک Request را ببینید.

الگوی رایج: Filter در ورودی Id می‌سازد یا از Header می‌خواند و در MDC می‌گذارد:

```java
MDC.put("traceId", traceId);
try {
    chain.doFilter(...);
} finally {
    MDC.clear();
}
```

الگوی لاگ:

```text
2026-09-17 15:01:02 ERROR [traceId=a1b2] c.a.p.PaymentService - payment failed orderId=9
java.util.concurrent.TimeoutException: ...
	at ...
```

در شکار (فصل ۷) اول `traceId` را فیلتر کنید.

## ۴. کجا لاگ کنیم؟ یک‌بار در مرز

پیشنهاد:

| لایه | لاگ Trace کامل؟ |
|------|------------------|
| Repository | معمولاً خیر |
| Service میانی | خیر (مگر مرز Anti-Corruption) |
| ControllerAdvice / Handler سراسری | بله — محل اصلی |
| Client HTTP خروجی | گاهی WARN/ERROR با Context فراخوانی |

اگر هر لایه لاگ کامل بزند، ترمینال «یک عالمه» می‌شود در حالی که یک علت دارید.

## ۵. چه چیزهایی را در پیام نگذارید

- Secret، Token، رمز، داده‌های حساس کارت؛
- کل Body عظیم؛
- Stack دستی با حلقه روی `getStackTrace` وقتی Logger همان کار را می‌کند.

## ۶. ساختار برای سیستم‌های متمرکز (ELK و مشابه)

علاوه بر متن Trace:

- فیلد `traceId`
- فیلد `error.kind` یا نام کلاس Exception
- پیام Root Cause جدا (اگر pipeline اجازه دهد)

این‌ها جست‌وجو را از «اسکرول ترمینال» به «کوئری» تبدیل می‌کنند؛ همان مهارت فصل ۷ روی ابزار بهتر.

## ۷. جمع‌بندی

لاگ خوب نصف Debug است: سطح درست، Throwable کامل، Id همبستگی، یک‌بار در مرز. بقیهٔ مسیر همان خواندن Cause و فریم Application است.

---

**قبلی:** [۱۱. نویز Framework](11-framework-noise-spring-servlet-jdbc-hibernate.md) · **بعدی:** [۱۳. Flood و Retry](13-flood-retry-and-cascading-exceptions.md)
