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

# ۱۳. IoC و Bean Lifecycle

**هدف یادگیری:** IoC (وارونگی کنترل) و DI (تزریق وابستگی) را با چرخهٔ حیات Bean از Construct تا Destroy بفهمید؛ تفاوت Singleton و Request Scope را به مسیر Request وصل کنید.

**پیش‌نیاز:** فصل ۱۲. جزئیات → [spring-boot](../spring-boot/00-README.md) فصل‌های DI و Lifecycle.

**خروجی پایان فصل:** می‌گویید یک `@Service` کی ساخته می‌شود، وابستگی‌ها کی تزریق می‌شوند، و چرا state درخواست را داخل Singleton نگذارید.

---

## ۱۳.۱ IoC به زبان ساده

به‌جای `new PaymentGateway()` داخل Service، Container نمونه را می‌سازد و وابستگی‌ها را می‌دهد. کنترل ساخت اشیاء از کد دامنه به Context منتقل می‌شود.

```java
@Service
public class OrderService {
    private final OrderRepository repo;
    public OrderService(OrderRepository repo) { this.repo = repo; }
}
```

Constructor Injection چرخه را واضح می‌کند: شیء بدون وابستگی کامل ساخته نمی‌شود.

---

## ۱۳.۲ چرخهٔ حیات Bean (Singleton)

```text
instantiate
  → inject dependencies
  → Aware callbacks
  → @PostConstruct / InitializingBean
  → Bean آماده در Context
  → … استفاده در هزاران Request …
  → @PreDestroy / DisposableBean
  → حذف از Context
```

Proxy (مثلاً برای `@Transactional`) ممکن است شیءای که دریافت می‌کنید پوشش‌دهندهٔ هدف واقعی باشد.

---

## ۱۳.۳ Scope و عمر

| Scope | عمر | استفادهٔ امن |
|-------|-----|---------------|
| Singleton (پیش‌فرض) | کل Context | بدون state درخواست |
| Request | یک HTTP Request | دادهٔ وابسته به همان درخواست |
| Session | نشست HTTP | state کاربر وب |
| Prototype | هر بار دریافت | عمر را خودتان مدیریت کنید |

نگه‌داشتن `HttpServletRequest` یا Entityی کاربر فعلی در فیلد Singleton = باگ همزمانی.

---

## ۱۳.۴ ترتیب وابستگی و چرخهٔ شکست

اگر Bean A به B نیاز دارد و B شکست در Init بخورد، Refresh Context شکست می‌خورد. دایرهٔ وابستگی سازنده معمولاً خطا می‌دهد؛ با `@Lazy` فقط بوی طراحی بد را عقب می‌اندازید.

---

## ۱۳.۵ جمع‌بندی

Bean Lifecycle مستقل از Request Lifecycle است مگر Scope بگوید وگرنه. فصل بعد مسیر یک Request را داخل DispatcherServlet تا Service می‌کشد.

---

[← قبلی](12-spring-boot-bootstrap-main-to-ready.md) | [فهرست](00-README.md) | [بعدی →](14-dispatcherservlet-to-controller-service.md)
