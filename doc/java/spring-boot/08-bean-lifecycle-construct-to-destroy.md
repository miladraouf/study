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

# ۸. Bean Lifecycle: از Construct تا Destroy

**هدف یادگیری:** چرخهٔ کامل یک Singleton را از ثبت BeanDefinition تا فراخوانی Destroy به‌ترتیب نام ببرید و بدانید کدام قلاب برای کدام کار امن است.

**پیش‌نیاز:** فصل ۷. Scopeهای غیر Singleton در فصل ۱۵. پروکسی که دور همین چرخه پیچیده می‌شود در فصل ۱۹ است.

**خروجی پایان فصل:** یک کلاس نمونه را با قلاب‌های آگاه، `@PostConstruct` و `@PreDestroy` می‌نویسید و می‌گویید چرا کار شبکه‌ای سنگین نباید داخل سازنده باشد.

---

## ۸.۱ از تعریف تا نمونه

قبل از هر شیء، BeanDefinition وجود دارد: نام، کلاس، Scope، و وابستگی‌ها. Component Scan و `@Bean` و Auto-Configuration فقط تعریف را ثبت می‌کنند. ساخت نمونه برای Singleton غیر Lazy داخل `refresh` است (فصل ۳).

```text
BeanDefinition
  → instantiate
  → populate properties
  → BeanNameAware / BeanFactoryAware / ApplicationContextAware
  → BeanPostProcessor.postProcessBeforeInitialization
  → @PostConstruct / InitializingBean.afterPropertiesSet
  → BeanPostProcessor.postProcessAfterInitialization   ← اغلب محل ساخت پروکسی
  → Bean آمادهٔ استفاده
  ...
  → @PreDestroy / DisposableBean.destroy
  → Bean حذف‌شده از Context
```

ترتیب Awareها جزئیات نسخه‌ای دارد، ولی قرارداد عملی ثابت است: تا قبل از `@PostConstruct` فرض نکنید Context کامل را دیده‌اید، و تا بعد از `postProcessAfterInitialization` فرض نکنید شیء داخل Context همان شیء خام شماست. ممکن است پروکسی باشد.

---

## ۸.۲ کد قلاب‌ها

```java
@Service
public class InventoryClient {

    @PostConstruct
    void warm() {
        // Context این Bean را ثبت کرده؛ فراخوانی همکارها مجاز است
    }

    @PreDestroy
    void shutdown() {
        // آزاد کردن کلاینت HTTP، بستن زمان‌بند اختصاصی
    }
}
```

`@PostConstruct` بعد از تزریق است؛ خواندن فیلد `final` امن است. استثنا از این متد یعنی شکست Startup برای آن Bean.

`InitializingBean` همان نقش را با وابستگی به API اسپرینگ دارد. برای کد دامنه Annotation کافی است. برای زیرساخت کتابخانه، Interface صریح‌تر است چون به اسکن Annotation وابسته نیست.

---

## ۸.۳ کجا کار را انجام ندهید

| محل | مناسب | نامناسب |
|-----|--------|---------|
| سازنده | چک آرگومان، انتساب `final` | تماس شبکه، خواندن Bean دیگر که هنوز ساخته نشده |
| `@PostConstruct` | بررسی پیکربندی، ثبت‌نام سبک | حلقهٔ بی‌پایان، انتظار برای سرویس بیرونی بدون Timeout |
| `ApplicationRunner` | گرمایش بعد از آماده شدن کل Context | کار هر Request |
| `@PreDestroy` | بستن منبع متعلق به همین Bean | تراکنش طولانی که Shutdown را قفل کند |

سازنده را خالص نگه دارید. اگر ساختن کلاینت HTTP ممکن است شکست بخورد، شکست در `@PostConstruct` یا در Factory Method `@Bean` هنوز Startup را متوقف می‌کند، ولی شیء نیمه‌ساخته در فیلدها کمتر می‌ماند.

`SmartLifecycle.start()` بعد از آماده شدن Context و با `phase` قابل ترتیب‌دهی است. برای کامپوننتی که باید بعد از DataSource بالا بیاید، از فاز استفاده کنید نه از ترتیب شانسی نام Bean.

---

## ۸.۴ Destroy فقط اگر Container صاحب باشد

Container وقتی `@PreDestroy` را صدا می‌زند که خودش Bean را ببندد: `context.close()`، توقف برنامه، یا Scopeای که تمام شده (Request تمام شد؛ فصل ۱۵).

این‌ها Destroy نمی‌گیرند:

- شیئی که با `new` ساخته‌اید.
- نمونهٔ Prototype که به فراخواننده داده شده، مگر Destruction Callback جدا ثبت کنید. Boot برای Prototype به‌طور پیش‌فرض Destroy را دنبال نمی‌کند چون مالک نمونه شما هستید.
- Process که با `kill -9` مرده. قلاب JVM اجرا نمی‌شود.

در خاموشی عادی، Context ابتدا پذیرش ترافیک را متوقف می‌کند (Graceful Shutdown در فصل ۱۸) و بعد Beanها را معکوس ترتیب ساخت می‌بندد. اگر `@PreDestroy` قفل بگیرد، توقف Pod طول می‌کشد و در نهایت SIGKILL می‌آید.

---

## ۸.۵ BeanPostProcessor کل کارخانه را لمس می‌کند

هر BeanPostProcessor روی تقریباً همهٔ Beanها اجرا می‌شود. `AutowiredAnnotationBeanPostProcessor` تزریق را کامل می‌کند. `AnnotationAwareAspectJAutoProxyCreator` بعد از init پروکسی می‌سازد و همان پروکسی را به‌جای شیء خام در Singleton Cache می‌گذارد.

نتیجهٔ عملی: وابستگی‌ای که در سازنده یا `@PostConstruct` به یک همکار می‌گیرید، اگر آن همکار قبلاً پروکسی شده باشد، پروکسی است. فراخوانی متد روی `this` داخل خود کلاس هرگز از پروکسی رد نمی‌شود. این نکته در `@Transactional` حیاتی است ([java-persistence](../java-persistence/00-README.md)، فصل ۱۸ آن مجموعه).

BeanPostProcessor نباید به Bean معمولی زود وابسته باشد؛ وگرنه ترتیب ساخت کارخانه به‌هم می‌ریزد و هشدار early reference می‌بینید.

---

## ۸.۶ آزمایش فکری

لاگ سازنده چاپ شده، لاگ `@PostConstruct` نه، و برنامه مرده است. کجا را ببینید؟

بین populate و init. محتمل: استثنا در تزریق (نوع ناسازگار)، یا BeanPostProcessor قبل از init، یا شکست در یک Aware. اگر سازنده هم نبود، مشکل در Instantiate است: استثنای خود سازنده یا نبود Bean همکار. این تفکیک از خواندن تصادفی Stack Trace مؤثرتر است.

---

## ۸.۷ چک‌لیست

- [ ] ترتیب instantiate → populate → init → use → destroy را می‌نویسم.
- [ ] کار I/O را از سازنده بیرون گذاشته‌ام.
- [ ] می‌دانم Prototype به‌طور پیش‌فرض `@PreDestroy` نمی‌گیرد.
- [ ] می‌دانم شیء بعد از init ممکن است پروکسی باشد.

---

## ۸.۸ جمع‌بندی

BeanDefinition شیء نیست. شیء در refresh ساخته می‌شود، بعد از init قابل استفاده است، و فقط با بستن مالک Container تمیز جمع می‌شود. فصل بعد از همین Beanهای آماده، مسیر Mapping یک Controller را شروع می‌کند.

---

[← قبلی](07-dependency-injection-styles.md) | [فهرست](00-README.md) | [بعدی →](09-rest-controllers-mapping-and-binding.md)
