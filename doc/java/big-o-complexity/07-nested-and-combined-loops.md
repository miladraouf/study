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

# ۷. حلقه‌های تو در تو و ترکیب حلقه‌ها

**هدف یادگیری:** بین جمع هزینه‌ها (حلقه‌های جدا) و ضرب (تو در تو) اشتباه نکنید.

**پیش‌نیاز:** [فصل ۶ — پیمایش خطی](06-linear-traversal-patterns.md)

**خروجی پایان فصل:** با دیدن ساختار حلقه بگویید نتیجه `O(n)` است یا `O(n²)` یا چیز دیگر.

**قبلی:** [الگوهای پیمایش خطی](06-linear-traversal-patterns.md) | **بعدی:** [خانواده‌های رایج Big O](08-common-big-o-families.md)

---

## ۷.۱ قانون طلایی

```text
حلقه‌های پشت‌سرهم  → هزینه را جمع کن
حلقه‌های تو در تو   → هزینه را ضرب کن
```

این قانون ۸۰٪ تحلیل روزمره را می‌پوشاند.

## ۷.۲ پشت‌سرهم: جمع

```python
for x in items:   # n
    a(x)
for x in items:   # n
    b(x)
```

`n + n = 2n` → `O(n)`.

## ۷.۳ تو در تو: ضرب

```python
for x in items:       # n
    for y in items:   # n
        check(x, y)
```

`n · n = n²` → `O(n²)`.

شهود: برای هر انتخاب `x`، همهٔ `y`ها را می‌بینید.

## ۷.۴ دام: تو در تو با کران ثابت

```python
for x in items:          # n
    for k in range(5):   # همیشه ۵
        work(x, k)
```

`n · 5 = 5n` → **`O(n)`** نه `O(n²)`.

حلقهٔ داخلی فقط وقتی `n` را وارد ضرب می‌کند که تکرارش وابسته به اندازهٔ ورودی رشد کند.

## ۷.۵ مثلثی شدن: هنوز `O(n²)`

```python
for i in range(n):
    for j in range(i + 1, n):
        use(items[i], items[j])
```

تعداد جفت‌ها ≈ `n(n-1)/2` که هنوز درجهٔ دو است → `O(n²)`.

ثابت `1/2` مثل `3` در `3n` حذف می‌شود.

## ۷.۶ دو اندازهٔ مختلف

```python
for a in list_a:      # n
    for b in list_b:  # m
        pair(a, b)
```

هزینه `n · m` → `O(n·m)`.  
اگر `m ≈ n`، همان `O(n²)` گفته می‌شود.

حلقه‌های جدا روی دو لیست:

```python
for a in list_a:  # n
    f(a)
for b in list_b:  # m
    g(b)
```

→ `O(n + m)`.

## ۷.۷ شکست زودهنگام داخل تو در تو

```python
for x in items:
    for y in items:
        if predicate(x, y):
            return True
```

Worst Case هنوز می‌تواند همهٔ جفت‌ها را ببیند → `O(n²)`.  
Best Case ممکن است خیلی زود برگردد. برچسب رایج مصاحبه: Worst Case را بگویید مگر سؤال خلافش باشد.

## ۷.۸ جدول تصمیم سریع

| ساختار | شمارش | Big O |
|--------|--------|-------|
| ۱ حلقه روی `n` | `n` | `O(n)` |
| `k` حلقهٔ جدا، `k` ثابت | `k·n` | `O(n)` |
| ۲ حلقه تو در تو روی `n` | `n²` | `O(n²)` |
| بیرونی `n`، داخلی ثابت | `c·n` | `O(n)` |
| بیرونی `n`، داخلی `m` | `n·m` | `O(n·m)` |
| ۳ حلقه تو در تو روی `n` | `n³` | `O(n³)` |

## ۷.۹ آزمایش فکری

کدام از این دو برای `n = 10_000` خطرناک‌تر است؟

- الف) ۱۰ حلقهٔ جدا روی لیست  
- ب) ۱ حلقهٔ تو در تو `n × n`

پاسخ: ب. الف ≈ `10n = 100_000`؛ ب ≈ `100_000_000`.  
این همان تفاوت «ثابت» با «درجه» است که در فصل ۵ دیدید.

## ۷.۱۰ جمع‌بندی

قبل از نوشتن Big O، ساختار حلقه را بکشید: پشت‌سرهم یا تو در تو؟ وابسته به `n` یا ثابت؟ همان دو سؤال معمولاً کافی است.

---

### خودآزمایی

```python
# ۱
for i in range(n):
    for j in range(n):
        for k in range(2):
            work()

# ۲
i = 1
while i < n:
    work()
    i *= 2
```

**راهنما:** (۱) `O(n²)` چون `2·n²`. (۲) `O(log n)` چون هر بار `i` دو برابر می‌شود.

**بعدی:** [خانواده‌های رایج Big O](08-common-big-o-families.md)
