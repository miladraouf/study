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

# ۱۹. Event-Driven Architecture

**هدف یادگیری:** Messaging را داخل معماری رویدادمحور ببینید و مرز سرویس، قرارداد رویداد و واکنش‌ها را طراحی کنید.

**پیش‌نیاز:** [فصل ۱۸ — چارچوب تصمیم](18-choosing-broker-decision-framework.md)، [فصل ۱۵](15-transactions-outbox-saga.md)

**خروجی پایان فصل:** بتوانید برای یک دامنه، رویدادها را نام‌گذاری و جریان واکنش را اسکچ کنید.

**قبلی:** [چارچوب تصمیم: کدام Broker؟](18-choosing-broker-decision-framework.md) | **بعدی:** [داخلی‌ها: Replication و Storage](20-broker-internals-replication-storage.md)

---

## ۱۹.۱ EDA چیست؟

در Event-Driven Architecture (معماری رویدادمحور)، اجزا بیشتر با **انتشار واقعیت‌های گذشته** هماهنگ می‌شوند تا با فراخوانی مستقیم همیشگی.

به‌جای:

```text
OrderService.call(Inventory.reserve)
OrderService.call(Notification.send)
```

بیشتر:

```text
OrderService.publish(OrderCreated)
Inventory / Notification / … خودشان واکنش نشان می‌دهند
```

Broker زیرساخت حمل است؛ EDA سبک فکر کردن به مرزها و زمان است.

## ۱۹.۲ Event در برابر Command در معماری

| | Event | Command |
|---|-------|---------|
| زمان فعل | گذشته: `OrderCreated` | امری: `CreateOrder` / `ReserveStock` |
| مالک واکنش | ناشر گیرنده را تعیین نمی‌کند | فرستنده انتظار انجام از مخاطب دارد |
| تعداد گیرنده | ۰..N | معمولاً ۱ مسئول |
| Coupling | به قرارداد رویداد | به توانایی مخاطب |

EDA خوب هر دو را دارد؛ فقط قاطی‌شان نمی‌کند.

## ۱۹.۳ Notification در برابر State Transfer

| سبک رویداد | محتوا | نتیجه |
|------------|-------|--------|
| Event Notification | «X تغییر کرد» + شناسه | Consumer باید منبع را بخواند |
| Event-Carried State Transfer | دادهٔ لازم داخل رویداد | Consumer مستقل‌تر؛ پیام بزرگ‌تر |
| Domain Event غنی | معنی دامنه + دادهٔ کافی | تعادل رایج در میکروسرویس |

انتخاب روی بار خواندن، اندازهٔ پیام و Encapsulation اثر می‌گذارد.

## ۱۹.۴ مرز سرویس و مالکیت داده

قواعد طلایی:

- هر سرویس Source of Truth دادهٔ خودش را دارد؛
- سرویس دیگر از روی رویداد **کپی خواندنی** می‌سازد اگر لازم است (Read Model)؛
- به‌روزرسانی مستقیم DB همسایه ممنوعِ معماری است.

این همان جایی است که Messaging به Decoupling واقعی تبدیل می‌شود، نه فقط صف بین دو API.

## ۱۹.۵ قرارداد رویداد به‌عنوان محصول

رویداد عمومی بین تیم‌ها یک API است:

- نام پایدار: `order.completed` نه `OrderSvc_v2_msg`؛
- نسخه و سازگاری؛
- مستند فیلدها و معنی؛
- مثال و سیاست Deprecation؛
- مالک Explicit (کدام تیم).

شکستن رویداد عمومی = شکستن چند سیستم پایین‌دست.

## ۱۹.۶ Orchestration در برابر Choreography (بازگشت معماری)

| | Choreography | Orchestration |
|---|--------------|---------------|
| کنترل | پخش‌شده در واکنش رویدادها | متمرکز در Orchestrator |
| رؤیت‌پذیری فرایند | سخت‌تر | آسان‌تر |
| Coupling | به نام رویدادها | به Orchestrator |
| مناسب | واکنش‌های ساده و مستقل | فرایندهای طولانی و شاخه‌دار |

بسیاری از سیستم‌های بالغ: Choreography برای Fan-out اطلاع‌رسانی، Orchestration برای Saga پیچیده.

## ۱۹.۷ دام‌های EDA

- «همه چیز Event» حتی وقتی یک Query Sync کافی است؛
- رویدادهای فنی (`DbRowUpdated`) به‌جای رویداد دامنه؛
- زنجیرهٔ واکنش‌های پنهان بدون Trace؛
- بدون Schema و مالک؛
- انتظار Consistency فوری در کل سیستم.

> Eventual consistency را به محصول و UI هم توضیح دهید؛ فقط مسئلهٔ Backend نیست.

## ۱۹.۸ اسکچ تمرین: فروشگاه

رویدادهای اولیه:

- `order.placed`
- `payment.captured`
- `inventory.reserved`
- `inventory.reservation_failed`
- `order.confirmed`
- `order.cancelled`

واکنش‌ها:

- `payment` به `order.placed` گوش می‌دهد (یا Orchestrator فرمان می‌دهد)؛
- `notification` به `order.confirmed`؛
- `analytics` به همهٔ پرداخت‌ها؛
- خواندن موجودی برای UI همچنان Sync می‌ماند.

## ۱۹.۹ جمع‌بندی

- EDA دربارهٔ واکنش به واقعیت‌های گذشته است، نه فقط «استفاده از Kafka».
- Event و Command را جدا نگه دارید.
- قرارداد رویداد را مثل محصول API مدیریت کنید.
- بین Choreography و Orchestration بر اساس پیچیدگی فرایند انتخاب کنید.

**بعدی:** [فصل ۲۰ — داخلی‌ها: Replication و Storage](20-broker-internals-replication-storage.md)
