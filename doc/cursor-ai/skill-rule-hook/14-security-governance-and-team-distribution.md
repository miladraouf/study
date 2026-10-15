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

# ۱۴. امنیت، Governance و توزیع تیمی

**هدف یادگیری:** Rule/Skill/Hook را طوری بنویسید و پخش کنید که ریسک نشت، دور زدن و آشفتگی سازمانی کم شود.

**پیش‌نیاز:** [فصل ۱۳](13-composing-rules-skills-hooks.md)

**خروجی پایان فصل:** چک‌لیست امنیتی و مسیر توزیع (Git / Team / Sync) را بدانید.

---

## ۱۴.۱ تهدیدهای مرتبط با سفارشی‌سازی

| تهدید | مثال | کاهش |
|-------|------|------|
| Secret در Git | توکن داخل Rule/Skill | ممنوعیت صریح + Pre-commit/Secret scan |
| حس امنیت کاذب | فقط Rule «حذف نکن» | Hook + CI + IAM |
| Hook مخرب در PR | اسکریپت exfil در `afterFileEdit` | Review اجباری `.cursor/hooks/**` |
| Skill گمراه‌کننده | Description فریبنده | Review + نام‌گذاری شفاف |
| Prompt injection از فایل‌ها | دستور در README | Hook روی خواندن حساس + آگاهی تیم |
| دور زدن Cloud | فقط User Hook محلی | سیاست در Project + Enterprise |

AI guidance جایگزین کنترل‌های کلاسیک امنیت نیست.

## ۱۴.۲ نوشتن امن

- هرگز Credential در Frontmatter یا بدنه نگذارید.
- در Hook، خروجی stdout را تمیز نگه دارید؛ لاگ حساس را به فایل محافظت‌شده ببرید.
- برای Gateهای حیاتی: `failClosed: true`.
- Skillهای خطرناک: `disable-model-invocation: true` تا فقط با `/name` صریح بیایند.
- اسکریپت Hook را از نظر وابستگی Supply Chain بررسی کنید.

## ۱۴.۳ مسیرهای توزیع

| روش | مناسب برای | نکته |
|-----|------------|------|
| Git در `.cursor/` | استاندارد تیم روی همان ریپو | بهترین پیش‌فرض |
| Team Rules Dashboard | سیاست سازمانی | قابل Enforce |
| Sync Skills for Cloud Agents | Skill شخصی روی Cloud | خصوصی برای همان کاربر؛ اشتراک تیمی نیست |
| Plugin / Team Marketplace | پخش بین چند ریپو | نیاز به بسته‌بندی Plugin |

Import مستقیم «فقط یک پوشه Skill از GitHub» بدون Plugin معمولاً مسیر رسمی نیست؛ از Marketplace/Plugin استفاده کنید.

## ۱۴.۴ سیاست Review پیشنهادی

در `CODEOWNERS`:

```text
.cursor/rules/000-project-core.mdc  @platform-team
.cursor/hooks/                      @security-team
.cursor/hooks.json                  @security-team
```

تغییر Always Rules و Hooks باید حداقل یک Approval از Owner امنیتی/پلتفرم داشته باشد.

## ۱۴.۵ Cloud و Enterprise (خلاصه عملی)

- Project command hooks روی Cloud Agent می‌آیند.
- User hooks نمی‌آیند.
- Prompt hooks روی Cloud نمی‌آیند.
- در Enterprise، Team/Enterprise hooks هم می‌توانند روی Cloud اعمال شوند.
- ادمین می‌تواند Sync Skills شخصی را برای کل تیم خاموش کند.

## ۱۴.۶ Privacy و داده

- Audit Hook ممکن است Prompt و مسیر فایل را لاگ کند — سیاست نگهداری و دسترسی تعریف کنید.
- برای داده‌های حساس، Hookهایی مثل اسکن قبل از Submit مفیدند ولی کامل نیستند.
- Rules روی Tab اعمال نمی‌شوند؛ برای Tab سیاست جدا (`beforeTabFileRead` و …) لازم است اگر آن سطح را می‌خواهید.

## ۱۴.۷ چک‌لیست Governance

- [ ] Secret در `.cursor` نیست
- [ ] Hooks خطرناک Code Owner دارند
- [ ] failClosed برای Gateهای حیاتی
- [ ] تمایز User/Project روشن است
- [ ] رفتار Cloud با انتظار تیم یکی است
- [ ] Team Rule enforced فقط برای موارد واقعاً اجباری

## ۱۴.۸ تمرین

یک سیاست یک‌صفحه‌ای برای تیمتان بنویسید: چه چیزی در User مجاز است، چه چیزی باید Project باشد، و کدام مسیرها CODEOWNERS دارند.

## ۱۴.۹ جمع‌بندی و گام بعد

امنیت = لایه‌های متعدد. فصل بعد وقتی چیزی کار نمی‌کند یا کند است را عیب‌یابی می‌کند.

**قبلی:** [ترکیب لایه‌ها](13-composing-rules-skills-hooks.md)  
**بعدی:** [عیب‌یابی و Anti-Pattern](15-debugging-performance-anti-patterns.md)
