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

# ۱۴. Isolation زمان اجرا: پورت، DB، Env و Artifact

**هدف یادگیری:** بعد از جدا کردن فایل‌ها، منابع Runtime مشترک را هم کنترل کنید.

**پیش‌نیاز:** [فصل ۱۳](13-review-apply-merge-and-pr.md)

**خروجی پایان فصل:** برای پروژهٔ خودتان بگویید کدام منابع Runtime باید جدا، اشتراکی یا سریالی باشند.

---

## ۱۴.۱ چرا فایل جدا کافی نیست؟

دو Worktree هنوز روی یک OS اجرا می‌شوند:

- یک جدول پورت‌ها
- اغلب یک Docker Engine
- ممکن است یک Postgres محلی
- Cacheها و فایل‌های قفل در مسیرهای Global

Agent A سرور را بالا می‌آورد؛ Agent B همان پورت را می‌خواهد و شکست می‌خورد — یا بدتر، به سرور A وصل می‌شود و فکر می‌کند کد خودش را تست می‌کند.

## ۱۴.۲ پورت‌ها

الگوی ساده: به هر Worktree یک پایهٔ پورت بدهید.

| Worktree | App | API |
|----------|-----|-----|
| اصلی | 3000 | 8080 |
| A | 3010 | 8081 |
| B | 3020 | 8082 |

مثال Env:

```env
PORT=3010
API_PORT=8081
```

در `package.json` یا Compose، پورت Hardcode را با Env جایگزین کنید.

اگر فقط یکی نیاز به Dev Server دارد، بقیه را روی Unit Test نگه دارید — ارزان‌ترین Isolation.

## ۱۴.۳ دیتابیس

گزینه‌ها از سبک به سنگین:

1. **سریالی:** فقط یک Agent Migration/Integration می‌زند
2. **Database جدا per Worktree:** `myapp_wt_a`, `myapp_wt_b`
3. **Schema جدا** در یک Instance (اگر ابزار پشتیبانی می‌کند)
4. **Container جدا** با پورت Host متفاوت
5. **Cloud/Testcontainers** برای Isolation قوی‌تر

نمونه URL:

```env
DATABASE_URL=postgres://postgres:postgres@localhost:5432/myapp_feat_invoice
```

Migration را روی DB اشتراکی بدون هماهنگی اجرا نکنید.

## ۱۴.۴ Env و Secret

- هر Worktree می‌تواند `.env` خودش را داشته باشد (کپی از Root در Setup)
- مقدارهای متفاوت برای پورت/DB/نام سرویس
- Secret واقعی Production را در Worktreeهای آزمایشی نریزید
- `.env` را Commit نکنید؛ در Ignore بماند

برای جزئیات امنیتی بیشتر: [فصل ۲۰](20-security-secrets-and-hooks.md).

## ۱۴.۵ Artifactها و وابستگی‌ها

| منبع | توصیه |
|------|--------|
| `node_modules` / venv | جدا per Worktree؛ Symlink نکنید |
| Build output (`dist`, `target`) | جدا (خودبه‌خود در هر پوشه) |
| Cache پکیج‌منیجر Global | اشتراک معمولاً OK |
| Docker Volumes با نام ثابت | خطرناک اگر موازی نوشته شوند |
| فایل‌های در `/tmp` با نام ثابت | نام را با Branch/Worktree Suffix کنید |

## ۱۴.۶ Docker Compose

نام پروژه را جدا کنید:

```bash
docker compose -p myapp_feat_invoice up -d
```

یا در `.env`:

```env
COMPOSE_PROJECT_NAME=myapp_feat_invoice
```

وگرنه Container/Volume با نام یکسان بین Worktreeها تصادم می‌کند.

## ۱۴.۷ چک‌لیست قبل از دو Dev Server

- [ ] `PORT`ها متفاوت‌اند
- [ ] `DATABASE_URL`ها متفاوت‌اند یا فقط یکی DB لازم دارد
- [ ] `COMPOSE_PROJECT_NAME` جدا است
- [ ] Queue/Redis با DB Index یا Instance جدا هستند
- [ ] هر Agent می‌داند کدام URL را تست کند

## ۱۴.۸ استراتژی «یک Runtime، چند Writer»

گاهی عاقلانه است فقط فایل‌ها موازی باشند و Runtime یکی باشد:

- Agent A فقط کد می‌نویسد و تست واحد می‌زند
- شما یا Agent B فقط سرویس را روی یک پورت بالا می‌آورید

این پیچیدگی را کم می‌کند؛ برای خیلی از روزها کافی است.

## ۱۴.۹ جمع‌بندی

Isolation Runtime همان لایهٔ پنجم است: پورت، DB، Compose Project، Env و Artifact. یا جداشان کنید، یا عمداً سریالی — ولی تصادفی نگذارید.

**قبلی:** [Review و PR](13-review-apply-merge-and-pr.md) · **بعدی:** [Cloud و Local موازی](15-cloud-agents-and-local-parallel.md)
