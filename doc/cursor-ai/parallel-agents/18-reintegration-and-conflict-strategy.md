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

# ۱۸. استراتژی یکپارچه‌سازی و Conflict

**هدف یادگیری:** بعد از موازی‌کاری موفق، ادغام را مثل یک عملیات مهندسی مدیریت کنید نه یک امید.

**پیش‌نیاز:** [فصل ۱۷](17-monorepo-shared-resources.md)؛ [فصل ۱۳](13-review-apply-merge-and-pr.md)

**خروجی پایان فصل:** برای چند PR موازی یک ترتیب Merge و سیاست Conflict بنویسید.

---

## ۱۸.۱ اصل Integrator واحد

در هر لحظه یک نفر (یا یک Agent تحت نظارت) مسئول وارد کردن تغییرات به `main` است. چند Apply هم‌زمان بدون هماهنگ‌کننده = آشوب تضمینی.

شما معمولاً همان Integrator هستید.

## ۱۸.۲ سیاست ترتیب

امتیازدهی ساده به هر Branch:

| عامل | امتیاز بالاتر اگر... |
|------|----------------------|
| ریسک | کوچک‌تر و برگشت‌پذیرتر باشد |
| همپوشانی | با بقیه کمتر برخورد فایل داشته باشد |
| وابستگی | دیگران به آن نیاز دارند (Contract) |
| فوریت | Production را می‌بندد |

اول مجموع بالاتر را Merge کنید، بعد بقیه را با `main` تازه به‌روز کنید.

## ۱۸.۳ به‌روزرسانی Branchهای زنده

بعد از هر Merge به `main`:

```bash
# در هر worktree زنده
git fetch origin
git merge origin/main
# یا: git rebase origin/main
```

Conflict را **همان‌جا** حل کنید، نه همه را برای آخر هفته بگذارید.

قرارداد تیم را رعایت کنید: بعضی تیم‌ها فقط Merge، بعضی Rebase روی Feature Branch.

## ۱۸.۴ انواع Conflict

### الف) متنی (Textual)

Git علامت Conflict می‌گذارد. تصمیم فایل‌به‌فایل؛ تست بعد از Resolve اجباری است.

### ب) معنایی (Semantic)

Git سبز Merge می‌کند ولی رفتار می‌شکند: مثلاً یکی نام فیلد API را عوض کرده، دیگری UI قدیمی نوشته.

پیشگیری: Contract-First، تست Integration، Review متمرکز روی مرزها.

### ج) تولیدشده (Generated / Lockfile)

بهتر است یک‌بار Generator/Install را دوباره اجرا کنید تا Merge دستی سه طرفه.

## ۱۸.۵ استراتژی‌های Resolve

1. **Accept مالک دامنه:** فایل متعلق به کیست؟
2. **تکه تکه:** از هر طرف بخش درست را نگه دارید
3. **بازنویسی کوچک روی Base تازه:** گاهی پاک‌تر از Resolve پیچیده است
4. **برگشت یکی از PRها:** اگر دو طراحی ناسازگارند، شجاعت Recycle

## ۱۸.۶ Apply در Cursor در برابر Merge Git

| روش | مناسب برای |
|-----|------------|
| PR + CI + Merge | کار پایدار تیمی |
| `/apply-worktree` | آزمایش محلی سریع |
| Cherry-pick Commitها | آوردن تکه از بازندهٔ Best-of-N |
| Patch فایل دستی | تغییرات بسیار کوچک |

برای کار واقعی محصول، PR را به Apply خام ترجیح دهید.

## ۱۸.۷ چک‌لیست پایان یکپارچه‌سازی

- [ ] همهٔ PRهای مرتبط Merge یا بسته شده‌اند
- [ ] `main` تست دود (Smoke) سبز است
- [ ] Worktreeهای مرده حذف شده‌اند
- [ ] Branchهای Remote پاک شده‌اند (در صورت سیاست تیم)
- [ ] نکات یادگیری (Hot File، Scope بد) یادداشت شده

## ۱۸.۸ جمع‌بندی

موازی‌کاری ارزان می‌شود اگر یکپارچه‌سازی گران و بی‌نظم نباشد. Integrator واحد، ترتیب بر اساس ریسک/وابستگی، به‌روزرسانی زودهنگام Branchها، و تمایز Conflict متنی از معنایی ستون‌های این فصل‌اند.

**قبلی:** [مونوریپو](17-monorepo-shared-resources.md) · **بعدی:** [اتوماسیون و Cleanup](19-automation-cleanup-disk.md)
