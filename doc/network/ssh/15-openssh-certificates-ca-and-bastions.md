<style>
* { direction: rtl; text-align: right; }
h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote,
table, thead, tbody, tr, th, td, hr, strong, em, a, span, div {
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

# ۱۵. گواهی‌های OpenSSH، CA و Bastion

## اهداف

در این فصل می‌آموزید:

- تفاوت certificate (گواهی) OpenSSH با X.509 و authorized key را بفهمید.
- CA (مرجع صدور گواهی) کاربر و host را با hierarchy و policy امن طراحی کنید.
- principal، validity، critical option و extension را درست اعمال کنید.
- `TrustedUserCAKeys`، `AuthorizedPrincipals*`، host certificate و KRL را عملیاتی کنید.
- rotation، revocation و bastion/ProxyJump را در الگوهای zero-trust ارزیابی کنید.

## گواهی OpenSSH چیست؟

یک SSH certificate کلید عمومی کاربر یا host به‌علاوهٔ metadata امضاشده توسط CA است. این فرمت OpenSSH است و PKI نوع X.509/TLS نیست. فایل certificate شامل مواردی مانند:

- نوع user یا host؛
- public key دارنده؛
- serial و key ID؛
- principals مجاز؛
- بازهٔ اعتبار؛
- critical options و extensions؛
- امضای CA.

private key دارنده داخل certificate نیست و باید جدا محافظت شود. سرور به‌جای نگهداری کلید تک‌تک کاربران، CA را trust می‌کند و policy را روی principalها اعمال می‌کند.

```bash
ssh-keygen -L -f alice-cert.pub
ssh-keygen -lf alice-cert.pub
```

### authorized key در برابر certificate

Authorized key ساده برای محیط کوچک شفاف است، اما توزیع، حذف، expiry و attribution در fleet دشوار می‌شود. certificate مزایای زیر دارد:

- اعتبار کوتاه‌مدت و کاهش وابستگی به revocation فوری؛
- identity و role در principal/key ID؛
- trust یک CA در هزاران host؛
- critical option قابل امضا؛
- صدور بر اساس IdP/MFA/CI identity.

در مقابل CA یک trust root پرقدرت است؛ compromise آن دامنهٔ بزرگی دارد و به HSM، separation of duties، audit و rotation نیاز دارد.

## ساخت CA آزمایشگاهی

برای CA جدید، Ed25519 انتخاب متداول و مدرن است:

```bash
umask 077
ssh-keygen -t ed25519 -f user_ca -C 'ssh-user-ca-2026'
ssh-keygen -t ed25519 -f host_ca -C 'ssh-host-ca-2026'
```

در محیط‌های دارای الزام FIPS، Ed25519 ممکن است مجاز/available نباشد؛ RSA با اندازه و الگوریتم امضای مناسب policy یا ECDSA ممکن است لازم باشد. رفتار provider و نسخهٔ OpenSSH/OpenSSL را آزمون کنید. CA خصوصی production نباید روی workstation یا همان bastion نگهداری شود.

## صدور user certificate

کاربر جفت‌کلید خود را می‌سازد:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_work -C 'alice@workstation'
```

CA فقط public key را امضا می‌کند:

```bash
ssh-keygen -s user_ca \
  -I 'alice@example.com/session-01' \
  -n 'alice,prod-readonly' \
  -V '-5m:+8h' \
  -z 202608020001 \
  ~/.ssh/id_work.pub
```

- `-s`: private key امضاکننده.
- `-I`: key ID برای audit؛ policy authorization به‌تنهایی نیست.
- `-n`: principals مجاز.
- `-V`: بازهٔ اعتبار؛ `-5m` skew محدود ساعت را تحمل می‌کند.
- `-z`: serial غیرصفر و یکتا برای audit/revocation.

خروجی معمولاً `id_work-cert.pub` است و OpenSSH کنار private key آن را خودکار پیدا می‌کند:

```bash
ssh -i ~/.ssh/id_work alice@server
ssh -o CertificateFile=~/.ssh/id_work-cert.pub -i ~/.ssh/id_work alice@server
```

همین ابزارهای Win32-OpenSSH را می‌توان در PowerShell به‌کار برد؛ مسیرها را صریح و invocation را با `&` انجام دهید:

```powershell
$SshDir = Join-Path $env:USERPROFILE ".ssh"
& ssh-keygen.exe -t ed25519 -f (Join-Path $SshDir "id_work") -C "alice@workstation"
& ssh.exe -o BatchMode=yes `
  -o "CertificateFile=$SshDir\id_work-cert.pub" `
  -i (Join-Path $SshDir "id_work") alice@server
if ($LASTEXITCODE -ne 0) { throw "Certificate login failed" }
```

صدور certificate باید روی signer محافظت‌شده انجام شود؛ وجود `ssh-keygen.exe` روی Windows مجوز انتقال private key مربوط به CA به workstation را ایجاد نمی‌کند.

اگر `-n` حذف شود، certificate principal ندارد؛ semantics پذیرش و `AuthorizedPrincipals*` حساس و نسخه‌محور است. در production همیشه principal صریح صادر کنید.

## principal؛ هویت، نقش یا هر دو؟

Principal (اصل هویتی مجاز) رشته‌ای است که سرور با policy محلی تطبیق می‌دهد. الگوهای رایج:

- هویت انسانی: `alice@example.com`
- نقش: `prod-readonly`
- workload: `ci:project-a:deploy`
- tenant/environment: `team-payments`, `staging-admin`

نباید role پرقدرت را صرفاً از ادعای کنترل‌نشدهٔ کاربر بگیرید. broker صدور باید identity را از IdP معتبر، MFA، device posture و approval به principal map کند.

دو الگو:

1. **principal = username:** ساده، ولی role portability کم.
2. **principal = identity/role و mapping محلی:** منعطف‌تر؛ `AuthorizedPrincipalsFile/Command` تعیین می‌کند کدام principal برای account مجاز است.

## اعتماد CA در سرور

Public key مربوط به user CA را روی سرور قرار دهید:

```text
# /etc/ssh/sshd_config
TrustedUserCAKeys /etc/ssh/trusted-user-ca-keys.pub
AuthorizedPrincipalsFile /etc/ssh/auth_principals/%u
```

```bash
sudo install -o root -g root -m 0644 user_ca.pub \
  /etc/ssh/trusted-user-ca-keys.pub
sudo install -d -o root -g root -m 0755 /etc/ssh/auth_principals
printf '%s\n' 'alice@example.com' 'prod-readonly' |
  sudo tee /etc/ssh/auth_principals/alice >/dev/null
sudo chmod 0644 /etc/ssh/auth_principals/alice
sudo sshd -t
sudo sshd -T -C user=alice,host=client,addr=192.0.2.10 |
  grep -E '^(trustedusercakeys|authorizedprincipals)'
```

سپس reload و تست با نشست دوم. file ownership/permissions با `StrictModes` و نسخه/سیستم‌عامل تعامل دارد.

### محدودیت principal در فایل

خط principal می‌تواند options داشته باشد؛ پشتیبانی دقیق تابع نسخه:

```text
restrict,command="/usr/local/sbin/read-only-console" prod-readonly
alice@example.com
```

هم‌زمانی options گواهی و فایل به‌صورت محدودکننده تفسیر می‌شود، اما جزئیات هر option را با `sshd_config(5)` و `authorized_keys(5)` همان نسخه بررسی کنید.

## `AuthorizedPrincipalsCommand`

برای policy پویا:

```text
AuthorizedPrincipalsCommand /usr/local/libexec/ssh-principals %u %k %i %s
AuthorizedPrincipalsCommandUser ssh-principals
```

tokenهای expansion و availability نسخه‌محورند؛ از manual همان release استفاده کنید. برنامه باید:

- owned by root و غیرقابل نوشتن توسط دیگران باشد؛
- با user کم‌اختیار اجرا شود؛
- timeout و fail-closed داشته باشد؛
- output را فقط در syntax معتبر تولید کند؛
- cache محدود و audit correlation داشته باشد؛
- در برابر injection از tokenها مقاوم باشد.

قرار دادن call شبکه‌ای شکننده در مسیر هر login availability را به directory/API گره می‌زند. cache امضاشده یا policy محلی اغلب پایدارتر است.

## Critical options و extensions

Critical option (گزینهٔ بحرانی) اگر ناشناخته باشد باید certificate را غیرقابل‌قبول کند. Extension (افزونه) قابلیت opt-in است. گزینه‌های رایج صدور:

```bash
ssh-keygen -s user_ca \
  -I 'alice/prod/incident-1234' \
  -n prod-readonly \
  -V '-2m:+30m' \
  -O source-address=198.51.100.0/24 \
  -O force-command='/usr/local/sbin/read-only-console' \
  -O no-agent-forwarding \
  -O no-port-forwarding \
  -O no-X11-forwarding \
  -O no-pty \
  alice.pub
```

نام و syntax گزینه‌ها را با `ssh-keygen(1)` نسخه بررسی کنید. قابلیت‌های متداول user certificate شامل `permit-pty`، `permit-agent-forwarding`، `permit-port-forwarding`، `permit-X11-forwarding` و `permit-user-rc` است. پیش‌فرض‌های `ssh-keygen -s` ممکن است extensionهای permit را درج کند؛ برای credential محدود آن‌ها را صریح بازبینی کنید:

```bash
ssh-keygen -L -f alice-cert.pub
```

`source-address` پشت NAT، VPN یا bastion ممکن است brittle باشد؛ سرور آدرس peer مستقیم را می‌بیند. `force-command` باید wrapper امن باشد و ورودی `SSH_ORIGINAL_COMMAND` را allowlist کند.

> certificate مجوز اضافی فراتر از policy سرور ایجاد نمی‌کند. `DisableForwarding`, `AllowTcpForwarding`, `PermitTTY`, `ForceCommand` و policy account همچنان اعمال می‌شوند.

## Host certificate

Host certificate به کلاینت ثابت می‌کند host key مقصد توسط host CA معتبر امضا شده است. ابتدا public host key را امضا کنید:

```bash
ssh-keygen -s host_ca \
  -I 'host:web01:2026-08' \
  -h \
  -n 'web01.example.com,web01' \
  -V '-5m:+52w' \
  -z 202608020101 \
  /etc/ssh/ssh_host_ed25519_key.pub
```

`-h` نوع certificate را host می‌کند. در سرور:

```text
HostKey /etc/ssh/ssh_host_ed25519_key
HostCertificate /etc/ssh/ssh_host_ed25519_key-cert.pub
```

در کلاینت، public host CA:

```text
@cert-authority *.example.com ssh-ed25519 AAAAC3... ssh-host-ca-2026
```

این خط را در `known_hosts` مدیریت‌شده قرار دهید. wildcard و scope را بیش از حد گسترده نکنید. principal مقصد باید با hostname مورد استفاده تطبیق کند؛ اتصال با IP نیازمند principal IP یا policy جداست. DNS canonicalization و aliasها را آگاهانه طراحی کنید.

برای مشاهده:

```bash
ssh-keygen -L -f /etc/ssh/ssh_host_ed25519_key-cert.pub
ssh -vvv web01.example.com
```

Host CA و user CA را جدا نگه دارید تا compromise یکی امکان جعل سمت دیگر را ندهد.

## سلسله‌مراتب CA

OpenSSH certificate زنجیرهٔ عمومی چندسطحی مانند X.509 را به‌صورت بومی و آزاد پشتیبانی نمی‌کند؛ کلاینت/سرور معمولاً CAای را که مستقیماً certificate را امضا کرده trust می‌کند. بنابراین «hierarchy» را عملیاتی طراحی کنید:

- root key آفلاین برای امضای/تأیید کلید CAهای صادرکننده در control plane؛
- issuerهای جدا برای user، host، محیط production و CI؛
- توزیع مستقیم public key issuerهای فعال به trust stores؛
- HSM/KMS یا signer محدود، quorum و audit برای کلیدهای حساس؛
- policy engine مستقل از signer.

اگر محصول CA شما delegation یا certificate format خاص دارد، interoperability را با OpenSSH واقعی آزمایش کنید؛ فرض زنجیرهٔ X.509 نکنید.

### دامنه‌های پیشنهادی

- `user-prod-ca`: گواهی انسانی کوتاه‌عمر، MFA و approval.
- `workload-prod-ca`: CI/service identity با command/source restrictions.
- `host-prod-ca`: host certificate بلندتر، صدور از inventory attested.
- issuerهای staging جدا از production.

## KRL و revocation

KRL (فهرست ابطال کلید) فرمت فشردهٔ OpenSSH برای revoke کردن key/certificate است:

```bash
ssh-keygen -k -f revoked.krl compromised_key.pub
ssh-keygen -Q -f revoked.krl compromised_key.pub
```

برای revoke certificate بر اساس CA/serial:

```bash
ssh-keygen -k -f revoked.krl -s user_ca.pub revoked-certs.txt
```

فرمت specification فایل ورودی، rangeهای serial و گزینه‌ها نسخه‌محور است؛ قبل از production با `ssh-keygen(1)` و fixture واقعی تست کنید. در سرور:

```text
RevokedKeys /etc/ssh/revoked.krl
```

اگر فایل `RevokedKeys` قابل خواندن نباشد، رفتار می‌تواند همهٔ public-key auth را fail کند؛ permission و deployment اتمیک را تست کنید.

Revocation strategy:

- certificate انسانی ۱۵ دقیقه تا چند ساعت: expiry دفاع اصلی، KRL برای incident فوری.
- host certificate طولانی‌تر: rotation و KRL اهمیت بیشتر.
- serial یکتا، issuance ledger و انتشار KRL با SLO.
- revoke کردن CA یعنی حذف trust آن CA یا KRL مناسب و جایگزینی issuer؛ plan اضطراری لازم است.

## Rotation بدون قطعی

### CA rotation

1. CA جدید را بسازید و public key را کنار CA قدیمی توزیع کنید.
2. verify کنید همهٔ verifierها هر دو را trust می‌کنند.
3. صدور جدید را به CA جدید منتقل کنید.
4. تا پایان عمر آخرین certificate قدیمی + حاشیهٔ clock صبر کنید.
5. CA قدیمی را از trust store حذف کنید.
6. private key قدیمی را طبق policy archive/destroy و شواهد audit را نگه دارید.

برای `TrustedUserCAKeys` می‌توان چند public key در یک فایل داشت. توزیع باید atomic و canary باشد.

### host key/certificate rotation

چند `HostKey` و `HostCertificate` را هم‌زمان ارائه کنید. قابلیت `UpdateHostKeys` کلاینت برای raw host keys وجود دارد، ولی تعامل آن با host certificate و نسخه‌ها را تست کنید. با host CA، صدور certificate جدید برای key جدید و overlap، migration را ساده‌تر می‌کند.

### clock

اعتبار certificate به ساعت وابسته است. NTP/chrony، alert skew و margin محدود لازم است. افزایش بیش‌ازحد backdate پنجرهٔ سوءاستفاده را زیاد می‌کند.

## Bastion و ProxyJump

Bastion/jump host (میزبان واسط کنترل‌شده) نقطهٔ ورود به شبکهٔ محدود است:

```bash
ssh -J alice@bastion.example.com alice@web01.internal
```

```sshconfig
Host bastion
    HostName bastion.example.com
    User alice
    IdentitiesOnly yes

Host *.internal
    User alice
    ProxyJump bastion
```

`ProxyJump` یک TCP forwarding از طریق bastion ایجاد می‌کند؛ authentication و host verification مقصد همچنان end-to-end بین کلاینت و مقصد انجام می‌شود. private key مقصد لازم نیست روی bastion باشد و agent forwarding لازم نیست.

چند hop:

```bash
ssh -J edge-bastion,zone-bastion web01.internal
```

قابلیت و syntax نسخه‌محور است؛ OpenSSH قدیمی‌تر از `ProxyCommand` استفاده می‌کند:

```sshconfig
ProxyCommand ssh -W %h:%p bastion.example.com
```

### سخت‌سازی bastion

- patching سریع، سطح نرم‌افزار کم و admin path جدا.
- user certificate کوتاه‌عمر و MFA در issuance یا login.
- `AllowGroups`/principal mapping و deny-by-default.
- محدودکردن forwarding مقصد با `PermitOpen`/`PermitListen` و `DisableForwarding` بر نقش.
- عدم نگهداری private key کاربران.
- session/connection audit با حریم خصوصی و retention.
- egress allowlist؛ bastion نباید generic proxy اینترنت شود.
- HA بدون shared static key؛ host certificate و centralized policy.

`ProxyJump` به‌تنهایی فرمان‌های end-to-end را برای bastion قابل مشاهده نمی‌کند؛ bastion عمدتاً metadata اتصال را می‌بیند. اگر session recording الزامی است، باید session در bastion terminate شود یا gateway تخصصی به‌کار رود؛ این trade-off امنیت، حریم خصوصی و end-to-end trust را تغییر می‌دهد.

## مقایسه با Zero Trust

Zero Trust (اعتماد صفر) محصول یا مترادف bastion نیست؛ اصولش verify explicitly، least privilege و assume breach است.

**Bastion شبکه‌محور سنتی:**

- اعتماد زیاد بر اساس رسیدن به subnet داخلی؛
- credential معمولاً بلندعمر؛
- choke point ساده ولی هدف پرارزش؛
- lateral movement ممکن است گسترده باشد.

**دسترسی zero-trust-aware:**

- تصمیم per-session بر identity، device، context و risk؛
- certificate کوتاه‌عمر با principal محدود؛
- policy مقصد یا gateway، نه صرفاً شبکه؛
- audit قابل انتساب و revoke سریع؛
- segment و مقصد محدود.

این دو قابل ترکیب‌اند: bastion به‌عنوان policy enforcement point با credential کوتاه‌عمر، نه منبع اعتماد دائمی. شبکهٔ خصوصی همچنان defense-in-depth است، نه مدرک هویت.

## الگوهای طراحی

### ۱. نیروی انسانی به production

IdP + MFA → broker → user certificate با عمر ۳۰ دقیقه، principal نقش و incident ID → ProxyJump → target با mapping محلی. برای admin role approval و session recording متناسب اضافه شود.

### ۲. CI به deployment wrapper

OIDC job → broker → certificate پنج‌دقیقه‌ای با principal پروژه، `force-command` و `source-address` در صورت پایداری egress → account بدون shell عمومی. artifact باید امضاشده و operation idempotent باشد.

### ۳. fleet host identity

node پس از bootstrap attested یک host key محلی تولید می‌کند؛ public key و inventory names به host issuer می‌روند؛ host certificate صادر و renew می‌شود. private host key از node خارج نمی‌شود.

### ۴. محیط disconnected

issuer آفلاین/دوره‌ای، certificate با عمر متناسب، trust bundle و KRL امضاشده از مسیر کنترل‌شده. عمر خیلی کوتاه بدون availability issuer می‌تواند lockout گسترده بسازد.

## Runbook صدور و incident

### صدور

1. هویت و entitlement را از منبع معتبر بگیرید.
2. public key و proof-of-possession یا جریان امضای واقعی را اعتبارسنجی کنید.
3. principal، TTL، source و capabilities را policy تعیین کند.
4. serial یکتا و key ID غیرحساس صادر کنید.
5. issuance event را append-only ثبت کنید.
6. certificate را با `ssh-keygen -L` و login canary تست کنید.

### compromise کاربر/کلید

1. sessionهای فعال و scope را شناسایی کنید.
2. serial/key را در KRL revoke و با SLA منتشر کنید.
3. IdP session/token و entitlement مرتبط را revoke کنید.
4. certificate جدید را فقط پس از re-authentication صادر کنید.
5. audit را بر key ID، serial، principal، source و target جست‌وجو کنید.

### compromise CA

1. صدور را فوراً متوقف و signer را isolate کنید.
2. public key CA را با rollout امن از trust stores حذف یا revoke کنید.
3. CA جایگزین را از مسیر مستقل توزیع کنید.
4. همهٔ certificateهای معتبر قبلی را مشکوک فرض و دوباره صادر کنید.
5. blast radius و loginها را forensic بررسی کنید.

## خطاهای رایج

- نگهداری user CA و host CA در یک کلید.
- certificate بلندعمر و تصور اینکه دیگر revocation لازم نیست.
- اعتماد به key ID به‌عنوان authorization.
- principalهای مبهم مثل `admin` بدون environment/issuer separation.
- private CA روی bastion یا CI runner.
- `source-address` ناسازگار با NAT/HA.
- فرض زنجیرهٔ چندسطحی X.509 در OpenSSH.
- انتشار KRL بدون تست خوانایی و rollback.
- استفاده از agent forwarding به‌جای ProxyJump.
- session recording بدون سیاست حریم خصوصی یا بدون پوشش فرمان‌های direct-to-target.

## تمرین

1. CA آزمایشگاهی جدا برای user و host بسازید و یک certificate یک‌ساعته صادر کنید.
2. دو principal را با `AuthorizedPrincipalsFile` به دو command محدود map کنید.
3. certificate با `no-pty` و `force-command` بسازید و اثر هرکدام را مشاهده کنید.
4. یک serial را KRL کنید و رفتار قبل/بعد را ثبت کنید.
5. rotation دو-CA با overlap و rollback طراحی کنید.
6. مسیر `ProxyJump` بسازید و ثابت کنید کلید مقصد روی bastion نیست.
7. طراحی bastion سنتی را به credential کوتاه‌عمر و policy per-session مهاجرت دهید.

## جمع‌بندی

OpenSSH certificate توزیع trust و عمر credential را بهتر می‌کند، اما CA را به دارایی حیاتی تبدیل می‌کند. جداسازی user/host/workload، principal دقیق، TTL کوتاه، options محدودکننده، ledger صدور، KRL و rotation بدون قطعی اجزای یک PKI عملیاتی‌اند. Bastion با `ProxyJump` مسیر را کنترل می‌کند؛ zero trust زمانی حاصل می‌شود که هر session بر هویت و context صریح، least privilege و audit معتبر تصمیم‌گیری شود.

## پیوندهای این مجموعه

- [۱۳. عملیات، مشاهده‌پذیری و عیب‌یابی](13-operations-observability-and-troubleshooting.md)
- [۱۴. خودکارسازی، Git و CI/CD](14-automation-git-and-ci-cd.md)
- [۱۶. کارایی، سازگاری و درون‌سازوکار پروتکل](16-performance-compatibility-and-protocol-internals.md)
