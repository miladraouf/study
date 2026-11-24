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

# ۶. Generic و Type Erasure در عمل

**هدف یادگیری:** بفهمید Generic (نوع پارامتری) در Compile چه تضمینی می‌دهد، در Runtime به چه تبدیل می‌شود (Type Erasure)، و این موضوع چطور به Jackson، JPA و APIهای بک‌اند ضربه می‌زند.

**پیش‌نیاز:** فصل‌های ۳ و ۵. آشنایی با `List<T>` روزمره.

**خروجی پایان فصل:** می‌توانید بگویید چرا `new ArrayList<String>()` در Runtime نوع عنصر را «به یاد ندارد» و برای `RestTemplate`/`ParameterizedTypeReference` چرا لازم است.

---

## ۶.۱ قرارداد Compile

```java
List<String> names = new ArrayList<>();
names.add("Ada");
// names.add(1); // خطا در Compile
String n = names.get(0); // بدون Cast صریح در منبع
```

کامپایلر Type Argument را چک می‌کند تا ایمنی بیشتری در کد منبع باشد.

---

## ۶.۲ Erasure: چرخه از Source تا Bytecode

تقریباً:

```text
List<String>  →  در Bytecode اغلب مثل List خام
get() → (String) cast توسط کامپایلر درج می‌شود
```

یعنی در Runtime اطلاعات Generic روی خودِ Instanceی `ArrayList` به‌صورت کامل باقی نمی‌ماند. بازتاب `list.getClass()` برابر `ArrayList` است نه `ArrayList<String>`.

پیامدها:

- نمی‌توانید `new T()` کنید بدون Factory
- نمی‌توانید `instanceof List<String>` بنویسید
- آرایهٔ Generic مستقیم محدودیت دارد

---

## ۶.۳ پل به Reflection و Frameworkها

بسیاری از فریم‌ورک‌ها Type را از **امضای متد/فیلد** می‌خوانند (جایی که Signature Generic را نگه می‌دارد)، نه از Instance:

```java
public List<OrderResponse> list() { ... }
```

Spring MVC / Jackson از `ResolvableType` یا Typeی Parameter برای ساخت `List<OrderResponse>` استفاده می‌کنند.

اگر Type را گم کنید:

```java
List list = restTemplate.getForObject(url, List.class); // عناصر اغلب LinkedHashMap می‌شوند
```

مسیر درست برای Generic پاسخ:

```java
ParameterizedTypeReference<List<OrderResponse>> type =
    new ParameterizedTypeReference<>() {};
ResponseEntity<List<OrderResponse>> res =
    restTemplate.exchange(url, HttpMethod.GET, null, type);
```

چرخه: subclass ناشناس `ParameterizedTypeReference` اطلاعات Generic را در Superclass Signature حفظ می‌کند تا Reflection بتواند بخواند.

---

## ۶.۴ Wildcard و Capture

- `List<? extends Payment>`: خواندن به‌صورت `Payment` امن‌تر؛ افزودن محدود
- `List<? super Payment>`: نوشتن `Payment` ممکن؛ خواندن به‌صورت `Object`

در API بک‌اند، برای ورودی Producer/Consumer این‌ها مهم‌اند؛ در DTOهای ساده معمولاً Type مشخص بهتر از Wildcard است.

---

## ۶.۵ Generic و Heap Pollution

با خام‌کردن Type یا Varargs Generic می‌توانید عنصر اشتباه وارد Collection کنید؛ خطا دیرتر با `ClassCastException` ظاهر می‌شود. هشدار Unchecked را جدی بگیرید — اغلب نشانهٔ شکستن قرارداد Compile است.

---

## ۶.۶ ارتباط با Optional و APIهای تابعی

`Optional<T>`، `Repository<T, ID>`، `CompletableFuture<T>` همه روی همین مدل‌اند. جزئیات Lambda و Functional Interface در [java-functional](../java-functional/00-README.md).

---

## ۶.۷ جمع‌بندی

Generic ایمنی Compile است؛ Runtime عمدتاً Erasure می‌بیند مگر Framework از Signature بخواند. وقتی Type در مرز HTTP یا Messaging گم شود، به‌جای DTO، `Map` می‌گیرید.

فصل بعد: Annotation و Reflection — سوختی که Spring با آن Bootstrap می‌کند.

---

[← قبلی](05-collections-and-iterators-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](07-annotations-and-reflection-compile-to-runtime.md)
