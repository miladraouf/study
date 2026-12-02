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

**هدف یادگیری:** خروجی `javap` را بخوانید و چند Instruction کلیدی را به معنای جاوا وصل کنید.

**پیش‌نیاز:** [فصل ۱۰](10-threads-from-jvm-view-states-dumps-deadlocks.md) و مدل Class File در [فصل ۳](03-from-source-to-execution-javac-classfile-interpreter.md)

**خروجی پایان فصل:** برای متد خواندن موجودی، پشتهٔ عملوند را تصور می‌کنید و `invokevirtual` و `invokestatic` و `getfield` را در خروجی `javap` پیدا می‌کنید، بدون حفظ کردن همهٔ کدهای دستور.

---

## ۱۱.۱ بایت‌کد جایی است که منبع و نسخهٔ کامپایل‌شده از هم جدا می‌شوند

سورس `place` را شما می‌خوانید و ماشین همان متن را اجرا نمی‌کند. `javap -c -p` بدنه را از هم باز می‌کند و `-p` عضو خصوصی را هم نشان می‌دهد. `javap -v -p` استخر ثابت و امضا را هم می‌آورد. این خواندن سه کار می‌کند.

هزینهٔ انتزاع را نشان می‌دهد، مثل جعبه‌گذاری و آرگومان متغیر و متد پل. اختلاف رفتار بین آنچه کامپایل شده و آنچه در ویرایشگر است را پیدا می‌کند. و پایهٔ فهم JIT است، چون کامپایلر از همین دستورها و از پروفایل اجرا شروع می‌کند. لازم نیست همهٔ Opcodeها را حفظ کنید. چند خانواده کافی است تا دامپ نخ فصل ۱۰ را به یک دستور واقعی وصل کنید.

مدل اجرایی مشخصات پشته‌ای است نه ثبات. `iload_1` متغیر محلی ۱ را روی پشتهٔ عملوند می‌گذارد. `iload_2` دومی را می‌گذارد. `iadd` دو مقدار بالا را جمع می‌کند.

`istore_3` نتیجه را در محلی ۳ می‌نویسد. قاب هر متد محلی‌ها را دارد و یک پشتهٔ عملوند با عمق حداکثر که در Class File نوشته شده. اگر Verifier ببیند پشته زیر صفر می‌رود، نوع‌ها نمی‌خوانند، یا پرش به وسط یک دستور است، `VerifyError` می‌دهد. بایت‌کد دست‌کاری‌شده یا ابزار خراب همین‌جا می‌میرد، پیش از آنکه موجودی کم شود.

## ۱۱.۲ نوع فراخوانی معلوم می‌کند چه کسی متد را انتخاب می‌کند

بار و ذخیره مثل `aload_0` و `istore` با `this` و محلی‌ها کار می‌کنند. `iconst_0` و `ldc` ثابت را از استخر می‌آورند. `getfield` و `putfield` و `getstatic` فیلد نمونه یا ایستا را می‌خوانند و می‌نویسند. `new` و `dup` و `athrow` ساخت و پرتاب‌اند.

`ifeq` و `goto` شاخه‌اند. `monitorenter` و `monitorexit` همان `synchronized` هستند. اگر در متد سفارش این دو را دیدید، قفل روی شیء است نه روی یک قفل کتابخانه‌ای، و دامپ فصل ۱۰ برایش `BLOCKED` نشان می‌دهد نه `park`.

`invokestatic` متد ایستا است و گیرندهٔ نمونه ندارد. `invokevirtual` متد نمونه را با نوع واقعی گیرنده انتخاب می‌کند. `invokeinterface` روی رابط است. `invokespecial` سازنده، متد خصوصی، یا `super` است.

`invokedynamic` پایهٔ لامبدا و بعضی ویژگی‌های پویا است و متد Bootstrap در استخر ثابت نشسته. Getter سادهٔ موجودی تقریباً سه دستور است. `aload_0`، `getfield` روی فیلد، و `ireturn`. کامپایلر چیزهایی می‌سازد که در سورس یک خط نبوده‌اند. متد پل برای جنریک، متدهای `lambda$...` کنار `invokedynamic`، و در نسخه‌های جدید الحاق رشته با `invokedynamic` به‌جای `StringBuilder` صریح در بایت‌کد منبع. Enum هم کلاس خاص است با `values` و `valueOf`.

یک کلاس با یک لامبدا و یک متد `synchronized` بنویسید و `javap -c -p` بگیرید. `invokedynamic` و `monitorenter` را پیدا کنید. تا این دو را نبینید، کندی گرم‌شدن یا قفل را فقط از روی سورس حدس می‌زنید.

## ۱۱.۳ جمع‌بندی

`javap` بایت‌کد متد موجودی را به پشتهٔ عملوند ترجمه می‌کند. `getfield` خواندن فیلد است، `invokevirtual` انتخاب نمونه است، و `monitorenter` ورود به قفل است. Verifier پیش از اجرا خوش‌فرم بودن را می‌سنجد.

فصل بعد می‌پرسد این کلاس، حتی اگر اسمش یکی باشد، با کدام بارکننده هویت گرفته است. دو `Order` با یک نام باینری می‌توانند دو نوع ناسازگار باشند.

---

**قبلی:** [۱۰. Thread از دید JVM](10-threads-from-jvm-view-states-dumps-deadlocks.md)  
**بعدی:** [۱۲. ClassLoader عمیق و JPMS](12-classloaders-deep-dive-and-jpms.md)
