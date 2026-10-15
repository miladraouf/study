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

# ۸. Merge، Conflict و Strategyها

Merge (ادغام) تاریخچهٔ دو خط توسعه را به هم وصل می‌کند. گاهی فقط Pointer جلو می‌رود (Fast-forward)؛ گاهی Commit ادغامی ساخته می‌شود؛ و گاهی روی همان خطوط فایل Conflict (تعارض) رخ می‌دهد. این فصل فرمان‌ها، Optionها و خروج ایمن از Conflict را پوشش می‌دهد.

**پیش‌نیاز:** [فصل ۷ — Branch و `switch`](07-branch-switch-and-checkout.md)

**خروجی پایان فصل:** Fast-forward را از Merge Commit تشخیص دهید، Conflict را Resolve کنید، Merge را Abort کنید، و Strategyهای رایج را در سطح کاربردی بشناسید.

---

**قبلی:** [۰۷ — Branch](07-branch-switch-and-checkout.md) | **بعدی:** [۰۹ — Remote، Fetch، Pull، Push](09-remote-fetch-pull-push.md)

## ۱. Fast-forward در برابر Merge Commit

فرض کنید روی `main` هستید و `feature` از نوادگان مستقیم `main` است و `main` جلو نرفته:

```text
main ─── A ─── B
                \
feature          C ─── D
```

```bash
git switch main
git merge feature
```

نتیجهٔ Fast-forward: `main` فقط به `D` اشاره می‌کند؛ Commit ادغامی ساخته نمی‌شود.

اگر `main` هم Commit جدید داشته باشد:

```text
main ─── A ─── B ─── E
                \
feature          C ─── D
```

Git یک Merge Commit با دو Parent می‌سازد (مگر Squash یا Strategy خاص).

## ۲. `git merge` و Optionهای کلیدی

```bash
git merge feature
git merge --ff-only feature
git merge --no-ff feature
git merge --squash feature
git merge -m "Merge branch 'feature'" feature
```

| Option | معنی | چه چیزی «بازنویسی» می‌شود؟ |
|--------|------|------------------------------|
| (پیش‌فرض) | اگر ممکن باشد FF؛ وگرنه Merge Commit | تاریخچهٔ موجود را بازنویسی نمی‌کند؛ Commit جدید می‌افزاید |
| `--ff-only` | فقط اگر Fast-forward ممکن باشد؛ وگرنه شکست | امن برای جلوگیری از Merge Commit ناخواسته |
| `--no-ff` | همیشه Merge Commit بساز حتی اگر FF ممکن باشد | تاریخچهٔ گراف واضح‌تر برای Feature |
| `--squash` | تغییرات را یکجا Stage می‌کند بدون Merge Commit خودکار | تاریخچهٔ Branch مبدأ در `main` به‌صورت یک Commit جدا دیده می‌شود؛ خود Branch مبدأ دست نمی‌خورد |
| `-m <msg>` | پیام Merge Commit | فقط متن Commit |
| `--abort` | لغو Merge در حال Conflict و بازگشت به قبل | Working Tree/Index به حالت پیش از Merge برمی‌گردد |
| `--continue` | ادامه بعد از Resolve (در برخی جریان‌ها) | Commit ادغامی را تکمیل می‌کند |

```bash
git merge --ff-only origin/main
git merge --no-ff feature/login
git merge --squash feature/big-refactor
git commit -m "Add login feature (squashed)"
```

> `--squash` تاریخچهٔ منتشرشده را Force-push نمی‌کند؛ فقط شکل ورود تغییرات به Branch فعلی را عوض می‌کند. هنوز باید خودتان `commit` بزنید.

## ۳. Conflict — نشانه‌ها و `git status`

وقتی هر دو طرف همان ناحیهٔ فایل را تغییر داده باشند:

```bash
git merge feature
# CONFLICT (content): Merge conflict in src/app.js
```

داخل فایل:

```text
<<<<<<< HEAD
کد سمت Branch فعلی (مثلاً main)
=======
کد سمت Branch ورودی (feature)
>>>>>>> feature
```

| بخش | معنی |
|-----|------|
| `<<<<<<< HEAD` | شروع نسخهٔ Branch فعلی |
| `=======` | جداکننده |
| `>>>>>>> <name>` | پایان نسخهٔ Branch ادغام‌شونده |

```bash
git status
```

فایل‌های Conflict معمولاً `both modified` یا `unmerged` هستند. بعد از ویرایش دستی:

```bash
git add src/app.js
git commit          # تکمیل Merge Commit (اگر پیام لازم باشد ویرایشگر باز می‌شود)
```

در صورت پشیمانی قبل از Commit نهایی:

```bash
git merge --abort
```

## ۴. جریان Resolve گام‌به‌گام

1. `git status` — فهرست فایل‌های Unmerged.
2. هر فایل را باز کنید؛ Markerها را حذف و نتیجهٔ درست را بنویسید.
3. `git add <file>` برای هر فایل حل‌شده.
4. اگر همه حل شد: `git commit` (یا در بعضی نسخه‌ها/جریان‌ها `git merge --continue`).
5. اگر اشتباه بود: `git merge --abort`.

تست و Build را قبل از Commit ادغامی اجرا کنید؛ Conflict متنی حل‌شده ≠ کد درست.

## ۵. Strategyها در سطح کاربردی

موتور پیش‌فرض مدرن معمولاً `ort` است (جایگزین عملی `recursive` در نسخه‌های جدید).

```bash
git merge -s ort feature
git merge -X ours feature
git merge -X theirs feature
git merge -s ours obsolete-branch
```

| مفهوم | معنی عملی | هشدار |
|-------|-----------|--------|
| `ort` / پیش‌فرض | ادغام سه‌طرفهٔ محتوا | Conflict را خودتان Resolve می‌کنید |
| `-X ours` | در Conflict محتوا، سمت فعلی را ترجیح بده | فایل‌های بدون Conflict از طرف دیگر می‌آیند؛ «همه‌چیز مال ما» نیست |
| `-X theirs` | در Conflict محتوا، سمت ورودی را ترجیح بده | همین محدودیت |
| `-s ours` | نتیجهٔ درخت = دقیقاً Branch فعلی؛ تاریخچهٔ طرف دیگر ثبت می‌شود بدون گرفتن فایل‌هایش | برای «باطل‌کردن» یک Branch در تاریخچه؛ بسیار خاص |

`ours`/`theirs` در Merge با معنی‌شان در Rebase جابه‌جا به نظر می‌رسند — همیشه با `status` و Diff چک کنید (فصل ۱۰).

## ۶. `git mergetool` به‌صورت کوتاه

```bash
git mergetool
git mergetool --tool=vscode
```

ابزار گرافیکی Markerها را نشان می‌دهد و نتیجه را می‌نویسد؛ بعد همچنان `git add` و تکمیل Merge لازم است. تنظیم ابزار پیش‌فرض:

```bash
git config merge.tool vscode
```

اجباری نیست؛ ویرایشگر متن + `status` برای اکثر کارها کافی است.

## ۷. چه چیزی بازنویسی می‌شود؟

| عمل | بازنویسی تاریخچهٔ منتشرشده؟ | اثر |
|-----|------------------------------|-----|
| `merge` معمولی / `--no-ff` | خیر | Commit جدید |
| `merge --ff-only` | خیر | فقط جابه‌جایی Pointer در صورت امکان |
| `merge --squash` + `commit` | خیر | یک Commit عادی روی Branch فعلی |
| `merge --abort` | خیر | بازگشت به حالت پیش از Merge |

Merge تاریخچهٔ مشترک را Rewrite نمی‌کند؛ برخلاف Rebase روی Commitهای منتشرشده (فصل ۱۰).

## ۸. اشتباهات رایج

1. **رها کردن Marker در فایل** — Build سبز نمی‌شود یا در Runtime خطا می‌دهد؛ قبل از `add` جستجوی `<<<<<<<` بزنید.
2. **`--abort` بعد از Commit ادغامی** — دیر است؛ باید `revert` یا Reset آگاهانه (فصل ۱۱).
3. **استفادهٔ کور از `-X theirs`** — ممکن است تغییرات مهم سمت خودتان حذف شود.
4. **Merge کردن Branch اشتباه روی `main`** — اول `git log --oneline --graph --decorate` را ببینید.
5. **فراموش کردن تست بعد از Resolve** — Conflict فقط متن را ادغام می‌کند، منطق را نه.

## ۹. چک‌لیست پایان فصل

- [ ] تفاوت Fast-forward و Merge Commit را روی گراف توضیح می‌دهم.
- [ ] `--ff-only`، `--no-ff` و `--squash` را به‌جا انتخاب می‌کنم.
- [ ] Markerهای Conflict را کامل پاک و فایل را `add` می‌کنم.
- [ ] در بن‌بست از `merge --abort` استفاده می‌کنم.
- [ ] می‌دانم Merge تاریخچهٔ منتشرشده را Force بازنویسی نمی‌کند.

---

**قبلی:** [۰۷ — Branch](07-branch-switch-and-checkout.md) | **بعدی:** [۰۹ — Remote، Fetch، Pull، Push](09-remote-fetch-pull-push.md)
