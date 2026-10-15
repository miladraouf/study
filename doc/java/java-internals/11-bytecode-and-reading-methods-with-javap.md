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

# ۱۱. Bytecode و خواندن متد با javap

**هدف یادگیری:** خروجی `javap` را بخوانید و چند Instruction کلیدی را به Sematics جاوا وصل کنید.

**پیش‌نیاز:** [فصل ۱۰](10-threads-from-jvm-view-states-dumps-deadlocks.md) و مدل Class File در [فصل ۳](03-from-source-to-execution-javac-classfile-interpreter.md)

**خروجی پایان فصل:** برای یک متد ساده، Operand Stack را تصور کنید و `invokevirtual` / `invokestatic` / `getfield` را تشخیص دهید.

---

## ۱۱.۱ چرا Bytecode؟

- فهم هزینهٔ انتزاع (Boxing، Varargs، Bridge Method)
- Debug اختلاف رفتار بین نسخهٔ Compileشده و Source
- پایهٔ فهم JIT: Compiler از همین Instructionها و Profile شروع می‌کند

نیازی نیست همهٔ Opcodeها را حفظ کنید.

## ۱۱.۲ ابزار

```bash
javap -c -p com.example.Demo
javap -v -p com.example.Demo   # verbose: constant pool, signatures
```

`-c` دیس‌اسمبل Code؛ `-p` اعضای private.

## ۱۱.۳ مدل اجرایی: Operand Stack

Bytecode مبتنی بر Stack است (نه Register در سطح Spec):

```text
iload_1    # local 1 را روی operand stack بگذار
iload_2
iadd       # دو مقدار بالای stack را جمع کن
istore_3   # نتیجه را در local 3 بگذار
```

Frame هر متد: Locals + Operand Stack با حداکثر عمق مشخص در Class File.

## ۱۱.۴ Instructionهای پرکاربرد

| گروه | مثال | معنی |
|------|------|------|
| Load/Store | `aload_0`, `istore` | this / locals |
| ثابت | `iconst_0`, `ldc` | ثابت‌ها از pool |
| میدان | `getfield`, `putfield`, `getstatic` | دسترسی Field |
| فراخوانی | `invokestatic`, `invokevirtual`, `invokeinterface`, `invokespecial`, `invokedynamic` | انواع Dispatch |
| شیء | `new`, `dup`, `athrow` | ساخت و پرتاب |
| کنترل | `ifeq`, `goto` | شاخه |
| مانیتور | `monitorenter`, `monitorexit` | `synchronized` |

`invokespecial`: سازنده، private، یا `super`.  
`invokedynamic`: پایهٔ Lambda و برخی Dynamic Featureها — Bootstrap Method در Constant Pool.

## ۱۱.۵ مثال ذهنی: Getter

سورس:

```java
public int getX() { return x; }
```

تقریباً:

```text
aload_0
getfield #x
ireturn
```

## ۱۱.۶ چیزهایی که Compiler برای شما می‌سازد

- Bridge Method برای Generics
- Lambda → متدهای `lambda$...` + `invokedynamic`
- String Concat در نسخه‌های جدید: `invokedynamic` به‌جای `StringBuilder` صریح در Bytecode منبع
- Enum: کلاس خاص و متدهای `values` / `valueOf`

## ۱۱.۷ Verify

Verifier تضمین می‌کند Stack underflow نشود، نوع‌ها سازگار باشند، و پرش به وسط Instruction نرود. Bytecode دستکاری‌شده یا ابزار خراب → `VerifyError`.

## ۱۱.۸ تمرین

1. یک کلاس با Lambda و یک `synchronized` متد بنویسید.
2. `javap -c -p` بگیرید.
3. `invokedynamic` و `monitorenter` را پیدا کنید.

---

**قبلی:** [۱۰. Thread از دید JVM](10-threads-from-jvm-view-states-dumps-deadlocks.md)  
**بعدی:** [۱۲. ClassLoader عمیق و JPMS](12-classloaders-deep-dive-and-jpms.md)
