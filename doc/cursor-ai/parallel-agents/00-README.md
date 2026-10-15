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

# چند Agent روی یک پروژه بدون تداخل؛ از صفر تا سطح Expert

چند Clone باز کردن در چند IDE کار می‌کند، اما معمولاً بهترین راه نیست. این مجموعه یاد می‌دهد تداخل از کجا می‌آید، کدام لایهٔ Isolation (ایزوله‌سازی) لازم است، و چرا برای بیشتر سناریوها **Git Worktree + یک Branch جدا برای هر Agent** انتخاب درست است — به‌خصوص داخل Cursor با `/worktree`، Agents Window و `/best-of-n`.

سؤال درست این نیست که «چند IDE باز کنم؟». سؤال درست این است:

> هر Agent روی **کدام Checkout**، **کدام Branch**، و **کدام محدودهٔ فایل/پورت/دیتابیس** کار می‌کند، و نتیجهٔ نهایی را **چه کسی و با چه ترتیبی** به خط اصلی برمی‌گرداند؟

> دو Agent که روی یک Working Tree (درخت کاری) واحد می‌نویسند، حتی با Promptهای جدا، دیر یا زود روی هم می‌نویسند. Isolation فایل‌سیستمی پیش‌فرض موازی‌کاری امن است؛ نه «امید به هماهنگی».

## ۱. موضوع در یک نگاه

پاسخ کوتاه برای شروع فوری:

| سناریو | پیشنهاد پیش‌فرض |
|--------|------------------|
| چند کار متفاوت روی یک Repo | `git worktree` یا Cursor `/worktree`؛ هر کار یک Branch |
| چند راه‌حل رقیب برای یک کار سخت | `/best-of-n`؛ هر مدل یک Worktree؛ یکی را برنده کنید |
| کارهای طولانی بدون مشغول کردن لپ‌تاپ | Cloud Agent روی VM/Branch جدا |
| نیاز به Config/Remote/Credential کاملاً مستقل | چند Clone (استثنا، نه پیش‌فرض) |
| تحقیق/بازبینی بدون ویرایش فایل | Subagent در همان Session کافی است؛ Worktree لازم نیست |

جریان ذهنی روزمره:

```text
کارها را طوری بشکنید که فایل‌ها کم‌هم‌پوشانی داشته باشند
  → برای هر نویسندهٔ موازی یک Checkout جدا (Worktree)
  → برای هر Checkout یک Branch جدا
  → وابستگی‌ها / پورت / DB را ایزوله یا عمداً اشتراک‌گذاری‌شده تعریف کنید
  → Review کنید، یکی‌یکی Apply/Merge/PR کنید
  → Worktreeهای تمام‌شده را پاک کنید
```

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی تداخل چند Agent روی یک پروژه؛
- مقایسهٔ Clone، Branch Switch، Stash، Worktree و Cloud Agent؛
- Git Worktree از مبانی تا عملیات روزمره؛
- جریان Cursor: `/worktree`، Agents Window، `/best-of-n`، `/apply-worktree`؛
- شکستن Task (وظیفه) و قرارداد «چه کسی کدام فایل را لمس می‌کند»؛
- Isolation زمان اجرا: پورت، Env، دیتابیس، `node_modules`، Build؛
- یکپارچه‌سازی نتایج، Conflict، PR و Cleanup؛
- تفاوت Subagent (Context جدا) با Parallel Writer (Checkout جدا)؛
- الگوهای Orchestration در سطح تیم و Expert Labs.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش کامل Git از صفر به‌عنوان دورهٔ مستقل (فقط به اندازهٔ Worktree و Merge لازم)؛
- جزئیات کامل Cloud Agents / MCP / Rules — برای آن‌ها به [راهنمای Cursor](../cursor/00-README.md) رجوع کنید؛
- ساخت Exploit، دور زدن دسترسی، یا هر کار غیرمجاز روی سیستم دیگران؛
- جایگزینی کامل CI/CD و Review انسانی با Agent.

پیش‌فرض مخاطب: با Git در حد Branch/Commit/Push آشنا هستید و Cursor یا IDE مشابه دارید. فرض نمی‌کنیم قبلاً Worktree استفاده کرده‌اید.

ارتباط با دورهٔ Cursor: فصل [۱۷ — Subagents و Multi-Agent](../cursor/17-subagents-and-multi-agent.md) Context و نقش‌ها را پوشش می‌دهد؛ این مجموعه روی **Isolation فایل‌سیستمی و Runtime** برای نویسنده‌های موازی عمیق می‌شود.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [مدل ذهنی: تداخل از کجا می‌آید؟](01-mental-model-interference.md)
2. [لایه‌های Isolation](02-isolation-layers.md)
3. [Clone در برابر Worktree در برابر Branch Switch](03-clone-vs-worktree-vs-branch.md)
4. [مبانی Git Worktree](04-git-worktree-fundamentals.md)
5. [قانون یک Agent، یک Checkout، یک Branch](05-one-agent-one-checkout-rule.md)

خروجی این سطح: می‌توانید بگویید چرا چند Clone پاسخ ابتدایی است، چرا Worktree معمولاً بهتر است، و قانون طلایی موازی‌کاری چیست.

### سطح دوم: Daily Use (استفادهٔ روزمره)

6. [گردش کار دستی با Worktree](06-manual-worktree-workflow.md)
7. [باز کردن Worktreeها در IDE](07-open-worktrees-in-ide.md)
8. [Cursor: `/worktree` و Agents Window](08-cursor-worktree-and-agents-window.md)
9. [شکستن کار بدون برخورد فایل](09-task-partitioning-without-collision.md)
10. [اشتباهات روزمرهٔ موازی‌کاری](10-everyday-mistakes.md)

خروجی این سطح: دو کار موازی را با Worktree (دستی یا Cursor) اجرا می‌کنید، محدودهٔ هر Agent را مشخص می‌کنید، و دامنه‌های رایج را بلد هستید.

### سطح سوم: Intermediate (پیکربندی واقعی)

11. [راه‌اندازی Worktree: `worktrees.json`، وابستگی و Env](11-worktrees-json-and-setup.md)
12. [Best-of-N و راه‌حل‌های رقیب](12-best-of-n-and-competing-solutions.md)
13. [Review، Apply، Merge و PR](13-review-apply-merge-and-pr.md)
14. [Isolation زمان اجرا: پورت، DB، Env و Artifact](14-runtime-isolation-ports-dbs-env.md)
15. [Cloud Agent در کنار کار Local](15-cloud-agents-and-local-parallel.md)

خروجی این سطح: Worktree را برای پروژهٔ واقعی Setup می‌کنید، بین چند نتیجه انتخاب می‌کنید، و می‌دانید چه چیزی غیر از فایل هم باید ایزوله شود.

### سطح چهارم: Advanced (طراحی و عملیات)

16. [Subagent در برابر Parallel Writer](16-subagents-vs-parallel-writers.md)
17. [مونوریپو و منابع مشترک](17-monorepo-shared-resources.md)
18. [استراتژی یکپارچه‌سازی و Conflict](18-reintegration-and-conflict-strategy.md)
19. [اتوماسیون، Cleanup و مدیریت دیسک](19-automation-cleanup-disk.md)
20. [امنیت، Secretها و Hookها در Worktree](20-security-secrets-and-hooks.md)

خروجی این سطح: برای مونوریپو و تیم، الگوی Isolation طراحی می‌کنید، ترتیب Merge را مدیریت می‌کنید، و Secret/دیسک را کنترل می‌کنید.

### سطح پنجم: Expert (معماری و تثبیت)

21. [الگوهای Orchestration چند Agent](21-orchestration-patterns.md)
22. [آزمایشگاه دست‌به‌کیبورد و پروژه‌های Expert](22-hands-on-labs.md)
23. [واژه‌نامه، چک‌لیست و مرجع فشرده](23-glossary-and-checklists.md)

خروجی این سطح: یک جریان موازی پایدار برای پروژهٔ خودتان طراحی، آزمایش و مستند می‌کنید.

## ۴. مسیر یادگیری پیشنهادی

- اگر فقط می‌خواهید امروز دو Agent موازی راه بیندازید: فصل‌های ۳ ← ۴ ← ۶ ← ۸ ← ۹.
- اگر از Cursor زیاد استفاده می‌کنید: ۸ ← ۱۱ ← ۱۲ ← ۱۳.
- اگر مونوریپو یا سرویس‌های مشترک دارید: ۱۴ ← ۱۷ ← ۱۸.
- اگر مسئول استاندارد تیم هستید: ۱۹ ← ۲۰ ← ۲۱ ← ۲۳.

## ۵. خروجی مورد انتظار کل مجموعه

پس از اتمام مسیر می‌توانید:

1. برای هر سناریو بین Clone، Worktree، Subagent و Cloud Agent انتخاب درست کنید؛
2. چند Agent را بدون بازنویسی روی هم روی یک پروژه جلو ببرید؛
3. نتیجه را کنترل‌شده Merge/PR کنید و Worktreeهای مرده را پاک کنید؛
4. محدودیت‌های Runtime (پورت، DB، دیسک، Secret) را قبل از آشوب پیش‌بینی کنید.
