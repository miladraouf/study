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

# ۱۲. هزینهٔ عملیات روی ساختارهای داده

**هدف یادگیری:** هزینهٔ عملیات رایج روی Array/List/Set/Map را در تحلیل پیمایش لحاظ کنید.

**پیش‌نیاز:** [فصل ۱۱ — Time و Space](11-time-vs-space.md)

**خروجی پایان فصل:** دیگر `in` روی List را با `in` روی Set یکی فرض نمی‌کنید.

**قبلی:** [Time در برابر Space](11-time-vs-space.md) | **بعدی:** [تعریف رسمی‌تر Big O](13-formal-big-o.md)

---

## ۱۲.۱ چرا این فصل برای پیمایش حیاتی است؟

حلقه فقط اسکلت است. اگر داخل حلقه عملیاتی با هزینهٔ `O(n)` صدا بزنید، کل الگوریتم ممکن است `O(n²)` شود — حتی با «یک `for`».

فرض‌های این فصل تقریبی و آموزشی‌اند (میانگین/پیاده‌سازی رایج). جزئیات زبان و پیاده‌سازی فرق می‌کند.

## ۱۲.۲ Array / List پویا (مثل Python `list`، Java `ArrayList`)

| عملیات | هزینهٔ رایج | نکته |
|--------|-------------|------|
| دسترسی با اندیس `a[i]` | `O(1)` | دسترسی مستقیم |
| به‌روزرسانی `a[i] = x` | `O(1)` | |
| پیمایش همه | `O(n)` | |
| `append` در انتها | Amortized `O(1)` | گاهی Resize — [فصل ۱۵](15-amortized-and-hidden-costs.md) |
| درج/حذف از وسط | `O(n)` | جابه‌جایی عنصرها |
| جستجو / `x in list` | `O(n)` | Linear Search |
| `list.count(x)` | `O(n)` | یک پیمایش |

## ۱۲.۳ Linked List (اگر با آن کار کنید)

| عملیات | هزینهٔ رایج |
|--------|-------------|
| رفتن به اندیس `i` | `O(n)` |
| درج/حذف وقتی Node را دارید | `O(1)` |
| جستجو | `O(n)` |
| پیمایش کامل | `O(n)` |

پس «لیست» در حرف عامیانه کافی نیست؛ Array-backed با Linked فرق دارد.

## ۱۲.۴ Hash Set / Hash Map (مثل Python `set`/`dict`)

| عملیات | متوسط رایج | Worst گاهی |
|--------|------------|------------|
| `add` / `__setitem__` | `O(1)` | بدتر با Collision/Reorder |
| `x in set` / کلید در map | `O(1)` | بدتر در حالات خصمانه |
| پیمایش همهٔ کلیدها/عنصرها | `O(n)` | |
| فضا | معمولاً `O(n)` | |

در تحلیل روزمره و مصاحبه اغلب Average `O(1)` برای lookup هش را می‌پذیرند؛ برای سیستم‌های حساس Worst را هم بپرسید.

## ۱۲.۵ Tree Set / Sorted Map (اشاره)

عملیات اصلی اغلب `O(log n)` است. اگر به ترتیب مرتب نیاز دارید، این هزینه منطق دارد؛ برای فقط membership، Hash معمولاً متوسط سریع‌تر است.

## ۱۲.۶ مثال: یک حلقه، دو Complexity

**نسخهٔ کند — عضویت روی List**

```python
def unique_keep_order_slow(items):
    result = []
    for x in items:          # n
        if x not in result:  # تا طول result ≤ n → O(n)
            result.append(x)
    return result
```

Time: `O(n²)` در Worst Case.

**نسخهٔ خطی‌تر — عضویت روی Set**

```python
def unique_keep_order(items):
    result = []
    seen = set()
    for x in items:
        if x not in seen:    # متوسط O(1)
            seen.add(x)
            result.append(x)
    return result
```

Time مورد انتظار: `O(n)`، Extra Space: `O(n)`.

## ۱۲.۷ هزینهٔ ساختن ساختار کمکی

ساخت `set(items)` خودش معمولاً Time `O(n)` و Space `O(n)` است. بعداً هر lookup متوسط `O(1)` می‌شود. این پیش‌پرداخت گاهی کل الگوریتم را از `O(n²)` به `O(n)` می‌آورد.

## ۱۲.۸ جدول تصمیم سریع برای Membership

| نیاز | ساختار پیشنهادی foremembership | هزینهٔ چک |
|------|--------------------------------|-----------|
| فقط وجود/عدم | Hash Set | متوسط `O(1)` |
| حفظ ترتیب درج + وجود | Set کمکی + List نتیجه | متوسط `O(1)` برای چک |
| دادهٔ مرتب + جستجو | آرایهٔ مرتب + Binary Search | `O(log n)` بعد از Sort |
| بدون حافظهٔ کمکی | پیمایش روی List | `O(n)` هر بار |

## ۱۲.۹ جمع‌بندی

Complexity پیمایش = (تعداد تکرارها) × (هزینهٔ هر تکرار). نوع Collection هزینهٔ هر تکرار را عوض می‌کند؛ همین تفاوت `O(n)` را از `O(n²)` جدا می‌کند.

---

### خودآزمایی

برای هر عنصر `x` در لیست A، بررسی `x in B`:

1. اگر B یک List باشد؟  
2. اگر اول `B_set = set(B)` بسازید و بعد چک کنید؟

**راهنما:** (۱) `O(n·m)`. (۲) ساخت `O(m)` + حلقه `O(n)` با lookup متوسط `O(1)` → مجموعاً حدود `O(n + m)`.

**بعدی:** [تعریف رسمی‌تر Big O](13-formal-big-o.md)
