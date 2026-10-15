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

# ۱۷. مونوریپو و منابع مشترک

**هدف یادگیری:** موازی‌کاری Agent را در Repoهای چندبسته/چنداپ بدون قفل شدن روی Shared Packages طراحی کنید.

**پیش‌نیاز:** [فصل ۱۶](16-subagents-vs-parallel-writers.md)؛ [فصل ۹](09-task-partitioning-without-collision.md)

**خروجی پایان فصل:** نقشهٔ Ownership برای یک مونوریپو نمونه incl. پکیج‌های Shared.

---

## ۱۷.۱ چرا مونوریپو سخت‌تر است؟

در مونوریپو مرز Feature روی دیسک واضح‌تر است، ولی:

- پکیج‌های `shared` / `ui` / `config` همه را به هم وصل می‌کنند
- یک Lockfile ریشه اغلب مشترک است
- Build یک Package ممکن است Consumerها را بشکند
- Toolingهایی مثل Nx/Turborepo/Bazel Cache و Task Graph دارند که فرض‌های موازی می‌سازند

## ۱۷.۲ قانون Ownership در مونوریپو

```text
هر Parallel Writer حداکثر یک "App/Package برگ" را Write می‌کند.
هر تغییر در packages/shared نیاز به مالک واحد یا مرحلهٔ سریالی دارد.
```

مثال ساختار:

```text
apps/web
apps/admin
apps/api
packages/ui
packages/config
packages/domain
```

موازی امن رایج: `apps/web` + `apps/admin` اگر هر دو فقط از API پایدار `packages/ui` مصرف کنند و آن را عوض نکنند.

## ۱۷.۳ استراتژی تغییر Shared

1. **اجتناب:** آیا می‌شود بدون دست زدن به Shared تمام کرد؟
2. **گسترش غیرشکننده:** افزودن API جدید بدون شکستن قدیم
3. **PR جدا برای Shared اول:** Merge کن، بعد Consumerها موازی شوند
4. **یک Agent مالک Shared:** بقیه Forbidden

هرگز دو Agent را هم‌زمان روی `packages/ui` رها نکنید مگر Best-of-N با یک برنده.

## ۱۷.۴ Task Graph و فیلتر Build

در Worktree فقط Taskهای لازم را اجرا کنید:

```bash
pnpm --filter @my/api test
pnpm turbo run test --filter=web...
```

این Runtime و زمان را کم می‌کند و احتمال دست زدن Agent به Packageهای نامرتبط را پایین می‌آورد.

در Prompt صریح بنویسید کدام Filter مجاز است.

## ۱۷.۵ Codegen و Schema مشترک

OpenAPI، Protobuf، Prisma، GraphQL Schema = Hot Files مونوریپو.

الگو:

- یک Agent/Job مالک Schema
- بقیه فقط بعد از Generate/Merge مصرف کنند
- یا Contract را Freeze کنید برای مدت موازی‌کاری

## ۱۷.۶ دیسک در مونوریپو

هر Worktree ممکن است `node_modules` غول‌آسا بسازد. کاهش هزینه:

- Package Manager سریع (pnpm/bun) با Store سراسری
- تعداد Worktreeهای زنده را محدود کنید ([فصل ۱۹](19-automation-cleanup-disk.md))
- برای Jobهای سنگین به Cloud بروید نه ۵ Worktree محلی

## ۱۷.۷ نقشهٔ Ownership نمونه

| مسیر | مالک موازی؟ | یادداشت |
|------|-------------|---------|
| `apps/web/**` | Agent A | |
| `apps/api/**` | Agent B | |
| `packages/ui/**` | فقط Integrator | تغییر غیرشکننده در PR جدا |
| `pnpm-lock.yaml` | فقط Integrator | |
| `turbo.json` / CI | سریالی | |

## ۱۷.۸ جمع‌بندی

در مونوریپو، Parallelism را روی برگ‌ها پخش کنید و Shared را گران فرض کنید. Filter Build، Contract-First و مالک واحد Lockfile/Schema جلوی انفجار Merge را می‌گیرند.

**قبلی:** [Subagent در برابر Writer](16-subagents-vs-parallel-writers.md) · **بعدی:** [یکپارچه‌سازی و Conflict](18-reintegration-and-conflict-strategy.md)
