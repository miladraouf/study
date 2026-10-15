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

# ۱۱. شبکهٔ مجازی: VPC/VNet، Subnet، Routing

**هدف یادگیری:** بفهمید منابع Cloud داخل یک شبکهٔ منطقی خصوصی شما زندگی می‌کنند و ترافیک چطور کنترل می‌شود.

**پیش‌نیاز:** [فصل ۵](05-regions-azs-edge-datacenters.md) و [فصل ۸](08-compute-vms-and-options.md)

**خروجی پایان فصل:** یک طرح سادهٔ Public/Private Subnet برای وب + دیتابیس بکشید.

---

## ۱۱.۱ VPC/VNet چیست؟

Virtual Private Cloud (یا Virtual Network در Azure) یک شبکهٔ ایزوله‌ٔ منطقی داخل حساب شماست. مثل «شهرک خصوصی» که IP range، Subnet، مسیرها و فایروال‌هایش را شما تعریف می‌کنید.

بدون فهم شبکه، Cloud فقط مجموعه‌ای از VMهای در دسترس اینترنت می‌ماند — و این خطرناک است.

## ۱۱.۲ بلوک‌های اصلی

| جزء | نقش |
|-----|-----|
| CIDR / Address Space | بازهٔ IP کل VPC (مثلاً `10.0.0.0/16`) |
| Subnet | تکه‌ای از IPها، معمولاً داخل یک AZ |
| Route Table | ترافیک به کجا برود |
| Internet Gateway / مشابه | مسیر به اینترنت عمومی |
| NAT Gateway / مشابه | خروج اینترنت برای منابع Private بدون ورود عمومی |
| Security Group / NSG / Firewall Rule | فیلتر ترافیک (Stateful یا بر اساس محصول) |
| Peering / Transit | اتصال VPCها به هم |
| VPN / Private Link | اتصال امن به On-Prem یا سرویس خصوصی |

نام‌ها بین Providerها فرق دارد؛ نقش‌ها شبیه است.

## ۱۱.۳ الگوی کلاسیک سه لایه

```text
Internet
   ↓
[ Public Subnet ]  Load Balancer / Bastion / (گاهی Web)
   ↓
[ Private Subnet ] App Servers
   ↓
[ Private Subnet ] Database
```

قوانین ساده:

- دیتابیس IP عمومی نگیرد؛
- App فقط از Load Balancer/ورودی مشخص ترافیک بگیرد؛
- مدیریت SSH از اینترنت بازِ همگانی نباشد.

## ۱۱.۴ Public در برابر Private Subnet

- **Public:** مسیر پیش‌فرض به Internet Gateway دارد؛ Resource می‌تواند IP عمومی بگیرد.
- **Private:** مسیر مستقیم اینترنت عمومی برای ورود ندارد؛ برای Update/خروج می‌تواند از NAT استفاده کند.

اشتباه رایج: همه چیز را Public کردن «چون راحت‌تر وصل می‌شوم».

## ۱۱.۵ Security Group در برابر «فایروال محیطی»

Security Group معمولاً روی ENI/Instance به‌صورت Stateful عمل می‌کند: اگر Outbound اجازه داده باشید، پاسخ برمی‌گردد.

مدل ذهنی خوب:

1. حداقل پورت را باز کنید؛
2. منبع را محدود کنید (به‌جای Anywhere)؛
3. برای لایه‌ها Rule جدا داشته باشید (Web ≠ DB)؛
4. Rule موقت Debug را همان روز ببندید.

## ۱۱.۶ DNS، Load Balancer و Ingress

کاربر نهایی معمولاً مستقیم به IP یک VM وصل نمی‌شود:

```text
DNS → Load Balancer → Instanceهای سالم در چند AZ
```

مزیت: Failover، Scale Out، خاتمهٔ TLS در یک جا، Health Check.

## ۱۱.۷ اتصال به دنیای بیرون از VPC

| نیاز | ابزار مفهومی |
|------|----------------|
| دفتر شرکت به Cloud | VPN Site-to-Site یا Dedicated Link |
| دو VPC در یک سازمان | Peering یا Hub-and-Spoke |
| دسترسی خصوصی به PaaS | Private Endpoint / Private Link |
| کاربران اینترنت | Public LB + WAF (در سطوح بالاتر) |

## ۱۱.۸ طراحی IP را دست‌کم نگیرید

اگر CIDRها همپوشانی داشته باشند، بعداً Peering و Hybrid دردناک می‌شود. از اول برای رشد جا بگذارید و بازه‌ها را مستند کنید.

---

**قبلی:** [۱۰. اشتباهات روزمره](10-everyday-beginner-mistakes.md) · **بعدی:** [۱۲. IAM](12-identity-and-access-iam.md)
