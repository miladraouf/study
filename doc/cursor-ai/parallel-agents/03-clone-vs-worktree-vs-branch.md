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

# ۳. Clone در برابر Worktree در برابر Branch Switch

**هدف یادگیری:** بین گزینه‌های رایج Isolation انتخاب آگاهانه کنید و بدانید چرا Worktree معمولاً برنده است.

**پیش‌نیاز:** [فصل ۲](02-isolation-layers.md)

**خروجی پایان فصل:** بتوانید در یک جمله بگویید برای سناریوی خودتان Clone لازم است یا Worktree کافی است.

---

## ۳.۱ چهار گزینه روی میز

1. **Branch Switch روی یک پوشه:** `git switch other-branch`
2. **Stash + Switch:** کار ناتمام را کنار بگذار، Branch عوض کن
3. **چند Clone:** `git clone` دوباره در پوشهٔ دیگر + IDE جدا
4. **Git Worktree:** چند Working Tree متصل به یک Repo

ایدهٔ ابتدایی شما گزینهٔ ۳ است. برای بیشتر کارها گزینهٔ ۴ بهتر است.

## ۳.۲ Branch Switch و Stash — چرا برای Agent موازی کافی نیست؟

روی یک پوشه فقط یک Checkout فعال دارید. پس:

- دو Agent نمی‌توانند هم‌زمان دو Branch مختلف را ویرایش کنند؛
- Stash برای «۵ دقیقه کار فوری» خوب است، نه برای دو جلسهٔ Agent یک‌ساعته؛
- Editor، Language Server، تست‌های در حال اجرا و فایل‌های Unsaved با Switch به‌هم می‌ریزند.

حکم: برای Context Switching انسانی کوتاه مفید؛ برای Parallel Agents ناکافی.

## ۳.۳ چند Clone — چه می‌دهد و چه می‌گیرد؟

### مزایا

- Isolation ذهنی واضح: `project-a` و `project-a-agent2`
- می‌توانید دو IDE کاملاً جدا باز کنید
- می‌توانید Remote، Credential یا حتی Git Config متفاوت بگذارید
- اگر یکی را خراب کردید، حذف پوشه ساده است

### معایب

- تاریخچه و Objectها دوبار (یا چندبار) روی دیسک می‌نشینند
- Fetch/Prune را باید در هر Clone تکرار کنید؛ آسان از هم عقب می‌مانند
- Branchها بین Cloneها «جادویی» مشترک نیستند مگر Push/Fetch کنید
- ابزارهایی که فرض می‌کنند یک Root دارید گیج می‌شوند
- برای Repoهای بزرگ (مونوریپو، تاریخچهٔ سنگین) کند و پرهزینه است

Clone وقتی انتخاب درست است که **استقلال کامل Repo** بخواهید، نه فقط دو کار موازی.

## ۳.۴ Worktree — همان جداسازی فایل، با اشتراک هوشمند

`git worktree` چند پوشه می‌سازد که:

- هر کدام فایل‌ها و Index خودشان را دارند؛
- همه به یک `.git` / Object Database وصل‌اند؛
- Remote و Refها مشترک‌اند؛
- Git اجازه نمی‌دهد یک Branch هم‌زمان در دو Worktree Checkout شود (محافظت مهم).

نتیجه عملی برای Agentها:

- Agent A در `../repo-feat-billing` روی `feat/billing`
- Agent B در `../repo-fix-copy` روی `fix/copy`
- Repo اصلی شما روی `main` یا کار روزمره‌تان دست‌نخورده می‌ماند

## ۳.۵ جدول مقایسه

| معیار | Switch/Stash | چند Clone | Worktree |
|-------|--------------|-----------|----------|
| کار موازی واقعی | ضعیف | قوی | قوی |
| فضای دیسک (Git Objects) | کم | زیاد | کم |
| سرعت ساخت محیط جدید | آنی (ولی مخرب) | کند | سریع |
| همگام‌ماندن با Remote | یک جا | چند جا باید Fetch شود | یک جا Fetch کافی است |
| جلوگیری از Checkout تکراری Branch | ندارد | ندارد (هر Clone جداست) | دارد |
| Config/Remote مستقل | خیر | بله | خیر (معمولاً مشترک) |
| مناسب Parallel Agents | خیر | بله، با هزینه | بله، پیش‌فرض توصیه‌شده |
| مناسب آزمایش مخرب Toolchain | محدود | بله | گاهی؛ Clone/VM امن‌تر |

## ۳.۶ حکم عملی (همان «بهترین راه»)

**پیش‌فرض پیشنهادی برای چند Agent روی یک پروژه:**

1. کار را از نظر فایل/ماژول Partition کنید ([فصل ۹](09-task-partitioning-without-collision.md))
2. برای هر نویسندهٔ موازی یک **Worktree + Branch** بسازید
3. در Cursor از `/worktree` یا Agents Window استفاده کنید ([فصل ۸](08-cursor-worktree-and-agents-window.md))
4. نتایج را یکی‌یکی Review و Merge/PR کنید
5. فقط وقتی Clone کنید که استقلال Config/Remote/Credential یا محیط دورریختنی کامل لازم باشد

چند IDE باز کردن هنوز مجاز است — ولی بهتر است هر IDE روی یک **Worktree** باز شود، نه لزوماً روی یک Clone کامل.

## ۳.۷ مثال تصمیم‌گیری

| سناریو | انتخاب |
|--------|--------|
| فیچر Billing + فیکس Copy همزمان | دو Worktree |
| مقایسهٔ سه مدل برای یک باگ Flaky | `/best-of-n` (چند Worktree) |
| یک Agent روی Windows وابستگی عجیب را می‌شکند | Clone جدا یا VM |
| کار ۸ ساعته روی CI واقعی لینوکس | Cloud Agent |
| فقط خواندن کد برای Review | Subagent / Ask Mode؛ Worktree لازم نیست |

## ۳.۸ جمع‌بندی

چند Clone شهودی است؛ Worktree همان Isolation فایل را ارزان‌تر و هم‌سان‌تر می‌دهد. Branch Switch برای موازی‌کاری Agent کافی نیست. از این فصل به بعد، Worktree را به‌عنوان ابزار اصلی یاد می‌گیرید.

**قبلی:** [لایه‌های Isolation](02-isolation-layers.md) · **بعدی:** [مبانی Git Worktree](04-git-worktree-fundamentals.md)
