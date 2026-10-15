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

# ۱۴. Versioning، SemVer و Changelog

بدون نسخهٔ مشخص، Artifact فقط «چیزی که دیروز Build شد» است. CI/CD به یک قرارداد نام‌گذاری نیاز دارد تا Rollback، وابستگی و حرف زدن با انسان ممکن شود.

**هدف یادگیری:** Semantic Versioning را درست به کار ببرید؛ بین نسخهٔ اپلیکیشن، Image Tag و Git Tag تمایز بگذارید؛ Changelog را از روی تاریخچه تولید کنید نه از حافظه.

**پیش‌نیاز:** [فصل ۹ — Release](09-artifacts-releases-and-status-badges.md)

**خروجی پایان فصل:** برای یک کتابخانه و یک سرویس Deployشده دو طرح نسخه می‌نویسید و می‌گویید Pipeline در کدام رویداد نسخه را می‌زند.

**قبلی:** [فصل ۱۳ — مقایسهٔ Platformها](13-gitlab-ci-jenkins-and-platform-comparison.md) | **بعدی:** [فصل ۱۵ — عیب‌یابی Pipeline](15-debugging-failures-and-common-mistakes.md)

---

## ۱۴.۱ چند هویت همزمان

یک Commit می‌تواند چند برچسب داشته باشد:

| هویت | مثال | مخاطب |
|------|------|--------|
| Git SHA | `a1b2c3d` | ماشین، Audit |
| Git Tag | `v1.4.0` | انسان + Pipeline Release |
| SemVer بسته | `1.4.0` در `package.json` | مصرف‌کنندهٔ کتابخانه |
| Image Tag | `1.4.0` و `a1b2c3d` | Orchestrator |
| Build number | `run-1842` | پشتیبانی، کمتر پایدار |

قانون: **SHA همیشه حقیقت است.** Tag و SemVer باید به یک SHA اشاره کنند. اگر `v1.4.0` را جابه‌جا Force-بزنید، همهٔ CDها دروغ می‌گویند — Tag Release را متحرک نکنید.

---

## ۱۴.۲ Semantic Versioning (SemVer)

قرارداد `MAJOR.MINOR.PATCH`:

| جزء | کی بالا می‌رود | مثال |
|-----|----------------|------|
| MAJOR | تغییر ناسازگار API عمومی | حذف Endpoint بدون نسخهٔ جدید مسیر |
| MINOR | قابلیت سازگار با قبل | فیلد JSON اختیاری جدید |
| PATCH | رفع باگ سازگار | اصلاح محاسبه |

پیش‌انتشار: `1.4.0-rc.1`. Build metadata: `1.4.0+gha.1842` (معمولاً در مقایسهٔ تقدم SemVer نادیده گرفته می‌شود).

SemVer برای **API عمومی کتابخانه** طراحی شده. برای اپ موبایل یا سرویس داخلی که مصرف‌کنندهٔ خارجی ندارد، تیم‌ها گاهی CalVer (`2026.09.17`) یا فقط SHA استفاده می‌کنند. اشکالی ندارد اگر مستند باشد. دروغ گفتن «SemVer داریم» در حالی که هر Deploy را MAJOR می‌زنید، بدتر از CalVer صادق است.

Breaking change در HTTP API بهتر است با نسخه‌کردن مسیر (`/v2`) همراه شود نه فقط عدد پکیج.

---

## ۱۴.۳ چه کسی عدد را می‌زند؟ انسان یا Pipeline؟

سه الگو:

1. **انسان در PR:** `package.json` را عوض می‌کند، Review می‌بیند، Tag بعد از Merge. شفاف، کند.
2. **Human Tag:** روی `main` سبز، انسان `git tag v1.4.0` می‌زند، CI Publish می‌کند. مناسب Delivery.
3. **Automatic bump:** ابزار Conventional Commits (`feat:` → MINOR، `fix:` → PATCH) روی Merge به `main` نسخه می‌زند و Tag می‌گذارد. مناسب کتابخانه و Deployment پیوسته.

Conventional Commits نمونه:

```text
feat(auth): add optional passkey login
fix(api): handle empty cart total
chore(ci): pin node 20
```

`chore` معمولاً نسخه را بالا نمی‌برد. اگر پیام‌ها شل باشند، اتوماسیون نسخهٔ بی‌معنی می‌سازد — پس قرارداد Commit بخشی از CI است نه زیبایی.

ابزارهایی مثل `semantic-release` همین الگو را پیاده می‌کنند. قبل از روشن کردن روی Prod، روی Repo آزمایشی ببینید چه Tagهایی می‌سازد.

---

## ۱۴.۴ Changelog

Changelog برای انسان است: چه چیزی در `1.4.0` نسبت به `1.3.2` عوض شد.

منبع خوب: PRهای Merge شده یا Conventional Commits، نه حافظهٔ Lead در روز Release.

Keep a Changelog ساختار رایجی است: Added / Changed / Fixed / Security. فایل `CHANGELOG.md` در Git باشد تا Review شود.

تولید خودکار از Commit:

- مزیت: فراموش نمی‌شود؛
- ضرر: `fix typo`های noisey؛ نیاز به فیلتر `chore`.

Release Notes در GitHub Release می‌تواند از همان Changelog بریده شود. بازاریابی را با Changelog مهندسی قاطی نکنید؛ لینک جدا بدهید.

---

## ۱۴.۵ نسخه در Pipeline

کارهای CI مرتبط:

- چک کند Tag با `package.json` یکی است؛
- جلوگیری از Publish دوبارهٔ همان نسخه به npm/PyPI (immutable)؛
- نوشتن نسخه روی Binary (`--version` در CLI باید با Tag بخواند).

```yaml
- name: Check tag matches package
  if: startsWith(github.ref, 'refs/tags/v')
  run: |
    TAG=${GITHUB_REF_NAME#v}
    PKG=$(node -p "require('./package.json').version")
    test "$TAG" = "$PKG"
```

برای Image: علاوه بر Tag SemVer، Tag SHA را Push کنید. Orchestrator Prod را روی Digest قفل کنید.

---

## ۱۴.۶ Monorepo و چند نسخه

در Monorepo هر بسته می‌تواند SemVer خودش را داشته باشد. Pipeline باید فقط بسته‌های تغییرکرده را Publish کند (path filter، ابزارهایی مثل Nx/Changesets). یک عدد نسخه برای کل Repo معمولاً برای کتابخانه‌های مستقل دروغ است؛ برای یک محصول تک‌ارتفاکت (یک Image) یک نسخه کافی است.

---

## ۱۴.۷ وابستگی و قفل

نسخهٔ **شما** با نسخهٔ **وابستگی** فرق دارد. CI باید از Lockfile نصب کند (فصل ۱). Dependabot/Renovate PR می‌سازند؛ CI همان PR را تست می‌کند. bump وابستگی MAJOR را بدون خواندن Changelog آن بسته Merge نکنید.

---

## ۱۴.۸ چک‌لیست

- [ ] SHA روی هر Artifact قابل بازیابی است؛
- [ ] Tag Release immutable است؛
- [ ] قرارداد SemVer یا جایگزین مستند است؛
- [ ] Changelog یا Release Notes از روی تاریخچه ساخته می‌شود؛
- [ ] Publish تکراری همان نسخه شکست می‌خورد نه overwrite بی‌صدا (اگر Registry اجازه بدهد).

---

**جمع‌بندی:** نسخه قرارداد بین انسان، Registry و Rollback است. SHA را پنهان نکنید؛ SemVer را فقط جایی که API عمومی دارید جدی بگیرید؛ Changelog را از حافظه ننویسید.

**قبلی:** [فصل ۱۳ — مقایسهٔ Platformها](13-gitlab-ci-jenkins-and-platform-comparison.md) | **بعدی:** [فصل ۱۵ — عیب‌یابی Pipeline](15-debugging-failures-and-common-mistakes.md)
