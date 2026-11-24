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

# ۳. از `SpringApplication.run` تا ApplicationContext

**هدف یادگیری:** مسیر `SpringApplication.run` را تا `ApplicationReadyEvent` مرحله‌به‌مرحله دنبال کنید و بدانید شکست Startup در کدام مرحله رخ داده است.

**پیش‌نیاز:** فصل ۱ و ۲. خلاصهٔ همین مسیر در [java-backend](../java-backend/00-README.md) (فصل ۱۲) آمده؛ اینجا جزئیات Boot است.

**خروجی پایان فصل:** با یک Startup ناموفق می‌گویید خطا مال Environment است، مال refresh و ساخت Bean است، یا مال بالا آمدن Embedded Server.

---

## ۳.۱ قرارداد `run`

```java
public static void main(String[] args) {
    ConfigurableApplicationContext ctx =
            SpringApplication.run(ShopApplication.class, args);
}
```

`run` یک ApplicationContext برمی‌گرداند که تا `close` (یا خاموشی JVM) زنده است. برای وب، نوع معمول `AnnotationConfigServletWebServerApplicationContext` است: هم Beanها را نگه می‌دارد، هم WebServer را به‌عنوان بخشی از چرخهٔ Context بالا می‌آورد.

اگر استثنا از `run` بیرون بپرد، Process نباید «نیمه‌بالا» بماند. FailureAnalyzer متن خطا را به راهنمای خوانا تبدیل می‌کند (مثلاً پورت اشغال).

---

## ۳.۲ مراحل اجرا

```text
SpringApplication.run(primarySource, args)
  ۱. ApplicationStartingEvent          (هنوز Environment کامل نیست)
  ۲. prepareEnvironment
       ApplicationEnvironmentPreparedEvent
  ۳. createApplicationContext          (نوع Context بر اساس Classpath وب)
  ۴. prepareContext                    (منابع، Initializerها)
       ApplicationContextInitializedEvent
  ۵. refreshContext
       بارگذاری BeanDefinition + Auto-Config
       نمونه‌سازی Singletonها
       شروع WebServer داخل refresh
       ContextRefreshedEvent
  ۶. afterRefresh / runners
       ApplicationStartedEvent
       ApplicationRunner و CommandLineRunner
       ApplicationReadyEvent
```

تفاوت Started و Ready عملی است: Started یعنی Context بالا آمده و Runnerها در آستانه‌اند یا در حال اجرایند؛ Ready یعنی Runnerها تمام شده‌اند و برنامه برای ترافیک «آماده» اعلام شده. Probeهای Kubernetes را با این تمایز تنظیم کنید؛ جزئیات تصویر و Probe در [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md).

---

## ۳.۳ refresh جایی است که Bean جان می‌گیرد

`refresh` از `AbstractApplicationContext` می‌آید و Boot آن را عوض نمی‌کند؛ فقط قبل و بعدش را غنی می‌کند. داخل refresh، به ترتیب تقریبی:

1. BeanFactory آماده و BeanDefinitionها ثبت می‌شوند (شامل Auto-Configuration).
2. BeanPostProcessorها ثبت می‌شوند.
3. Singletonهای غیر Lazy ساخته و تزریق می‌شوند.
4. برای برنامهٔ وب، ServletWebServerApplicationContext سرور توکار را Start می‌کند و DispatcherServlet را ثبت می‌کند.
5. Context در حالت Active قرار می‌گیرد.

اگر یک `@Bean` در سازنده استثنا بدهد، شما هنوز به Runner نرسیده‌اید. لاگ را از پایینِ علت ریشه‌ای بخوانید، نه از اولین خط FailureAnalyzer.

Lazy Initialization (`spring.main.lazy-initialization=true`) ساخت Singleton را به اولین استفاده موکول می‌کند. Startup کوتاه‌تر می‌شود و خطا دیرتر، سرِ Request، ظاهر می‌شود. برای Production معمولاً معاملهٔ بدی است مگر دلیل اندازه‌گیری‌شده داشته باشید.

---

## ۳.۴ Listener و Runner

```java
@Component
class StartupLogger implements ApplicationListener<ApplicationReadyEvent> {
    @Override
    public void onApplicationEvent(ApplicationReadyEvent event) {
        var env = event.getApplicationContext().getEnvironment();
        System.out.println("ready on port " + env.getProperty("local.server.port"));
    }
}
```

| قلاب | کی صدا زده می‌شود | استفادهٔ درست |
|------|-------------------|---------------|
| `ApplicationContextInitializer` | قبل از refresh | افزودن PropertySource خیلی زود |
| `ApplicationListener` | متناسب با Event | مشاهده، نه کار سنگین کسب‌وکار |
| `ApplicationRunner` | بعد از Started، قبل از Ready | گرمایش Cache، بررسی اتصال |
| `CommandLineRunner` | همان پنجره، با `String[] args` | کار یک‌بارهٔ خط فرمان |

Runner اگر استثنا بدهد، Ready منتشر نمی‌شود و Boot برنامه را شکست‌خورده می‌بندد. کار طولانی را به Runner گره نزنید؛ وگرنه Readiness عقب می‌افتد.

---

## ۳.۵ نوع Context به Classpath وب بستگی دارد

- فقط `spring-context`: معمولاً `AnnotationConfigApplicationContext` (بدون پورت).
- `spring-boot-starter-web`: Context مخصوص Servlet و شروع Tomcat.
- WebFlux روی Classpath و بدون MVC: Context واکنشی. آن مسیر در [java-reactive](../java-reactive/00-README.md) است.

اگر هر دو پشتهٔ وب اشتباهاً حاضر باشند، Boot باید یک نوع را انتخاب کند و در لاگ هشدار بدهد. این انتخاب در `createApplicationContext` رخ می‌دهد، نه داخل Controller شما.

---

## ۳.۶ بستن Context

با SIGTERM، JVM Shutdown Hook بستن Context را صدا می‌زند. Destroy Beanها، توقف WebServer و آزاد شدن پورت در همین مسیر است (فصل ۸ و ۱۸). `SpringApplication.exit(ctx)` برای برنامهٔ کوتاه‌عمر کد خروجی Process را از ExitCodeGeneratorها جمع می‌کند.

---

## ۳.۷ چک‌لیست

- [ ] شش مرحلهٔ `run` را بدون نگاه به منبع می‌شمارم.
- [ ] فرق `ApplicationStartedEvent` و `ApplicationReadyEvent` را در Probe توضیح می‌دهم.
- [ ] می‌دانم استثنای سازندهٔ Bean داخل refresh است، نه داخل Runner.
- [ ] Lazy Init را به‌عنوان جابه‌جایی خطا می‌شناسم، نه حذف آن.

---

## ۳.۸ جمع‌بندی

`run` Environment را می‌سازد، Context را refresh می‌کند، سرور را بالا می‌آورد و بعد Ready را اعلام می‌کند. فصل بعد داخل مرحلهٔ Environment می‌ماند: Property از کجا می‌آید و کدام منبع برنده است.

---

[← قبلی](02-starters-bom-and-classpath-activation.md) | [فهرست](00-README.md) | [بعدی →](04-environment-propertysource-and-precedence.md)
