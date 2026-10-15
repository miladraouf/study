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

# ۱۱. راه‌اندازی Worktree: `worktrees.json`، وابستگی و Env

**هدف یادگیری:** هر Worktree جدید را با حداقل اصطکاک به حالت «قابل کار برای Agent» برسانید.

**پیش‌نیاز:** [فصل ۱۰](10-everyday-mistakes.md)؛ [فصل ۸](08-cursor-worktree-and-agents-window.md)

**خروجی پایان فصل:** یک `.cursor/worktrees.json` مناسب پروژهٔ خودتان طراحی کنید.

---

## ۱۱.۱ مشکل واقعی

ساخت Worktree فقط کد را Checkout می‌کند. معمولاً کم دارید:

- وابستگی‌ها
- فایل Env
- Generatableها (Prisma Client، OpenAPI و غیره)
- گاهی Migration یا Seed سبک

اگر Setup دستی بماند، Parallel Agents از دقیقهٔ اول می‌لنگند.

## ۱۱.۲ فایل `.cursor/worktrees.json`

Cursor هنگام ساخت Worktree (Agents Window، IDE، CLI) این فایل را می‌خواند. ترتیب جستجو:

1. در مسیر خود Worktree
2. در Root پروژه

کلیدها:

| کلید | نقش |
|------|-----|
| `setup-worktree-unix` | macOS/Linux (اولویت روی Unix) |
| `setup-worktree-windows` | Windows |
| `setup-worktree` | Fallback عمومی |

هر کلید یا آرایهٔ فرمان است یا مسیر یک Script نسبی به محل فایل.

متغیر مفید: `ROOT_WORKTREE_PATH` به Main Checkout اشاره می‌کند (برای کپی `.env`).

## ۱۱.۳ مثال Node.js

```json
{
  "setup-worktree-unix": [
    "npm ci",
    "cp \"$ROOT_WORKTREE_PATH/.env\" .env"
  ],
  "setup-worktree-windows": [
    "npm ci",
    "copy \"%ROOT_WORKTREE_PATH%\\.env\" .env"
  ]
}
```

با pnpm/bun معمولاً سریع‌تر است:

```json
{
  "setup-worktree": [
    "pnpm install",
    "pnpm exec prisma generate"
  ]
}
```

## ۱۱.۴ مثال Python

```json
{
  "setup-worktree-unix": [
    "python -m venv .venv",
    ". .venv/bin/activate && pip install -r requirements.txt",
    "cp \"$ROOT_WORKTREE_PATH/.env\" .env"
  ],
  "setup-worktree-windows": [
    "python -m venv .venv",
    ".\\.venv\\Scripts\\pip install -r requirements.txt",
    "copy \"%ROOT_WORKTREE_PATH%\\.env\" .env"
  ]
}
```

## ۱۱.۵ مثال Script فایل (پیچیده)

`.cursor/worktrees.json`:

```json
{
  "setup-worktree-windows": "setup-worktree-windows.ps1",
  "setup-worktree-unix": "setup-worktree-unix.sh"
}
```

`setup-worktree-windows.ps1` کنار همان فایل:

```powershell
$ErrorActionPreference = 'Stop'
pnpm install
if (Test-Path "$env:ROOT_WORKTREE_PATH\.env") {
  Copy-Item "$env:ROOT_WORKTREE_PATH\.env" .env -Force
}
pnpm exec prisma generate
Write-Host "Worktree setup complete"
```

## ۱۱.۶ چه چیزی را Setup نکنید؟

- Symlink کردن `node_modules` به Main — می‌تواند Main را خراب کند؛ Cursor هم توصیه به اجتناب کرده
- Seed سنگین Production-like در هر Worktree — کند و خطرناک
- کپی کور Secretهای Production
- بالا آوردن کل Docker Compose اگر همهٔ Agentها هم‌زمان پورت مشترک می‌خواهند

حداقل لازم برای «تست واحد + ویرایش» را خودکار کنید؛ محیط کامل را آگاهانه روشن کنید.

## ۱۱.۷ Setup دستی وقتی Cursor نیست

همان ایده‌ها در README تیم:

```bash
git worktree add ../wt -b feat/x
cd ../wt
make bootstrap   # یا task setup
```

`make bootstrap` باید همان کار `worktrees.json` را بکند تا Local و Cursor یکی شوند.

## ۱۱.۸ عیب‌یابی Setup

1. Output panel → `Worktrees Setup`
2. فرمان‌ها را دستی در پوشهٔ Worktree اجرا کنید
3. مسیر `.env` و Permission را چک کنید
4. روی Windows تفاوت `copy` و `cp` و Quoteها را جدی بگیرید

## ۱۱.۹ قالب حداقل برای اکثر پروژه‌ها

```json
{
  "setup-worktree-windows": [
    "pnpm install"
  ],
  "setup-worktree-unix": [
    "pnpm install"
  ]
}
```

بعداً کپی Env و Generate را اضافه کنید وقتی درد واقعی دیدید — نه از روز اول همه چیز را پیچیده کنید.

## ۱۱.۱۰ جمع‌بندی

Worktree بدون Bootstrap نصف Isolation است. `worktrees.json` همان «onboard خودکار Agent» است: نصب، Env امن، Generate؛ بدون Symlink خطرناک و بدون Seed سنگین پیش‌فرض.

**قبلی:** [اشتباهات روزمره](10-everyday-mistakes.md) · **بعدی:** [Best-of-N](12-best-of-n-and-competing-solutions.md)
