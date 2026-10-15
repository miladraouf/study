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

# راهنمای جامع SSH؛ از صفر تا سطح Expert

این مجموعه، SSH یا Secure Shell (پوستهٔ امن) را از پیش‌نیازهای شبکه و سیستم‌عامل تا طراحی زیرساخت سازمانی، OpenSSH Certificate (گواهی OpenSSH)، پاسخ به رخداد و جزئیات داخلی Protocol (پروتکل) آموزش می‌دهد. هر فصل یک سند مستقل است؛ بااین‌حال، ترتیب پیشنهادی فصل‌ها یک مسیر یادگیری پیوسته می‌سازد.

> SSH فقط ابزاری برای ورود به سرور نیست. SSH یک خانوادهٔ پروتکل برای احراز هویت، ایجاد کانال رمزنگاری‌شده، اجرای فرمان، انتقال فایل، Forwarding (هدایت ترافیک) و ساخت ارتباطات ماشینی کنترل‌شده است.

## ۱. SSH در یک نگاه

در یک اتصال معمولی:

1. SSH Client (کلاینت SSH) به SSH Server (سرور SSH)، معمولاً روی TCP Port (درگاه TCP) شمارهٔ `22`، متصل می‌شود.
2. دو طرف نسخهٔ پروتکل و Algorithm (الگوریتم)های قابل پشتیبانی را اعلام می‌کنند.
3. با Key Exchange یا KEX (تبادل کلید)، یک Session Key (کلید نشست) موقت می‌سازند.
4. Client، هویت Server را با Host Key (کلید میزبان) بررسی می‌کند.
5. Server، هویت User (کاربر) را با یک یا چند روش احراز هویت می‌سنجد.
6. درون ارتباط رمزنگاری‌شده، یک یا چند Channel (کانال) برای Shell (پوسته)، اجرای فرمان، SFTP، Tunnel (تونل) یا قابلیت‌های دیگر ساخته می‌شود.

سه پرسش امنیتی اصلی در SSH عبارت‌اند از:

- آیا به Server درست متصل شده‌ایم؟
- آیا User یا Machine (ماشین) درخواست‌کننده مجاز است؟
- پس از اتصال، این هویت دقیقاً اجازهٔ انجام چه کارهایی را دارد؟

پاسخ حرفه‌ای به هر سه پرسش ضروری است. داشتن یک Key Pair (جفت‌کلید) به‌تنهایی زیرساخت SSH را امن نمی‌کند.

## ۲. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها و مبانی شبکه، Terminal و سیستم‌عامل](01-prerequisites-and-network-foundations.md)
2. [تاریخچه، معماری و لایه‌های پروتکل SSH](02-ssh-history-architecture-and-protocol.md)
3. [رمزنگاری، کلیدها و مدل اعتماد](03-cryptography-and-trust-model.md)
4. [نصب و راه‌اندازی روی Linux، macOS و Windows](04-installation-and-platforms.md)

خروجی این سطح: درک تفاوت Client و Server، مسیر یک اتصال، نقش TCP، Host Key، User Key، Fingerprint (اثر انگشت کلید) و مدل TOFU.

### سطح دوم: Daily Administration (کاربری و مدیریت روزمره)

5. [اولین اتصال و استفادهٔ روزمره](05-first-connection-and-daily-usage.md)
6. [پیکربندی Client و Server](06-client-and-server-configuration.md)
7. [روش‌های احراز هویت](07-authentication-methods.md)
8. [مدیریت Key و ssh-agent](08-key-and-agent-management.md)

خروجی این سطح: اتصال امن بدون میان‌بُرهای خطرناک، ساخت Alias (نام مستعار)، خواندن تنظیمات مؤثر، انتخاب روش احراز هویت و مدیریت چرخهٔ عمر کلید.

### سطح سوم: Data Plane (انتقال داده و شبکه)

9. [انتقال فایل با SFTP، SCP و rsync و Mount با SSHFS](09-file-transfer-and-mounting.md)
10. [Tunnel، Port Forwarding، Proxy و Bastion](10-tunneling-forwarding-and-proxies.md)

خروجی این سطح: انتخاب ابزار درست انتقال فایل و طراحی Local، Remote و Dynamic Forwarding با توجه به Bind Address (نشانی اتصال) و مرزهای اعتماد.

### سطح چهارم: Security Engineering (مهندسی امنیت)

11. [سخت‌سازی و استقرار امن](11-hardening-and-secure-deployment.md)
12. [مدل تهدید، حملات و پاسخ به رخداد](12-threat-model-attacks-and-incident-response.md)

خروجی این سطح: ساخت Baseline (خط مبنا) نسخه‌آگاه، جلوگیری از Lockout (قفل‌شدن دسترسی)، محدودسازی مجوزها، پایش سوءاستفاده و اجرای Playbook (رویهٔ عملیاتی) رخداد.

### سطح پنجم: Production and Expert Topics (محیط عملیاتی و موضوعات تخصصی)

13. [عملیات، Observability و عیب‌یابی سیستماتیک](13-operations-observability-and-troubleshooting.md)
14. [Automation، Git و CI/CD](14-automation-git-and-ci-cd.md)
15. [OpenSSH Certificate، CA و معماری Bastion](15-openssh-certificates-ca-and-bastions.md)
16. [کارایی، سازگاری و جزئیات داخلی پروتکل](16-performance-compatibility-and-protocol-internals.md)

خروجی این سطح: تشخیص خطا بر اساس شواهد، طراحی Automation (خودکارسازی) غیرتعاملی امن، جایگزینی فهرست عظیم کلیدها با CA و تحلیل مذاکره، Channel و Flow Control (کنترل جریان).

### سطح ششم: Practice and Reference (تمرین و مرجع)

17. [آزمایشگاه‌های عملی و پروژه‌های سطح Expert](17-hands-on-labs-and-expert-projects.md)
18. [مرجع فرمان‌ها، واژه‌نامه و چک‌لیست‌ها](18-command-reference-glossary-and-checklists.md)

فصل ۱۷ مسیر اجرای آموخته‌ها در محیط ایزوله است. فصل ۱۸ برای مراجعهٔ سریع طراحی شده و جای مطالعهٔ مفهومی فصل‌های قبل را نمی‌گیرد.

### سطح هفتم: Enterprise Extensions (قابلیت‌های سازمانی)

19. [GSSAPI/Kerberos، X11 Forwarding و TUN/TAP](19-enterprise-gssapi-x11-and-tun.md)

این فصل وابستگی‌های Kerberos سازمانی، ریسک Credential Delegation (واگذاری اعتبارنامه)، مدل امنیتی X11 و ساخت Tunnel شبکه‌ای در سطح TUN/TAP را پوشش می‌دهد. مطالعهٔ آن پس از فصل‌های ۱۰ تا ۱۳ توصیه می‌شود.

## ۳. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۱۹ را به‌ترتیب بخوانید. پس از هر دو یا سه فصل، آزمایش متناظر فصل ۱۷ را اجرا کنید. فرمان‌ها را صرفاً Copy/Paste (کپی و اجرا) نکنید؛ پیش از اجرا بتوانید اثر، هویت اجراکننده، مقصد و روش بازگشت تغییر را توضیح دهید.

### مسیر System Administrator (مدیر سیستم)

`01 → 04 → 05 → 06 → 07 → 08 → 09 → 11 → 13 → 17 → 18`

سپس برای معماری چندسروری فصل‌های ۱۰ و ۱۵ و برای محیط Kerberos/Active Directory فصل ۱۹ را اضافه کنید.

### مسیر Developer و DevOps

`01 → 03 → 05 → 06 → 08 → 09 → 10 → 14 → 17 → 18`

پیش از استفاده در Production (محیط عملیاتی)، فصل‌های ۱۱ تا ۱۳ الزامی‌اند.

### مسیر Security Engineer (مهندس امنیت)

`01 → 02 → 03 → 07 → 08 → 10 → 11 → 12 → 15 → 16 → 19 → 17`

برای ارزیابی واقعی، Threat Model (مدل تهدید) را پیش از انتخاب تنظیمات بنویسید؛ Hardening (سخت‌سازی) بدون شناخت دارایی و مهاجم، ممکن است صرفاً پیچیدگی ایجاد کند.

### مسیر عیب‌یابی سریع

ابتدا فصل ۱۳ و Decision Tree (درخت تصمیم) فصل ۱۸ را ببینید؛ سپس بر اساس نشانه:

- خطای Host Key یا Fingerprint: فصل‌های ۳، ۵ و ۱۲؛
- خطای Authentication (احراز هویت): فصل‌های ۷ و ۸؛
- خطای Configuration (پیکربندی): فصل ۶؛
- خطای Network یا Forwarding: فصل‌های ۱ و ۱۰؛
- ناسازگاری Algorithm: فصل‌های ۳ و ۱۶؛
- خطای GSSAPI، Kerberos، X11 یا TUN/TAP: فصل ۱۹؛
- رخداد امنیتی یا Key سرقت‌شده: فصل ۱۲.

## ۴. روش استفاده از مثال‌ها

مثال‌ها باید با نسخهٔ نصب‌شده و مستندات همان Platform (سکو) تطبیق داده شوند:

```bash
ssh -V
ssh -G example-host
sshd -t
sshd -T
```

دو فرمان آخر به SSH Server و معمولاً دسترسی مدیریتی نیاز دارند. مسیر Binary (فایل اجرایی)، نام Service (سرویس) و برخی Directive (دستورالعمل)ها میان Linux Distribution (توزیع لینوکس)، macOS، Windows OpenSSH، PuTTY، Dropbear و تجهیزات شبکه متفاوت‌اند.

قاعدهٔ امن تغییر Server:

1. نشست مدیریتی فعلی را باز نگه دارید.
2. از تنظیمات نسخهٔ پشتیبان و روش Out-of-Band (دسترسی خارج از باند) مطمئن شوید.
3. Syntax (نحو) و تنظیمات مؤثر را آزمایش کنید.
4. به‌جای توقف ناگهانی، در صورت امکان Service را Reload (بازخوانی) کنید.
5. اتصال جدید را در پنجره‌ای جداگانه بیازمایید.
6. فقط پس از موفقیت، نشست قدیمی را ببندید.

## ۵. اصولی که در تمام فصل‌ها ثابت‌اند

- هشدار تغییر Host Key را بدون بررسی علت دور نزنید.
- Private Key (کلید خصوصی) را میان دستگاه‌ها یا افراد کپی نکنید؛ برای هر هویت و دستگاه کلید مستقل بسازید.
- خاموش‌کردن دائمی Host Verification (اعتبارسنجی میزبان) راه‌حل Automation نیست.
- کلید بدون Passphrase (عبارت عبور) فقط با Threat Model، کنترل فایل، عمر محدود و دامنهٔ مجوز محدود قابل توجیه است.
- `root` Login، Password Authentication و Port Forwarding را بر اساس نیاز واقعی و لایه‌های جبرانی تصمیم‌گیری کنید؛ تغییر Port به‌تنهایی کنترل امنیتی مؤثری نیست.
- Algorithmها و Directiveها نسخه‌آگاه‌اند. تنظیم قدیمی اینترنت را بدون بررسی نسخه و Compatibility (سازگاری) تقلید نکنید.
- Authentication با Authorization (مجوزدهی) یکسان نیست؛ پس از اثبات هویت باید مجوزها محدود شوند.
- Availability (دسترس‌پذیری) نیز بخشی از امنیت است؛ Hardening نباید مسیر بازیابی را نابود کند.

## ۶. معیار رسیدن به سطح Expert

پس از پایان این مجموعه، فرد باید بتواند:

- Handshake (دست‌دهی) SSH را از TCP Connection تا ایجاد Channel توضیح دهد؛
- تفاوت Host Authentication و User Authentication را تحلیل کند؛
- Fingerprint را از یک کانال مستقل اعتبارسنجی کند؛
- Configuration مؤثر Client و Server را با ابزار، نه حدس، استخراج کند؛
- Password، Public Key، FIDO2، MFA و Certificate را بر اساس تهدید مقایسه کند؛
- چرخهٔ عمر Key شامل صدور، توزیع، نگهداری، Rotation (چرخش) و Revocation (ابطال) را طراحی کند؛
- Forwarding و Bastion را همراه با مسیر ترافیک و Bind Address رسم کند؛
- استقرار امن را بدون Lockout اجرا و Rollback (بازگشت) کند؛
- خطا را از لایهٔ Network، KEX، Host Verification، Authentication، Authorization یا Channel جدا کند؛
- Log (لاگ)های Client و Server را با Timeline (خط زمانی) رخداد تطبیق دهد؛
- OpenSSH CA، Principal، Critical Option، Extension و KRL را طراحی و اداره کند؛
- Automation و CI/CD را بدون `sshpass` و بدون نادیده‌گرفتن Host Key پیاده کند؛
- محدودیت‌های SSH، تفاوت آن با VPN و خطر Agent Forwarding را توضیح دهد؛
- Kerberos Ticket، SPN، Delegation، X11 و TUN/TAP را همراه با مرزهای اعتماد تحلیل کند؛
- برای نسخه‌ها و پیاده‌سازی‌های متفاوت، تصمیم سازگار و قابل دفاع بگیرد.

Expert بودن به معنی حفظ‌کردن Optionها نیست؛ یعنی توانایی ساخت مدل ذهنی، جمع‌آوری شواهد، سنجش Trade-off (موازنه)، طراحی Failure Mode (حالت خرابی) و انتخاب کنترل متناسب.

## ۷. محیط آزمایش پیشنهادی

حداقل دو ماشین مجازی یا Container (کانتینر) در یک شبکهٔ ایزوله در نظر بگیرید:

- یک Client عادی؛
- یک Server آزمایشی با Console (کنسول) در دسترس؛
- در آزمایش‌های پیشرفته، یک Bastion و یک مقصد داخلی؛
- Snapshot (تصویر لحظه‌ای) یا روش بازسازی سریع؛
- داده و Credential (اعتبارنامه) غیرواقعی.

برای شروع عملی به [فصل ۱۷](17-hands-on-labs-and-expert-projects.md) بروید. Server آزمایشی را پیش از Hardening، MFA یا Tunnel به اینترنت عمومی متصل نکنید.

## ۸. قرارداد نگارشی مجموعه

- اصطلاح انگلیسی در نخستین کاربرد با توضیح فارسی آمده است.
- بلوک فرمان‌ها چپ‌به‌راست است.
- مثال‌ها ممکن است نیازمند جایگزینی `user`، `host`، Port، مسیر و Fingerprint باشند.
- عبارت «در نسخهٔ پشتیبانی‌شده» یعنی باید `man` Page (صفحهٔ راهنما)، Release Note (یادداشت انتشار) یا مستند رسمی همان نسخه بررسی شود.
- RFCها رفتار Protocol را توصیف می‌کنند، اما قابلیت‌ها و Default (پیش‌فرض)های محصول را باید در مستند پیاده‌سازی نیز بررسی کرد.

## ۹. نقطهٔ شروع

اگر با IP، DNS، TCP، Terminal، Permission و تفاوت Client/Server آشنا نیستید، از [فصل ۱](01-prerequisites-and-network-foundations.md) آغاز کنید.

اگر همین امروز باید یک اتصال برقرار کنید، پس از نصب مطابق [فصل ۴](04-installation-and-platforms.md)، [فصل ۵](05-first-connection-and-daily-usage.md) را بخوانید؛ اما پیش از استفادهٔ عملیاتی، فصل‌های امنیتی ۱۱ و ۱۲ را کنار نگذارید.
