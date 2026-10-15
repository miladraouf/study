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

# ۱۱. Time در برابر Space

**هدف یادگیری:** پیچیدگی زمان و حافظه را جدا گزارش کنید و Trade-off (مبادله) ساده را ببینید.

**پیش‌نیاز:** [فصل ۱۰ — Caseها](10-best-average-worst-case.md)

**خروجی پایان فصل:** برای یک پیمایش بگویید Time و Extra Space چیست.

**قبلی:** [Best / Average / Worst](10-best-average-worst-case.md) | **بعدی:** [هزینهٔ عملیات Collection](12-collection-operation-costs.md)

---

## ۱۱.۱ دو محور جدا

| محور | سؤال | نماد رایج |
|------|------|-----------|
| Time Complexity | کار/زمان با بزرگ شدن `n` چطور رشد می‌کند؟ | مثلاً Time `O(n)` |
| Space Complexity | حافظه چطور رشد می‌کند؟ | مثلاً Space `O(1)` یا `O(n)` |

یک الگوریتم می‌تواند زمان خطی و فضای ثابت داشته باشد — یا هر دو خطی.

## ۱۱.۲ فضای ورودی در برابر فضای اضافی

معمولاً در تحلیل الگوریتم می‌پرسند:

> علاوه بر خودِ ورودی، چقدر حافظهٔ **اضافی** لازم است؟

مثال:

```python
def max_value(items):
    m = items[0]
    for x in items:
        if x > m:
            m = x
    return m
```

- Time: `O(n)`
- Extra Space: `O(1)` (چند متغیر)
- خودِ `items` از قبل `O(n)` فضا گرفته؛ اغلب آن را جدا حساب می‌کنند

## ۱۱.۳ وقتی فضا را فدای زمان می‌کنیم

پیدا کردن تکراری:

**الف) بدون ساختار کمکی — کندتر**

برای هر عنصر، بقیه را بگرد → Time `O(n²)`، Extra Space `O(1)`.

**ب) با Set دیده شده‌ها — سریع‌تر**

```python
def has_duplicate(items):
    seen = set()
    for x in items:
        if x in seen:
            return True
        seen.add(x)
    return False
```

- Time متوسط/مورد انتظار: `O(n)` (با فرض هزینهٔ تقریباً ثابت عملیات Set)
- Extra Space: `O(n)` در Worst Case

این Trade-off کلاسیک است: حافظه می‌دهید، زمان می‌گیرید.

## ۱۱.۴ کپی کردن Collection

```python
copy = items[:]  # یا list(items)
```

معمولاً Time `O(n)` و Extra Space `O(n)`.

## ۱۱.۵ خروجی هم فضا می‌خواهد

اگر تابع لیست جدیدی به اندازهٔ ورودی برمی‌گرداند، فضای خروجی `O(n)` است. بعضی تحلیل‌ها آن را جدا از «فضای کمکی کاری» می‌شمارند. در جواب‌های دقیق مشخص کنید کدام را می‌گویید.

## ۱۱.۶ قالب گزارش خوب

به‌جای «Complexityاش `O(n)` است» بنویسید:

```text
Time: O(n)
Extra Space: O(1)
```

یا:

```text
Time: O(n)
Extra Space: O(n) برای Set کمکی
```

## ۱۱.۷ جمع‌بندی

Time و Space دو برچسب‌اند. در پیمایش مجموعه‌ها، نسخهٔ «یک گذر با چند متغیر» اغلب `O(n)` زمان و `O(1)` فضای اضافی است؛ نسخهٔ با جدول کمکی ممکن است فضا را بالا ببرد تا زمان یا سادگی بهتر شود.

---

### خودآزمایی

برای ساختن دیکشنری شمارش تکرار کلمات یک لیست `n` کلمه‌ای:

1. Time؟  
2. Extra Space در بدترین حالت؟

**راهنما:** Time معمولاً `O(n)`؛ Space تا `O(n)` اگر همه یکتا باشند (یا بر حسب تعداد کلیدهای متمایز).

**بعدی:** [هزینهٔ عملیات روی ساختارهای داده](12-collection-operation-costs.md)
