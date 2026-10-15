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

# ۶. `log`، `show`، `blame` و پیمایش تاریخچه

بعد از Commit باید بتوانید تاریخچه را بخوانید: چه کسی، چه زمانی، چه تغییری، روی کدام مسیر. ابزارهای اصلی این فصل همگی عمدتاً **خواندنی** هستند و Working Tree / Index را عوض نمی‌کنند.

**پیش‌نیاز:** [فصل ۵ — commit و amend](05-commit-message-and-amend.md)

**خروجی پایان فصل:** با Optionهای پرکاربرد `git log` تاریخچه را فیلتر و مصور می‌کنید؛ یک Commit یا Tag را با `show` باز می‌کنید؛ با `blame` خط‌ها را به Commit نسبت می‌دهید؛ و از `shortlog` و Pretty Format برای خلاصه استفاده می‌کنید.

---

**قبلی:** [فصل ۵](05-commit-message-and-amend.md) | **بعدی:** [فصل ۷ — Branch و checkout](07-branch-switch-and-checkout.md)

## ۶.۱ `git log` — مرور Commitها

```bash
git log
git log --oneline
git log --oneline --graph --decorate --all
```

| Option | معنی |
|--------|------|
| `--oneline` | یک خط برای هر Commit (Hash کوتاه + Subject) |
| `--graph` | رسم ASCII شاخه‌ها و Mergeها |
| `--decorate` | نمایش نام Branch/Tag کنار Commit |
| `--all` | همهٔ Refها نه فقط Branch فعلی |
| `-n <count>` / `-<n>` | محدود کردن تعداد (مثلاً `-n 20` یا `-10`) |
| `--author=<pattern>` | فیلتر نویسنده |
| `--since=` / `--until=` | بازهٔ زمانی |
| `--grep=<pattern>` | جستجو در پیام Commit |
| `-p` / `--patch` | نمایش Diff هر Commit |
| `--stat` | آمار فایل‌های تغییرکرده |
| `--follow` | دنبال کردن فایل بعد از Rename (معمولاً با یک مسیر) |
| `-- path` | فقط Commitهایی که آن مسیر را لمس کرده‌اند |

نمونه‌های ترکیبی:

```bash
git log --oneline --graph --decorate --all -n 30
git log --author="Maryam" --since="2026-01-01" --until="2026-09-01"
git log --grep="fix:" --oneline
git log -p -n 3
git log --stat -- src/auth/
git log --follow -- onboarding.md
git log main..feature --oneline
git log --merges --oneline
git log --no-merges --oneline
```

### بازه بین دو Ref

| عبارت | معنی آموزشی |
|-------|-------------|
| `git log A..B` | Commitهایی که به B می‌رسند ولی به A نه |
| `git log A...B` | Commitهای reachable از یکی از دو طرف ولی نه از هر دو (متقارن) |

برای Review شاخه: اغلب `git log main..feature` «چه چیزی روی feature هست که در main نیست».

## ۶.۲ `git show` — جزئیات یک Object

```bash
git show
git show HEAD
git show abc1234
git show v1.2.0
git show HEAD:src/app.js
git show --stat HEAD
git show -1 --name-only
```

رفتار رایج برای Commit:

- متادیتای Author/Date/پیام؛
- Diff نسبت به Parent (برای Merge رفتار خاصی دارد).

برای Tag Annotated، `show` پیام Tag و Commit اشاره‌شده را هم نمایش می‌دهد.

| هدف | فرمان |
|-----|--------|
| آخرین Commit | `git show` یا `git show HEAD` |
| Commit با Hash | `git show <sha>` |
| فایل در یک Revision | `git show <rev>:<path>` |
| فقط نام فایل‌ها | `git show --name-only <rev>` |

## ۶.۳ `git blame` — نسبت خط به Commit

```bash
git blame README.md
git blame -L 10,40 src/app.js
git blame -L 10,+30 src/app.js
git blame -w src/app.js
```

| Option | معنی |
|--------|------|
| `-L <start>,<end>` | محدود به بازهٔ خطوط |
| `-L <start>,+N` | از خط start به اندازهٔ N خط |
| `-w` | نادیده گرفتن تغییر فقط فاصله |
| `-C` / `-M` | تشخیص Move/Copy بین‌فایلی (پیشرفته‌تر) |

خروجی هر خط معمولاً شامل Hash کوتاه، Author، تاریخ و محتوای خط است. برای یافتن «این باگ از کی آمده» ابتدا `blame`، سپس `show <sha>`.

```bash
git blame -L 80,120 src/pay/gateway.js
git show a1b2c3d
```

## ۶.۴ `git shortlog` — خلاصه بر اساس Author

```bash
git shortlog
git shortlog -sn
git shortlog -sn --all --since="2026-01-01"
```

| Option | معنی |
|--------|------|
| `-s` | فقط تعداد |
| `-n` | مرتب بر اساس تعداد |
| `-e` | نمایش ایمیل |
| `--all` | همهٔ Refها |

کاربرد: گزارش مشارکت، Retrospective، یا پیدا کردن Authorهای فعال — نه جایگزین `log -p`.

## ۶.۵ Pretty Format به‌صورت مختصر

```bash
git log --pretty=oneline
git log --pretty=short
git log --pretty=fuller
git log --pretty=format:"%h %ad %an %s" --date=short
git log --pretty=format:"%C(yellow)%h%Creset %s %C(cyan)(%cr)%Creset"
```

| Placeholder رایج | معنی |
|------------------|------|
| `%H` / `%h` | Hash کامل / کوتاه |
| `%an` / `%ae` | Author name / email |
| `%ad` / `%ar` / `%cr` | تاریخ Author / نسبی |
| `%s` | Subject |
| `%d` | Decoratorها (Branch/Tag) |
| `%n` | خط جدید |

برای Alias پایدار:

```bash
git config --global alias.lg "log --graph --pretty=format:'%Cred%h%Creset -%C(yellow)%d%Creset %s %Cgreen(%cr) %C(bold blue)<%an>%Creset' --abbrev-commit --all"
```

## ۶.۶ لمس نواحی

| فرمان | Working Tree | Index | Repository |
|-------|:------------:|:-----:|:----------:|
| `git log` | | | خواندن |
| `git show` | | | خواندن |
| `git blame` | خواندن فایل فعلی برای نمایش خطوط | | خواندن تاریخچه |
| `git shortlog` | | | خواندن |

این فرمان‌ها تاریخچه را بازنویسی نمی‌کنند. برای تغییر تاریخچه به فصل‌های Undo / Rebase مراجعه کنید.

## ۶.۷ سناریوی عیب‌یابی با تاریخچه

1. ببینید آخرین تغییرهای Branch چیست: `git log --oneline -n 15`.
2. فایل مشکوک را محدود کنید: `git log -p -- path/to/file`.
3. خط را به Commit وصل کنید: `git blame -L ...`.
4. خود Commit را باز کنید: `git show <sha>`.
5. اگر Rename رخ داده: `git log --follow -- path`.

## ۶.۸ اشتباهات رایج

1. فراموش کردن `--` قبل از مسیر وقتی نام فایل شبیه Option/Ref است.
2. انتظار دیدن Commitهای Branch دیگر بدون `--all` یا نام Ref.
3. تفسیر غلط `A..B` در مقایسهٔ Branchها.
4. اتکا به `blame` روی فایلی که Formatters کل فایل را در یک Commit عوض کرده‌اند (نویز تاریخچه).
5. فرض اینکه `shortlog` کیفیت Review را می‌دهد — فقط آمار Author است.

## ۶.۹ تمرین کوتاه

```bash
git log --oneline --graph --decorate -n 20
git log --author="$(git config user.name)" --oneline -n 10
git log --stat -n 1
git show HEAD
git shortlog -sn -n 5

# اگر فایلی دارید:
git blame -L 1,20 README.md
```

## ۶.۱۰ چک‌لیست پایان فصل

- [ ] `log` را با `--oneline --graph --decorate --all` بلدم.
- [ ] فیلترهای `--author`، `--since`، `--grep`، `-p`، `--stat`، `--follow` و path را می‌شناسم.
- [ ] با `show` یک SHA یا Tag را باز می‌کنم.
- [ ] `blame -L` را برای بازهٔ خطوط به‌کار می‌برم.
- [ ] `shortlog -sn` و یک Pretty Format ساده را امتحان کرده‌ام.

---

**قبلی:** [فصل ۵](05-commit-message-and-amend.md) | **بعدی:** [فصل ۷ — Branch و checkout](07-branch-switch-and-checkout.md)
