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

# ۱۶. امنیت و سخت‌سازی دفاعی

**هدف یادگیری:** کنترل‌های دفاعی ضروری روی Broker را بشناسید و سطح حمله را کوچک کنید.

**پیش‌نیاز:** [فصل ۱۵ — Transaction، Outbox و Saga](15-transactions-outbox-saga.md)

**خروجی پایان فصل:** یک چک‌لیست سخت‌سازی حداقلی برای Broker در محیط واقعی داشته باشید.

**قبلی:** [Transaction، Outbox و Saga](15-transactions-outbox-saga.md) | **بعدی:** [Observability و عیب‌یابی](17-observability-troubleshooting.md)

---

## ۱۶.۱ چرا Broker هدف جذابی است؟

اگر کسی به Broker دسترسی پیدا کند، می‌تواند:

- Commandهای داخلی تزریق کند؛
- داده‌های حساس رویدادها را بخواند؛
- با Publish انبوه سیستم را از پا درآورد؛
- Consumerها را به پردازش دادهٔ مخرب وادارد.

Broker را مثل دیتابیس حساس رفتار دهید، نه مثل کش عمومی.

## ۱۶.۲ لایه‌های دفاعی

| لایه | کنترل |
|------|--------|
| شبکه | Broker فقط در شبکهٔ خصوصی؛ Security Group / Firewall |
| حمل | TLS برای داده در مسیر |
| هویت | Authentication قوی (نه guest/guest) |
| مجوز | Authorization در سطح Queue/Topic/عملیات |
| داده | کمینه‌گرایی Payload؛ رمزنگاری فیلدهای حساس |
| عملیات | Audit، چرخش کلید، به‌روزرسانی نسخه |

## ۱۶.۳ Authentication و Authorization

- کاربران/سرویس‌ها هویت جدا داشته باشند (نه یک رمز مشترک برای همه)؛
- اصل Least Privilege: سرویس اعلان فقط به Topic اعلان Publish کند؛
- در Kafka: ACLها؛ در RabbitMQ: Virtual Host + permissions؛
- ترجیح Credential کوتاه‌عمر / مکانیزم‌های مدرن هویت وقتی ممکن است.

## ۱۶.۴ TLS و اعتماد

- ارتباط Client ↔ Broker را رمز کنید؛
- Certificate را جدی بگیرید (انقضا، زنجیرهٔ اعتماد)؛
- Management UI را روی اینترنت باز نگذارید؛ اگر لازم است پشت VPN و Auth قوی.

## ۱۶.۵ ایمن‌سازی پیام

- رمز عبور، توکن خام، کارت بانکی کامل را در پیام نگذارید؛
- اگر لازم است، Encryption در سطح فیلد + کلید مدیریت‌شده؛
- Retention را برای داده‌های حساس کوتاه‌تر کنید؛
- دسترسی به DLQ را محدود کنید — آنجا اغلب دادهٔ مشکل‌دار و حساس جمع می‌شود.

## ۱۶.۶ حفاظت در برابر سوءاستفاده و اشتباه

| ریسک | کنترل دفاعی |
|------|-------------|
| Publish بی‌رویه | Quota، Rate limit، Max length صف |
| Consumer مخرب/اشتباه | ACL جدا، محیط Stage |
| Schema poison | Validation / Schema Registry |
| Dependency confuse در کلاینت‌ها | قفل نسخه، منبع معتبر پکیج |

این فصل راهنمای حمله نیست؛ فقط کنترل دفاعی برای مالک سیستم است.

## ۱۶.۷ Multi-tenancy با احتیاط

اگر چند تیم/مستأجر یک Cluster را سهم می‌برند:

- جداسازی نام Topic با پیشوند؛
- Quota؛
- ترجیحاً Cluster یا حداقل VHost جدا برای مرزهای امنیتی سخت؛
- سیاست واضح Retention و هزینه.

## ۱۶.۸ چک‌لیست حداقلی Production

1. دسترسی شبکه محدود است؟
2. TLS فعال است؟
3. کاربر پیش‌فرض غیرفعال/عوض شده؟
4. ACL/مجوز per-service دارید؟
5. UI مدیریت اینترنت‌باز نیست؟
6. اسرار در Vault/Secret Manager است نه در Git؟
7. به‌روزرسانی امنیتی Broker برنامه‌ دارد؟
8. Backup/Replica و تست Restore برای تعریف‌های حیاتی؟
9. Audit ورود ادمین فعال است؟
10. DLQ و Topicهای حساس قفل دسترسی دارند؟

## ۱۶.۹ جمع‌بندی

- Broker را دارایی حساس بدانید.
- شبکه + TLS + AuthN/AuthZ حداقل سه‌گانه است.
- دادهٔ حساس را وارد جریان نکنید مگر با کنترل قوی.
- Quota و Schema validation از بسیاری از بلایای عملیاتی جلوگیری می‌کنند.

**بعدی:** [فصل ۱۷ — Observability و عیب‌یابی](17-observability-troubleshooting.md)
