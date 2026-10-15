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

# ۱۲. مدل تهدید، حملات و پاسخ به رخداد SSH

این فصل SSH را نه فقط یک پروتکل رمزنگاری‌شده، بلکه یک سامانهٔ اعتماد شامل کارخواه، سرور، انسان، کلید، Agent (عامل نگه‌دارندهٔ کلید)، DNS، شبکه، زنجیرهٔ تأمین و فرایند عملیاتی بررسی می‌کند. رمزنگاری سالم، خطای اعتماد یا سرقت هویت را خودکار حل نمی‌کند.

> **اصل نسخه‌آگاهی:** وضعیت CVE (شناسهٔ عمومی آسیب‌پذیری)، نسخهٔ اصلاح‌شده، امکان exploit و کنترل جبرانی را فقط از advisory (اطلاعیهٔ امنیتی) OpenSSH، فروشندهٔ سیستم‌عامل و تیم پاسخ سازمان در زمان رخداد تعیین کنید. این فصل عمداً ادعا نمی‌کند کدام نسخه اکنون «آخرین» یا «ایمن» است؛ توزیع‌ها اغلب وصله را backport می‌کنند.

## اهداف یادگیری

پس از این فصل می‌توانید:

- دارایی، Trust boundary (مرز اعتماد)، مهاجم و مسیر سوءاستفادهٔ SSH را مدل کنید.
- شکست TOFU، سرقت credential، سوءاستفاده از Agent و تونل‌سازی را تحلیل کنید.
- نشانه‌های حمله را از لاگ سرور، کارخواه، شبکه و هویت به هم مرتبط کنید.
- چرخهٔ containment، eradication و recovery را بدون تخریب شواهد اجرا کنید.
- کلید کاربر، Host key و CA را با دامنه و ترتیب درست rotate کنید.
- Playbook (راهنمای اجرایی رخداد) قابل تمرین برای سناریوهای متداول بسازید.

## ۱. روش ساخت مدل تهدید

مدل تهدید را برای هر مسیر واقعی بسازید، نه برای «SSH به‌طور کلی»:

1. **دامنه:** چه Clientهایی به چه Serverهایی، از کدام شبکه و با چه نقش‌هایی وصل می‌شوند؟
2. **دارایی:** چه چیزی باید محرمانه، صحیح یا در دسترس بماند؟
3. **مرز اعتماد:** داده یا اختیار در کجا از یک مالک/سطح اعتماد به دیگری عبور می‌کند؟
4. **مهاجم:** چه توان، دسترسی، انگیزه و محدودیتی دارد؟
5. **سناریو:** پیش‌شرط، مسیر حمله، اثر و شواهد قابل مشاهده چیست؟
6. **کنترل:** پیشگیری، کشف، پاسخ و بازیابی چگونه آزموده می‌شوند؟
7. **ریسک باقیمانده:** چه چیزی پذیرفته، منتقل یا زمان‌دار اصلاح می‌شود؟

برای اولویت‌بندی از احتمال و اثر استفاده کنید، اما عددهای بدون داده را «دقت علمی» تلقی نکنید. یک سناریوی کم‌احتمال با اثر فاجعه‌بار، مانند سرقت CA، به playbook مستقل نیاز دارد.

## ۲. دارایی‌ها

دارایی‌های مهم SSH فقط کلید خصوصی نیستند:

- کلید خصوصی کاربر، حساب سرویس، Host و CA.
- passphrase، seed مربوط به OTP و recovery codeهای MFA.
- `authorized_keys`، `known_hosts`، `ssh_config`، `sshd_config` و policyهای PAM.
- socket و حافظهٔ `ssh-agent`، hardware token و PIN.
- session تعاملی، فرمان، فایل منتقل‌شده و تونل‌های فعال.
- هویت، گروه، principal گواهی و مجوز `sudo`.
- inventory میزبان‌ها، fingerprintها، logها و زمان قابل اعتماد.
- DNS، IPAM، route، BGP و رکوردهای SSHFP.
- Bastion، سامانهٔ صدور گواهی، secret manager، CI/CD و image پایه.
- availability مسیر مدیریت و کنسول اضطراری.
- محرمانگی metadata مانند نام کاربر، مبدأ، مقصد و الگوی فعالیت.

## ۳. مرزهای اعتماد

مرزهای متداول:

- انسان ↔ دستگاه کاربر و عامل سخت‌افزاری.
- Client ↔ `ssh-agent` و socket آن.
- Client ↔ شبکهٔ محلی، VPN، اینترنت و Bastion.
- resolver ↔ DNS authoritative، و شبکه ↔ سامانهٔ مسیریابی BGP.
- Client ↔ کلید Host ارائه‌شده توسط Server.
- Server ↔ سامانهٔ هویت، PAM، LDAP/AD یا MFA provider.
- `sshd` ممتاز ↔ session کاربر کم‌امتیاز.
- Bastion ↔ شبکه‌های تولید و مدیریت.
- CI runner ↔ secret manager و مقصد deploy.
- مدیر بسته ↔ repository، mirror، کلید امضا و build pipeline.
- سامانهٔ تولید ↔ مخزن مرکزی log و SOC.

هر عبور باید مشخص کند چه ادعایی اعتماد می‌شود: «این IP همان میزبان است»، «این کلید متعلق به Alice است»، «این گروه معتبر است» یا «این بسته اصیل است».

## ۴. مهاجمان و توانایی‌ها

- مهاجم اینترنتی بدون credential که اسکن و brute force می‌کند.
- مهاجم کم‌سرعت دارای فهرست نام کاربری و گذرواژه‌های لو‌رفته.
- بدافزار روی workstation که فایل، clipboard، حافظه یا socket Agent را می‌بیند.
- کاربر داخلی مجاز اما کنجکاو یا مخرب.
- مدیر یا اپراتور Bastion با امتیاز بالا.
- Server مخرب که Client را فریب می‌دهد.
- Client مخرب که parser، subsystem یا منابع Server را هدف می‌گیرد.
- مهاجم شبکه با توان MITM، DNS poisoning، route hijack یا کنترل Wi-Fi.
- مهاجم زنجیرهٔ تأمین با دسترسی به package، build، dependency یا image.
- مهاجم پس از foothold که SSH را برای حرکت جانبی یا C2 به کار می‌برد.
- مهاجم دارای کلید دزدیده‌شده، اما بدون passphrase یا عامل دوم.

بین capability (توانایی) و intent (قصد) تفاوت بگذارید. کنترل مناسب برای مهاجم اینترنتی الزاماً در برابر administrator آلوده کافی نیست.

## ۵. MITM و شکست TOFU

MITM (مرد میانی) زمانی رخ می‌دهد که مهاجم میان Client و Server قرار گیرد و بکوشد هر طرف را جای طرف دیگر معرفی کند. SSH با Host key هویت Server را تأیید می‌کند؛ اما اولین دریافت کلید اغلب با TOFU (اعتماد در اولین استفاده) انجام می‌شود.

### ۵.۱ شکست‌های رایج TOFU

- کاربر در اولین اتصال fingerprint را بدون کانال مستقل می‌پذیرد.
- هشدار تغییر Host key با حذف خط `known_hosts` دور زده می‌شود.
- image clone شده و چند میزبان Host key یکسان دارند.
- IP یا hostname بازیافت شده، اما ورودی قدیمی معتبر تلقی می‌شود.
- نام مستعار، load balancer یا NAT چند هویت را پشت یک نام مبهم قرار می‌دهد.
- automation از `StrictHostKeyChecking=no` و فایل `known_hosts` تهی استفاده می‌کند.
- DNS یا route پیش از ثبت اعتماد اولیه دست‌کاری شده است.

### ۵.۲ کنترل‌ها

- fingerprint اولیه را از inventory، کنسول ابری، کانال سازمانی مستقل یا config management معتبر توزیع کنید.
- برای مقیاس، SSH Host Certificates (گواهی میزبان SSH) با CA محافظت‌شده و `@cert-authority` به کار ببرید.
- SSHFP را تنها وقتی مبنای اعتماد کنید که DNSSEC از resolver تا رکورد واقعاً اعتبارسنجی شود؛ DNS عادی احراز هویت مستقل نمی‌دهد.
- `StrictHostKeyChecking=yes` برای automation و محیط حساس، همراه lifecycle مدیریت `known_hosts`.
- تغییر Host key را رخداد قابل بررسی بدانید، نه مزاحمت کاربری.
- برای rotation برنامه‌ریزی‌شده از چند Host key و `UpdateHostKeys` فقط پس از آزمون نسخه/سیاست استفاده کنید.

نمونهٔ pin کردن CA:

```text
@cert-authority *.prod.example ssh-ed25519 AAAAC3... host-ca
```

دامنهٔ wildcard را بیش‌ازحد وسیع نکنید؛ compromise یک CA به تمام نام‌های تحت آن دامنه اثر می‌گذارد.

## ۶. سرقت credential

Credential (مدرک احراز هویت) ممکن است گذرواژه، کلید خصوصی، گواهی، token MFA یا session فعال باشد.

مسیرهای سرقت:

- phishing، password reuse و credential stuffing.
- بدافزار، infostealer، keylogger یا دسترسی به home/backup.
- کلید در repository، image، artifact، ticket یا log CI.
- clipboard یا command history حاوی secret.
- مجوز فایل ضعیف، backup رمزنگاری‌نشده یا snapshot عمومی.
- پیکربندی MFA با recovery ضعیف یا social engineering پشتیبانی.

کنترل‌ها:

- حذف گذرواژه برای نقش‌های حساس پس از استقرار روش جایگزین.
- کلید اختصاصی هر فرد/کارکرد، passphrase، hardware-backed key و MFA.
- secret scanning با توجه به false positive و محدودیت کشف.
- credential کوتاه‌عمر، inventory، last-used telemetry و revoke سریع.
- عدم نمایش secret در آرگومان process، log و متغیرهای debug.
- EDR، patching workstation و جداسازی حساب مدیریت از استفادهٔ روزمره.

اگر کلید در Git commit شده، حذف فایل از آخرین commit کافی نیست: کلید را فوراً باطل و rotate کنید؛ بازنویسی history فقط exposure ثانویه را کاهش می‌دهد.

## ۷. Brute force، password spraying و enumeration

Brute force (آزمون فراگیر) تعداد زیادی رمز را علیه یک حساب امتحان می‌کند. Password spraying (پاشش گذرواژه) چند رمز رایج را علیه حساب‌های بسیار و با نرخ پایین به کار می‌برد.

نشانه‌ها:

- تعداد زیاد `Failed password` یا `Invalid user`.
- مبدأهای متعدد با نام‌های مشترک یا یک مبدأ با نام‌های فراوان.
- موفقیت غیرعادی پس از زنجیره‌ای از شکست‌ها.
- ورود در ساعت، کشور، ASN یا دستگاه غیرمعمول.
- افزایش connectionهای احرازنشده و drop مربوط به `MaxStartups`.

کنترل‌ها:

- `PasswordAuthentication no`، MFA و Allowlist.
- rate limit لایه‌ای با caveat مربوط به NAT و حملهٔ توزیع‌شده.
- `MaxAuthTries` و `LoginGraceTime` متناسب با MFA/latency.
- هشدار بر اساس الگوی چندبعدی، نه فقط threshold یک IP.
- نام حساب ممتاز غیرقابل حدس، کنترل اصلی نیست و فقط نویز را تغییر می‌دهد.

Fail2ban حملهٔ توزیع‌شده یا spraying آهسته را قابل اتکا متوقف نمی‌کند. Lockout سراسری نیز می‌تواند به DoS علیه حساب مدیر تبدیل شود.

## ۸. کلید دزدیده‌شده و passphrase

سناریوها را تفکیک کنید:

1. فایل کلید رمزنگاری‌شده دزدیده شده، passphrase ناشناخته است.
2. کلید و passphrase هر دو لو رفته‌اند.
3. کلید در Agent باز شده و مهاجم به socket دسترسی دارد.
4. hardware token دزدیده شده، PIN یا حضور کاربر هنوز لازم است.
5. SSH certificate کوتاه‌عمر دزدیده شده و تا انقضا معتبر است.

Passphrase زمان می‌خرد، اما revoke را منتفی نمی‌کند. قدرت مشتق‌سازی و قالب کلید نسخه‌وابسته است و passphrase ضعیف ممکن است آفلاین شکسته شود.

پاسخ:

- fingerprint و دامنهٔ نصب کلید را از inventory و لاگ تعیین کنید.
- کلید را از `authorized_keys`، CA policy یا سامانهٔ هویت revoke کنید.
- اگر private key میزبان یا CA است، playbook متفاوت و گسترده‌تری اجرا کنید.
- device مبدأ را isolate و برای سرقت بیشتر بررسی کنید.
- نشست‌ها و تونل‌های فعال را شناسایی و در صورت نیاز terminate کنید.
- کلید جایگزین را از دستگاه پاک و مورد اعتماد صادر کنید.

## ۹. hijacking عامل و Agent forwarding

Agent hijacking (ربایش عامل) یعنی مهاجم از دسترسی به socket `ssh-agent` برای درخواست امضا استفاده کند؛ لازم نیست private key را استخراج کند.

در Agent forwarding، socket از طریق Server میانی در دسترس session قرار می‌گیرد. root یا کاربرِ دارای دسترسی کافی روی Server میانی ممکن است تا زمان اتصال از Agent استفاده کند. confirmation در Agent یا hardware touch ریسک را کم می‌کند، اما مقصد و معنای هر امضا همیشه برای کاربر روشن نیست.

کنترل‌ها:

- `ForwardAgent no` به‌صورت پیش‌فرض.
- `ProxyJump` برای عبور از Bastion بدون ارائهٔ Agent به آن.
- کلیدهای جدا برای trust domainها و lifetime کوتاه Agent.
- `ssh-add -c` برای تأیید هر استفاده و `ssh-add -t` برای انقضا، با caveat پشتیبانی Agent.
- socket با مجوز صحیح، workstation سالم و عدم اشتراک namespace/process با workload نامطمئن.
- در Server: `AllowAgentForwarding no` برای نقش‌هایی که نیاز ندارند.

فرمان‌های مشاهده:

```bash
ssh-add -l
ssh-add -L
printf '%s\n' "$SSH_AUTH_SOCK"
```

نمایش کلید عمومی به معنی اثبات حفاظت کلید خصوصی نیست. Agent forwarding را صرفاً به دلیل راحتی زنجیرهٔ SSH فعال نکنید.

## ۱۰. Server مخرب علیه Client

Server مخرب یا compromise‌شده می‌تواند:

- خروجی ترمینال شامل escape sequence مخرب یا فریب بصری تولید کند.
- کاربر را به واردکردن secret در shell/برنامهٔ جعلی ترغیب کند.
- از Agent/X11 forwarding یا mountهای جانبی سوءاستفاده کند.
- فایل‌های دانلودی، completion، prompt یا clipboard را آلوده کند.
- Client آسیب‌پذیر را با پاسخ پروتکلی خاص هدف بگیرد.
- metadata کلیدهای ارائه‌شده را جمع کند.

کنترل:

- Client و terminal emulator را patch کنید.
- Agent، X11 و port forwarding را فقط برای مقصد مورد اعتماد فعال کنید.
- روی Server ناشناس secret تایپ نکنید و command paste را بازبینی کنید.
- حساب مدیریت و workstation را از browsing/کار روزمره جدا کنید.
- `CanonicalizeHostname`، wildcardهای config و `Match exec` را بازبینی کنید تا policy ناخواسته اعمال نشود.

## ۱۱. Client مخرب علیه Server

Client مخرب می‌تواند:

- daemon یا کتابخانهٔ آن را با ورودی crafted هدف بگیرد.
- connectionهای احرازنشده را برای resource exhaustion باز نگه دارد.
- پس از ورود از shell، SFTP، subsystem، PTY یا Forwarding سوءاستفاده کند.
- `authorized_keys` یا wrapper ضعیف را با `SSH_ORIGINAL_COMMAND` تزریق کند.
- فایل حجیم، path traversal در ابزار جانبی یا symlink race ایجاد کند.
- با credential معتبر از ضعف authorization بهره ببرد.

کنترل‌های مهم: patching، `MaxStartups`، `PerSourceMaxStartups` در نسخهٔ پشتیبان، Allowlist، `ForceCommand` امن، `internal-sftp`، quota، MAC، seccomp/sandbox داخلی نسخه، حداقل مجوز و مانیتور منابع. chroot به‌تنهایی boundary کامل امنیتی نیست.

## ۱۲. زنجیرهٔ تأمین

Supply-chain attack (حملهٔ زنجیرهٔ تأمین) ممکن است package، source، compiler، dependency، repository، mirror، build runner، container image یا configuration management را آلوده کند.

پرسش‌های مدل تهدید:

- بسته از کدام vendor و repository می‌آید و امضا چگونه اعتبارسنجی می‌شود؟
- چه کسی می‌تواند pipeline، mirror یا base image را تغییر دهد؟
- SBOM (فهرست مواد نرم‌افزاری)، provenance (منشأ قابل اثبات) و hash کجا ثبت می‌شود؟
- آیا Host key داخل image clone شده است؟
- آیا build log یا artifact شامل deploy key است؟
- rollback به نسخهٔ «قبلی» واقعاً امن است یا آسیب‌پذیر؟

کنترل‌ها:

- repository پشتیبانی‌شده، امضای package و جداسازی دسترسی انتشار.
- build تکرارپذیر یا provenance امضاشده در صورت امکان.
- image حداقلی، اسکن‌شده و تولید Host key در first boot.
- secret خارج از image و تزریق زمان اجرا.
- canary و telemetry پس از update.
- تنوع منبع اطلاعات: advisory upstream، vendor و CERT.

## ۱۳. DNS، BGP و مسیر شبکه

DNS poisoning می‌تواند hostname را به IP مهاجم ببرد؛ BGP hijack (ربایش مسیر BGP) می‌تواند ترافیک IP درست را منحرف کند. رمزنگاری SSH زمانی محافظت می‌کند که Client تغییر Host key را نپذیرد.

کنترل:

- Host key/certificate pinning مستقل از مسیر.
- DNSSEC validation برای SSHFP، نه صرف وجود رکورد.
- VPN یا شبکهٔ مدیریت، RPKI/route monitoring در سطح اپراتور و هشدار تغییر مسیر.
- ثبت IP مقصد نهایی و fingerprint مشاهده‌شده در telemetry.
- عدم اتکا به source IP به‌عنوان تنها عامل هویت.

اگر fingerprint معتبر باقی مانده، مهاجم مسیر معمولاً نمی‌تواند session را رمزگشایی کند؛ اما می‌تواند DoS، downgrade در محدودهٔ الگوریتم‌های مشترک، metadata collection یا فریب در اعتماد اولیه ایجاد کند.

## ۱۴. سوءاستفاده از Port forwarding

SSH سه نوع رایج دارد:

- Local forwarding: پورت روی Client به مقصدی از دید Server وصل می‌شود.
- Remote forwarding: پورت روی Server/سمت دور به مقصدی از دید Client وصل می‌شود.
- Dynamic forwarding: SOCKS proxy ایجاد می‌کند.

سوءاستفاده‌ها:

- دورزدن segmentation و دسترسی به database داخلی.
- انتشار سرویس داخلی به بیرون با remote forward.
- proxy برای exfiltration یا مرور ناشناس.
- pivot از Bastion به شبکه‌های ممنوع.
- دسترسی به cloud metadata یا control plane از مسیر Server.

کنترل‌های نسخه‌آگاه:

```text
AllowTcpForwarding no
AllowAgentForwarding no
PermitTunnel no
X11Forwarding no
```

برای نیاز محدود:

```text
Match Group db-operators
    AllowTcpForwarding local
    PermitOpen db.internal.example:5432
    PermitTTY no
```

`PermitOpen` مقصد را محدود می‌کند، اما DNS resolution، چند IP، Unix socket forwarding و قابلیت گزینه‌ها نسخه‌وابسته‌اند. برای remote forwarding، `GatewayPorts`, `PermitListen` و bind address را نیز بررسی کنید. policy را با تست واقعی و خروجی `sshd -T -C` تأیید کنید.

## ۱۵. تونل SSH به‌عنوان C2

C2 (فرماندهی و کنترل) کانالی است که مهاجم برای کنترل implant یا انتقال داده استفاده می‌کند. SSH به دلیل رمزنگاری، proxy و حضور مشروع در شبکه جذاب است.

الگوها:

- فرایند ناشناخته با اتصال SSH خروجی و ماندگار.
- reverse tunnel با `ssh -R` یا ابزار autossh.
- dynamic SOCKS با `ssh -D`.
- اتصال به VPS یا دامنهٔ تازه‌ثبت‌شده روی 22 یا پورت غیرمعمول.
- session طولانی با حجم/زمان‌بندی beacon-like.
- اجرای `sshd` کاربر روی پورت بالا یا binary تغییرنام‌یافته.
- persistence در cron، systemd user service، startup script یا container.

Detection باید process، parent، command line، socket، DNS، flow و هویت کاربر را هم‌بسته کند. inspection محتوای رمز‌شده در شبکه معمولاً ممکن نیست؛ metadata و endpoint telemetry مهم‌ترند. پورت 22 را تنها شاخص SSH ندانید و هر اتصال طولانی را هم حمله تلقی نکنید.

کنترل:

- egress allowlist و proxy/Firewall بر اساس نیاز.
- EDR و audit اجرای `ssh`, `sshd`, `autossh` و کتابخانه‌های مشابه.
- محدودسازی نصب/اجرای binary و service persistence.
- جلوگیری از Forwarding برای حساب‌های بی‌نیاز.
- baseline مقصد، زمان، کاربر و حجم؛ سپس anomaly detection قابل توضیح.

## ۱۶. پاسخ نسخه‌آگاه به CVE

هنگام انتشار CVE:

1. advisory رسمی upstream و vendor را دریافت کنید.
2. شرط exploit را استخراج کنید: Client/Server، pre-auth/post-auth، feature، سیستم‌عامل، libc، sandbox و تنظیم لازم.
3. inventory واقعی package و build vendor را جمع کنید.
4. backport را از changelog/advisory فروشنده تأیید کنید؛ banner نسخه کافی نیست.
5. exposure را بسنجید: اینترنتی، مبدأهای مجاز، احراز هویت و قابلیت آسیب‌پذیر.
6. IOC (شاخص compromise) و امکان logging را بررسی کنید.
7. patch را در canary و سپس موجی منتشر کنید.
8. اگر patch فوری نیست، کنترل جبرانی رسمی و زمان‌دار اعمال کنید.
9. پس از patch، سلامت سرویس و شواهد compromise قبلی را بررسی کنید.

فرمان‌های inventory وابسته به توزیع:

```bash
ssh -V
sshd -T
rpm -q openssh-server
dpkg-query -W openssh-server
```

شمارهٔ نسخهٔ گزارش‌شده به‌تنهایی اثبات آسیب‌پذیری یا ایمنی نیست. اسکنرهای banner-based ممکن است backport را false positive اعلام کنند؛ به همان اندازه، feature غیرفعال ممکن است دوباره فعال شود، پس patch همچنان هدف اصلی است.

## ۱۷. منابع Detection و لاگ

### ۱۷.۱ Server

- journal/syslog مربوط به `sshd`.
- رویداد ورود موفق و ناموفق، روش، مبدأ و fingerprint در سطح log مناسب.
- auditd یا MAC denial.
- تغییر فایل‌های تنظیم، `authorized_keys`، Host key و گروه‌ها.
- process، socket، session، sudo و subsystem.

نمونهٔ جست‌وجوی ابتدایی:

```bash
journalctl -u sshd --since "2026-08-02 08:00:00 UTC"
journalctl -u ssh --since "2026-08-02 08:00:00 UTC"
last -Fai
lastb -Fai
ss -tpn
```

نام unit، availability `lastb` و قالب لاگ میان توزیع‌ها متفاوت است. نبود رویداد، نبود حمله را اثبات نمی‌کند.

### ۱۷.۲ Client و endpoint

- process creation برای `ssh`, `scp`, `sftp`, `ssh-add`, `sshd`, `autossh`.
- تغییر `known_hosts`, `config`, private key و Agent socket.
- هشدار Host key، مقصد، کاربر، command line و parent process.
- EDR telemetry، login سیستم‌عامل، browser/download و removable media.

### ۱۷.۳ شبکه و هویت

- NetFlow، Firewall، VPN، DNS و route telemetry.
- لاگ Bastion، CA issuance، PAM/MFA و directory group.
- secret manager access و CI job.
- cloud control-plane و console access.

### ۱۷.۴ هم‌بستگی‌های باارزش

- ورود موفق با کلیدی که پیش‌تر روی آن میزبان دیده نشده است.
- موفقیت بعد از شکست‌های توزیع‌شده.
- یک fingerprint از چند کشور/دستگاه در زمان ناممکن.
- ورود حساب سرویس همراه PTY یا Forwarding.
- تغییر `authorized_keys` بلافاصله پیش از ورود.
- Host key warning هم‌زمان با تغییر DNS/route.
- ایجاد reverse tunnel پس از اجرای process ناشناس.
- صدور certificate با principal یا TTL غیرمعمول.

`LogLevel VERBOSE` می‌تواند fingerprint را بهتر ثبت کند، اما حجم و حریم خصوصی را ارزیابی کنید. `DEBUG` دائمی مناسب نیست.

## ۱۸. اصول پاسخ به رخداد

چرخهٔ عملی:

1. **Triage (ارزیابی اولیه):** صحت هشدار، دامنه، شدت و مالک را تعیین کنید.
2. **Preservation (حفظ شواهد):** زمان، log، حافظه/دیسک و telemetry فرّار را طبق رویه ثبت کنید.
3. **Containment (مهار):** مسیر سوءاستفاده را متوقف کنید بدون اینکه دامنهٔ رخداد را پنهان سازید.
4. **Eradication (ریشه‌کنی):** persistence، بدافزار، credential و علت ریشه‌ای را حذف کنید.
5. **Recovery (بازیابی):** از منبع مورد اعتماد بازسازی، دسترسی را مرحله‌ای باز و پایش را تشدید کنید.
6. **Lessons learned:** کنترل، playbook، inventory و آموزش را اصلاح کنید.

تعویض کلید بدون پاک‌سازی endpoint آلوده باعث سرقت کلید جدید می‌شود. خاموش‌کردن فوری میزبان نیز ممکن است حافظه و اتصال‌های فرّار را از بین ببرد؛ تصمیم باید با Incident commander (فرمانده رخداد) و نیاز عملیاتی/حقوقی هماهنگ باشد.

## ۱۹. Containment

گزینه‌ها با توجه به شدت:

- مسدودسازی مبدأ/مقصد در Firewall و قطع egress C2.
- حذف موقت کاربر از گروه مجاز یا lock حساب.
- revoke کلید یا certificate و غیرفعال‌سازی token MFA.
- بستن session/tunnel مخرب با ثبت PID، socket و شواهد قبل از termination.
- جداسازی endpoint یا Server از شبکه، حفظ کانال forensic.
- محدودکردن Bastion یا CA و توقف issuance در compromise گسترده.
- فعال‌کردن دسترسی فقط از کنسول یا مسیر Break-glass کنترل‌شده.

Caveatها:

- مسدودسازی یک IP برای مهاجم توزیع‌شده کافی نیست.
- حذف `authorized_keys` ممکن است persistence دیگری مانند user CA، حساب جدید یا `sshd_config` پنهان را نبیند.
- kill کردن process می‌تواند trigger مهاجم یا از دست رفتن شواهد ایجاد کند.
- تغییر سراسری Host key بدون اطلاع Clientها outage و عادت خطرناک پذیرش هشدار می‌سازد.

## ۲۰. Eradication

- malware، service، cron، user unit، container و binary ناشناس را حذف یا میزبان را rebuild کنید.
- تغییرات `sshd_config`, PAM, NSS, sudoers, firewall و MAC را با منبع مورد اعتماد مقایسه کنید.
- تمام credentialهای قابل دسترس از میزبان آلوده را در معرض فرض کنید.
- کلیدهای اضافه در همهٔ homeها، `AuthorizedKeysCommand` و CA trust را بررسی کنید.
- package integrity و repository configuration را اعتبارسنجی کنید.
- vulnerability را patch و misconfiguration را اصلاح کنید.
- حساب، گروه، token، API key و cloud credential جانبی را نیز rotate کنید.

در compromise سطح root، «پاک‌سازی دستی» تضمین اعتماد نمی‌دهد؛ rebuild از image تأییدشده و بازگردانی دادهٔ بررسی‌شده معمولاً معتبرتر است.

## ۲۱. Recovery

- image، package، config و Host key سالم را از منشأ قابل اعتماد فراهم کنید.
- credential جدید را پس از پاکی endpoint صادر کنید.
- دسترسی را ابتدا به تیم پاسخ، سپس canary و بعد کاربران بازگردانید.
- known_hosts یا CA trust جدید را از کانال مستقل توزیع کنید.
- ruleهای موقت containment را مالک‌دار و تاریخ‌دار کنید.
- logging را پیش از بازگشایی تأیید و detection حساس‌تر را برای دوره‌ای نگه دارید.
- business function، SFTP، automation، MFA، Bastion و rollback را تست کنید.
- وضعیت revoke و انقضای credential قدیمی را اثبات کنید.

## ۲۲. چرخش کلید کاربر

ترتیب امن معمول:

1. دامنهٔ exposure و سلامت دستگاه صادرکننده را تعیین کنید.
2. کلید جدید را با نوع/اندازهٔ مورد تأیید نسخه و policy بسازید.
3. public key جدید را از کانال احراز‌شده اضافه کنید.
4. با نشست مستقل ورود جدید را آزمون کنید.
5. کلید قدیمی را از تمام مقصدها و CA policy حذف/revoke کنید.
6. sessionهای قدیمی و Agentها را بررسی کنید.
7. inventory، fingerprint، مالک و incident record را به‌روز کنید.

```bash
ssh-keygen -lf ~/.ssh/id_ed25519.pub
ssh-add -d ~/.ssh/id_ed25519
```

مسیر و نوع کلید نمونه است. کلید جدید را روی endpoint مشکوک نسازید و private key را برای «توزیع آسان» کپی نکنید.

## ۲۳. چرخش Host key

Host key rotation باید اعتماد Client را حفظ و مهاجم را حذف کند:

- ابتدا مشخص کنید کلید صرفاً دوره‌ای rotate می‌شود یا private key compromise شده است.
- کلید جدید را روی میزبان پاک بسازید؛ clone نکنید.
- در چرخش عادی، دورهٔ overlap و `UpdateHostKeys` می‌تواند انتقال را ساده کند، مشروط به نسخه و اعتماد فعلی.
- در compromise، اعتماد به کلید قبلی برای معرفی کلید جدید کافی نیست؛ fingerprint/CA جدید را از کانال مستقل توزیع کنید.
- inventory، SSHFP دارای DNSSEC، CA certificate و known_hosts مدیریت‌شده را به‌روز کنید.
- کلید قدیمی را حذف و استفادهٔ پس از revoke را هشدار دهید.
- automation و host pinning را پیش از حذف نهایی آزمون کنید.

اگر Host CA compromise شده است، فقط تعویض کلید یک Server کافی نیست: CA جدید، بازصدور گواهی همهٔ میزبان‌های دامنه، حذف trust قدیمی و بررسی صدورهای مشکوک لازم است.

## ۲۴. Forensics

Forensics (جرم‌یابی دیجیتال) باید قابل تکرار و دارای chain of custody (زنجیرهٔ نگه‌داری شواهد) باشد.

### داده‌های فرّار

- زمان سیستم، uptime، کاربران و sessionهای متصل.
- process tree، command line، environment حساس با کنترل دسترسی.
- socket، tunnel، route، ARP/neighbor و DNS cache.
- Agent socket، کلیدهای loadشده و processهای دارای دسترسی.
- containerها، namespaceها و mountهای فعال.

### داده‌های پایدار

- journal/syslog، audit، auth، Bastion، VPN، MFA و CA.
- `sshd_config` و Includeها، PAM، sudoers، firewall، MAC policy.
- تمام `authorized_keys`, `known_hosts`, private/public Host keyها و metadata.
- package database، hash binary، repository و update history.
- cron، systemd، shell profile، startup item و account/group history.
- cloud log، snapshot و CI/CD records.

### اصول

- زمان‌ها را به UTC normalize کنید و clock drift را ثبت کنید.
- اصل را write-protect کنید؛ hash و مشخصات جمع‌آوری را ثبت کنید.
- ابزار جمع‌آوری ممکن است شواهد را تغییر دهد؛ آن را مستند کنید.
- private key و محتوای session دادهٔ حساس است؛ دسترسی و retention محدود باشد.
- privacy، قانون کار و الزامات قضایی محل را با تیم حقوقی هماهنگ کنید.

نمونهٔ snapshot متنی ابتدایی، نه جایگزین ابزار forensic:

```bash
date -u
uptime
who
ps auxf
ss -tpna
journalctl -u sshd --since "2026-08-02 08:00:00 UTC"
```

روی میزبان مشکوک به rootkit، خروجی ابزارهای همان میزبان قابل اعتماد کامل نیست.

## ۲۵. Playbook شمارهٔ ۱: ورود موفق مشکوک

### Trigger

هشدار ورود موفق از مبدأ/زمان جدید یا fingerprint غیرمنتظره.

### Triage

1. هویت کاربر، مبدأ، مقصد، روش احراز هویت و زمان را تأیید کنید.
2. با مالک از کانال مستقل تماس بگیرید؛ به همان session اعتماد نکنید.
3. شکست‌های قبل، MFA، VPN، Bastion و CA issuance را correlate کنید.
4. session، process، sudo و tunnelهای ایجادشده را پیدا کنید.

### Containment

- حساب/کلید مشکوک را revoke و session را پس از حفظ شواهد ببندید.
- endpoint کاربر را isolate کنید.
- اگر حرکت جانبی دیده می‌شود، مقصدها و egress را محدود کنید.

### Eradication و Recovery

- endpoint و Serverها را بررسی/بازسازی کنید.
- همهٔ credentialهای در دسترس مهاجم را rotate کنید.
- دسترسی را با کلید جدید و MFA از دستگاه سالم برگردانید.
- detection برای fingerprint و رفتار مرتبط بسازید.

## ۲۶. Playbook شمارهٔ ۲: هشدار تغییر Host key

### Trigger

Client پیام mismatch برای Host key نشان می‌دهد.

### اقدام

1. **هشدار را دور نزنید و `known_hosts` را کورکورانه پاک نکنید.**
2. hostname، IP، مسیر ProxyJump و config مؤثر Client را ثبت کنید.
3. fingerprint مشاهده‌شده و مورد انتظار را از کانال مستقل مقایسه کنید.
4. تغییر برنامه‌ریزی‌شده، rebuild، IP reuse، DNS change و incident را بررسی کنید.
5. DNS، route/BGP، certificate و log Server را بررسی کنید.

اگر تغییر مشروع است، trust store مدیریت‌شده را به‌روز و علت را ثبت کنید. اگر نامشروع است، اتصال را متوقف، مسیر/میزبان را مهار و دامنهٔ پذیرش کلید جعلی توسط Clientهای دیگر را جست‌وجو کنید.

## ۲۷. Playbook شمارهٔ ۳: کلید خصوصی لو‌رفته

### Trigger

کلید در repository، ticket، دستگاه سرقت‌شده یا malware پیدا شده است.

### اقدام فوری

1. fingerprint را استخراج و نوع کلید را تعیین کنید: user، service، Host یا CA.
2. استفاده را در همهٔ لاگ‌ها و inventory جست‌وجو کنید.
3. کلید را در کل دامنه revoke کنید؛ منتظر اثبات استفاده نمانید.
4. دستگاه/سامانهٔ مبدأ را isolate و exposure سایر secretها را بررسی کنید.
5. sessionها و certificateهای وابسته را terminate/revoke کنید.

### بازیابی

کلید جدید را در محیط سالم صادر، ابتدا اضافه و تست، سپس بقایای قدیمی را حذف کنید. برای کلید Host یا CA از playbook چرخش گسترده استفاده کنید. تاریخچهٔ Git را در صورت نیاز پاک‌سازی کنید، اما آن را جای revoke ندانید.

## ۲۸. Playbook شمارهٔ ۴: تونل C2 یا Forwarding غیرمجاز

### Trigger

process یا flow نشان‌دهندهٔ `-R`, `-D`، autossh یا session ماندگار نامتعارف است.

### Triage

- parent process، user، command line، destination، bind address و زمان شروع.
- PID، socket، bytes، DNS و persistence.
- مشروعیت عملیاتی و ticket تغییر.
- دسترسی‌هایی که از دو سوی tunnel قابل دستیابی بوده‌اند.

### پاسخ

1. شواهد فرّار را ثبت کنید.
2. egress مقصد و حساب را مهار کنید.
3. tunnel را terminate و persistence را حذف کنید.
4. endpoint را برای malware و credential theft بررسی کنید.
5. دامنهٔ pivot و exfiltration را از flow/application log تعیین کنید.
6. Forwarding را برای نقش مربوط محدود و detection پایدار اضافه کنید.

## ۲۹. Playbook شمارهٔ ۵: CVE بحرانی SSH

### Trigger

اطلاعیهٔ معتبر upstream/vendor یا exploitation مشاهده‌شده.

### اقدام

1. Incident owner و change owner تعیین کنید.
2. شرط آسیب‌پذیری را به inventory نگاشت کنید.
3. میزبان‌های exposed را اولویت‌بندی کنید.
4. IOC و telemetry را پیش از تغییر جمع کنید.
5. patch vendor را در canary تست و موجی rollout کنید.
6. کنترل جبرانی را فقط با expiry و معیار خروج اعمال کنید.
7. پس از patch، نسخهٔ package/advisory، سلامت سرویس و عدم exploitation را ثبت کنید.

Rollback به build آسیب‌پذیر فقط برای availability و با تأیید ریسک، isolation و زمان بسیار محدود قابل بررسی است.

## ۳۰. چک‌لیست آمادگی

- [ ] دارایی‌ها، مرزهای اعتماد و مسیرهای SSH inventory شده‌اند.
- [ ] مالک هر کلید، CA، Bastion و سرویس مشخص است.
- [ ] fingerprint اولیه از کانال مستقل توزیع می‌شود.
- [ ] `StrictHostKeyChecking=no` در automation شناسایی و حذف/استثنا شده است.
- [ ] گذرواژه، MFA، Agent و Forwarding threat model جدا دارند.
- [ ] telemetry سرور، Client، شبکه، VPN، MFA و CA قابل هم‌بستگی است.
- [ ] زمان‌ها هماهنگ و retention/دسترسی لاگ تعریف شده است.
- [ ] detection برای ورود جدید، تغییر کلید و tunnel غیرمجاز آزموده شده است.
- [ ] revoke کلید user، service، Host و CA تمرین شده است.
- [ ] دسترسی Out-of-band و rebuild از image سالم ممکن است.
- [ ] playbookها مالک، شماره تماس، اختیار containment و معیار خروج دارند.
- [ ] advisory vendor و backport در فرایند CVE لحاظ می‌شود.
- [ ] chain of custody و الزامات حریم خصوصی مستند است.

## ۳۱. Anti-patternها

- پذیرش اولین fingerprint بدون کانال مستقل در محیط حساس.
- پاک‌کردن `known_hosts` برای رفع هر mismatch.
- استفادهٔ دائمی از `StrictHostKeyChecking=no`.
- تصور اینکه passphrase، revoke کلید دزدیده‌شده را غیرضروری می‌کند.
- Agent forwarding عمومی به دلیل راحتی.
- تشخیص brute force فقط با شمارش یک IP.
- اتکا به banner برای نتیجه‌گیری قطعی دربارهٔ CVE.
- rotate کردن credential روی endpoint هنوز آلوده.
- تعویض Host key compromise‌شده از طریق همان trust قبلی.
- kill فوری process پیش از ثبت شواهد فرّار.
- rebuild Server بدون بررسی credentialهایی که از آن قابل دسترس بوده‌اند.
- یکسان دانستن chroot با sandbox کامل.
- مجاز دانستن تمام Forwardingها برای هر کاربر Bastion.
- نگه‌داری log فراوان بدون ساعت هماهنگ، کنترل دسترسی یا query قابل استفاده.

## ۳۲. مثال مدل تهدید کوتاه

### سامانه

CI از runner ابری به Server تولید از طریق Bastion deploy می‌کند.

### دارایی و مرز

deploy key، artifact، حساب تولید و Agent بین runner، Bastion و Server از مرزهای اعتماد عبور می‌کنند.

### تهدید

مهاجم dependency پروژه را آلوده می‌کند، روی runner کد اجرا می‌گیرد و با Agent forwarded به تولید pivot می‌کند.

### کنترل پیشنهادی

- runner موقت و محدود، artifact امضاشده و secret کوتاه‌عمر.
- بدون Agent forwarding؛ certificate با principal فقط deploy و TTL کوتاه.
- Bastion با `PermitOpen` فقط مقصد لازم.
- `ForceCommand` روی حساب deploy و عدم PTY.
- ثبت issuance، fingerprint، commit، artifact digest و مقصد.
- egress محدود و revoke خودکار پایان job.

### ریسک باقیمانده

اگر pipeline مجاز به تولید artifact مخرب باشد، SSH سالم جلوی deploy منطقی اما مخرب را نمی‌گیرد؛ approval، provenance و کنترل برنامه نیز لازم است.

## ۳۳. سناریو و تمرین

### سناریو

کاربر می‌گوید هنگام اتصال به `db-prod` هشدار تغییر Host key دیده، خط مربوط را پاک کرده و وارد شده است. دقایقی بعد، `ssh-agent` او برای اتصال به دو Server دیگر استفاده شده و DNS نیز برای پنج دقیقه پاسخ متفاوت داده است.

### تمرین تحلیل

1. دارایی‌های در معرض و مرزهای اعتماد شکسته را فهرست کنید.
2. سه فرضیه بسازید: rebuild مشروع، DNS/MITM، و compromise خود `db-prod`.
3. داده‌های فرّار Client، Server، Agent، DNS، Bastion و شبکه را اولویت‌بندی کنید.
4. containmentی طراحی کنید که هم Agent abuse را متوقف کند و هم شواهد را حفظ کند.
5. تعیین کنید کدام کلیدهای کاربر، Host و downstream باید rotate شوند.
6. روش توزیع مجدد trust را بدون اتکا به DNS مشکوک تعریف کنید.
7. detectionهای ماندگار برای mismatch و fingerprint جدید بنویسید.

### پاسخ مورد انتظار در سطح بالا

socket Agent و sessionها باید سریع اما پس از ثبت شواهد مهار شوند؛ کلیدهای قابل استفاده از Agent و credentialهای تایپ‌شده در Server مشکوک در دامنهٔ exposure قرار می‌گیرند. fingerprint جدید باید از inventory/کنسول مستقل تأیید شود. پاک‌کردن known_hosts زنجیرهٔ اعتماد را شکسته و لازم است Clientهای دیگر نیز برای پذیرش همان کلید جست‌وجو شوند.

## ۳۴. تمرین Tabletop

Tabletop exercise (تمرین رومیزی) ۶۰ دقیقه‌ای:

1. دقیقهٔ ۰: SOC ورود موفق با certificate ناشناخته به Bastion می‌بیند.
2. دقیقهٔ ۱۰: CA log نشان می‌دهد principal مدیر با TTL یک‌هفته‌ای صادر شده است.
3. دقیقهٔ ۲۰: reverse tunnel از Bastion به VPS کشف می‌شود.
4. دقیقهٔ ۳۰: یکی از دو node سامانهٔ CA telemetry ندارد.
5. دقیقهٔ ۴۰: تیم عملیات می‌گوید تعویض CA باعث outage گسترده می‌شود.

تیم باید فرمانده رخداد، معیار compromise CA، دامنهٔ revoke، روش trust جدید، ترتیب recovery، شواهد لازم و communication را تعیین کند. موفقیت با سرعت صرف سنجیده نمی‌شود؛ حفظ شواهد، کاهش blast radius، تصمیم‌های ثبت‌شده و بازگشت اعتماد معیارهای مهم‌اند.

## جمع‌بندی

امنیت SSH به صحت زنجیرهٔ اعتماد از انسان و Client تا Host key، شبکه، Server، CA و زنجیرهٔ تأمین وابسته است. MITM اغلب از پذیرش نادرست کلید، سرقت credential از endpoint و حرکت جانبی از قابلیت‌های مشروع مانند Agent و Forwarding بهره می‌برد. دفاع مؤثر، احراز هویت قوی را با pinning، حداقل مجوز، محدودسازی تونل، telemetry چندلایه و فرایند revoke/rotation تمرین‌شده ترکیب می‌کند.

پاسخ موفق فقط بستن یک IP یا تعویض یک کلید نیست: شواهد حفظ می‌شود، دامنهٔ exposure تعیین می‌گردد، مسیر حمله مهار و ریشه‌کن می‌شود، اعتماد از منبع سالم بازسازی و سپس detection و playbook اصلاح می‌شود. در موضوع CVE و الگوریتم‌ها، advisory همان نسخه و فروشنده بر حدس مبتنی بر شمارهٔ نسخه برتری دارد.
