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

# ۱۰. اشتباهات روزمرهٔ تازه‌واردها

**هدف یادگیری:** دامنه‌ای که بیشترین دردِ امنیت، هزینه و خرابی را می‌سازند بشناسید و از روز اول دور بزنید.

**پیش‌نیاز:** فصل‌های ۶ تا ۹

**خروجی پایان فصل:** یک چک‌لیست ضد-اشتباه برای هر آزمایش Cloud داشته باشید.

---

## ۱۰.۱ امنیت: درهای باز

| اشتباه | چرا خطرناک است | جایگزین بهتر |
|--------|----------------|--------------|
| SSH/RDP باز به `0.0.0.0/0` | اسکن و حملهٔ دائمی اینترنت | محدود کردن IP، VPN، Bastion، Session Manager |
| Bucket عمومی تصادفی | نشت داده | Block Public Access + بررسی ACL/Policy |
| Access Key در Git | سوءاستفادهٔ فوری | Secret Manager، OIDC، چرخش کلید |
| کار با Root Account | انفجار شعاع خرابی | کاربر/Role با Least Privilege |
| بدون MFA | سرقت حساب | MFA اجباری |

## ۱۰.۲ هزینه: منابع یتیم

- VM تست که ماه‌ها روشن است؛
- دیسک و Snapshot بعد از حذف VM؛
- Load Balancer و IP ثابت بدون استفاده؛
- Cluster کانتینر برای «فردا» که امشب روشن ماند؛
- لاگ با Retention ابدی.

عادت نجات‌دهنده: هر جمعه ۳۰ دقیقه Inventory + پاک‌سازی.

## ۱۰.۳ شبکه و Region

- ساخت Resource در Region اشتباه به‌خاطر پیش‌فرض Console؛
- دیتابیس در Region A و اپ در Region B بدون دلیل (Latency + هزینهٔ Transfer)؛
- باز کردن همهٔ پورت‌ها «تا کار کند» و فراموش کردن بستن.

## ۱۰.۴ عملیات

- هیچ Backup/Snapshot قبل از تغییر بزرگ؛
- تغییر دستی در Production بدون یادداشت؛
- یک VM تنها برای سرویس حیاتی بدون AZ دوم؛
- نداشتن مانیتورینگ حتی ساده (CPU، Disk، 5xx).

## ۱۰.۵ ذهنی و تیمی

- «Cloud خودش امن و Scale است»؛
- کپی Production Data روی حساب تست بدون Masking؛
- رمز مشترک یک نفر برای کل تیم؛
- نبود Owner برای هر Resource (Tag `owner`).

## ۱۰.۶ چک‌لیست پایان هر Session آزمایشی

- [ ] VMها Stop یا Delete شدند
- [ ] Volume/Snapshot/IP اضافی نیست
- [ ] Bucket تست خالی/حذف شد یا Lifecycle دارد
- [ ] Security Group/Firewall موقتی بسته شد
- [ ] کلید موقتی Revoke شد
- [ ] Budget هنوز منطقی است

## ۱۰.۷ داستان کوتاه واقعی‌نما

توسعه‌دهنده یک VM با GPU برای تست مدل روشن می‌کند، سفر می‌رود، دو هفته بعد صورتحساب چند صد دلاری می‌آید. مشکل از Cloud نیست؛ از نبود Budget Alert و عادت خاموشی است.

درس: **Elasticity بدون Observability هزینه‌ای، مثل شیر آب بدون دسته است.**

---

با این فصل، سطح Daily Use تمام می‌شود. از اینجا به شبکه، هویت و سرویس‌های واقعی‌تر می‌رویم.

**قبلی:** [۹. Storage](09-storage-object-block-file.md) · **بعدی:** [۱۱. شبکهٔ مجازی](11-virtual-networks-vpc.md)
