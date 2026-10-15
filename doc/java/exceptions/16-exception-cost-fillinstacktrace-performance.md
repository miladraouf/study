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

# ۱۶. هزینهٔ Exception، fillInStackTrace و دام‌های Performance

**هدف یادگیری:** بفهمید چرا Exception برای مسیر داغ گران است و این موضوع چه ربطی به سیل لاگ دارد — بدون اینکه به بهانهٔ Performance، Cause را حذف کنید.

**پیش‌نیاز:** [فصل ۱۴](14-exception-strategy-across-application-layers.md)

**خروجی پایان فصل:** تشخیص می‌دهید کجا throw زیاد نشانهٔ طراحی بد است و کجا بهینه‌سازی `fillInStackTrace` مجاز است.

---

## ۱. هزینه از کجا می‌آید؟

ساخت بسیاری از Exceptionها شامل `fillInStackTrace()` است: پیمایش Stack و ساخت آرایهٔ فریم‌ها. نسبت به یک `if` یا برگرداندن `Optional` خالی، گران‌تر است — به‌ویژه در حلقهٔ پرتکرار.

هزینهٔ دوم: **لاگ کردن** Trace کامل (I/O، serialization متن).

پس Flood لاگ = هم CPU هم دیسک/شبکه.

## ۲. Exception به‌عنوان کنترل جریان

ضدالگو:

```java
try {
    return map.get(key).f();
} catch (NullPointerException e) {
    return defaultValue;
}
```

یا استفاده از throw برای هر miss در پارسر داغ. نتیجه: ترمینال پر، پروفایل پر از `fillInStackTrace`.

به‌جای آن: چک صریح، `Optional`، کد خطا در مسیر داغ.

## ۳. `fillInStackTrace` سفارشی

بعضی Exceptionهای داخلی Override می‌کنند تا Stack نسازند (مثلاً برخی کنترل جریان در Frameworkها). در لاگ، Trace کوتاه یا گمراه‌کننده می‌بینید.

```java
@Override
public synchronized Throwable fillInStackTrace() {
    return this; // بدون فریم
}
```

فقط وقتی مجاز است که:

- نوع کاملاً داخلی و پرتکرار باشد؛
- هرگز برای Debug Production به‌عنوان تنها سیگنال نباشد؛
- تیم بداند این نوع «بدون Stack» است.

برای خطاهای واقعی کسب‌وکار/زیرساخت، Stack را نکشید.

## ۴. بازاستفاده از نمونهٔ Exception

ساخت یک نمونهٔ استاتیک و پرتاب مکرر همان شیء: Stack ثابت/غلط می‌ماند و Debug را خراب می‌کند. نکنید مگر در موارد بسیار خاص و مستند.

## ۵. تعادل با قابلیت مشاهده

بهینه کردن با حذف لاگ Cause = صرفه‌جویی کاذب. هزینهٔ یک مهندس که دو ساعت در ترمینال شنا می‌کند بیشتر از چند میکروثانیه Stack است — برای مسیر خطا که نادر است.

بهینه کنید: مسیرهای **داغ موفق**؛ نه با کور کردن مسیر خطا.

## ۶. نشانه‌ها در پروفایلر

اگر `Throwable.fillInStackTrace` یا `Logger` مربوط به ERROR درصد بالا گرفته:

1. آیا نرخ خطا واقعاً بالاست؟ (حادثه)
2. یا طراحی throw در مسیر عادی است؟
3. یا Retry/Flood است؟ (فصل ۱۳)

## ۷. جمع‌بندی

Exception برای استثناست. هزینه واقعی را بشناسید؛ به قیمت از دست دادن Root Cause در لاگ، «بهینه» نکنید.

---

**قبلی:** [۱۵. Async](15-exceptions-in-threads-async-completablefuture.md) · **بعدی:** [۱۷. آزمایشگاه و مرجع](17-labs-glossary-and-checklists.md)
