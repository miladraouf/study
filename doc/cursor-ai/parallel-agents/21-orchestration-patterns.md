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

# ۲۱. الگوهای Orchestration چند Agent

**هدف یادگیری:** چند الگوی آماده‌ٔ تیمی برای روزهای واقعی داشته باشید، نه فقط فرمان‌های پراکنده.

**پیش‌نیاز:** فصل‌های ۱ تا ۲۰

**خروجی پایان فصل:** یکی از الگوها را به‌عنوان استاندارد شخصی/تیمی انتخاب و سفارشی کنید.

---

## ۲۱.۱ نقش‌ها

| نقش | مسئولیت |
|-----|----------|
| Dispatcher | شکستن کار، تعیین Ownership، روشن کردن Agentها |
| Writer | پیاده‌سازی در Worktree خودش |
| Critic/Reviewer | خواندن Diff؛ معمولاً بدون Write موازی |
| Integrator | ترتیب Merge، Resolve، Cleanup |
| Runtime Owner | پورت/DB/Compose — اغلب همان Integrator |

در کار فردی، شما همهٔ نقش‌ها هستید؛ فقط کلاه عوض می‌کنید.

## ۲۱.۲ الگوی Fan-out / Fan-in

```text
Dispatcher کار را می‌شکند
  → Writer A (worktree A)
  → Writer B (worktree B)
  → Writer C (cloud)
Integrator یکی‌یکی Fan-in به main
```

بهترین الگوی پیش‌فرض برای فیچرهای کم‌هم‌پوشان.

## ۲۱.۳ الگوی Contract Spine

```text
1) Writer0: فقط Contract/Schema (سریالی، PR کوچک)
2) Fan-out روی Consumer/Implementerها
3) Fan-in
```

برای API + چند Client ضروری است.

## ۲۱.۴ الگوی Best-of-N Tournament

```text
یک Prompt + معیار
  → N worktree رقیب
  → داوری با تست/Diff
  → یک برنده Apply/PR
  → حذف بازنده‌ها
```

برای مسائل سخت و مبهمِ راه‌حل، نه کارهای مشخص.

## ۲۱.۵ الگوی Pair: Builder + Critic

```text
یک Worktree
  Builder می‌نویسد
  Critic (subagent/chat جدا) فقط نقد و تست پیشنهاد می‌دهد
  Builder اصلاح می‌کند
```

موازی‌کاری سبک بدون هزینهٔ چند Checkout. وقتی یک مأموریت واحد دارید عالی است.

## ۲۱.۶ الگوی Hotfix Lane

```text
Main worktree: فیچر بلندمدت (دست نزن)
Hotfix worktree از origin/main
  → PR فوری
  → حذف
بازگشت به فیچر
```

جایگزین مدرن Stash وحشت‌زده.

## ۲۱.۷ الگوی Local Interactive + Cloud Batch

```text
صبح: Cloud را برای Suite/Refactor بزرگ روشن کن
روز: Local worktree برای UI/تجربه
عصر: Integrator نتایج Cloud را Review و Merge می‌کند
```

## ۲۱.۸ ضدالگوهای Orchestration

- همه Writer، هیچ Integrator
- Fan-out بدون Ownership فایل
- Tournament بدون معیار
- Critic که خودش هم‌زمان روی همان Checkout Patch بزرگ می‌زند
- پنج الگوی هم‌زمان برای یک تیم دو نفره

## ۲۱.۹ کارت استاندارد یک‌صفحه‌ای تیم

کپی کنید در Wiki:

```text
پیش‌فرض موازی: git worktree / Cursor /worktree
هر Writer: branch + paths مجاز
Shared/Lockfile: سریالی
خروج: PR از worktree
سقف worktree زنده: 3
Best-of-N فقط با معیار ازپیش‌نوشته
Secret: فقط test env در worktree
```

## ۲۱.۱۰ جمع‌بندی

Orchestration یعنی نقش، ترتیب و سقف — نه فقط «چند Agent روشن کنیم». Fan-out/Fan-in پیش‌فرض است؛ Contract Spine برای وابستگی؛ Tournament برای رقابت؛ Pair برای کیفیت تک‌مأموریت.

**قبلی:** [امنیت](20-security-secrets-and-hooks.md) · **بعدی:** [آزمایشگاه عملی](22-hands-on-labs.md)
