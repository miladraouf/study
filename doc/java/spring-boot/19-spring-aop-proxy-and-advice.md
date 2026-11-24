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

# ۱۹. AOP در Spring: Proxy و Advice

**هدف یادگیری:** ببینید Proxy کی در چرخهٔ Bean ساخته می‌شود، Advice (توصیه) در چه نقطه‌ای دور متد می‌پیچد، و چرا فراخوانی داخلی `this` از تراکنش و امنیت رد نمی‌شود.

**پیش‌نیاز:** فصل ۸. `@Transactional` در [java-persistence](../java-persistence/00-README.md) (فصل ۸ و ۱۸). `@PreAuthorize` در [spring-security](../spring-security/00-README.md) (فصل ۱۲). خلاصهٔ مرز تراکنش در [java-backend](../java-backend/00-README.md) (فصل ۲۰).

**خروجی پایان فصل:** برای یک متد Annotation‌دار می‌گویید فراخواننده پروکسی را دیده یا شیء خام را، و ترتیب Adviceها را در ورود و خروج رسم می‌کنید.

---

## ۱۹.۱ پروکسی بعد از init

`AnnotationAwareAspectJAutoProxyCreator` یک BeanPostProcessor است. در `postProcessAfterInitialization` اگر کلاس یا متدش نشانگر AOP داشته باشد (Aspect شما، `@Transactional`، `@PreAuthorize`, …) یک پروکسی می‌سازد و همان را در Context می‌گذارد.

```text
شیء خام ساخته و @PostConstruct شده
  → AutoProxyCreator
  → پروکسی JDK یا CGLIB
  → همکارها پروکسی را تزریق می‌کنند نه شیء خام را
```

وابستگی تزریق‌شده از این به بعد این مسیر را دارد:

```text
فراخوانی روی مرجع تزریق‌شده
  → Advice (شروع تراکنش، مجوز متد، سنجش زمان)
  → متد Target
  → Advice خروج (Commit یا Rollback، یا تکمیل Span)
```

پروکسی JDK فقط Interface را پیاده می‌کند. اگر همکار شما نوع کلاس مشخص بخواهد و کلاس Interface نداشته باشد، Spring به CGLIB (زیرکلاس) رو می‌آورد. متد `final` و کلاس `final` را CGLIB بازنویسی نمی‌کند؛ Advice روی آن‌ها اجرا نمی‌شود. روی متد تراکنشی `final` نگذارید.

کلاس باید قابل‌زیرکلاس‌سازی باشد و متد قابل‌مشاهده. متد `private` هرگز از پروکسی رد نمی‌شود چون فراخوانی‌اش داخل همان شیء است و Advice نقطه‌ای برای نشستن ندارد.

`@PostConstruct` روی شیء خام اجرا می‌شود، قبل از اینکه پروکسی جای آن را در Cache بگیرد. داخل `@PostConstruct` اگر متد `@Transactional` همان کلاس را صدا بزنید، هنوز پروکسی در کار نیست. کار تراکنشی را به Runner یا به اولین فراخوانی بیرونی موکول کنید.

---

## ۱۹.۲ انواع Advice و ترتیب یک فراخوانی

```java
@Aspect
@Component
public class TimingAspect {
    @Around("execution(* com.shop.service.OrderService.place(..))")
    public Object time(ProceedingJoinPoint join) throws Throwable {
        long t0 = System.nanoTime();
        try {
            return join.proceed();
        } finally {
            LoggerFactory.getLogger(getClass())
                    .info("place took {} ms", (System.nanoTime() - t0) / 1_000_000);
        }
    }
}
```

| Advice | لحظه |
|--------|------|
| `@Around` | دور همه؛ خودش `proceed` را کنترل می‌کند |
| `@Before` | قبل از متد؛ مقدار برگشتی را عوض نمی‌کند |
| `@AfterReturning` | بعد از بازگشت عادی |
| `@AfterThrowing` | اگر متد استثنا بدهد |
| `@After` | در هر دو خروج، شبیه `finally` |

اگر `proceed` را صدا نزنید، متد اصلی اجرا نمی‌شود. چند `@Around` لایه‌های تو در تو هستند. ترتیب با `@Order` است: عدد کوچک‌تر بیرونی‌تر است. برای یک متد هم تراکنشی و هم امنیتی، مجوز باید بیرون تراکنش تصمیم بگیرد تا کار پایگاه قبل از رد شدن مجوز شروع نشود. این ترتیب را با یک تست قرمز ثابت کنید، نه با فرض پیش‌فرض نسخه.

استثنا از متد اصلی از لایه‌ها بیرون می‌آید مگر Advice آن را ببلعد. قورت دادن استثنا در `@Around` تراکنش را از Rollback محروم می‌کند چون مدیر تراکنش استثنا را نمی‌بیند. جزئیات Rollback در [java-persistence](../java-persistence/00-README.md).

`@Transactional` خودش یک Around روی متد `public` است که از بیرون Bean صدا زده شود. سطح انتشار (`REQUIRED`، `REQUIRES_NEW`) فقط وقتی معنی دارد که ورود از پروکسی باشد.

---

## ۱۹.۳ خودفراخوانی

```java
@Service
public class OrderService {
    @Transactional
    public void place() { bill(); }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void bill() { /* نوشتن صورتحساب */ }
}
```

`place` از بیرون پروکسی وارد می‌شود و تراکنش می‌گیرد. `this.bill()` مستقیم به شیء خام است. `REQUIRES_NEW` اجرا نمی‌شود. این باگ در لاگ SQL با یک Commit تنها دیده می‌شود نه با دو تراکنش.

درمان‌ها، به ترتیب ترجیح:

1. انتقال `bill` به Bean دیگر تا فراخوانی از پروکسی آن Bean بگذرد.
2. تزریق خود از طریق `ObjectProvider` فقط اگر طراحی واقعاً به دو فاز روی همان نوع نیاز دارد؛ خوانایی کم می‌شود.
3. `AopContext.currentProxy()` که به `exposeProxy` وابسته است و کد دامنه را به Spring گره می‌زند.

بهترین طراحی همان گزینهٔ ۱ است. «خود-تزریقی» را به‌عنوان عادت تیمی نگذارید.

---

## ۱۹.۴ AspectJ زمان کامپایل در برابر پروکسی Spring

Spring AOP پروکسی زمان اجراست و فقط فراخوانی Bean از بیرون را می‌بیند. AspectJ بافندگی زمان کامپایل یا Load-Time می‌تواند `this` را هم ببیند ولی Build را پیچیده می‌کند. در این مجموعه فرض پیش‌فرض پروکسی Spring است. اگر کسی گفت «Annotation هست پس حتماً اجرا می‌شود»، سؤال بعدی این است: فراخوانی از کدام مرجع بود؟

نقطهٔ برش خیلی کلی مثل `execution(* *(..))` روی هر Bean هزینه و شگفتی می‌سازد، از جمله روی Beanهای زیرساختی. بسته را به `com.shop.service..*` محدود کنید.

پروکسی یک شیء اضافه در مسیر است، نه یک Thread جدا. Advice روی همان نخ Tomcat اجرا می‌شود (فصل ۱۸). کار کند داخل `@Around` همان استخر درخواست را اشغال می‌کند.

---

## ۱۹.۵ آزمایش

تست واحد `new OrderService().place()` تراکنش ندارد چون پروکسی اصلاً ساخته نشده. سبز بودن این تست اثبات Commit نیست. برای اثبات Advice باید Context حداقل همان Bean و Auto-Config تراکنش را بالا بیاورد، یا رفتار را از همکار جدا کنید و مطمئن شوید فراخوانی از بیرون Bean است (فصل ۱۷).

آزمایش دوم: یک `@Around` که `proceed` را صدا نزند. اگر پایگاه نوشته شد، یا نقطهٔ برش نخورده یا مسیر دیگری غیر از پروکسی وجود دارد. اگر نوشته نشد و تست سرویس مستقیم سبز است، دارید شیء خام را صدا می‌زنید.

امنیت متد (`@PreAuthorize`) همان پروکسی است. دور زدنش با `this` یعنی مجوز چک نمی‌شود. آن را در [spring-security](../spring-security/00-README.md) با تست MockMvc از بیرون Bean بسنجید، نه با فراخوانی داخلی.

---

## ۱۹.۶ چک‌لیست

- [ ] پروکسی را محصول بعد از init می‌دانم.
- [ ] متد `private` و `final` را برای Advice نامزد نمی‌کنم.
- [ ] خودفراخوانی را دور زدن پروکسی می‌دانم.
- [ ] Advice را از بلعیدن استثنای تراکنش منع می‌کنم.
- [ ] تست بدون Context را شاهد اجرای AOP حساب نمی‌کنم.
- [ ] `@Around` کند را روی نخ درخواست می‌بینم.

---

## ۱۹.۷ جمع‌بندی

AOP در Spring یک پروکسی دور Bean است، نه تغییر جادویی همهٔ فراخوانی‌های زبان. چرخه این است: ساخت خام، init، سپس پروکسی، سپس هر ورود بیرونی از Advice به Target و برعکس. فصل بعد همین مدل شرط و `@AutoConfiguration` را برای یک Starter که خودتان می‌نویسید به کار می‌گیرد.

---

[← قبلی](18-embedded-server-tomcat-connector-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](20-custom-starter-and-autoconfiguration.md)
