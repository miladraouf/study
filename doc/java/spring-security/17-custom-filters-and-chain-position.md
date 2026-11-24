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

# ۱۷. Filter سفارشی و جای درست در Chain

**هدف یادگیری:** Filter امنیتی سفارشی را در موقعیت درست زنجیره قرار دهید؛ قبل/بعد از Authentication را اشتباه نکنید.

**پیش‌نیاز:** فصل‌های ۳ و ۶.

**خروجی پایان فصل:** با `addFilterBefore/After` یک Filter Correlation یا API-Key را جای درست می‌گذارید.

---

## ۱۷.۱ چرا ترتیب حیاتی است؟

اگر قبل از ساخت Authentication به `SecurityContext` تکیه کنید خالی است. اگر بعد از Authorization بیاید دیر است.

```java
http.addFilterBefore(apiKeyFilter, UsernamePasswordAuthenticationFilter.class);
```

---

## ۱۷.۲ الگوی امن

- کار کم و سریع
- شکست واضح با Status درست
- بدون I/O سنگین در مسیر داغ مگر لازم
- پاک‌سازی ThreadLocal در finally

---

## ۱۷.۳ جمع‌بندی

Filter سفارشی قدرت است؛ جای غلط = حفره یا False Positive. فصل بعد Session پیشرفته.

---

[← قبلی](16-oauth2-resource-server.md) | [فهرست](00-README.md) | [بعدی →](18-session-fixation-concurrency-and-state.md)
