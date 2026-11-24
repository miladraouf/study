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

# ۱۵. Scopeها: Singleton، Request، Session و Proxy

**هدف یادگیری:** Scope (دامنهٔ حیات Bean) را به سؤال «چند نمونه و تا کی» وصل کنید و مکانیزم Scoped Proxy را وقتی Singleton به Bean کوتاه‌عمر وابسته است توضیح دهید.

**پیش‌نیاز:** فصل ۷ و ۸. Session امنیتی و تثبیت نشست در [spring-security](../spring-security/00-README.md) (فصل ۷ و ۱۸) است؛ اینجا فقط Scope کانتینر است.

**خروجی پایان فصل:** تشخیص می‌دهید یک وضعیت باید Singleton باشد، Request-scoped باشد، یا اصلاً Bean نباشد و به‌صورت شیء محلی متد بماند.

---

## ۱۵.۱ پیش‌فرض: یک نمونه برای کل Context

```java
@Service
public class PricingEngine {
    public Quote price(String sku) { return new Quote(sku); }
}
```

بدون `@Scope`، Scope برابر `singleton` است. یک نمونه در refresh ساخته می‌شود، در Cache می‌ماند، و بین همهٔ Threadهای درخواست مشترک است. به همین دلیل فیلد قابل‌نوشتن روی `@Service` و `@RestController` خطرناک است.

Prototype (`@Scope("prototype")`) هر بار `getBean` یک نمونهٔ تازه می‌سازد. تزریق آن به سازندهٔ Singleton فقط یک‌بار رخ می‌دهد: همان یک نمونه برای همیشه داخل فیلد Singleton می‌ماند. این خلاف شهود رایج است. Prototype داخل Singleton بدون Proxy یا `ObjectProvider` «هر بار تازه» نیست.

---

## ۱۵.۲ Request و Session

| Scope | نمونهٔ جدید | Destroy |
|-------|-------------|---------|
| `singleton` | یک‌بار در Context | بستن Context |
| `prototype` | هر بار گرفتن از Factory | پیش‌فرض دنبال نمی‌شود |
| `request` | هر Request HTTP | پایان همان Request |
| `session` | هر HttpSession | ابطال یا انقضای Session |
| `application` | یک‌بار به ازای ServletContext | توقف وب‌اپ |

```java
@Component
@Scope(value = WebApplicationContext.SCOPE_REQUEST, proxyMode = ScopedProxyMode.TARGET_CLASS)
public class RequestAudit {
    private final List<String> steps = new ArrayList<>();
    public void mark(String step) { steps.add(step); }
}
```

Bean درخواست فقط وقتی ساخته می‌شود که داخل یک Request زنده به آن دسترسی شود. در Runner یا نخ پس‌زمینه `ScopeNotActiveException` می‌گیرید چون Request attributes وجود ندارد.

وضعیت نشست کاربر را کورکورانه `@Scope("session")` نکنید. نشست را سرور نگه می‌دارد و در چند نمونهٔ افقی گم می‌شود مگر Session Replication داشته باشید. برای API بی‌حالت، شیء محلی یا توکن بیرونی مناسب‌تر است.

---

## ۱۵.۳ چرا Proxy لازم است

Singleton در Startup ساخته می‌شود، یعنی خیلی قبل از Request. Container نمی‌تواند نمونهٔ Request را همان لحظه در سازنده بگذارد. راه‌حل Boot/Spring: یک Proxy تزریق می‌کند که هر فراخوانی متد را به نمونهٔ Scope جاری هدایت می‌کند.

```text
سازندهٔ OrderController در Startup
  → فیلد = پروکسی RequestAudit
Request ۱ وارد می‌شود
  → اولین فراخوانی متد پروکسی
  → نمونهٔ واقعی RequestAudit برای Request ۱
  → پایان Request → @PreDestroy همان نمونه
Request ۲ → نمونهٔ دیگر
```

`proxyMode = TARGET_CLASS` یعنی پروکسی CGLIB روی کلاس. `INTERFACES` یعنی پروکسی JDK و کلاس باید Interface داشته باشد. بدون `proxyMode`، تزریق Request-scoped به Singleton در Startup شکست می‌خورد یا نمونهٔ اشتباه قفل می‌شود.

`ObjectProvider<RequestAudit>` جایگزین پروکسی است: در لحظهٔ نیاز `getObject()` می‌گیرید. در کد دامنه گاهی خواناتر است چون Call Site نشان می‌دهد دریافت تنبل است.

---

## ۱۵.۴ چه چیزی را Scope نکنید

- DTO درخواست: با Jackson ساخته می‌شود و با تمام متد می‌میرد. Bean کردنش فایده ندارد.
- Entity: مالک آن Persistence Context است ([java-persistence](../java-persistence/00-README.md)).
- کلاینت HTTP یا DataSource: ساختشان گران است و باید Singleton باشند. وضعیت هر تماس را روی شیء محلی بگذارید نه روی فیلد مشترک.

اگر به «یک نقشهٔ سراسری از درخواست‌های در حال اجرا» نیاز دارید، ساختار باید همگام باشد (`ConcurrentHashMap`) و در Filter با `finally` پاک شود. Scope درخواست این نقشه را جایگزین نمی‌کند؛ هر Bean درخواست فقط وضعیت همان درخواست را دارد.

---

## ۱۵.۵ آزمایش

یک `@Service` فیلد `int calls` را در هر متد افزایش می‌دهد و در پاسخ برمی‌گرداند. زیر دو درخواست همزمان عددها جهش غیرمنتظره دارند. علت Scope است نه Tomcat: یک نمونه و یک فیلد بدون همگام‌سازی. درمان: فیلد را حذف کنید یا از LongAdder آگاهانه استفاده کنید. `@Scope("prototype")` روی Service این باگ را حل نمی‌کند اگر Controller فیلد را یک‌بار گرفته باشد.

---

## ۱۵.۶ چک‌لیست

- [ ] Singleton را مشترک بین Threadها و بدون وضعیت قابل‌تغییر می‌خواهم.
- [ ] می‌دانم Prototype تزریق‌شده در Singleton فقط یک‌بار ساخته می‌شود.
- [ ] برای Request داخل Singleton پروکسی یا ObjectProvider دارم.
- [ ] Bean درخواست را خارج از Request صدا نمی‌زنم.
- [ ] نشست HTTP را انبار دادهٔ کسب‌وکار نمی‌کنم.

---

## ۱۵.۷ جمع‌بندی

Scope سؤال مالکیت نمونه است. Proxy فقط طناب دسترسی از عمر بلند به عمر کوتاه است. فصل بعد شرط‌هایی را می‌گوید که اصلاً تصمیم می‌گیرند این BeanDefinition ثبت شود یا نه.

---

[← قبلی](14-content-negotiation-and-messageconverters.md) | [فهرست](00-README.md) | [بعدی →](16-conditional-and-autoconfiguration-mechanism.md)
