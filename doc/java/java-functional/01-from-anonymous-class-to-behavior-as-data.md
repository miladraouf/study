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

# ۱. از Anonymous Class تا مدل ذهنی رفتار به‌عنوان داده

**هدف یادگیری:** بفهمید چرا جاوا به Lambda و Functional Interface نیاز پیدا کرد، و «پاس دادن رفتار» با پاس دادن Object چه فرقی دارد.

**پیش‌نیاز:** Interface، متد، Anonymous Inner Class (کلاس داخلی ناشناس) در حد آشنایی.

**خروجی پایان فصل:** می‌توانید یک Callback قدیمی با Anonymous Class را به شکل مفهومی به Lambda ترجمه کنید و بگویید کدام بخش «داده» است و کدام «رفتار».

---

## ۱. مسئله: کد تکراری برای یک متد

قبل از Java 8، برای پاس دادن یک تکه منطق معمولاً Interface تعریف می‌کردید و با Anonymous Class پیاده‌سازی می‌کردید:

```java
button.addActionListener(new ActionListener() {
    @Override
    public void actionPerformed(ActionEvent e) {
        System.out.println("clicked");
    }
});
```

مشکل این الگو:

- نویز نحوی زیاد برای یک متد؛
- تمرکز خواننده روی `new … @Override` است نه روی منطق واقعی؛
- هر کتابخانه Callback خودش را اختراع می‌کرد (`Runnable`, `Comparator`, `ActionListener`, …) بدون قرارداد نام‌گذاری مشترک برای «ورودی/خروجی/شرط».

## ۲. رفتار به‌عنوان داده (Behavior as Data)

در Functional Programming، تابع را مثل مقدار می‌توان به متغیر نسبت داد، به متد پاس داد، یا برگرداند.

در جاوا این کار **بدون تبدیل زبان به Haskell** انجام شد:

- تایپِ رفتار = یک Functional Interface؛
- مقدارِ رفتار = یک Lambda یا Method Reference که آن Interface را پیاده می‌کند؛
- در Runtime همچنان یک Object دارید که متد SAM را صدا می‌زند — نه یک Function Pointer خام مثل C.

> مدل ذهنی: Lambda «ساحره» نیست؛ کوتاه‌نوشت برای پیاده‌سازی یک Interface تک‌متدی است.

## ۳. مقایسهٔ سه‌گانه

| شکل | چه می‌نویسید | تمرکز خواننده |
|-----|----------------|----------------|
| Anonymous Class | کلاس کامل + `@Override` | ساختار شیء |
| Lambda | `(args) -> body` | منطق |
| Method Reference | `Class::method` | نام متد موجود |

هر سه در نهایت به یک Instance سازگار با Target Type (نوع هدف) تبدیل می‌شوند.

```java
Runnable r1 = new Runnable() {
    @Override public void run() { tick(); }
};
Runnable r2 = () -> tick();
Runnable r3 = this::tick;
```

## ۴. OOP جاوا از بین نرفت

نکات مهم برای جلوگیری از سوءتفاهم:

1. Lambda هنوز داخل Type System شیءگرای جاوا است؛ تایپ آن از Context (بافت) استنباط می‌شود.
2. نمی‌توانید بنویسید `var f = (x) -> x + 1` بدون Target Type مشخص (تا قبل از ویژگی‌های محدود بعدی؛ در عمل به Interface نیاز دارید).
3. State (وضعیت) و Side Effect (اثر جانبی) ممنوع نیستند — فقط باید آگاهانه مدیریت شوند. `Consumer` دقیقاً برای اثر جانبی طراحی شده است.

## ۵. چرا پکیج `java.util.function` مهم شد؟

وقتی همه فقط `Runnable` و `Callable` داشتند، برای «شرط روی T» یا «T → R» تایپ استاندارد نبود. پکیج `java.util.function` این شکاف را پر کرد تا:

- Stream، Optional، `Collection.removeIf`، و APIهای شما یک زبان مشترک داشته باشند؛
- Composition (`andThen`, `and`, …) یک‌بار در JDK پیاده شود؛
- Primitive Specialization برای کاهش Boxing ممکن شود.

جزئیات تایپ‌ها از فصل ۵ به بعد است؛ اینجا فقط جای آن‌ها در معماری را ببینید.

## ۶. آزمایش فکری

برای هر سناریو بگویید «رفتار» چیست و تقریباً چه شکلی از Interface می‌خواهید (هنوز نام دقیق لازم نیست):

1. از لیست فقط سفارش‌های پرداخت‌شده را نگه دارید → شرط روی عنصر.
2. هر سفارش را به DTO تبدیل کنید → ورودی به خروجی.
3. برای هر سفارش ایمیل بفرستید → اثر جانبی، بدون خروجی مفید.
4. یک شناسهٔ یکتا برای Request بسازید → تولید مقدار بدون ورودی.

پاسخ کوتاه: ۱) Predicateگونه، ۲) Functionگونه، ۳) Consumerگونه، ۴) Supplierگونه.

## ۷. جمع‌بندی

- Anonymous Class رفتار را با شیء کامل بیان می‌کرد؛ Lambda همان کار را با تمرکز روی منطق می‌کند.
- در جاوا، رفتار همیشه پشت یک Functional Interface می‌نشیند.
- `java.util.function` واژگان مشترک این رفتارها را استاندارد کرد.

---

**قبلی:** [فهرست مجموعه](00-README.md) · **بعدی:** [۲. Functional Interface](02-functional-interface-sam-and-annotation.md)
