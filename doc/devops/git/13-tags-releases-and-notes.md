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

# ۱۳. Tag، Release و Annotated Tag

**هدف یادگیری:** بتوانید نسخهٔ ثابت نرم‌افزار را با Tag (برچسب) علامت‌گذاری کنید، Annotated Tag بسازید، Tag را به Remote بفرستید یا حذف کنید، و یک گردش‌کار Release (انتشار) ساده با SemVer طراحی کنید.

**پیش‌نیاز:** [فصل ۱۲ — Stash و کار موقت](12-stash-and-temporary-work.md)؛ آشنایی با Branch، Commit و `git push` / `git fetch`.

**خروجی پایان فصل:** برای یک Commit مشخص، Lightweight یا Annotated Tag می‌سازید؛ Tag را Push می‌کنید؛ با `git show` جزئیات را می‌خوانید؛ و می‌دانید چرا برای Release معمولاً Annotated Tag ترجیح داده می‌شود.

**قبلی:** [۱۲ — Stash و کار موقت](12-stash-and-temporary-work.md) · **بعدی:** [۱۴ — `.gitignore`، Attributes و Git LFS](14-gitignore-attributes-and-lfs.md)

---

## ۱۳.۱ Tag چیست و چه زمانی استفاده می‌شود؟

Branch (شاخه) یک اشارهٔ متحرک به نوک تاریخچه است؛ با هر Commit جدید جابه‌جا می‌شود. Tag (برچسب) معمولاً یک اشارهٔ **ثابت** به یک Commit خاص است و برای نام‌گذاری لحظه‌های مهم به‌کار می‌رود:

- انتشار نسخهٔ محصول (`v1.2.0`)؛
- Milestone (نقطهٔ عطف) پروژه؛
- نقطهٔ شروع یک Hotfix از یک نسخهٔ قدیمی؛
- علامت‌گذاری Commitای که در CI/CD Deploy شده است.

> Tag تاریخچه را بازنویسی نمی‌کند؛ فقط یک نام پایدار به یک Object (شیء) موجود می‌دهد. حذف یا جابه‌جایی Tag روی Remote می‌تواند برای تیم گیج‌کننده باشد — مثل تغییر معنای یک نسخهٔ منتشرشده.

---

## ۱۳.۲ Lightweight Tag در برابر Annotated Tag

| نوع | ساخت | محتوای ذخیره‌شده | کاربرد رایج |
|-----|------|------------------|-------------|
| Lightweight (سبک) | `git tag <name>` | فقط یک Ref به Commit | علامت شخصی موقت، آزمایش محلی |
| Annotated (حاشیه‌دار) | `git tag -a <name>` | Object جدا با Tag، پیام، نویسنده، تاریخ (و در صورت نیاز امضا) | Release رسمی، Archive، Signing |

برای انتشار عمومی و تیمی، **Annotated Tag** استاندارد عملی است؛ ابزارهای Release در GitHub/GitLab معمولاً روی همین نوع کار می‌کنند و پیام Tag می‌تواند خلاصهٔ تغییرات باشد.

---

## ۱۳.۳ ساخت و فهرست کردن Tag با `git tag`

### ساخت Lightweight

```bash
git tag v1.0.0-rc1
git tag v1.0.0-rc1 abcdef1
```

اگر Commit مشخص ننویسید، Tag روی `HEAD` ساخته می‌شود.

### ساخت Annotated

```bash
git tag -a v1.0.0 -m "Release 1.0.0: first stable API"
git tag -a v1.0.0 -m "Release 1.0.0" HEAD~3
```

| Option | معنی |
|--------|------|
| `-a` / `--annotate` | ساخت Annotated Tag Object |
| `-m <msg>` / `--message` | پیام Tag (بدون آن معمولاً Editor باز می‌شود) |
| `-F <file>` | خواندن پیام از فایل |
| `-s` / `--sign` | Annotated + امضای GPG/SSH (جزئیات در فصل ۱۹) |
| `-u <key>` | کلید امضا را صریح مشخص می‌کند |
| `-f` / `--force` | بازنویسی Tag موجود (خطرناک روی Remote) |

### فهرست و الگو (Pattern)

```bash
git tag
git tag -l
git tag -l "v1.*"
git tag -l "v2.0.*"
git tag --list "*-rc*"
```

| Option | معنی |
|--------|------|
| `-l` / `--list` | فهرست Tagها؛ با آرگومان، Pattern می‌پذیرد |
| `--sort=version:refname` | مرتب‌سازی شبیه Version (نسخه) |
| `-n` / `-n<num>` | نمایش خطوط پیام Annotated در فهرست |
| `--contains <commit>` | Tagهایی که آن Commit را شامل می‌شوند |
| `--points-at <object>` | Tagهایی که دقیقاً به آن Object اشاره دارند |
| `--merged` / `--no-merged` | فیلتر نسبت به Branch فعلی |

مثال مرتب‌سازی نسخه‌ای:

```bash
git tag -l "v*" --sort=-version:refname
```

---

## ۱۳.۴ مشاهدهٔ جزئیات با `git show`

```bash
git show v1.0.0
git show v1.0.0 --stat
git show v1.0.0^{commit}
```

برای Annotated Tag، `git show` ابتدا خودِ Tag Object (پیام، Tagger، تاریخ) و سپس Commit هدف را نشان می‌دهد. برای Lightweight معمولاً فقط Commit نمایش داده می‌شود.

| دستور مرتبط | کاربرد |
|-------------|--------|
| `git rev-parse v1.0.0` | Hash (چکیده) نهایی Ref |
| `git cat-file -p v1.0.0` | محتوای خام Object (در فصل ۱۸ عمیق‌تر) |
| `git describe --tags` | نزدیک‌ترین Tag به `HEAD` به‌همراه فاصلهٔ Commit |

```bash
git describe --tags --dirty --always
```

خروجی نمونه: `v1.2.0-5-gabcdef1` یعنی ۵ Commit بعد از `v1.2.0`؛ `--dirty` اگر Working Tree تمیز نباشد علامت می‌گذارد.

---

## ۱۳.۵ حذف Tag محلی

```bash
git tag -d v1.0.0-rc1
git tag --delete v1.0.0-rc1 v1.0.0-rc2
```

| Option | معنی |
|--------|------|
| `-d` / `--delete` | حذف Tag از Repository محلی |

حذف محلی روی Remote اثر ندارد تا صریحاً حذف Remote را Push کنید.

---

## ۱۳.۶ Push کردن Tag به Remote

به‌صورت پیش‌فرض `git push` معمولاً **Tagها را نمی‌فرستد**. باید صریح Push کنید:

```bash
git push origin v1.0.0
git push origin refs/tags/v1.0.0
```

ارسال همهٔ Tagها:

```bash
git push origin --tags
git push --tags
```

| Option / شکل | معنی / ریسک |
|--------------|-------------|
| `git push origin <tag>` | فقط همان Tag؛ امن‌تر برای Release |
| `--tags` | همهٔ Tagهای محلی که روی Remote نیستند؛ ممکن است Tagهای آزمایشی هم بروند |
| `--follow-tags` | همراه Push معمولی، Annotated Tagهای مرتبط با Commitهای در حال Push را می‌فرستد |

توصیهٔ تیمی: برای Release از `git push origin vX.Y.Z` استفاده کنید؛ `--tags` را فقط وقتی همهٔ Tagهای محلی «رسمی» هستند به‌کار ببرید.

دریافت Tagها از Remote معمولاً با `git fetch` (و در بسیاری پیکربندی‌ها `git pull`) انجام می‌شود:

```bash
git fetch origin --tags
git fetch origin tag v1.0.0
```

---

## ۱۳.۷ حذف Tag از Remote

شکل مدرن و خوانا:

```bash
git push origin --delete v1.0.0
```

شکل کلاسیک با Refspec (مشخص‌کنندهٔ Ref):

```bash
git push origin :refs/tags/v1.0.0
```

سمت چپ خالی یعنی «این Ref را روی Remote حذف کن». معادل مفهومی همان `--delete` است.

> اگر نسخهٔ `v1.0.0` قبلاً منتشر و دانلود شده، حذف یا Force-update آن Tag روی Remote تقریباً همیشه اشتباه است؛ به‌جای آن نسخهٔ بعدی (`v1.0.1` یا `v1.1.0`) بسازید.

بازنویسی اجباری Tag روی Remote (فقط در موارد استثنایی مثل غلط املایی قبل از اعلام عمومی):

```bash
git tag -f -a v1.0.0 -m "Corrected release notes"
git push origin refs/tags/v1.0.0 --force
```

---

## ۱۳.۸ SemVer (Semantic Versioning) به‌صورت فشرده

[Semantic Versioning](https://semver.org/) نسخه را به‌صورت `MAJOR.MINOR.PATCH` تعریف می‌کند:

| جزء | چه زمانی بالا می‌رود؟ |
|-----|------------------------|
| MAJOR | تغییر ناسازگار در API عمومی |
| MINOR | قابلیت جدید سازگار با قبل |
| PATCH | رفع باگ سازگار با قبل |

پیش‌انتشار و Build:

- `1.0.0-alpha.1`، `1.0.0-rc.2` — Pre-release؛
- `1.0.0+build.42` — متادیتای Build (معمولاً در اولویت مقایسه نادیده گرفته می‌شود).

قرارداد رایج در Git: پیشوند `v` مثل `v1.4.2`. مهم‌تر از خودِ `v`، **ثبات قرارداد تیم** است.

---

## ۱۳.۹ گردش‌کار Release پیشنهادی

1. روی Branch پایدار (مثلاً `main`) از تمیز بودن Working Tree مطمئن شوید: `git status`.
2. Changelog / Release Notes را در Commit جدا یا همراه آخرین Commit آماده کنید.
3. Annotated Tag بسازید:

```bash
git checkout main
git pull --ff-only
git tag -a v1.4.2 -m "v1.4.2: fix auth timeout and docs"
```

4. Tag (و در صورت نیاز Commitهای باقی‌مانده) را Push کنید:

```bash
git push origin main
git push origin v1.4.2
```

5. در GitHub/GitLab از همان Tag یک Release بسازید و Artifact (در صورت وجود) را پیوست کنید.
6. CI را طوری تنظیم کنید که Push شدن Tag با الگوی `v*` Pipeline انتشار را اجرا کند.

Checkout کردن کد یک نسخهٔ قدیمی برای بازرسی:

```bash
git switch --detach v1.4.2
# کار تمام شد → بازگشت
git switch main
```

`--detach` یعنی روی Commit ثابت هستید نه نوک Branch؛ برای ساخت Branch از آن نسخه:

```bash
git switch -c hotfix/1.4.3 v1.4.2
```

---

## ۱۳.۱۰ اشتباهات رایج

1. **ساخت Lightweight برای Release رسمی** — پیام، نویسنده و امضا ندارید؛ Annotated کنید.
2. **فرض اینکه `git push` Tag را می‌برد** — صریح `git push origin <tag>` بزنید.
3. **`git push --tags` با Tagهای آزمایشی محلی** — Tagهای شخصی به Remote می‌روند و تیم را گیج می‌کنند.
4. **جابه‌جایی Tag بعد از اعلام نسخه** — مصرف‌کنندگان همان نام را با محتوای دیگر می‌گیرند؛ نسخهٔ جدید بسازید.
5. **Tag روی Commit اشتباه** — قبل از Tag، `git log -1 --oneline` و در صورت نیاز `git show` را چک کنید.
6. **حذف فقط محلی** — فکر می‌کنید از Remote هم پاک شده؛ باید `--delete` روی Push بزنید.
7. **استفاده از Tag به‌جای Branch برای کار روزانه** — Tag برای نقطهٔ ثابت است؛ توسعه روی Branch بماند.

---

## ۱۳.۱۱ چک‌لیست پایان فصل

- [ ] تفاوت Lightweight و Annotated را با یک جمله توضیح می‌دهم.
- [ ] با `-a` و `-m` یک Annotated Tag می‌سازم و با `git show` می‌خوانم.
- [ ] با `-l "v*"` فهرست فیلترشده می‌گیرم.
- [ ] یک Tag را با `git push origin <tag>` می‌فرستم و می‌دانم `--tags` چه ریسکی دارد.
- [ ] Tag Remote را با `--delete` یا `:refs/tags/...` حذف می‌کنم (روی Repo آزمایشی).
- [ ] یک جریان Release با SemVer و Annotated Tag روی کاغذ یا Repo آزمایشی طراحی می‌کنم.

---

**قبلی:** [۱۲ — Stash و کار موقت](12-stash-and-temporary-work.md) · **بعدی:** [۱۴ — `.gitignore`، Attributes و Git LFS](14-gitignore-attributes-and-lfs.md)
