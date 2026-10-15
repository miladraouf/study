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

# ۱۶. آزمایشگاه‌های دست‌به‌کیبورد

**هدف یادگیری:** با تمرین، شمارش، برچسب Big O و تفاوت ثابت در برابر درجه را در عمل حس کنید.

**پیش‌نیاز:** ترجیحاً تا [فصل ۱۲](12-collection-operation-costs.md)؛ برای بخش‌های پایانی تا ۱۵.

**خروجی پایان فصل:** چند آزمایش را خودتان اجرا یا روی کاغذ حل کرده باشید.

**قبلی:** [Amortized و هزینه‌های پنهان](15-amortized-and-hidden-costs.md) | **بعدی:** [واژه‌نامه و چک‌لیست‌ها](17-glossary-and-checklists.md)

---

## آزمایش ۱ — شمارش خام تا Big O

بدون اجرا، برای هر کدام شمارش خام و Big O بنویسید (`n = len(a)`):

```python
# A
for x in a:
    print(x)

# B
for x in a:
    print(x)
for x in a:
    print(x)
for x in a:
    print(x)

# C
for x in a:
    for y in a:
        print(x, y)

# D
for x in a:
    for k in range(3):
        print(x, k)
```

**پاسخ نمونه:**  
A: `n` → `O(n)`  
B: `3n` → `O(n)`  
C: `n²` → `O(n²)`  
D: `3n` → `O(n)`

پیام کلیدی: B و D از نظر کلاس مثل A هستند؛ C نیست.

---

## آزمایش ۲ — حس کردن رشد با زمان‌سنجی ساده

در Python (یا زبان خودتان) دو تابع بسازید:

```python
import time

def linear(a):
    s = 0
    for x in a:
        s += x
    return s

def quadratic(a):
    c = 0
    for x in a:
        for y in a:
            c += (x == y)
    return c
```

برای اندازه‌های مثل `1_000`، `2_000`، `4_000` زمان بگیرید.

**سؤال:** وقتی `n` دو برابر می‌شود، زمان `linear` تقریباً چند برابر می‌شود؟ `quadratic` چطور؟

**انتظار:** خطی حدود ۲×؛ درجه دو حدود ۴× (با نویز سیستم).

---

## آزمایش ۳ — سه گذر در برابر یک گذر

```python
def three_pass(a):
    return sum(a), min(a), max(a)

def one_pass(a):
    total = 0
    lo = hi = a[0]
    for x in a:
        total += x
        if x < lo: lo = x
        if x > hi: hi = x
    return total, lo, hi
```

روی آرایهٔ بزرگ (مثلاً میلیون‌ها عدد) زمان هر دو را مقایسه کنید.

**سؤال:** آیا هر دو `O(n)`اند؟ کدام در عمل سریع‌تر است؟

**انتظار:** بله هر دو `O(n)`؛ `one_pass` معمولاً ثابت بهتری دارد.

---

## آزمایش ۴ — List در برابر Set برای Membership

```python
def has_overlap_list(a, b):
    for x in a:
        if x in b:      # b به صورت list
            return True
    return False

def has_overlap_set(a, b):
    b_set = set(b)
    for x in a:
        if x in b_set:
            return True
    return False
```

`a` و `b` را با اندازه‌های رو به رشد از اعداد تقریباً بدون همپوشانی پر کنید و زمان Worst-ish را ببینید.

**سؤال:** Complexity تقریبی هر کدام چیست؟

**انتظار:** اولی حدود `O(n·m)`؛ دومی حدود `O(n + m)`.

---

## آزمایش ۵ — تحلیل نوشتاری کامل

این تابع را مثل یک پاسخ مصاحبه تحلیل کنید:

```python
def first_repeated(items):
    seen = []
    for x in items:
        if x in seen:
            return x
        seen.append(x)
    return None
```

قالب پاسخ:

1. `n` چیست؟  
2. Best / Worst Time؟  
3. Extra Space؟  
4. نسخهٔ بهتر با چه ساختاری؟

**پاسخ نمونه:**  
`n = len(items)`؛ Best `O(1)` اگر تکرار همان اوایل باشد؛ Worst Time `O(n²)` به‌خاطر `in` روی List؛ Extra Space تا `O(n)`؛ با `seen = set()` معمولاً Time مورد انتظار `O(n)`.

---

## آزمایش ۶ — تشخیص جمع در برابر ضرب (کاغذی)

برای هر توصیف فقط بگویید `O(n)` یا `O(n²)` یا `O(n+m)`:

1. اعتبارسنجی لیست، سپس جمع همان لیست  
2. برای هر سفارش، پیمایش همهٔ کاربران  
3. پیمایش کاربران با طول `n` و سفارش‌ها با طول `m` پشت‌سرهم  

**پاسخ:** `O(n)`؛ `O(n·m)` (اگر هر دو ≈ `n` آنگاه `O(n²)`)؛ `O(n+m)`.

---

## آزمایش ۷ — کران‌ها (Advanced)

برای `T(n) = 3n + 20` بگویید کدام‌ها درست‌اند:

- `O(n)`  
- `O(n²)`  
- `Ω(n)`  
- `Θ(n)`  
- `Θ(n²)`  

**پاسخ:** چهار تای اول درست‌اند (دوم شل ولی از نظر تعریف درست)؛ آخری غلط است.

---

## جمع‌بندی آزمایشگاه

اگر فقط یک حس از این فصل بماند:

> چند برابر کردن گذرهای خطی کلاس Big O را عوض نمی‌کند؛ تو در تو کردن یا عملیات گران داخل حلقه عوض می‌کند.

**بعدی:** [واژه‌نامه و چک‌لیست‌ها](17-glossary-and-checklists.md)
