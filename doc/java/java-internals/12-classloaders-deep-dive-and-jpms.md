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

# ۱۲. ClassLoader عمیق و JPMS

**هدف یادگیری:** سلسله‌مراتب ClassLoader، هویت کلاس (Class ≠ فقط اسم)، و قواعد JPMS را به هم وصل کنید.

**پیش‌نیاز:** [فصل ۱۱](11-bytecode-and-reading-methods-with-javap.md) و [فصل ۷](07-finding-classes-classpath-modules-and-load-errors.md)

**خروجی پایان فصل:** بگویید چرا دو کلاس با یک Binary Name می‌توانند ناسازگار باشند، Delegation را شرح دهید، و `exports`/`requires` را در حد عملی به کار ببرید.

---

## ۱۲.۱ هویت کلاس

یک کلاس در JVM با جفت زیر شناسایی می‌شود:

**Binary Name + ClassLoader تعریف‌کننده**

پس `com.Foo` لودشده با Loader-A با `com.Foo` لودشده با Loader-B **دو تایپ جدا** هستند. Cast بین آن‌ها → `ClassCastException` عجیب. این ریشهٔ بسیاری از دردهای Plugin و Application Server است.

## ۱۲.۲ Delegation مدل کلاسیک (Parent-first)

به‌صورت سنتی:

1. Bootstrap ClassLoader (Native؛ کلاس‌های هسته مثل `Object`)
2. Platform / Extension
3. System / Application ClassLoader (`-cp`)

درخواست Load معمولاً اول به Parent داده می‌شود (جلوگیری از جایگزینی کلاس‌های هسته). برخی محیط‌ها (Servlet container برای وب‌اپ) **child-first** برای کلاس‌های اپ دارند.

## ۱۲.۳ Custom ClassLoader

کاربردها: Plugin، Isolation، Hot Reload، رمزگشایی کلاس در پرواز.

ریسک‌ها:

- نشت Metaspace اگر Loader و کلاس‌هایش GC نشوند
- نقض Delegation و ناامنی
- قفل و Deadlock در بارگذاری موازی (در نسخه‌های قدیمی‌تر دردسر بیشتر بود)

## ۱۲.۴ JPMS — سیستم ماژول

`module-info.java` نمونه:

```java
module com.example.app {
    requires java.sql;
    requires com.example.lib;
    exports com.example.app.api;
}
```

مفاهیم:

- **requires:** وابستگی به ماژول دیگر
- **exports:** کدام Package برای دیگران قابل‌استفادهٔ Compile/Runtime است
- **opens:** Reflection مجاز (برای Frameworkها)
- **provides / uses:** Service Loader قوی‌تر

قوی‌ترین تغییر ذهنی: Encapsulation در سطح Package بین ماژول‌ها — حتی `public` بودن کافی نیست اگر export نشده باشد.

## ۱۲.۵ Unnamed Module و Automatic Module

کد Classpath کلاسیک وارد **Unnamed Module** می‌شود با خوانایی گسترده (سازگاری). JAR روی Module Path بدون `module-info` → Automatic Module. این پل مهاجرت است نه طراحی نهایی ایده‌آل.

## ۱۲.۶ Reflection و `--add-opens`

Frameworkهایی مثل Spring/Hibernate اغلب به Deep Reflection نیاز دارند. در جاوا ۱۶+ محدودیت‌ها سخت‌تر شد؛ گاهی:

```bash
--add-opens java.base/java.lang=ALL-UNNAMED
```

در Production این فلگ‌ها را آگاهانه و مستند اضافه کنید؛ نشانهٔ وابستگی به Encapsulation شکسته است.

## ۱۲.۷ سرویس‌لودر

`ServiceLoader` با فایل‌های `META-INF/services/...` یا بخش `provides` ماژول، پیاده‌سازی را پیدا می‌کند. شکست اینجا اغلب به شکل «پیاده‌سازی پیدا نشد» است نه Compile Error.

## ۱۲.۸ جمع‌بندی میانی تا اینجا

اکنون می‌توانید مسیر کلاس از دیسک تا تایپ Runtime را توضیح دهید و Bytecode را بخوانید. فصل بعد سراغ اثبات نشت حافظه می‌رود.

---

**قبلی:** [۱۱. Bytecode](11-bytecode-and-reading-methods-with-javap.md)  
**بعدی:** [۱۳. نشت حافظه و Heap Dump](13-memory-leaks-heap-dumps-and-common-patterns.md)
