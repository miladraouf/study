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

# ۱۸. بهینه‌سازی‌های پنهان: Escape Analysis، Intrinsic و Scalar Replacement

**هدف یادگیری:** بفهمید چرا بعضی `new`ها در پروفایل دیده نمی‌شوند و چرا بعضی APIهای استاندارد «غیرممکن سریع»اند.

**پیش‌نیاز:** [فصل ۱۷](17-jit-tiered-compilation-inlining-deopt.md) و [فصل ۵](05-object-layout-references-and-identity.md)

**خروجی پایان فصل:** Escape Analysis را تعریف کنید، Intrinsic را با مثال بشناسید، و محدودیت اتکا به این بهینه‌سازی‌ها را بگویید.

---

## ۱۸.۱ Escape Analysis (تحلیل فرار)

کامپایلر می‌پرسد: آیا این Object از متد/Thread فرار می‌کند؟

- به فیلد ذخیره می‌شود؟
- برگردانده می‌شود؟
- به Thread دیگر می‌رسد؟

اگر **NoEscape** (یا ArgEscape محدود): فرصت بهینه‌سازی.

## ۱۸.۲ Scalar Replacement

Object فرارنکرده می‌تواند به چند Scalar (فیلدهایش روی Register/Stack) شکسته شود — عملاً تخصیص Heap حذف می‌شود.

مثال ذهنی: یک Point موقتی داخل متد برای محاسبه که هرگز از متد بیرون نمی‌رود.

پیامد برای اندازه‌گیری: «تعداد `new` در Source» ≠ «تعداد تخصیص واقعی بعد از JIT».

## ۱۸.۳ Lock Elision

اگر Monitor فقط روی Object غیر فرار باشد، JIT ممکن است `synchronized` را حذف کند (چون Thread دیگر آن Object را نمی‌بیند). اتکا برای صحت همزمانی نکنید؛ فقط بدون Contention هزینه را کم می‌کند.

## ۱۸.۴ Intrinsic

برخی متدها توسط VM به کد دست‌چین سخت‌افزاری/کتابخانه‌ای وصل می‌شوند، نه به Bytecode معمولی:

- `System.arraycopy`
- بعضی عملیات `Math`
- AES و CRC در مسیرهای خاص
- بخش‌هایی از `String` / مقایسه

برای همین بازنویسی دستی با حلقهٔ جاوا گاهی **کندتر** از API استاندارد است.

## ۱۸.۵ Branch Prediction و Profile

کد با شاخهٔ تقریباً همیشه درست، سریع‌تر از شاخهٔ ۵۰/۵۰ است. تغییر الگوی داده بعد از Warm-up می‌تواند Deopt یا مسیر کند را فعال کند.

## ۱۸.۶ چه زمانی بهینه‌سازی «ناپدید» می‌شود؟

- اجرای با Debugger فعال / بعضی Agentها
- `-Xint`
- متد خیلی بزرگ برای Inline → Escape Analysis محدود
- Polymorphism زیاد روی Call Site
- Exception در مسیر داغ

## ۱۸.۷ راهنمای عملی برنامه‌نویس

1. اول الگوریتم و تخصیص‌های واقعاً فرار را درست کنید.
2. از API استاندارد برای کپی/رمز/ریاضی استفاده کنید.
3. Micro-optimization قبل از پروفایل نکنید.
4. بنچمارک را با JMH و Warm-up انجام دهید.

## ۱۸.۸ پل به Native

وقتی Intrinsic یا عملکرد کافی نباشد، مرز JNI/FFM و حافظهٔ مستقیم وارد می‌شود — با هزینهٔ پیچیدگی و ایمنی.

---

**قبلی:** [۱۷. JIT](17-jit-tiered-compilation-inlining-deopt.md)  
**بعدی:** [۱۹. مرز Native](19-native-boundary-jni-ffm-and-direct-memory.md)
