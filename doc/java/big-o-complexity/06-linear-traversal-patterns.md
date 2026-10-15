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

# ۶. الگوهای پیمایش خطی

**هدف یادگیری:** الگوهای روزمرهٔ یک‌گذری و چندگذری روی Collection را سریع به‌عنوان `O(n)` بشناسید.

**پیش‌نیاز:** [فصل ۵ — حذف ثابت‌ها](05-constants-vanish-o3n-equals-on.md)

**خروجی پایان فصل:** برای کدهای رایج map/filter/sum/search خطی برچسب درست بزنید.

**قبلی:** [چرا `O(3n)` همان `O(n)` است؟](05-constants-vanish-o3n-equals-on.md) | **بعدی:** [حلقه‌های تو در تو](07-nested-and-combined-loops.md)

---

## ۶.۱ الگوی پایه: یک گذر کامل

هر بار که باید «همهٔ عنصرها را ببینی» و روی هر کدام کار ثابت انجام دهی، نامزد `O(n)` هستی.

مثال‌ها:

- جمع، میانگین، min/max
- ساخت لیست جدید با تبدیل هر عنصر (map)
- فیلتر کردن با بررسی ثابت روی هر عنصر
- کپی کردن Collection
- شمارش شرطی (`count` با شرط ساده)

## ۶.۲ جستجوی خطی (Linear Search)

```python
def contains(items, target):
    for x in items:
        if x == target:
            return True
    return False
```

- Worst Case: `O(n)`
- Best Case: `O(1)` اگر همان اول پیدا شود

در گفتار معمولی می‌گویند «جستجوی خطی `O(n)` است» و منظور Worst Case است.

## ۶.۳ چند گذر جدا، همان کلاس

الگوهای متداول که هنوز `O(n)` می‌مانند:

```text
validate همه → transform همه → aggregate همه
```

یا:

```text
sum(nums) + min(nums) + max(nums)
```

جمع هزینه‌ها: `n + n + n = 3n` → `O(n)`.

اگر هر گذر I/O سنگین دارد، از نظر مهندسی ادغام کنید؛ از نظر Big O کلاس یکی است. یادآوری: [فصل ۵](05-constants-vanish-o3n-equals-on.md).

## ۶.۴ Dual Pointer / یک گذر هوشمند

گاهی با یک پیمایش خطی مسئله‌ای را حل می‌کنید که در نگاه اول دو حلقه می‌طلبید:

```python
def two_sum_sorted(sorted_nums, target):
    left, right = 0, len(sorted_nums) - 1
    while left < right:
        s = sorted_nums[left] + sorted_nums[right]
        if s == target:
            return True
        if s < target:
            left += 1
        else:
            right -= 1
    return False
```

تعداد گام‌ها حداکثر حدود `n` → `O(n)` (با فرض ورودی مرتب).  
اینجا Complexity خوب از **الگوی دسترسی** می‌آید، نه از جادو.

## ۶.۵ وقتی «خطی به نظر می‌رسد» ولی نیست

```python
def has_duplicate_naive(items):
    for i, x in enumerate(items):
        if x in items[i+1:]:   # این خودش می‌تواند تا O(n) هزینه داشته باشد
            return True
    return False
```

حلقهٔ بیرونی `n` است، ولی `x in ...` روی لیست هزینهٔ خطی دارد → مجموعاً حدود `O(n²)`.

قانون: **هر عملیات داخل حلقه را هم قیمت‌گذاری کنید.** جزئیات در [فصل ۱۲](12-collection-operation-costs.md).

## ۶.۶ Streaming: `n` بزرگ، حافظه کوچک

پیمایش خطی می‌تواند `O(n)` زمان و `O(1)` حافظهٔ اضافی باشد:

```python
def max_in_stream(iterable):
    current = None
    for x in iterable:
        if current is None or x > current:
            current = x
    return current
```

زمان `O(n)`، فضای اضافی `O(1)` — جز خودِ ورودی اگر از قبل در حافظه باشد.

## ۶.۷ چک‌لیست سریع تشخیص `O(n)`

- [ ] روی حدوداً همهٔ عنصرها یک‌بار (یا چندبار با ضریب ثابت) می‌آیید؟
- [ ] داخل حلقه عملیات با هزینهٔ ثابت دارید؟
- [ ] حلقهٔ تو در تو وابسته به `n` ندارید؟
- [ ] متدهایی مثل `in` روی List یا `index` داخل حلقه قایم نشده؟

اگر همه مثبت بود، برچسب روزمره: **`O(n)`**.

## ۶.۸ جمع‌بندی

پیمایش خطی ستون فقرات تحلیل Collectionهاست. بیشتر کدهای روزمره یا `O(n)` هستند یا با یک عملیات گران داخل حلقه ناگهان `O(n²)` می‌شوند.

---

### خودآزمایی

Big O زمان (Worst Case) را بگویید:

1. چاپ همهٔ کلیدهای یک dict با `n` کلید  
2. سه بار `sum` جدا روی یک لیست  
3. برای هر عنصر، `items.count(x)` صدا زدن  

**راهنما:** `O(n)`، `O(n)`، `O(n²)`.

**بعدی:** [حلقه‌های تو در تو و ترکیب حلقه‌ها](07-nested-and-combined-loops.md)
