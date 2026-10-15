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

# ۳۰. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مفاهیم مجموعه را با کار دست‌به‌کیبورد تثبیت کنید. هر Lab یک معیار قبول دارد.

**پیش‌نیاز:** تا فصل ۲۹ به‌صورت مفهومی؛ برای هر Lab همان فصل‌های اشاره‌شده کافی است.

**خروجی پایان فصل:** حداقل چهار Lab و یک مینی‌پروژه را کامل کرده‌اید و اعداد را در برگهٔ فصل ۱۲ نوشته‌اید.

**قبلی:** [فصل ۲۹](29-architecture-choices-that-change-hardware.md) | **بعدی:** [فصل ۳۱ — مرجع](31-reference-glossary-and-checklists.md)

---

تمرین‌ها روی ماشین و دیتابیس **خودتان** یا محیط آزمایشی مجاز. به سرویس دیگران بار واقعی نفرستید.

## Lab A — مسیر یک Request روی کاغذ (فصل ۱–۶)

یک Endpoint واقعی پروژهٔ خودتان را انتخاب کنید. جدول بودجه بسازید: Payload، تعداد Query، تخمین T_cpu و T_wait، منبع مشکوک.

**قبول:** جدول پر باشد و حداقل یک فرض با برچسب «باید اندازه گرفته شود».

## Lab B — معنی RAM (فصل ۳ و ۷)

Process API را بالا بیاورید، Warmup با ۱۰–۵۰ Request، RSS و (اگر JVM) Heap Used/Max را ثبت کنید. اگر دسترسی دارید `jcmd VM.native_memory` یا معادل.

**قبول:** سه عدد کنار هم و یک جمله: «برای این سرویس بدون Peak، Baseline ≈ … است.»

## Lab C — از DAU تا QPS (فصل ۱۴–۱۵)

با فرض محصول یا لاگ یک روز: Peak RPS بسازید، ضریب Query را از لاگ SQL یا حدس برچسب‌دار بگذارید، QPS read/write را بنویسید.

**قبول:** سه سناریو عادی / اوج روز / رویداد روی کاغذ.

## Lab D — Little's Law روی Pool (فصل ۱۶ و ۲۷)

با متریک یا تخمین: RPS × T_hold را حساب کنید. اندازهٔ فعلی Pool را مقایسه کنید. آیا خیلی بزرگ است یا تنگ؟

**قبول:** یک عدد C_db و پیشنهاد Pool با سقف جمع Instanceها.

## Lab E — Load خیلی کوچک (فصل ۲۱)

با `k6` یا معادل، یک GET واقعی (نه سلامت خالی) را ۲ دقیقه با ۱۰ VUs بزنید. p95، Error، CPU را ثبت کنید. سپس VU را دو برابر کنید. آیا Latency خطی ماند؟

نمونهٔ `k6` حداقلی:

```javascript
import http from 'k6/http';
import { check } from 'k6';

export const options = { vus: 10, duration: '2m' };

export default function () {
  const res = http.get('http://localhost:8080/api/items?limit=20');
  check(res, { 'status 200': (r) => r.status === 200 });
}
```

URL را به سرویس خودتان عوض کنید.

**قبول:** دو ردیف جدول (۱۰ و ۲۰ VU) و حدس Bottleneck با درخت فصل ۲۶ — حتی اگر حدس «نمی‌دانم، CPU پایین و متریک DB ندارم» باشد.

## Lab F — جنگ RAM روی یک ماشین (فصل ۲۴)

Docker Compose یا معادل: API + Postgres. حد حافظه برای API نزدیک Heap. یک Query سنگین یا `pgbench` همزمان. مشاهده: آیا API Kill شد یا DB کند شد؟

**قبول:** یک پاراگراف تفسیر + بودجهٔ RAM پیشنهادی برای همان Compose.

## Lab G — Burst دروغ می‌گوید (فصل ۲۵، اگر Cloud دارید)

Flavor Burstable یا Volume با Burst: Test ۵ دقیقه و Test ۳۰ دقیقه با بار متوسط. IOPS/CPU Credit را مقایسه کنید.

**قبول:** اگر Cloud ندارید، این Lab را با خواندن مستند سقف IOPS Volume خودتان و نوشتن «تضمین در برابر Burst» جایگزین کنید.

## مینی‌پروژهٔ Expert — برگهٔ ظرفیت یک سرویس واقعی

برای یک API با دیتابیس:

1. برگهٔ [فصل ۱۲](12-first-sizing-worksheet-small-api.md) را کامل پر کنید؛
2. حداقل متریک‌های [فصل ۱۳](13-measure-before-guess-metrics.md) را نام ببرید که هر خانه را بعداً عوض می‌کنند؛
3. نقطهٔ شکست را با Test یا با محدودیت صریح «Test نشده» بنویسید؛
4. تصمیم معماری [فصل ۲۹](29-architecture-choices-that-change-hardware.md) که بیشترین اثر را دارد مشخص کنید؛
5. Flavor نسخهٔ ۰ برای API و DB پیشنهاد دهید با تاریخ بازبینی.

**قبول:** سند یک‌صفحه‌ای که شخص دیگری بتواند بدون شما جلسهٔ ظرفیت را بفهمد.

## ترتیب پیشنهادی

A → B → C → D → E → پروژه. F و G اگر محیط دارید.

اگر Lab E را روی Production عمومی اجرا کنید، معیار قبول صفر است — محیط خودتان.

---

**جمع‌بندی:** آزمایشگاه یعنی عدد روی سرویس خودتان، نه حفظ فرمول. پروژهٔ پایانی یک صفحهٔ ظرفیت قابل‌دفاع است: فرض، متریک، Test، معماری، Flavor، تاریخ بازبینی.

**قبلی:** [فصل ۲۹](29-architecture-choices-that-change-hardware.md) | **بعدی:** [فصل ۳۱ — مرجع](31-reference-glossary-and-checklists.md)
