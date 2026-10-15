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

# ۵. سه مسئلهٔ اصلی: Atomicity، Visibility و Ordering

**هدف یادگیری:** هر باگ همزمانی را در یکی از سه سطل بگذارید تا ابزار درست انتخاب شود؛ نه اینکه همه جا `synchronized` بپاشید.

**پیش‌نیاز:** [فصل ۴](04-thread-api-start-join-sleep-daemon.md)

**خروجی پایان فصل:** برای یک قطعه‌کد می‌گویید مشکل اتمی بودن است، مشاهده، ترتیب، یا ترکیبی؛ و می‌دانید `volatile` کدام سطل را پر می‌کند.

---

## ۱. چرا سه سطل؟

CPU و کامپایلر برای سرعت:

- عملیات چندقدمی را خرد می‌کنند (اتمی نیستند)؛
- مقدار را در Register / Cache نگه می‌دارند (Thread دیگر نمی‌بیند)؛
- دستورها را جابه‌جا می‌کنند (Ordering).

بدون قرارداد زبان (JMM)، شهود «خط‌ها به ترتیب سورس اجرا و فوراً برای همه دیده‌ می‌شوند» غلط است.

## ۲. Atomicity (اتمی بودن)

عمل **اتمی** از دید همزمانی یعنی از بیرون نصفه‌کاره دیده نمی‌شود.

| عمل | در جاوا اتمی است؟ |
|-----|-------------------|
| خواندن/نوشتن `int`، `boolean`، Reference | بله (ولی Visibility جداست) |
| خواندن/نوشتن `long` / `double` غیرvolatile | در مدل قدیمی ممکن است دو تکه شود؛ با `volatile` یا Java 5+ برای `volatile long` امن‌تر است — در عمل برای مشترک از `volatile` یا `AtomicLong` استفاده کنید |
| `i++`، `i += 1` | خیر |
| `check` سپس `act` | خیر |
| ساخت شیء کامل + انتشار Reference | خیر، مگر با Safe Publication |

ابزار اتمی بودن مرکب: قفل روی همان Invariant، یا CAS/`Atomic*` برای یک متغیر.

## ۳. Visibility (قابلیت مشاهده)

Thread A مقدار `ready = true` می‌نویسد. Thread B ممکن است تا مدت نامشخص `false` ببیند، چون:

- مقدار در Cache محلی مانده؛
- کامپایلر خواندن را hoisting کرده (`while (!ready)` تبدیل به حلقهٔ بی‌نهایت روی یک خواندن).

قفل (Unlock سپس Lock بعدی همان Monitor)، نوشتن/خواندن `volatile`، `join`، و چند عمل j.u.c یک **دژ حافظه** می‌سازند. جزئیات قواعد: [فصل ۱۴](14-java-memory-model-and-happens-before.md).

## ۴. Ordering (ترتیب)

```text
Thread A:          Thread B:
data = 42;         if (ready)
ready = true;          print(data);
```

بدون همگام‌سازی، B ممکن است `ready == true` و `data` را مقدار قبلی ببیند، چون نوشتن‌ها از دید B مرتب نیستند. این همان آزمایش [java-internals فصل ۱۵](../java-internals/15-java-memory-model-and-happens-before.md) است؛ اینجا سطل‌بندی‌اش مهم است: مشکل Visibility+Ordering است، نه لزوماً `++`.

## ۵. چه ابزاری کدام سطل را می‌پوشاند؟

| ابزار | Atomicity مرکب | Visibility / Ordering |
|--------|----------------|------------------------|
| هیچ | خیر | خیر |
| `volatile` روی یک فیلد | فقط برای همان خواندن/نوشتن تکی | بله برای همان فیلد (+ پیگ‌بک نوشته‌های قبل از write) |
| `synchronized` / `Lock` | بله، داخل یک قفل مشترک | بله، از Unlock به Lock بعدی |
| `AtomicInteger` و دوستان | برای همان متغیر (و متدهای `updateAndGet`) | بله برای همان متغیر |
| Immutable + انتشار امن | نیاز به تغییر نیست | با انتشار درست، بله |

`volatile` **جایگزین قفل برای `i++` نیست.**

## ۶. مثال تفکیک

**فقط Visibility:** پرچم توقف `boolean running`. یک Thread `false` می‌کند، دیگری در حلقه می‌خواند → `volatile` یا `AtomicBoolean`.

**Atomicity:** شمارندهٔ مشترک → `AtomicInteger` یا قفل.

**چند فیلد وابسته:** `x` و `y` باید با هم عوض شوند → یک قفل (یا یک شیء Immutable جدید که اتمی منتشر شود).

## ۷. پیگ‌بک حافظه (پیش‌نمایش)

وقتی A قبل از نوشتن `volatile ready` فیلدهای دیگر را می‌نویسد، و B بعد از خواندن `ready == true` آن فیلدها را می‌خواند، JMM آن نوشته‌ها را هم برای B قابل مشاهده می‌کند. این پایهٔ Safe Publication با `volatile` است — [فصل ۸](08-volatile-flags-and-safe-publication.md) و [۱۵](15-safe-publication-immutability-and-dcl.md).

بدون خواندن همان `volatile`، پیگ‌بک ندارید.

## ۸. دام: «روی ماشین من درست کار می‌کند»

یک Core، JIT سرد، یا Debug ممکن است Reorder را نشان ندهد. تست تک‌ماشین، باگ Visibility را اثبات نمی‌کند. مدل را با JMM بسنجید، نه با شانس.

## ۹. جمع‌بندی

- سه سطل: اتمی بودن، مشاهده، ترتیب.
- ابزار را با سطل انتخاب کنید.
- فصل بعد اولین ابزار سنگین روزمره است: `synchronized`.

---

**قبلی:** [۴. APIی Thread](04-thread-api-start-join-sleep-daemon.md) · **بعدی:** [۶. synchronized](06-synchronized-monitors-and-reentrancy.md)
