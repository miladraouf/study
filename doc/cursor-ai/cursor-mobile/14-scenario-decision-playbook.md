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

# ۱۴. انتخاب مسیر درست برای هر سناریو (تصمیم‌گیری Expert)

**هدف یادگیری:** در ۳۰ ثانیه مسیر درست را انتخاب کنید.

**پیش‌نیاز:** فصل‌های ۸ تا ۱۳

**خروجی پایان فصل:** یک درخت تصمیم ذهنی برای خانه/شرکت/موبایل داشته باشید.

---

## ۱۴.۱ درخت تصمیم

```text
آیا سیاست شرکت Cloud را برای این Repo مجاز می‌داند؟
├─ خیر → Remote Control (اگر PC روشن و مجاز) یا صبر تا دسکتاپ امن
└─ بله
   ├─ آیا کار به فایل/ابزار فقط‌محلی وابسته است؟
   │  ├─ بله → Remote Control یا Move پس از Commit
   │  └─ خیر → Cloud Agent از Web/iOS
   └─ آیا سرویس خصوصی لازم است؟
      ├─ بله → Cloud+Tunnel / Self-Hosted / Remote Control
      └─ خیر → Cloud Agent معمولی
```

## ۱۴.۲ ماتریس سناریو

| سناریو | مسیر برنده | چرا |
|--------|------------|-----|
| Android، کار ساده، Repo روی GitHub Cloud | PWA + Cloud Agent | رسمی، بدون اپ native |
| iPhone، چند Agent موازی، نوتیفیکیشن مهم است | اپ iOS + Cloud | Live Activities / Push |
| ترک شرکت با کار نیمه‌تمام محلی | `/remote-control` | حفظ محیط محلی |
| سفر چندروزه، PC خاموش | فقط Cloud Agent | Remote Control می‌میرد |
| Fix CI روی Repo مجاز | Cloud از موبایل | مستقل از حضور شما |
| داده بسیار حساس، Cloud ممنوع | دسکتاپ داخل سیاست؛ موبایل حداکثر Review | کاهش سطح حمله |
| نیاز به دیتابیس داخلی | Self-Hosted یا Remote Control یا Tunnel | شبکه مهم‌تر از UI موبایل است |

## ۱۴.۳ قوانین سرانگشتی Expert

1. **اگر PC باید روشن بماند تا کار پیش برود، آن کار برای سفر طولانی شکننده است.**
2. **اگر معیار Done قابل نوشتن نیست، از موبایل شروع نکنید.**
3. **اگر Secret جدید لازم است، اول Dashboard، بعد Agent جدید.**
4. **اگر Diff بیش از آستانهٔ توجه موبایل است، Merge را به دسکتاپ موکول کنید.**
5. **یک حساب، چند سطح — Sessionها همگام‌اند؛ نگران «گم شدن کار» نباشید، نگران مسیر اجرا باشید.**

## ۱۴.۴ ضدالگوهای تصمیم

- انتخاب Remote Control فقط چون «حس کنترل بیشتر» می‌دهد، در حالی که Cloud کافی و پایدارتر است؛
- انتخاب Cloud برای Repoای که Cloneش از اینترنت ممکن نیست؛
- نصب PWA و انتظار IDE کامل؛
- دور زدن Admin با حساب شخصی روی کد شرکت.

## ۱۴.۵ جمع‌بندی

Expert بودن در موبایل Cursor یعنی انتخاب معماری اجرا، نه حفظ کردن منوهای اپ. هر بار بپرسید: Tool کجا اجرا می‌شود، داده کجا می‌رود، و اگر گوشی یا PC خاموش شد چه می‌ماند؟

**قبلی:** [شبکهٔ خصوصی](13-private-network-self-hosted-enterprise.md)  
**بعدی:** [آزمایشگاه‌ها](15-hands-on-labs.md)
