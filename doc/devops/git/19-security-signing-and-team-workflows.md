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

# ۱۹. امنیت، Signing و گردش‌کار تیمی

Git به‌تنهایی هویت واقعی نویسنده را تضمین نمی‌کند؛ فقط آنچه در Config یا Metadata (فراداده) Commit نوشته‌اید را ثبت می‌کند. در تیم، بدون Signing (امضا)، Branch Protection (محافظت از شاخه) و گردش‌کار مشخص، اشتباه یا سوءاستفاده به‌راحتی وارد `main` می‌شود.

**هدف یادگیری:** هویت Commit را با GPG/SSH امضا و Verify کنید؛ Secret را از تاریخچه دور نگه دارید؛ Protected Branch و CODEOWNERS را بفهمید؛ بین Trunk-based، GitHub Flow و Git Flow انتخاب آگاهانه کنید.

**پیش‌نیاز:** [فصل ۱۸ — داخلی‌ها: Object، Ref و Plumbing](18-internals-objects-refs-and-plumbing.md)؛ آشنایی با Push/Pull از [فصل ۹](09-remote-fetch-pull-push.md) و Tag از [فصل ۱۳](13-tags-releases-and-notes.md).

**خروجی پایان فصل:** می‌توانید Commit/Tag امضا‌شده بسازید و Verify کنید؛ سیاست «هرگز Credential در Repo» را اعمال کنید؛ برای تیم کوچک/متوسط یک Workflow و قواعد PR پیشنهاد دهید.

**قبلی:** [داخلی‌ها](18-internals-objects-refs-and-plumbing.md) | **بعدی:** [عیب‌یابی و Performance](20-troubleshooting-performance-and-pitfalls.md)

---

## ۱۹.۱ چرا هویت را Verify کنیم؟

### اشتباه رایج در `user.email` و `user.name`

هر Commit فیلدهای Author (نویسنده) و Committer (ثبت‌کننده) دارد. این مقادیر از `git config` می‌آیند مگر Override شوند:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@company.com"
git config user.email   # سطح local پروژه را هم چک کنید
```

دام‌های رایج:

| دام | پیامد |
|-----|--------|
| ایمیل شخصی روی Repo سازمانی | Commit به حساب سازمانی Linked نمی‌شود؛ آمار و Ownership (مالکیت) اشتباه |
| ایمیل اشتباه تایپی | GitHub/GitLab شما را به‌عنوان Author نمی‌شناسد |
| چند هویت روی یک ماشین بدون `includeIf` | Commitهای پروژهٔ A با هویت پروژهٔ B |
| `user.email` خالی یا ساختگی | تاریخچهٔ غیرقابل‌اعتماد برای Audit (ممیزی) |

> Git محتوا را Hash می‌کند؛ هویت Author را به‌صورت رمزنگاری‌شده ثابت نمی‌کند مگر Signing فعال باشد.

### مفهوم Commit Spoofing (جعل هویت Commit)

هر کسی می‌تواند محلی بنویسد:

```bash
git -c user.name="Alice" -c user.email="alice@company.com" commit -m "fix"
```

بدون Signing، Remote فقط یک رشتهٔ نام/ایمیل می‌بیند. **Spoofing** یعنی ثبت Commit با هویت جعلی. Signing با کلید خصوصی شما ثابت می‌کند «این Commit با کلیدی که به این هویت Linked است ساخته شده» — نه فقط «کسی این رشته را در Config گذاشته».

چه چیزهایی Signing را کامل نمی‌کنند؟

- Signing جایگزین Code Review نیست؛
- Signing جایگزین Protected Branch نیست؛
- Signing به‌تنهایی Secret را از Diff حذف نمی‌کند.

---

## ۱۹.۲ Signing با GPG و SSH

دو مسیر رایج: **GPG** (سنتی، گسترده) و **SSH** (ساده‌تر اگر همین کلید را برای `git@` دارید).

### آماده‌سازی مفهومی

1. یک Key Pair (جفت کلید) بسازید یا از کلید موجود استفاده کنید.
2. کلید عمومی را به GitHub/GitLab اضافه کنید (بخش SSH/GPG keys).
3. به Git بگویید با کدام کلید و کدام روش امضا کند.
4. روی Host، Verification را برای Branchهای حساس اجباری کنید (اختیاری ولی توصیه‌شده).

### پیکربندی GPG (خلاصه عملی)

```bash
# فهرست کلیدها (ابزار خارج از Git؛ معمولاً gpg)
gpg --list-secret-keys --keyid-format=long

git config --global user.signingkey YOUR_KEY_ID
git config --global commit.gpgsign true
git config --global gpg.program gpg
```

روی Windows گاهی مسیر کامل `gpg.exe` لازم است. اگر امضا در ترمینال گیر کرد، Agent مربوط به Passphrase را بررسی کنید.

### پیکربندی SSH Signing

```bash
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
```

فایل مجاز بودن کلیدها (بسته به نسخهٔ Git/Host):

```bash
git config --global gpg.ssh.allowedSignersFile ~/.config/git/allowed_signers
```

فرمت `allowed_signers` معمولاً شبیه این است (جزئیات را از مستند Host بخوانید):

```text
you@company.com namespaces="git" ssh-ed25519 AAAA... comment
```

### امضای Commit و Tag

| فرمان | معنی |
|-------|------|
| `git commit -S` | یک Commit را امضا کن (حتی اگر `commit.gpgsign` خاموش باشد) |
| `git commit -S -m "msg"` | امضا + پیام |
| `git config commit.gpgsign true` | همهٔ Commitهای بعدی به‌صورت پیش‌فرض امضا شوند |
| `git tag -s v1.2.0 -m "release"` | Annotated Tag امضا‌شده |
| `git tag -a v1.2.0` | Annotated بدون امضا (متفاوت از `-s`) |

مثال:

```bash
git commit -S -m "fix: correct invoice rounding"
git tag -s v2.0.0 -m "release 2.0.0"
```

### Verify کردن امضا

```bash
git log --show-signature -5
git verify-commit HEAD
git verify-tag v2.0.0
git show --show-signature HEAD
```

خروجی خوب معمولاً عبارت‌هایی مثل `Good signature` / وضعیت Verified روی Host را نشان می‌دهد. اگر کلید عمومی در `allowedSigners` یا Keyring نباشد، محلی «نامعتبر» دیده می‌شود حتی اگر روی GitHub سبز باشد — دو لایه را جدا بفهمید: **Verify محلی Git** و **Verify پلتفرم**.

### دام‌های Signing

- Amend بعد از Push روی Commit امضا‌شده → Commit جدید؛ نیاز به Force با احتیاط و امضای دوباره؛
- Rebase تاریخچهٔ مشترک → همهٔ Commitهای بازنویسی‌شده باید دوباره امضا شوند (`rebase` با تنظیمات مربوط به `gpgSign`)؛
- CI که Commit می‌سازد بدون کلید → یا Bot Signing جدا، یا استثنا در سیاست؛
- فراموش کردن افزودن کلید عمومی به Host → امضا محلی هست، Verified روی UI نیست.

---

## ۱۹.۳ Secret در تاریخچه

### قانون طلایی

**هرگز** API Key، رمز، Private Key، فایل `.env` واقعی، یا Token را Commit نکنید — حتی در Repo خصوصی. Clone بعدی، Fork، Backup و Log CI همان Secret را پخش می‌کنند.

پیشگیری عملی:

| لایه | ابزار / کار |
|------|-------------|
| محلی | `.gitignore` برای `.env`، `*.pem`، `credentials*` |
| قبل از Commit | Pre-commit Hook یا Secret Scanner (مثل gitleaks، detect-secrets) |
| Host | Secret scanning روی Push/PR |
| فرآیند | Template `.env.example` بدون مقدار واقعی |

اگر Secret را Stage کردید ولی هنوز Commit نکرده‌اید:

```bash
git restore --staged path/to/secret.env
# فایل را از Working Tree هم پاک یا به خارج از Repo ببرید
```

اگر فقط در آخرین Commit (منتشرنشده) است: Amend / Reset نرم طبق [فصل ۱۱](11-undo-reset-restore-revert-clean.md) — سپس Secret را Rotate کنید اگر احتمال لو رفتن هست.

### پاک‌سازی تاریخچه (سطح بالا — خطرناک)

اگر Secret وارد چند Commit شده و Push شده:

1. **فوراً Credential را Rotate/Revoke کنید** (مهم‌تر از پاک کردن Git).
2. تاریخچه را با ابزار بازنویسی تاریخچه پاک کنید — نه با یک Commit جدید که فقط فایل را حذف کند (فایل در Objectهای قدیمی می‌ماند).

ابزارهای رایج (فقط اشارهٔ سطح بالا):

| ابزار | نقش |
|-------|-----|
| [`git filter-repo`](https://github.com/newren/git-filter-repo) | بازنویسی مدرن و توصیه‌شدهٔ تاریخچه |
| BFG Repo-Cleaner | حذف فایل/Blobهای بزرگ یا Secret از تاریخچه |
| `git filter-branch` | قدیمی‌تر؛ معمولاً دیگر پیش‌فرض توصیه نیست |

> هشدار: این کارها History Rewrite هستند. همهٔ Cloneها باید Force-sync شوند؛ PRهای باز می‌شکنند؛ بدون هماهنگی تیم ممنوع است. جزئیات اجرایی را فقط روی Repo آزمایشی و با Runbook تیم انجام دهید — این فصل دستورالعمل حمله یا پاک‌سازی کور ارائه نمی‌دهد.

بعد از پاک‌سازی موفق: همهٔ Secretهای درگیر را همچنان Rotate‌شده فرض کنید.

---

## ۱۹.۴ Protected Branches و CODEOWNERS

### Protected Branch (شاخهٔ محافظت‌شده)

روی `main` / `master` / `release/*` معمولاً:

| قاعده | چرا |
|-------|-----|
| منع Push مستقیم | همه چیز از PR عبور کند |
| Require Pull Request Review | حداقل یک چشم انسان |
| Require status checks (CI) | تست/Lint سبز قبل از Merge |
| Require signed commits | هویت امضا‌شده |
| Restrict who can push | فقط Bot یا Release Manager |
| منع Force Push / حذف Branch | جلوگیری از بازنویسی تاریخچهٔ مشترک |

مفهومی: Protection روی Host است نه داخل خود Git محلی؛ Clone محلی همچنان `reset --hard` می‌کند ولی Push رد می‌شود.

### CODEOWNERS (مفهومی)

فایل `CODEOWNERS` می‌گوید برای مسیرهای خاص چه کسانی باید Review کنند:

```text
# مثال مفهومی
*                    @team-leads
/src/payments/       @payments-owners @security-team
/.github/workflows/  @platform-team
/docs/               @tech-writers
```

نکته‌ها:

- Owner جایگزین تست خودکار نیست؛
- مسیرهای حساس (Hook، CI، Secret template، Infra) Owner سخت‌گیرانه‌تر بگیرند؛
- CODEOWNERS بدون Branch Protection که Review را اجباری کند، فقط راهنماست.

---

## ۱۹.۵ مقایسهٔ Workflowها

| مدل | ایدهٔ اصلی | مناسب برای | هزینه |
|-----|------------|------------|-------|
| **Trunk-based** | همه به‌سرعت به یک Trunk (`main`) Merge می‌کنند؛ Feature Flag برای کارهای ناتمام | تیم‌های با CI قوی و Release مکرر | نیاز به انضباط تست و Flag |
| **GitHub Flow** | Branch کوتاه‌عمر از `main` → PR → Merge به `main` → Deploy | اکثر محصولات وب و تیم‌های کوچک/متوسط | Branch بلند‌عمر ممنوع |
| **Git Flow** | `main` + `develop` + `feature/*` + `release/*` + `hotfix/*` | محصول با Releaseهای نسخه‌ای سنگین و چند خط نگهداری | پیچیدگی و Mergeهای بیشتر |

راهنمای انتخاب سریع:

```text
تیم کوچک، Deploy مداوم؟     → GitHub Flow یا Trunk-based
چند نسخهٔ همزمان در Production؟ → Git Flow یا تغییرات کنترل‌شده روی release branches
CI ضعیف / بدون Review؟       → اول Protection و CI؛ بعد مدل Branch
```

هیچ مدلی جادو نیست: بدون Review و تست، هر سه شکست می‌خورند.

### Conventional Commits و بهداشت PR (خلاصه)

**Conventional Commits** پیام را ساخت‌یافته می‌کند:

```text
feat(api): add invoice PDF export
fix(auth): handle expired refresh token
docs: clarify signing setup
chore(ci): cache pnpm store
```

مزایا: Changelog خودکار، SemVer ساده‌تر، Review سریع‌تر.

بهداشت PR:

- یک موضوع در هر PR؛ Diff کوچک‌تر بهتر Review می‌شود؛
- عنوان و توضیح «چرا» را بگویید نه فقط «چه»؛
- قبل از Request Review: `rebase`/`merge` با پایهٔ به‌روز، Conflict حل‌شده، CI محلی اگر دارید؛
- Commitهای WIP را قبل از Merge با Interactive Rebase تمیز کنید — فقط روی Branch شخصی؛
- بعد از Merge، Branch را حذف کنید تا نویز نماند.

لینک مفهومی به [فصل ۵](05-commit-message-and-amend.md)، [فصل ۱۰](10-rebase-interactive-and-vs-merge.md) و [فصل ۱۷](17-hooks-ci-and-automation.md).

---

## ۱۹.۶ چک‌لیست امنیتی و تیمی

- [ ] `user.name` / `user.email` برای این Repo درست است (`git config --show-origin user.email`)
- [ ] Signing با GPG یا SSH پیکربندی و یک‌بار با `git log --show-signature` تأیید شده
- [ ] `.env` و کلیدها در `.gitignore` هستند؛ Secret Scanner در Pre-commit یا CI هست
- [ ] می‌دانید اگر Secret Push شد اول Rotate است بعد History Rewrite
- [ ] `main` Protected است: PR + Review + CI (+ در صورت نیاز Signed commits)
- [ ] CODEOWNERS برای مسیرهای حساس تعریف شده
- [ ] Workflow تیم مکتوب است (Trunk / GitHub Flow / Git Flow) و Branch بلند‌عمر ممنوع یا محدود است
- [ ] قالب Conventional Commit یا راهنمای پیام Commit در Repo هست
- [ ] Force Push به Branch مشترک از نظر سیاست ممنوع یا فقط برای Maintainers است

---

## ۱۹.۷ جمع‌بندی

امنیت Git ترکیبی از **هویت امضا‌شده**، **جلوگیری از Secret**، **محافظت Branch روی Host** و **گردش‌کار انسانی** است. Signing دروغ Author را سخت می‌کند؛ Protection دروغ «بدون Review وارد main شد» را سخت می‌کند؛ Scanner دروغ «Secret را بعداً پاک می‌کنیم» را بی‌اثر می‌کند.

**قبلی:** [داخلی‌ها](18-internals-objects-refs-and-plumbing.md)  
**بعدی:** [عیب‌یابی، Performance و دام‌ها](20-troubleshooting-performance-and-pitfalls.md)
