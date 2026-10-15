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

# ۱۴. Git، Pull Request و Bugbot

**هدف یادگیری:** خروجی Agent را وارد جریان استاندارد Git/PR کنید و از Review خودکار بهره ببرید.

**پیش‌نیاز:** [فصل ۸](08-review-checkpoints-and-undo.md)

**خروجی پایان فصل:** یک Branch تمیز از کار Agent بسازید، PR باز کنید، و نقش Bugbot را بدانید.

---

## ۱۴.۱ قاعدهٔ همکاری با Git

Agent می‌تواند فرمان Git بزند، ولی سیاست پیشنهادی بسیاری از تیم‌ها این است:

- بدون درخواست صریح، Commit/Push نکند (در Rules بنویسید)
- شما Review کنید، بعد Commitهای کوچک بزنید
- برای کارهای موازی از Branch جدا استفاده کنید

کمک: [Git integration help](https://cursor.com/help/integrations/git.md).

## ۱۴.۲ جریان پیشنهادی روزانه

```text
1) Branch از main بساز
2) وظیفه را به Agent بده
3) Diff را Review کن
4) تست محلی
5) Commitهای اتمی
6) Push و PR
7) Bugbot + Review انسانی
8) Merge
```

## ۱۴.۳ پیام Commit خوب برای کار AI-assisted

بد:

```text
ai changes
```

خوب:

```text
Fix expired coupon leaving orders in Pending

Include regression test for checkout coupon validation.
```

اگر بخشی از کار Agent بوده، در بدنهٔ Commit یا PR ذکر شفاف اشکالی ندارد؛ مسئولیت نهایی همچنان با Author انسانی است.

## ۱۴.۴ PR با کیفیت

در توضیح PR بنویسید:

- مشکل / هدف
- رویکرد
- نحوهٔ تست
- ریسک‌ها و Follow-up

می‌توانید از Agent بخواهید پیش‌نویس PR Body بسازد، اما اعداد و ادعاهای امنیتی را خودتان تأیید کنید.

## ۱۴.۵ Bugbot

Bugbot سرویس Review خودکار PR است که روی تغییرات (انسانی یا Agent) نظر می‌گذارد: باگ محتمل، رگرسیون، مسائل امنیتی رایج و مشابه.

منبع: [Bugbot docs](https://cursor.com/docs/bugbot.md)، [Bugbot help](https://cursor.com/help/ai-features/bugbot.md).

نکات:

- جایگزین Review انسانی برای تغییرات حساس نیست
- False Positive دارد؛ قضاوت کنید
- قیمت/سهمیه ممکن است جدا از پلن اصلی باشد
- می‌توانید از Skillهایی مثل `/review-bugbot` در جریان محلی هم کمک بگیرید

## ۱۴.۶ تعامل `@cursor` روی Issue/PR

در اکوسیستم Cloud/GitHub می‌توان با اشاره به Cursor از روی Issue یا PR کار ساخت یا اصلاح کرد. جزئیات در [فصل ۱۵](15-cloud-agents-automations-mobile.md).

## ۱۴.۷ Cursor Blame و تغییرات AI

برای ردیابی اینکه کدام بخش‌ها با کمک AI آمده و با چه Promptی، قابلیت‌هایی مانند Cursor Blame مطرح است. در تیم‌های Audit-friendly مفید است تا منشأ تغییر روشن بماند.

## ۱۴.۸ Anti-Patternهای Git+AI

- یک Commit غول‌آسا شامل ۱۰ موضوع نامرتبط
- Force-push روی Branch اشتراکی بعد از Agent
- Commit کردن `.env` یا خروجی آزمایشی
- Merge کردن فقط چون Bugbot سکوت کرده
- نادیده گرفتن CI قرمز با این بهانه که «Agent گفته درست است»

## ۱۴.۹ چک‌لیست قبل از درخواست Review

- [ ] `git status` تمیز و مرتبط است
- [ ] تست/لینت محلی پاس شده
- [ ] PR توضیح دارد
- [ ] Diff فایل‌های حساس دوباره خوانده شده
- [ ] Bugbot (در صورت فعال بودن) بررسی شده

## ۱۴.۱۰ جمع‌بندی و گام بعد

Git همچنان منبع حقیقت تیمی است. Agent سرعت می‌دهد؛ Branch، PR و Review کیفیت را حفظ می‌کنند.

**قبلی:** [Skills و Hooks](13-skills-hooks-and-plugins.md)  
**بعدی:** [Cloud Agents و Automations](15-cloud-agents-automations-mobile.md)
