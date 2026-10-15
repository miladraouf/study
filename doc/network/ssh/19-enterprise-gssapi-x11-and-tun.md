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

# ۱۹ — قابلیت‌های سازمانی SSH: GSSAPI/Kerberos، X11 و TUN/TAP

این فصل سه قابلیت پیشرفته و مستقل **OpenSSH** را پوشش می‌دهد: **GSSAPI (رابط برنامه‌نویسی عمومی خدمات امنیتی)** برای احراز هویت مبتنی بر Kerberos، **X11 Forwarding (هدایت برنامه‌های گرافیکی X11)** و **TUN/TAP (رابط شبکهٔ مجازی لایهٔ ۳/لایهٔ ۲)**. هر سه قابلیت می‌توانند مرز اعتماد و سطح حمله را به‌طور چشمگیری گسترش دهند؛ فعال‌سازی آن‌ها باید موردی، محدود، قابل مشاهده و برگشت‌پذیر باشد.

> **هشدار سازگاری:** وجود Option، نام دقیق Directive، مقدار پیش‌فرض و رفتار GSSAPI، X11 و TUN/TAP به **Build، سیستم‌عامل، Vendor، Patch و نسخه** وابسته است. خروجی `ssh -V`، `ssh -G <host>`، `sshd -T`، `ssh -Q help` در صورت پشتیبانی، صفحه‌های `man ssh`, `man ssh_config`, `man sshd_config` و مستند رسمی **نسخهٔ نصب‌شده** را مرجع نهایی قرار دهید. وجود یک نام در این فصل تضمین نمی‌کند Binary محلی با آن قابلیت Build شده باشد.

برای مبانی پیکربندی به [فصل ۰۶](./06-client-and-server-configuration.md)، برای Forwarding معمول به [فصل ۱۰](./10-tunneling-forwarding-and-proxies.md)، برای Hardening به [فصل ۱۱](./11-hardening-and-secure-deployment.md)، برای Threat Model و Incident Response به [فصل ۱۲](./12-threat-model-attacks-and-incident-response.md)، برای مشاهده‌پذیری و عیب‌یابی به [فصل ۱۳](./13-operations-observability-and-troubleshooting.md)، برای سازگاری و جزئیات پروتکل به [فصل ۱۶](./16-performance-compatibility-and-protocol-internals.md)، برای Labهای عمومی به [فصل ۱۷](./17-hands-on-labs-and-expert-projects.md) و برای مرجع فرمان‌ها به [فصل ۱۸](./18-command-reference-glossary-and-checklists.md) مراجعه کنید.

---

## اهداف یادگیری

پس از این فصل می‌توانید:

- Realm، KDC، TGT، Service Ticket و Service Principal را در جریان احراز هویت SSH جای دهید؛
- وابستگی نام میزبان، DNS، زمان و Keytab را در خطای Kerberos تحلیل کنید؛
- Delegation اعتبارنامهٔ Kerberos را از Agent Forwarding تفکیک و ریسک Multi-hop را ارزیابی کنید؛
- X11 Trusted و Untrusted، Cookie، `DISPLAY` و محدودیت Wayland را توضیح دهید؛
- TUN/TAP را از `-L`، `-R`، `-D` و یک VPN کامل متمایز کنید؛
- تغییرات را فقط در Lab ایزوله اجرا، شواهد عیب‌یابی جمع‌آوری و Cleanup کنید؛
- برای Production سیاست Least Privilege (کمترین سطح دسترسی)، Monitoring و Incident Response طراحی کنید.

## پیش‌نیاز و حدود ایمنی

- تسلط بر نام‌گذاری DNS، Route، Firewall، Permission و پیکربندی Client/Server؛
- دسترسی Console یا مسیر مدیریتی دوم پیش از Reload کردن `sshd`؛
- Realm آزمایشی یا Domain آزمایشی، حساب و Ticket غیرعملیاتی برای GSSAPI؛
- X Server محلی و `xauth` فقط برای Lab مربوط به X11؛
- دو VM ایزوله برای TUN/TAP، همراه Snapshot و بدون Route به شبکهٔ سازمان؛
- ثبت مقادیر مؤثر پیش از تغییر: `ssh -G`, `sshd -T` و Policyهای KDC/AD؛
- جایگزینی همهٔ Placeholderهای زاویه‌دار مانند `<SSH_FQDN>` و `<REALM>` پیش از اجرا.

فرمان‌های شبکهٔ این فصل عمداً Default Route، Bridge عملیاتی، NAT یا IP Forwarding را خودکار تغییر نمی‌دهند. هرگز نمونهٔ Lab را بدون طراحی Route و Rollback روی Production کپی نکنید.

## مدل ذهنی مشترک: سه Plane و سه مرز

هر قابلیت را در سه Plane (صفحهٔ عملکردی) بررسی کنید:

1. **Control Plane (صفحهٔ کنترل):** SSH Optionها، KDC Policy، `sshd_config` و Authorization؛
2. **Data Plane (صفحهٔ داده):** پیام GSSAPI، جریان X11 یا Packetهای عبوری از TUN/TAP؛
3. **Operations Plane (صفحهٔ عملیات):** Log، Ticket/Interface Lifecycle، Cleanup و پاسخ به رخداد.

و سه مرز اعتماد را مشخص کنید:

- چه Secret یا Capability از Client به Server قابل استفاده می‌شود؟
- Server یا برنامهٔ Remote به کدام Resource محلی/شبکه‌ای دسترسی پیدا می‌کند؟
- پس از پایان نشست چه Artifactی باقی می‌ماند؟

---

# بخش اول — GSSAPI و Kerberos

## ۱. واژه‌ها و اجزای معماری Kerberos

**Kerberos (پروتکل احراز هویت شبکه‌ای مبتنی بر Ticket)** به‌جای ارسال Password به هر سرویس، از Ticketهای زمان‌دار و رمزنگاری‌شده استفاده می‌کند.

- **Realm (قلمرو مدیریتی Kerberos):** فضای اعتماد و نام‌گذاری؛ معمولاً مانند `EXAMPLE.COM` با حروف بزرگ نمایش داده می‌شود، اما الزاماً همان DNS Domain نیست.
- **KDC یا Key Distribution Center (مرکز توزیع کلید):** سرویس منطقی صادرکنندهٔ Ticket؛ معمولاً شامل AS و TGS است.
- **AS یا Authentication Service (سرویس احراز هویت اولیه):** پس از اثبات هویت کاربر، TGT صادر می‌کند.
- **TGT یا Ticket-Granting Ticket (Ticket دریافت Ticket):** اعتبارنامه‌ای که Client برای درخواست Service Ticket از TGS به‌کار می‌برد؛ برای خود SSH Server صادر نشده است.
- **TGS یا Ticket-Granting Service (سرویس صدور Ticket خدمت):** با TGT، Ticket مخصوص یک Service Principal صادر می‌کند.
- **Service Ticket (Ticket خدمت):** برای یک Service Principal مشخص و با عمر محدود صادر می‌شود.
- **Principal (هویت Kerberos):** نام یک User یا Service در Realm؛ برای نمونه `alice@EXAMPLE.COM`.
- **Service Principal (هویت سرویس):** هویت Kerberos سرویس، برای نمونه `host/ssh01.example.com@EXAMPLE.COM`.
- **SPN یا Service Principal Name (نام هویت سرویس):** نامی که سرویس را به Account/Key متصل می‌کند. در Active Directory مقدار Attribute ممکن است به‌شکل `HOST/ssh01.example.com` باشد، درحالی‌که نمایش کامل Principal در Kerberos شامل `@REALM` نیز می‌شود.
- **Keytab (فایل کلید بلندمدت سرویس):** Secretهای Service Principal روی Server؛ حفاظت آن هم‌ارز حفاظت Private Key حساس است.
- **Ticket Cache (حافظهٔ Ticket):** محل نگه‌داری TGT و Ticketها؛ ممکن است فایل، Kernel Keyring، KCM، Credential Manager یا سازوکار دیگری باشد.

### جریان احراز هویت SSH

```text
User/Client                    KDC                     SSH Server
    |                           |                           |
    |-- AS exchange ---------->|                           |
    |<-- TGT ------------------|                           |
    |-- TGT + request for      |                           |
    |   host/ssh01.example.com->|                           |
    |<-- service ticket -------|                           |
    |                                                       |
    |-- GSSAPI exchange carrying service ticket ---------->|
    |<-- mutual-auth/proof (when negotiated) ---------------|
    |================ encrypted SSH session ================|
```

SSH Transport، Host Key Verification و Kerberos نقش یکسان ندارند. Kerberos می‌تواند هویت User را به Server اثبات کند، اما Client همچنان باید Host Key سرور SSH را طبق Policy اعتبارسنجی کند. خاموش‌کردن `StrictHostKeyChecking` با این تصور که «Kerberos کافی است» کنترل مستقلی را حذف می‌کند.

## ۲. نام سرویس، FQDN و SPN

برای SSH معمولاً Service Class برابر `host` و نام Instance برابر **FQDN یا Fully Qualified Domain Name (نام دامنهٔ کامل)** است:

```text
host/ssh01.example.com@EXAMPLE.COM
```

سه نام باید با طراحی سازگار باشند:

1. نامی که کاربر یا `HostName` کلاینت به آن متصل می‌شود؛
2. نام Canonical (استانداردشده) که Library/OpenSSH برای ساخت Principal انتخاب می‌کند؛
3. Principal موجود در KDC و Key متناظر در Keytab سرور.

Alias، CNAME، Load Balancer، نام کوتاه و تغییر نام Server ممکن است باعث درخواست Ticket برای Principal اشتباه شوند. برای VIP یا Alias باید SPN متناظر، مالک یکتا و معماری Key امن طراحی شود؛ ثبت یک SPN روی چند Account در AD باعث Ambiguity و خطا می‌شود و اشتراک بی‌ضابطهٔ Keytab دامنهٔ آسیب را افزایش می‌دهد.

نمونهٔ بازرسی روی Linux/Unix، بدون نمایش Key:

```bash
hostname -f
getent hosts <SSH_FQDN>
getent ahosts <SSH_FQDN>
sudo klist -k -e /etc/krb5.keytab
```

در Active Directory، Administrator مجاز می‌تواند SPN را با ابزارهای Domain بررسی کند؛ فرمان را فقط با Account و Scope خواندنی مناسب اجرا کنید:

```powershell
setspn -Q HOST/<SSH_FQDN>
setspn -L <COMPUTER_OR_SERVICE_ACCOUNT>
```

از `setspn -A` به‌صورت بی‌محابا استفاده نکنید؛ برای ثبت کنترل‌شده، مستند Microsoft نسخهٔ محیط و رفتار `setspn -S` را بررسی کنید تا Duplicate تشخیص داده شود.

## ۳. Ticket Cache و چرخهٔ عمر

فرمان‌های MIT/Heimdal ممکن است در Flag و Backend متفاوت باشند:

```bash
# دریافت TGT؛ Password را در خط فرمان قرار ندهید
kinit <USER>@<REALM>

# نمایش cache و زمان اعتبار
klist

# نمایش Encryption Type در پیاده‌سازی‌های پشتیبانی‌شده
klist -e

# حذف ticketهای cache جاری
kdestroy
```

برای دیدن نوع Cache:

```bash
printf '%s\n' "${KRB5CCNAME:-<library-default>}"
```

`KRB5CCNAME` ممکن است به `FILE:`, `DIR:`, `KEYRING:`, `KCM:` یا Provider دیگری اشاره کند. Permission فایل به‌تنهایی برای همهٔ Backendها کافی نیست؛ ACL، Namespace، Session و رفتار Logout را بررسی کنید.

اصول Lifecycle:

- TGT کوتاه‌عمر و Renewability محدود بر اساس Policy؛
- عدم استفاده از Ticket واقعی Production در Capture یا Lab؛
- اجرای `kdestroy` پس از کار حساس، در کنار Logout و پاک‌سازی Cache واگذارشده روی Server؛
- پرهیز از Copy کردن Cache میان Hostها یا Containerها؛
- ثبت نکردن خروجی Trace کامل در Ticket عمومی، زیرا Principal، Hostname و Metadata حساس دارد.

## ۴. تنظیمات Client و خط فرمان

نمونهٔ محدود به یک Host:

```sshconfig
Host ssh-gss-lab
    HostName <SSH_FQDN>
    User <REMOTE_USER>
    GSSAPIAuthentication yes
    GSSAPIDelegateCredentials no
    CanonicalizeHostname no
```

اتصال با GSSAPI بدون Delegation:

```bash
ssh -o GSSAPIAuthentication=yes \
    -o GSSAPIDelegateCredentials=no \
    <REMOTE_USER>@<SSH_FQDN>
```

در OpenSSHهای پشتیبانی‌کننده:

- `-K`، GSSAPI Authentication را فعال و Credential را نیز Delegate می‌کند؛ فقط برای مقصدی که واقعاً به آن اعتماد دارید.
- `-k`، Forward/Delegation اعتبارنامهٔ GSSAPI را غیرفعال می‌کند.

```bash
# فقط در lab و پس از تأیید مستند نسخه
ssh -K <REMOTE_USER>@<TRUSTED_LAB_FQDN>

# لغو delegation که شاید از config آمده باشد
ssh -k <REMOTE_USER>@<SSH_FQDN>
```

`-K` را با Optionهای هم‌نام در ابزارهای دیگر اشتباه نگیرید. برای SSO تک‌مرحله‌ای معمولاً `GSSAPIAuthentication yes` کافی است؛ Delegation را صرفاً وقتی فعال کنید که برنامهٔ روی Server باید از طرف User به سرویس بعدی Kerberos متصل شود.

تنظیم مؤثر را پیش از اتصال بررسی کنید:

```bash
ssh -G ssh-gss-lab | grep -iE 'gssapi|canonical|hostname|user'
ssh -V
```

## ۵. تنظیمات Server، Keytab و PAM

Directiveهای رایج، در Buildهایی که GSSAPI را دارند:

```sshconfig
# /etc/ssh/sshd_config.d/40-gssapi-lab.conf
GSSAPIAuthentication yes
GSSAPICleanupCredentials yes
GSSAPIStrictAcceptorCheck yes
UsePAM yes
```

- `GSSAPIAuthentication`: پذیرش احراز هویت GSSAPI؛
- `GSSAPICleanupCredentials`: پاک‌سازی Credential Cache ایجادشده برای Session هنگام پایان؛
- `GSSAPIStrictAcceptorCheck`: معمولاً Server را به پذیرش Principal منطبق با Hostname فعلی محدود می‌کند؛ خاموش‌کردن آن برای Alias/چندنامی یک Trade-off امنیتی است، نه راه‌حل عمومی؛
- `UsePAM`: در Buildهای دارای PAM، Account و Session Policy را فعال می‌کند و ممکن است Authentication نیز تحت تأثیر قرار گیرد.

وجود GSSAPI در `sshd` به‌تنهایی کافی نیست؛ Server باید Keytab قابل خواندن برای Process دارای Privilege مناسب، Principal صحیح و Algorithm/Encryption Type مجاز داشته باشد. Keytab را در Git، Backup بدون Encryption یا Ticket پشتیبانی قرار ندهید.

قبل از Reload:

```bash
sudo sshd -t
sudo sshd -T | grep -iE 'gssapi|usepam'
```

برای دیدن اثر `Match`، پارامترهای واقعی را جایگزین کنید:

```bash
sudo sshd -T \
  -C user=<REMOTE_USER>,host=<SSH_FQDN>,addr=<CLIENT_IP> \
  | grep -iE 'gssapi|usepam|authenticationmethods'
```

`AuthenticationMethods` می‌تواند برای ترکیب روش‌ها استفاده شود، اما Syntax و تعامل GSSAPI با PAM/Keyboard-Interactive را روی Build واقعی Lab آزمایش کنید. روشن بودن `UsePAM` به معنی آن نیست که Password Authentication باید الزاماً روشن بماند؛ Directiveهای Authentication را جدا و با درک رفتار PAM تنظیم کنید.

### Linux/Unix و Active Directory در سطح معماری

دو الگوی متداول:

1. Linux/Unix عضو Realm با MIT/Heimdal KDC؛ نام‌نگاشت User و Authorization محلی مدیریت می‌شود.
2. Linux عضو AD با ابزارهایی مانند SSSD، realmd یا Winbind؛ Kerberos احراز هویت را انجام می‌دهد و NSS/PAM/SSSD می‌تواند Identity، Group و Account Policy را تأمین کند.

```text
OpenSSH sshd
  |-- GSSAPI/Kerberos library --> KDC / AD Domain Controller
  |-- NSS/SSSD/Winbind --------> user, uid, groups
  `-- PAM ---------------------> account/session policy, home, limits, MFA hooks
```

احراز هویت موفق Kerberos مساوی Authorization موفق Unix نیست. User باید به Account محلی/دایرکتوری نگاشت شود، UID/GID پایدار داشته باشد و Policyهایی مانند `AllowGroups`، PAM Account، Shell، Expiry و `Match` را عبور کند.

در Windows OpenSSH Server/Client، قابلیت و Integration با SSPI/GSSAPI بین Release و Distributionها یکسان نیست. از روی وجود Windows Domain نتیجه نگیرید که Binary نصب‌شده `GSSAPIAuthentication` را پشتیبانی می‌کند. `ssh -V`، `ssh -G`, Help محلی، Event Log و مستند Microsoft/OpenSSH همان Build را بررسی کنید. ممکن است استفاده از WSL، یک Build ثالث یا روش احراز هویت دیگری لازم باشد؛ این انتخاب باید با Policy سازمان سازگار باشد.

## ۶. DNS، Canonicalization و Reverse DNS

Kerberos به نام سرویس حساس است. DNS یک Dependency امنیتی و عملیاتی است، نه فقط Convenience.

بررسی Forward و Reverse:

```bash
dig +short <SSH_FQDN> A
dig +short <SSH_FQDN> AAAA
dig +short -x <SERVER_IP>
```

یا روی سیستم‌هایی بدون `dig`:

```bash
getent hosts <SSH_FQDN>
getent hosts <SERVER_IP>
```

ریسک‌های رایج:

- نام کوتاه به Search Domain غیرمنتظره تکمیل می‌شود؛
- CNAME به نامی می‌رسد که SPN ندارد؛
- PTR قدیمی، نام Canonical متفاوتی برمی‌گرداند؛
- Split-horizon DNS از دو شبکه نام/نشانی متفاوت می‌دهد؛
- Client و KDC برداشت متفاوتی از Realm Mapping دارند؛
- `CanonicalizeHostname` یا Optionهای وابسته به GSSAPI/DNS رفتار نام را تغییر می‌دهند.

Optionهایی مانند `CanonicalizeHostname`, `CanonicalDomains`, `CanonicalizeMaxDots`, `CanonicalizeFallbackLocal` و در برخی Buildها `GSSAPITrustDNS` باید فقط پس از مطالعهٔ `man ssh_config` همان نسخه به‌کار روند. اعتماد به DNS برای Canonicalization در DNS غیرقابل اعتماد می‌تواند Principal هدف را تغییر دهد. Host Key Verification را مستقل و سخت‌گیر نگه دارید.

`UseDNS` در `sshd_config` عمدتاً به Lookup/اعتبارسنجی نام Client برای برخی رفتارهای Server مربوط است و درمان عمومی خطای SPN نیست. ابتدا نام Service Principal درخواستی را از Trace استخراج کنید.

## ۷. Clock Skew و Time Source

Kerberos برای جلوگیری از Replay به زمان حساس است. اختلاف ساعت بیش از Tolerance سیاست Realm باعث خطاهایی مانند «Clock skew too great»، Ticket not yet valid یا Expired می‌شود.

```bash
date -u
timedatectl status
chronyc tracking
chronyc sources -v
```

در Windows:

```powershell
Get-Date
w32tm /query /status
w32tm /query /source
```

ساعت را در Production با `date -s` یا تغییر ناگهانی دستی اصلاح نکنید. Root Cause مربوط به NTP/Chrony، Hypervisor Time، Suspend/Resume، Snapshot یا Domain Time Hierarchy را رفع کنید. پس از تثبیت زمان، Ticket قدیمی را Destroy و دوباره دریافت کنید.

## ۸. Multi-hop، Delegation و گسترش مرز اعتماد

سناریو:

```text
Workstation --SSH/GSSAPI--> Bastion --Kerberos--> Database
```

بدون Delegation، Bastion فقط هویت User را برای ورود SSH تأیید می‌کند و معمولاً TGT قابل استفادهٔ User برای Hop بعدی ندارد. با `GSSAPIDelegateCredentials yes` یا `ssh -K`، Credential واگذارشده روی Bastion در دسترس Session قرار می‌گیرد؛ در نتیجه Compromise شدن Bastion یا Processهای دارای دسترسی می‌تواند امکان Impersonation تا پایان عمر Ticket را ایجاد کند.

Delegation مرز اعتماد را از «Server مجاز به پذیرش ورود» به «Server مجاز به عمل‌کردن از طرف User نزد سرویس‌های دیگر» گسترش می‌دهد.

### Credential Forwarding در برابر Agent Forwarding

| ویژگی | GSSAPI Credential Delegation | SSH Agent Forwarding |
|---|---|---|
| دارایی | Ticket/Cache Kerberos واگذارشده | دسترسی به Socket عامل امضای SSH |
| Secret خام | بسته به سازوکار، Credential قابل استفاده در Remote Session | Private Key معمولاً منتقل نمی‌شود |
| کاربرد Hop بعد | سرویس‌های Kerberos و SSH سازگار | احراز هویت Public Key در SSH و ابزارهای Agent-aware |
| محدودیت زمانی | Ticket Lifetime/Policy | عمر Agent، Key و Session/Socket |
| خطر Host میانی | استفاده از Credential برای سرویس‌های مجاز | درخواست امضا از Agent تا وقتی Socket قابل دسترسی است |
| Cleanup | `kdestroy`، Logout و Server Cleanup | بستن Session/Agent، حذف Key یا Kill Agent |

هیچ‌کدام «بی‌خطر» نیستند. برای دسترسی SSH چندمرحله‌ای، `ProxyJump` غالباً بهتر است زیرا Authentication مقصد روی Client انجام می‌شود و Bastion به Credential مقصد دسترسی مستقیم نمی‌گیرد. جزئیات را در [فصل ۱۰](./10-tunneling-forwarding-and-proxies.md) ببینید.

### Caveat دربارهٔ Constrained Delegation

**Constrained Delegation (واگذاری محدودشده)** در Active Directory می‌تواند سرویس‌ها/مسیرهای قابل واگذاری را محدود کند، اما روشن‌کردن `GSSAPIDelegateCredentials` در OpenSSH به‌تنهایی آن را ایجاد یا تضمین نمی‌کند. Protocol Transition، S4U، Resource-Based Constrained Delegation، Forwardable Flag، Account «sensitive and cannot be delegated» و قابلیت Library/Daemon مسائل مستقلی‌اند.

طراحی AD Delegation باید توسط تیم Identity انجام شود، SPN و Service Account اختصاصی داشته باشد و با Ticket واقعی و Logهای KDC آزمایش شود. ادعای «Constrained است، پس Host میانی قابل اعتماد نیست» نادرست است؛ Host میانی همچنان محل اجرای Code و نقطهٔ سرقت Session/داده است.

## ۹. Threat Model مربوط به GSSAPI

### دارایی‌ها

- TGT، Service Ticket، Keytab و Password اولیه؛
- Mapping هویت به UID/Group و Authorization Policy؛
- DNS Record، SPN Ownership و Time Source؛
- Logهای حاوی Principal، IP و Trace؛
- Credential واگذارشده روی Bastion/Server.

### تهدیدها

1. سرقت Ticket Cache از Workstation یا Server میانی؛
2. سرقت Keytab و جعل سرویس تا زمان Rotation؛
3. ثبت Duplicate یا اشتباه SPN و هدایت Ticket به Account نادرست؛
4. DNS Spoofing/Poisoning همراه با Canonicalization ناامن؛
5. Delegation بیش‌ازحد و Lateral Movement (حرکت جانبی)؛
6. Encryption Type قدیمی یا Policy ناسازگار؛
7. باقی‌ماندن Cache پس از Logout یا Crash؛
8. Mapping اشتباه Principal به Account دارای Privilege؛
9. افشای Trace/Log یا فرمان حاوی Secret؛
10. اتکای نادرست به Kerberos و حذف Host Key Verification.

### کنترل‌ها

- Delegation پیش‌فرض خاموش و فقط برای Host/Service ضروری؛
- TGT کوتاه‌عمر، عدم Forwardable بودن برای Userهای حساس و Tiering مدیریتی؛
- حفاظت Keytab با Permission، Encryption at Rest و Rotation؛
- DNS امن و SPN یکتا با Owner مشخص؛
- جداسازی Bastion، EDR، Patch و ممنوعیت Session کاربران نامرتبط؛
- `GSSAPICleanupCredentials yes` همراه با آزمون Logout/Crash؛
- Alert روی تغییر SPN، Login غیرعادی، Delegation و صدور Ticket نامعمول؛
- حفظ Host Key Verification و محدودسازی `AllowGroups`/PAM/`Match`.

## ۱۰. عیب‌یابی GSSAPI، مرحله‌به‌مرحله

### جمع‌آوری شواهد Client

```bash
klist
ssh -G <SSH_ALIAS> | grep -iE 'hostname|user|gssapi|canonical'
ssh -vvv <SSH_ALIAS>
```

Verbose Log می‌تواند Metadata حساس داشته باشد؛ پیش از اشتراک‌گذاری Sanitize کنید.

برای MIT Kerberos و پیاده‌سازی‌های سازگار:

```bash
env KRB5_TRACE=/dev/stderr \
  ssh -vvv -o GSSAPIAuthentication=yes <REMOTE_USER>@<SSH_FQDN>
```

Trace نشان می‌دهد کدام Cache، KDC، Realm و Service Principal استفاده شده است. همهٔ Libraryها `KRB5_TRACE` را پشتیبانی نمی‌کنند و Format ثابت نیست.

### شواهد Server

```bash
sudo sshd -t
sudo sshd -T | grep -i gssapi
sudo journalctl -u ssh -u sshd --since '<START_TIME>' --until '<END_TIME>'
sudo klist -k -e /etc/krb5.keytab
```

در توزیع‌های Syslog-based مسیر ممکن است `/var/log/auth.log` یا `/var/log/secure` باشد. افزایش موقت `LogLevel` باید Change Record، زمان پایان و Cleanup داشته باشد؛ Log بسیار پرجزئیات را دائمی نکنید.

### Decision Tree (درخت تصمیم)

```text
آیا klist یک TGT معتبر نشان می‌دهد؟
 +-- خیر --> kinit؛ سپس DNS/KDC reachability، password/policy و clock را بررسی کن
 `-- بله
     |
     +-- آیا trace برای host/<expected-fqdn>@REALM ticket می‌گیرد؟
     |   +-- خیر --> realm mapping، DNS/canonicalization، SPN و clock
     |   `-- بله
     |
     +-- آیا ssh -vvv روش gssapi را offer و server آن را accept می‌کند؟
     |   +-- خیر --> build، client config، sshd -T، Match و policy
     |   `-- بله
     |
     +-- خطای decrypt/acceptor؟
     |   +-- بله --> keytab، SPN ownership، kvno/enctype و strict acceptor
     |   `-- خیر
     |
     `-- auth موفق ولی login رد؟
         --> user mapping، NSS/SSSD، PAM account، groups، shell و Allow*/Match
```

### نشانه، علت محتمل و آزمون بعدی

| نشانه | علت محتمل | آزمون بعدی |
|---|---|---|
| `Server not found in Kerberos database` | SPN اشتباه/نام Canonical متفاوت | Principal در Trace و Query SPN |
| `Clock skew too great` | Time Source یا Snapshot | UTC و NTP هر سه سمت |
| `No credentials cache found` | `kinit` نشده یا Cache در Session دیگر | `KRB5CCNAME`, `klist`, Login Session |
| `Key table entry not found` | Principal/Enctype در Keytab نیست | `klist -k -e` و SPN |
| `Decrypt integrity check failed` | Keytab/KVNO قدیمی یا SPN روی Account دیگر | Rotation History و KDC Log |
| GSSAPI رد و Password Prompt می‌شود | روش غیرفعال یا شکست Silent | `ssh -vvv`, `ssh -G`, `sshd -T` |
| Auth موفق، Session بسته می‌شود | PAM/Account/Shell/Group | Server Log و `getent passwd` |
| Hop اول موفق، Hop دوم Credential ندارد | Delegation خاموش یا Ticket غیرقابل Forward | `klist -f` در دو سمت و Policy |

## ۱۱. Cleanup و Incident Response برای Kerberos

Cleanup عادی:

```bash
klist
kdestroy
```

در Server آزمایشی بررسی کنید Cache واگذارشده پس از Logout حذف شده است؛ مسیر را حدس نزنید و Cache کاربر دیگری را حذف نکنید.

اگر Ticket Cache مشکوک به سرقت است:

1. Session و Host مشکوک را ایزوله و زمان رخداد را ثبت کنید؛
2. Ticket Cacheهای User را Destroy کنید، اما بدانید حذف محلی نسخهٔ کپی‌شده را باطل نمی‌کند؛
3. Account/Policy و در صورت نیاز Password/Key را طبق Runbook تیم Identity تغییر دهید؛
4. Ticket Lifetime را در Window رخداد لحاظ و KDC/Service Logها را Correlate کنید؛
5. Delegation، SPN Change و Loginهای جانبی را Hunt کنید؛
6. اگر Keytab افشا شده، Key سرویس را Rotate، Keytabها را امن توزیع و نسخهٔ قدیمی را حذف کنید؛
7. DNS، Time، EDR و علت دسترسی به Cache/Keytab را اصلاح کنید؛
8. Trace و Evidence را با کنترل دسترسی نگه دارید.

ابطال Password کاربر لزوماً همهٔ Ticketهای صادرشده را فوراً از همهٔ Serviceها پس نمی‌گیرد. واکنش دقیق به AD/MIT KDC، Ticket Lifetime، Service Behavior و Policy سازمان وابسته است.

---

# بخش دوم — X11 Forwarding

## ۱۲. مدل X11 و نقش SSH

در X11، اصطلاح «Server» با برداشت معمول برعکس به‌نظر می‌رسد: **X Server (سرویس نمایش و ورودی)** روی Workstation کاربر اجرا می‌شود و **X Client (برنامهٔ گرافیکی)** ممکن است روی Host راه‌دور اجرا شود. SSH کانال X11 را از Remote Application به X Server محلی هدایت می‌کند.

```text
Remote X application
       |
       | DISPLAY=localhost:10.0 (synthetic)
       v
remote sshd -- encrypted SSH channel --> local ssh --> local X server
```

SSH روی Remote یک `DISPLAY` مصنوعی تنظیم می‌کند و Cookie جعلی/میانجی را با `xauth` مدیریت می‌کند. `DISPLAY` را دستی به `:0` یا IP Workstation تغییر ندهید؛ این کار ممکن است Tunnel و کنترل Cookie را دور بزند.

## ۱۳. تفاوت `-X` و `-Y`

- `ssh -X`: **Untrusted X11 Forwarding (هدایت X11 غیرقابل اعتماد)** را درخواست می‌کند. در پیاده‌سازی سازگار از X11 SECURITY Extension و Timeout برای محدودکردن Client راه‌دور استفاده می‌شود.
- `ssh -Y`: **Trusted X11 Forwarding (هدایت X11 قابل اعتماد)** را درخواست می‌کند. Remote Application محدودیت‌های Untrusted را ندارد و عملاً باید مانند برنامهٔ محلی مورد اعتماد تلقی شود.

```bash
# نقطهٔ شروع کم‌خطرتر در lab
ssh -X <USER>@<LAB_HOST>

# فقط وقتی برنامه و host کاملاً قابل اعتمادند
ssh -Y <USER>@<TRUSTED_LAB_HOST>
```

`-Y` صرفاً «رفع مشکل GUI» نیست؛ حذف یک مرز امنیتی است. حتی `-X` نیز Sandbox کامل نیست: پشتیبانی SECURITY Extension و رفتار Toolkitها متفاوت است و آسیب‌پذیری X Server/Library همچنان ممکن است.

## ۱۴. Cookie، `xauth`، `DISPLAY` و Timeout

**MIT-MAGIC-COOKIE-1 (Cookie احراز اتصال X11)** Bearer Secret است. SSH معمولاً Cookie موقت سمت Remote می‌سازد و دسترسی را از کانال خود Proxy می‌کند.

بررسی بدون چاپ مقدار Cookie:

```bash
printf 'DISPLAY=%s\n' "${DISPLAY:-<unset>}"
xauth list | awk '{print $1, $2, "<redacted>"}'
```

مقدار Cookie را در Chat، Log یا Screen Recording منتشر نکنید. `xhost +` کنترل دسترسی را به‌طور خطرناک باز می‌کند و راه‌حل عیب‌یابی قابل قبول نیست.

Client Config:

```sshconfig
Host x11-lab
    HostName <LAB_FQDN>
    User <LAB_USER>
    ForwardX11 yes
    ForwardX11Trusted no
    ForwardX11Timeout 10m
```

`ForwardX11Timeout` برای Forwarding غیرقابل اعتماد است؛ پس از انقضا، اتصال‌های X11 جدید ممکن است رد شوند. Default و واحدهای زمان را در `man ssh_config` همان نسخه بررسی کنید. `-Y` محدودیت SECURITY/Timeout مشابه `-X` را تضمین نمی‌کند.

## ۱۵. تنظیمات Server

نمونهٔ محدود برای Lab:

```sshconfig
# sshd_config
X11Forwarding yes
X11DisplayOffset 10
X11UseLocalhost yes
```

- `X11Forwarding`: اجازهٔ ایجاد Channel مربوط به X11؛
- `X11DisplayOffset`: نقطهٔ شروع شمارهٔ Displayهای Proxy؛
- `X11UseLocalhost yes`: Listener سمت Server را معمولاً به Loopback محدود می‌کند؛ خاموش‌کردن آن Exposure شبکه‌ای را افزایش می‌دهد.

`xauth` باید در مسیر مورد انتظار موجود باشد؛ برخی Buildها Directive مربوط به Location آن دارند. قبل از Reload:

```bash
command -v xauth
sudo sshd -t
sudo sshd -T | grep -i x11
```

برای حساب‌هایی که نیاز ندارند، X11 را خاموش نگه دارید. `DisableForwarding yes` در نسخه‌های پشتیبانی‌شده می‌تواند مجموعه‌ای از Forwardها را برای حساب محدود ببندد؛ اثر دقیق را با `sshd -T -C` آزمایش کنید.

## ۱۶. Threat Model مربوط به X11

X11 ذاتاً سطح حملهٔ بزرگی دارد. یک Remote GUI مخرب، به‌ویژه با Trusted Forwarding، ممکن است:

- Keystroke یا Clipboard را مشاهده/تغییر دهد؛
- Windowهای دیگر را Capture یا رویداد ورودی تزریق کند؛
- از ضعف X Server، Extension، Font/Image Parser یا Toolkit سوءاستفاده کند؛
- Cookie را بدزدد و در Window اعتبار آن اتصال جدید بسازد؛
- کاربر را با پنجرهٔ جعلی برای دریافت Secret فریب دهد؛
- از Resource Consumption برای DoS استفاده کند.

کنترل‌ها:

- پیش‌فرض `ForwardX11 no` و مجوز موردی؛
- ترجیح `-X` با Timeout کوتاه، نه `-Y`؛
- اجرای Remote Application فقط از Host و Package مورد اعتماد؛
- Workstation به‌روز و X Server کمینه؛
- عدم استفاده برای Admin Session حاوی Secretهای دیگر؛
- جداسازی Lab/VM یا Remote Desktop اختصاصی برای برنامه‌های Legacy؛
- پاک‌سازی Session و عدم اشتراک Cookie.

## ۱۷. Wayland و نکات Windows

**Wayland (پروتکل نمایش مدرن با جداسازی بهتر Clientها)** مستقیماً با X11 Forwarding یکی نیست. بسیاری از Desktopهای Wayland، برنامه‌های X11 را از طریق **XWayland (لایهٔ سازگاری X11 روی Wayland)** اجرا می‌کنند؛ بنابراین `ssh -X` ممکن است کار کند، محدود باشد یا به تنظیمات Desktop/Portal وابسته باشد. وجود `WAYLAND_DISPLAY` تضمین یا ردکنندهٔ X11 نیست؛ `DISPLAY` و XWayland را جدا بررسی کنید.

در Windows، `ssh.exe` به‌تنهایی X Server نیست. معمولاً یک X Server ثالث لازم است و رفتار امنیتی، Cookie، Firewall و Clipboard آن محصول باید جدا Hardening شود. بعضی Buildهای OpenSSH یا محیط‌های WSL/MSYS/Cygwin رفتار متفاوت دارند. مستند Build نصب‌شده را بررسی کنید و X Server را روی Interface عمومی Listen نکنید.

## ۱۸. عیب‌یابی X11

```bash
ssh -vvv -X <USER>@<LAB_HOST>
```

پس از ورود:

```bash
printf 'DISPLAY=%s\n' "${DISPLAY:-<unset>}"
command -v xauth
```

یک برنامهٔ کوچک و غیرحساس موجود در همان OS را آزمایش کنید؛ نام Packageها بین توزیع‌ها متفاوت است. ابتدا از اجرای Desktop کامل یا Application حاوی Secret خودداری کنید.

```text
آیا X server محلی در حال اجرا و DISPLAY محلی معتبر است؟
 +-- خیر --> X server/XWayland و session محلی
 `-- بله
     |
     +-- آیا ssh -vvv درخواست X11 forwarding را نشان می‌دهد؟
     |   +-- خیر --> -X/-Y و ssh -G
     |   `-- بله
     |
     +-- آیا server آن را پذیرفته و DISPLAY remote تنظیم شده؟
     |   +-- خیر --> X11Forwarding، Match، xauth و log server
     |   `-- بله
     |
     +-- فقط بعد از مدتی خراب می‌شود؟
     |   --> ForwardX11Timeout و untrusted cookie expiry
     |
     `-- فقط برنامه‌ای خاص خراب است؟
         --> SECURITY extension/toolkit incompatibility؛ -Y فقط با پذیرش ریسک
```

خطاهای رایج:

- `X11 forwarding request failed on channel 0`: Policy سرور، نبود `xauth`، Display Offset/Socket یا Build؛
- `Can't open display`: `DISPLAY` اشتباه، Cookie منقضی، X Server محلی یا Firewall؛
- برنامه با `-X` کار نمی‌کند اما با `-Y` کار می‌کند: احتمال ناسازگاری SECURITY Extension؛ این شواهد برای اصلاح معماری است، نه مجوز دائمی `-Y`؛
- تأخیر زیاد: X11 Round Tripهای فراوان دارد و روی WAN ضعیف عمل می‌کند.

### جایگزین‌ها

- CLI، TUI یا Web UI با HTTPS؛
- Remote Desktop با Policy و MFA سازمانی؛
- اجرای برنامه روی Workstation و انتقال فقط داده با SFTP؛
- Application Streaming یا VDI؛
- Port Forward محدود به یک Web Service محلی مطابق [فصل ۱۰](./10-tunneling-forwarding-and-proxies.md).

---

# بخش سوم — TUN/TAP روی SSH

## ۱۹. مدل TUN/TAP و تفاوت با Forwardهای معمول

- **TUN (رابط مجازی لایهٔ ۳):** Packetهای IP را حمل می‌کند؛ مناسب Point-to-Point Routing.
- **TAP (رابط مجازی لایهٔ ۲):** Frameهای Ethernet را حمل می‌کند؛ Broadcast، ARP و Bridge را نیز وارد مدل می‌کند و سطح حمله/پیچیدگی بیشتری دارد.

در OpenSSH:

- `ssh -w <local_tun>[:<remote_tun>]` درخواست Tunnel Device می‌کند؛ مقدار `any` در نسخه‌های پشتیبانی‌شده تخصیص خودکار می‌خواهد.
- `Tunnel point-to-point` معمولاً TUN و `Tunnel ethernet` معمولاً TAP را انتخاب می‌کند.
- `TunnelDevice <local>:<remote>` شماره/Device در Config Client را مشخص می‌کند.
- `PermitTunnel no|yes|point-to-point|ethernet` سمت Server سیاست پذیرش را تعیین می‌کند.

Syntax، نام Interface و پشتیبانی Ethernet به OS/Build وابسته است. بعضی سیستم‌ها `/dev/net/tun`، بعضی `/dev/tunN` دارند و Windows OpenSSH معمولاً همان مدل Unix را بدون Driver/Build مناسب ارائه نمی‌کند.

### مقایسه با `-L`، `-R`، `-D` و VPN

| قابلیت | واحد حمل | Route سیستم | DNS | دامنهٔ دسترسی |
|---|---|---|---|---|
| `-L` | جریان TCP/Unix مشخص | معمولاً بدون Route جدید | مقصد غالباً سمت Server Resolve می‌شود | یک Listener/مقصد |
| `-R` | جریان TCP/Unix مشخص | معمولاً بدون Route جدید | وابسته به نوع Forward | Listener سمت Remote |
| `-D` | SOCKS در سطح Application | Application باید Proxy-aware باشد | `socks5h` می‌تواند Remote Resolve کند | مقصدهای Policyشده |
| `-w` TUN/TAP | Packet IP یا Frame Ethernet | Route/Interface لازم | خودکار حل نمی‌شود | بالقوه Subnetهای کامل |
| VPN کامل | Packet همراه Control Plane | معمولاً مدیریت Route/DNS | اغلب Integration دارد | شبکه/Policy گسترده |

`ssh -w` یک «VPN کامل» با Address Management، Route Distribution، DNS Integration، Kill Switch، HA و Policy Engine نیست. SSH فقط Channel و Device را فراهم می‌کند؛ Address، Route، Forwarding، Firewall، MTU، DNS و Monitoring بر عهدهٔ شماست.

## ۲۰. Privilege، Device و پیکربندی

ایجاد/بازکردن TUN/TAP معمولاً به Root، Capability یا Device از پیش‌ساخته با Owner محدود نیاز دارد. اجرای کل `ssh` به‌صورت Root برای Convenience طراحی مناسبی نیست. الگوی بهتر:

1. Administrator Device مشخص را از پیش می‌سازد؛
2. Owner/Permission فقط به حساب Tunnel داده می‌شود؛
3. Server فقط `point-to-point` را مجاز می‌کند؛
4. Route و Firewall کمینه و صریح‌اند؛
5. حساب Shell، Agent، X11 و Port Forward اضافی ندارد؛
6. Lifecycle و Cleanup توسط سرویس کنترل‌شده انجام می‌شود.

Client Config نمونه:

```sshconfig
Host tun-lab
    HostName <LAB_SERVER_FQDN>
    User <TUNNEL_ACCOUNT>
    Tunnel point-to-point
    TunnelDevice 10:10
    ExitOnForwardFailure yes
```

Server:

```sshconfig
# فقط روی lab
PermitTunnel point-to-point
```

`ExitOnForwardFailure` شکست Setup اولیه را بهتر آشکار می‌کند، اما سالم‌بودن Route، MTU، DNS یا Reachability را در تمام عمر تضمین نمی‌کند.

## ۲۱. آزمایش ایمن Point-to-Point در Lab

### توپولوژی و Placeholderها

```text
LAB-CLIENT tun10 192.0.2.1 peer 192.0.2.2
        ===== SSH tunnel =====
LAB-SERVER tun10 192.0.2.2 peer 192.0.2.1
```

Range مستندی `192.0.2.0/24` برای مثال استفاده شده است. پیش از اجرا مطمئن شوید با Routeهای موجود Conflict ندارد:

```bash
ip route get 192.0.2.1
ip route get 192.0.2.2
ip link show tun10
```

وجود Default Route در دو فرمان نخست طبیعی است؛ اگر Route اختصاصی/محلی برای این نشانی‌ها، Address هم‌پوشان یا Interface به نام `tun10` از قبل وجود دارد، **متوقف شوید** و شماره/Range آزمایش را با مسئول Lab هماهنگ کنید. خطای `Device "tun10" does not exist` در بررسی سوم پیش از ساخت Tunnel مطلوب است. فرمان‌های زیر باید در دو VM ایزوله با Console اجرا شوند.

### گام ۱: قابلیت و Policy را بدون تغییر شبکه بررسی کنید

روی هر دو سمت:

```bash
ssh -V
test -c /dev/net/tun && echo "TUN device exists" || echo "verify OS-specific TUN support"
```

روی Server:

```bash
sudo sshd -t
sudo sshd -T | grep -i permittunnel
```

### گام ۲: نشست را با Device ثابت ایجاد کنید

از Client، فقط پس از فعال‌سازی کنترل‌شدهٔ `PermitTunnel point-to-point` در Lab:

```bash
sudo ssh -vv -N \
  -o Tunnel=point-to-point \
  -w 10:10 \
  <TUNNEL_ACCOUNT>@<LAB_SERVER_FQDN>
```

این نمونه به‌علت نیاز معمول Device از `sudo` استفاده می‌کند؛ در طراحی Production Device از پیش‌ساخته و Privilege محدود را ترجیح دهید. نشست را باز نگه دارید. اگر تخصیص شکست خورد، به‌جای امتحان شماره‌های تصادفی Log را بررسی کنید.

### گام ۳: فقط Address نقطه‌به‌نقطه را تنظیم کنید

روی Console مربوط به LAB-CLIENT:

```bash
sudo ip address add 192.0.2.1 peer 192.0.2.2 dev tun10
sudo ip link set dev tun10 mtu 1400 up
```

روی Console مربوط به LAB-SERVER:

```bash
sudo ip address add 192.0.2.2 peer 192.0.2.1 dev tun10
sudo ip link set dev tun10 mtu 1400 up
```

از `replace` استفاده نشده است تا پیکربندی موجود تصادفاً overwrite نشود. در صورت پیام `File exists` متوقف شوید و وضعیت را بررسی کنید.

### گام ۴: بدون IP Forwarding آزمایش کنید

از Client:

```bash
ip -brief address show dev tun10
ip route show dev tun10
ping -c 3 192.0.2.2
```

از Server:

```bash
ip -brief address show dev tun10
ip route show dev tun10
ping -c 3 192.0.2.1
```

این Lab فقط Endpoint-to-Endpoint است. هیچ Route به Subnet دیگر، NAT، Bridge یا `net.ipv4.ip_forward=1` اضافه نکنید.

### گام ۵: Cleanup قطعی

درحالی‌که نشست SSH هنوز باز است، فقط Addressهایی را که خودتان افزوده‌اید از Consoleهای جدا حذف کنید:

روی Client:

```bash
sudo ip address del 192.0.2.1 peer 192.0.2.2 dev tun10
sudo ip link set dev tun10 down
```

روی Server:

```bash
sudo ip address del 192.0.2.2 peer 192.0.2.1 dev tun10
sudo ip link set dev tun10 down
```

سپس نشست SSH را با `Ctrl-C` ببندید و بررسی نهایی را انجام دهید:

```bash
ip route show dev tun10
ip -brief address show dev tun10
```

اگر نشست پیش از Cleanup قطع شد، OS ممکن است Interface را هم‌زمان با بسته‌شدن File Descriptor حذف کرده باشد؛ در این حالت پیش از اجرای فرمان حذف، وضعیت را دوباره بخوانید و خطای «Device not found» را با ایجاد مجدد Interface پاسخ ندهید.

## ۲۲. Routing، IP Forwarding، Firewall، MTU و DNS

### Routing و IP Forwarding

برای رسیدن به Host سوم، هر دو سمت باید Route برگشت صحیح داشته باشند. Server نیز ممکن است IP Forwarding نیاز داشته باشد. این تغییر Server را به Router تبدیل می‌کند و می‌تواند Segmentation را دور بزند؛ بنابراین در این فصل فرمان فعال‌سازی سراسری ارائه نمی‌شود.

پیش از هر Deployment، Flow Matrix بنویسید:

```text
source CIDR -> destination CIDR:protocol/port
return route
firewall enforcement point
owner and expiry
```

از Routeهای فراگیر مانند `0.0.0.0/0` یا `::/0` در آزمایش خودداری کنید. Route مقصد باید Prefix حداقلی، Metric مشخص و Cleanup متناظر داشته باشد.

### Firewall

Firewall باید هم روی Interface Tunnel و هم روی مسیر Forward کنترل کند:

- Default Deny برای Traffic ورودی/Forward؛
- Allow فقط Source، Destination، Protocol و Port ضروری؛
- Egress Filtering برای جلوگیری از Pivot؛
- Logging Rate-limited برای Dropهای مهم؛
- هماهنگی با nftables/iptables/pf/firewalld و Policy مدیریت‌شده؛
- بررسی IPv6 مستقل از IPv4.

`PermitTunnel` فقط اجازهٔ ساخت Device را کنترل می‌کند؛ جای Firewall و Route Policy را نمی‌گیرد.

### MTU و PMTUD

Packet داخل SSH/TCP Encapsulation می‌شود و Path MTU کوچک‌تر می‌تواند Fragmentation، Black Hole یا Stall ایجاد کند. نشانهٔ کلاسیک: Ping کوچک کار می‌کند اما Transfer بزرگ Freeze می‌شود.

```bash
ip link show dev tun10
tracepath 192.0.2.2
ping -c 3 -M do -s 1300 192.0.2.2
```

Flagهای Ping به OS وابسته‌اند. MTU را با اندازه‌گیری تنظیم کنید؛ عدد `1400` مثال Lab است، نه Default Production. Tunnel-over-TCP می‌تواند در Loss بالا به **TCP-over-TCP Meltdown (افت کارایی ناشی از کنترل ازدحام تو‌در‌تو)** منجر شود.

### DNS

TUN به‌تنهایی Resolver، Search Domain یا Split DNS را تغییر نمی‌دهد. دست‌کاری سراسری `/etc/resolv.conf` برای یک Tunnel آزمایشی خطرناک است. در Production از Resolver Manager سیستم، Split DNS محدود به Domain و Rollback استفاده کنید. DNS Leak، DNSSEC و Trust مرجع پاسخ را در Threat Model وارد کنید.

## ۲۳. TAP/Ethernet و Caveat مهم

`Tunnel ethernet` و `PermitTunnel ethernet` در Buildهای پشتیبانی‌شده TAP می‌سازند. اتصال TAP به Bridge می‌تواند Broadcast Domain، DHCP، ARP/NDP و حملات لایهٔ ۲ را میان دو سایت امتداد دهد.

این فصل عمداً فرمان ساخت Bridge ارائه نمی‌کند. بدون طراحی STP/Loop Prevention، DHCP Guard، MAC Policy، Broadcast Control و Emergency Disconnect، TAP را به NIC یا Bridge Production متصل نکنید. برای بیشتر نیازها، TUN لایهٔ ۳ با Route و Firewall محدود قابل دفاع‌تر است.

## ۲۴. Threat Model مربوط به TUN/TAP

### دارایی‌ها و مرزها

- Route Table و Default Gateway؛
- Subnetهای داخلی و Management Plane؛
- DNS Resolver و Search Domain؛
- Firewall State و IP Forwarding؛
- Privilege لازم برای Device؛
- SSH Account/Key و Host Key؛
- Packet Metadata و دادهٔ عبوری.

### تهدیدها

1. **Route Injection (تزریق مسیر):** افزودن Route وسیع یا با Metric ترجیحی برای ربودن Traffic؛
2. **Lateral Movement:** دسترسی از Tunnel به Subnetهایی که برای User مجاز نبوده‌اند؛
3. دورزدن NAC، Proxy، IDS یا Segmentation؛
4. Source Spoofing روی Interface مجازی؛
5. DNS Hijack/Leak با تغییر Resolver؛
6. IPv6 Bypass وقتی فقط IPv4 Filter شده است؛
7. TAP Loop، Rogue DHCP یا ARP Poisoning؛
8. Privilege Escalation از Helper/Scriptهای Device Setup؛
9. Persistence از Route/Firewall باقی‌مانده پس از قطع SSH؛
10. DoS از MTU، Broadcast، Bandwidth یا Tunnel بی‌پایان.

### کنترل‌ها

- `PermitTunnel no` به‌عنوان Default؛ `point-to-point` فقط برای Account و Host ضروری؛
- حساب و Key اختصاصی، Expiry، Source Restriction و بدون PTY/X11/Agent/Forwardهای دیگر؛
- Interface و Route ثابت، Prefix حداقلی و Anti-spoofing؛
- Firewall دوطرفه و Egress Filtering؛
- عدم تغییر Default Route و DNS سراسری مگر با طرح مصوب؛
- Monitoring ایجاد Interface، Route Change، Forwarded Flow و Login؛
- Service Manager با Cleanup تضمین‌شده در Success/Failure؛
- TAP ممنوع مگر نیاز مستند و کنترل‌های لایهٔ ۲؛
- آزمون Fail-closed هنگام قطع SSH، Reboot و Crash.

## ۲۵. عیب‌یابی TUN/TAP

```text
آیا build گزینهٔ -w/Tunnel را می‌شناسد؟
 +-- خیر --> capability/OS/build documentation
 `-- بله
     |
     +-- آیا client و server اجازهٔ بازکردن device دارند؟
     |   +-- خیر --> /dev/net/tun، capability، owner، PermitTunnel و log
     |   `-- بله
     |
     +-- آیا interface در هر دو سمت ایجاد و UP شده است؟
     |   +-- خیر --> device number، setup race و OS naming
     |   `-- بله
     |
     +-- آیا endpoint مقابل ping می‌شود؟
     |   +-- خیر --> address/prefix، firewall، route و packet capture محدود
     |   `-- بله
     |
     +-- فقط subnet پشت endpoint در دسترس نیست؟
     |   --> forward policy، return route، firewall و anti-spoof
     |
     `-- کوچک کار می‌کند، بزرگ نه؟
         --> MTU/PMTUD، nested tunnel و TCP-over-TCP
```

شواهد کم‌خطر:

```bash
ssh -vvv -o Tunnel=point-to-point -w 10:10 <ACCOUNT>@<LAB_SERVER>
ip -details link show dev tun10
ip address show dev tun10
ip route show table main
ss -tnp
```

Capture فقط با مجوز و روی Interface Lab:

```bash
sudo tcpdump -ni tun10 -c 50
```

Capture ممکن است Payload حساس داشته باشد؛ Scope، Retention و دسترسی فایل را محدود کنید.

خطاهای رایج:

| نشانه | علت محتمل | اقدام |
|---|---|---|
| `Tunnel device open failed` | Device/Driver/Privilege | Capability، Owner و OS support |
| `administratively prohibited` | `PermitTunnel` یا `Match` | `sshd -T -C` و Server Log |
| Interface هست، Address نیست | SSH Address Management انجام نمی‌دهد | Setup کنترل‌شدهٔ دو سمت |
| Endpoint Ping می‌شود، Subnet نه | IP Forwarding/Return Route/Firewall | Flow Matrix؛ تغییر فقط با Approval |
| ارتباط یک‌طرفه | Route نامتقارن یا Stateful Firewall | Route و Counter دو سمت |
| DNS نام‌ها را حل نمی‌کند | Resolver جدا تنظیم نشده | Split DNS طراحی‌شده |
| پس از قطع، Route مانده | Cleanup ناقص | Service lifecycle و حذف دقیق Artifact |

## ۲۶. نکات Windows/OpenSSH Build

در Windows وجود `ssh.exe` یا `sshd.exe` به معنی پشتیبانی TUN/TAP نیست. Driver، Privilege Model و Integration شبکه متفاوت‌اند و Build استاندارد ممکن است `-w` را ارائه نکند یا رفتار Unix را نداشته باشد.

```powershell
ssh -V
ssh -h
ssh -G <HOST_ALIAS> | Select-String -Pattern 'tunnel'
```

اگر Option ناشناخته است، با نصب Driver تصادفی یا Binary بدون منشأ معتبر Production را تغییر ندهید. Release Note و مستند Vendor همان Build را بررسی و در صورت نیاز VPN سازمانی پشتیبانی‌شده انتخاب کنید.

---

# سیاست، عملیات و آزمایش

## ۲۷. خط‌مشی پیشنهادی Production

### Baseline سرور عمومی

```sshconfig
GSSAPIAuthentication no
X11Forwarding no
PermitTunnel no
AllowAgentForwarding no
```

این Baseline فقط نقطهٔ شروع است. اگر GSSAPI نیاز سازمانی است، آن را با Realm/Group/Host Scope مناسب فعال کنید. برای Roleهای جدا از `Match` و فایل Drop-in استفاده کنید و تنظیم مؤثر را آزمایش کنید.

نمونهٔ مفهومی حساب Tunnel محدود؛ Directiveهای قابل استفاده در `Match` به نسخه وابسته‌اند:

```sshconfig
Match User <DEDICATED_TUNNEL_ACCOUNT>
    PermitTunnel point-to-point
    X11Forwarding no
    AllowAgentForwarding no
    AllowTcpForwarding no
    PermitTTY no
```

این مثال به‌تنهایی حساب را امن نمی‌کند؛ Shell/Command، Key Restriction، Source، Firewall، Route و Privilege Device باید جدا محدود شوند. جایگاه `Match` و بازگشت به Global Context را طبق [فصل ۰۶](./06-client-and-server-configuration.md) مدیریت کنید.

## ۲۸. آزمایش‌های ایمن پیشنهادی

### Lab A — GSSAPI بدون Delegation

1. TGT آزمایشی بگیرید و `klist` را ثبت کنید.
2. با `GSSAPIDelegateCredentials no` متصل شوید.
3. در `ssh -vvv` Principal هدف و روش انتخاب‌شده را بیابید.
4. روی Server بررسی کنید Cache قابل استفاده برای Hop بعدی ایجاد نشده است.
5. Logout، `kdestroy` و حذف Log حساس را انجام دهید.

### Lab B — اثر نام Alias

1. بدون تغییر DNS Production، دو Alias محلی در Realm آزمایشی تعریف کنید.
2. با `KRB5_TRACE` Principal درخواستی هر نام را مقایسه کنید.
3. نشان دهید چرا CNAME بدون SPN/Keytab متناظر شکست می‌خورد.
4. هیچ SPN واقعی را حذف یا جابه‌جا نکنید.

### Lab C — X11 Untrusted

1. در VM Workstation با X Server آزمایشی، `ssh -X` را اجرا کنید.
2. `DISPLAY` Remote را ثبت و Cookie را Redact کنید.
3. با `ForwardX11Timeout 2m` رفتار اتصال جدید پس از Timeout را مشاهده کنید.
4. Session را ببندید و نبود Listener/Process باقی‌مانده را بررسی کنید.

### Lab D — TUN نقطه‌به‌نقطه

Lab بخش ۲۱ را فقط در دو VM ایزوله اجرا کنید. معیار موفقیت فقط Ping دو Endpoint و Cleanup کامل است؛ فعال‌کردن Forwarding یا دسترسی به Subnet دیگر بخشی از آزمایش نیست.

## ۲۹. چک‌لیست Production

### GSSAPI/Kerberos

- [ ] Build و نسخهٔ Client/Server از Directiveهای مورد استفاده پشتیبانی می‌کنند.
- [ ] FQDN، Realm Mapping، SPN یکتا و Keytab/KVNO مستند و آزموده‌اند.
- [ ] DNS Forward/Reverse و Time Source پایدار و Monitor می‌شوند.
- [ ] Host Key Verification مستقل و سخت‌گیر باقی مانده است.
- [ ] Delegation پیش‌فرض خاموش و هر استثنا دارای Owner، مقصد و Expiry است.
- [ ] User Mapping، PAM Account، Group و `Match` آزمایش شده‌اند.
- [ ] Keytab Permission، Backup، Rotation و Incident Runbook وجود دارد.
- [ ] Cache پس از Logout/Crash طبق انتظار Cleanup می‌شود.
- [ ] KDC، SSH و Identity Logها با Time همگام Correlate می‌شوند.

### X11

- [ ] نیاز تجاری X11 ثبت شده و جایگزین کم‌خطرتر ارزیابی شده است.
- [ ] `-X` با Timeout کوتاه انتخاب شده؛ هر `-Y` استثنا و زمان‌دار است.
- [ ] `X11UseLocalhost yes` و `xauth` سالم‌اند.
- [ ] X Server/XWayland و Workstation Patch و Hardening شده‌اند.
- [ ] Cookie در Log/Support Ticket افشا نمی‌شود.
- [ ] حساب‌های غیرنیازمند با `X11Forwarding no` محدودند.

### TUN/TAP

- [ ] `PermitTunnel no` Baseline و استثنا فقط `point-to-point` است.
- [ ] Account، Key، Device و Privilege اختصاصی و کمینه‌اند.
- [ ] هیچ Default Route یا DNS سراسری ناخواسته تغییر نمی‌کند.
- [ ] Flow Matrix، Return Route، Firewall و IPv6 Policy تصویب شده‌اند.
- [ ] MTU با اندازه‌گیری تعیین و Failure در Payload بزرگ آزموده شده است.
- [ ] TAP/Bridge یا ممنوع است یا کنترل‌های لایهٔ ۲ مصوب دارد.
- [ ] ایجاد Interface/Route و Traffic غیرعادی Monitor می‌شود.
- [ ] Disconnect، Crash و Reboot Cleanup را Fail-closed می‌کنند.
- [ ] Rollback و Console خارج از Tunnel در دسترس‌اند.

## ۳۰. تمرین‌ها

1. برای `host/app.example.com@EXAMPLE.COM` جریان AS، TGS و SSH را رسم و Secretهای هر گام را مشخص کنید.
2. توضیح دهید چرا اتصال با IP Address می‌تواند GSSAPI را بشکند، حتی وقتی TCP و Host Key سالم‌اند.
3. سه تفاوت Delegation Kerberos، Agent Forwarding و `ProxyJump` را از دید Host میانی بنویسید.
4. یک Failure Injection برای Clock Skew طراحی کنید که ساعت Production را تغییر ندهد.
5. سیاستی بنویسید که GSSAPI را برای Group سازمانی مجاز ولی Delegation را خاموش نگه دارد.
6. توضیح دهید چرا موفقیت برنامه با `ssh -Y` اثبات نمی‌کند `-Y` راه‌حل Production است.
7. Threat Model یک X Client مخرب را با Asset، Entry Point، Control و Detection تکمیل کنید.
8. برای TUN یک Flow Matrix فقط برای یک مقصد TCP طراحی کنید؛ سپس توضیح دهید چرا `-L` احتمالاً انتخاب کم‌خطرتر است.
9. سناریوی Route Injection با `0.0.0.0/0` را تحلیل و کنترل‌های Prevent/Detect/Recover پیشنهاد کنید.
10. Runbook Cleanup بنویسید که در قطع ناگهانی SSH، Address، Route، Firewall Rule و Credential موقت را دقیقاً حذف کند.

## جمع‌بندی

- GSSAPI احراز هویت SSH را با Kerberos یکپارچه می‌کند، اما به نام سرویس، DNS، زمان، Keytab، Mapping و Policy وابسته است.
- `GSSAPIDelegateCredentials` مرز اعتماد را تا Host و سرویس‌های Hop بعدی گسترش می‌دهد؛ آن را با Agent Forwarding یکی ندانید.
- `ssh -X` محدودتر از `ssh -Y` است، ولی X11 در هر دو حالت سطح حملهٔ بزرگی دارد و جایگزین‌های مدرن ترجیح دارند.
- `ssh -w` فقط Device و Channel می‌دهد؛ VPN کامل، Route Manager، DNS Manager یا Firewall نیست.
- `PermitTunnel`, X11 و Delegation باید پیش‌فرض خاموش، موردی، زمان‌دار، قابل مشاهده و دارای Cleanup باشند.
- رفتار واقعی را از مستند، Optionها و تنظیم مؤثر **Build و نسخهٔ نصب‌شده** تأیید کنید؛ حافظه یا Default یک Vendor را به محیط دیگر تعمیم ندهید.
