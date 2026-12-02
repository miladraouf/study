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

**خروجی پایان فصل:** اگر فروشگاه بالا نیاید، می‌گویید خطا مال Environment است، مال refresh و ساخت Bean است، یا مال بالا آمدن سرور توکار، و چرا مشتری ۴۲ هنوز به `POST /orders` نرسیده است.

---

## ۳.۱ `run` یا Context زنده برمی‌گرداند یا کل فرآیند را می‌خواباند

`main` فروشگاه یک خط است. `SpringApplication.run` کلاس برنامه و آرگومان‌ها را می‌گیرد و یک `ConfigurableApplicationContext` برمی‌گرداند. این شیء تا `close`، یا تا خاموشی JVM، زنده است. Bean سفارش، مبدل JSON، و در برنامهٔ وب خود سرور، زیر همین Context هستند.

برای وب، نوع معمول `AnnotationConfigServletWebServerApplicationContext` است. هم تعریف Bean را نگه می‌دارد و هم WebServer را بخشی از چرخهٔ همان Context بالا می‌آورد. تا این شیء برنگردد، پورت مال مشتری نیست.

```java
public static void main(String[] args) {
    ConfigurableApplicationContext ctx =
            SpringApplication.run(ShopApplication.class, args);
}
```

اگر استثنا از `run` بیرون بپرد، فرآیند نباید نیمه‌بالا بماند. پورت نباید باز بماند در حالی که DataSource ساخته نشده، و Bean نباید بماند در حالی که سرور مرده است. `FailureAnalyzer` متن خطا را به راهنمای خوانا تبدیل می‌کند. پورت اشغال یکی از همان ترجمه‌هاست.

تحلیلگر جای مرحله را عوض نمی‌کند. فقط علت را قابل‌خواندن می‌کند. لاگ را از علت ریشه‌ای بخوانید، نه از اولین خط همین تحلیلگر. تا Ready اعلام نشود، `POST /orders` یا اتصال را رد می‌کند یا به فرآیندی می‌رسد که Context فعال ندارد.

## ۳.۲ شش ایستگاه تا اعلام آمادگی

اول `ApplicationStartingEvent` منتشر می‌شود. هنوز Environment کامل نیست. شنونده‌ای که اینجا دنبال URL پایگاه بگردد، زود رسیده است. بعد `prepareEnvironment` ویژگی‌ها را جمع می‌کند و `ApplicationEnvironmentPreparedEvent` می‌آید. اگر رمز پایگاه این‌جا غایب باشد، شکست مال همین ایستگاه است و هنوز Bean سفارش ساخته نشده. فصل بعد برندهٔ منبع ویژگی را باز می‌کند.

سپس `createApplicationContext` نوع ظرف را از روی Classpath انتخاب می‌کند. `prepareContext` منابع و Initializerها را وصل می‌کند و `ApplicationContextInitializedEvent` می‌آید. بعد `refreshContext` تعریف Bean و Auto-Config را بار می‌کند، Singletonهای غیرتأخیری را می‌سازد، و سرور توکار را داخل همین refresh شروع می‌کند. `ContextRefreshedEvent` یعنی ظرف فعال شده است. هنوز Runnerها تمام نشده‌اند.

`afterRefresh` وارد پنجرهٔ Runner می‌شود. `ApplicationStartedEvent` یعنی Context بالا آمده و Runnerها در آستانه‌اند یا در حال اجرایند. `ApplicationRunner` و `CommandLineRunner` همین‌جا کار یک‌باره می‌کنند. `ApplicationReadyEvent` وقتی می‌آید که آن Runnerها تمام شده باشند و برنامه برای ترافیک آماده اعلام شده باشد.

پروب آمادگی کوبرنتیس را با همین تمایز بگذارید. Started یعنی ظرف هست. Ready یعنی کار پیش از ترافیک هم تمام شده. جزئیات پروب در [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md) است. اگر پروب روی Started باشد و Runner هنوز اتصال را گرم نکرده، مشتری ۴۲ ممکن است به فرآیندی برسد که health را قبول کرده و اولین سفارش را نصفه می‌بیند.

## ۳.۳ جان گرفتن Bean داخل refresh است، نه داخل کنترلر

`refresh` از `AbstractApplicationContext` می‌آید. Boot ترتیب خودش را عوض نمی‌کند. قبل و بعد را غنی می‌کند. داخل refresh، اول BeanFactory آماده می‌شود و BeanDefinitionها، از جمله Auto-Configuration، ثبت می‌شوند.

بعد BeanPostProcessorها ثبت می‌شوند. بعد Singletonهای غیر Lazy ساخته و تزریق می‌شوند. برای وب، `ServletWebServerApplicationContext` سرور توکار را Start می‌کند و DispatcherServlet را ثبت می‌کند. آخر Context در حالت Active قرار می‌گیرد. از این لحظه به بعد است که یک درخواست می‌تواند به کنترلر برسد، اگر Runnerها و پروب هم اجازه بدهند.

اگر سازندهٔ یک `@Bean` استثنا بدهد، هنوز به Runner نرسیده‌اید. سرویس سفارش اصلاً نمونه نشده است. `POST` بعدی به متد `place` نمی‌رسد چون فرآیندی که باید گوش بدهد یا مرده یا هنوز refresh را تمام نکرده. Lazy Initialization با `spring.main.lazy-initialization=true` ساخت Singleton را به اولین استفاده موکول می‌کند.

Startup کوتاه‌تر می‌شود و خطا دیرتر، سر همان درخواست ۴۲، ظاهر می‌شود. موجودی ممکن است تا آن لحظه سالم بماند و پاسخ ۵۰۰ شود. برای Production معمولاً معاملهٔ بدی است، مگر دلیل اندازه‌گیری‌شده داشته باشید. خطا حذف نشده. جابه‌جا شده است.

قلاب‌ها هم زمان دارند. `ApplicationContextInitializer` قبل از refresh است و برای افزودن PropertySource خیلی زود به‌درد می‌خورد. `ApplicationListener` متناسب با رخداد است و برای مشاهده است، نه کار سنگین کسب‌وکار. `ApplicationRunner` بعد از Started و قبل از Ready است.

گرمایش کش یا بررسی اتصال اینجاست. `CommandLineRunner` همان پنجره را با `String[] args` می‌بیند و برای کار یک‌بارهٔ خط فرمان است. اگر Runner استثنا بدهد، Ready منتشر نمی‌شود و Boot برنامه را شکست‌خورده می‌بندد. کار طولانی را به Runner گره نزنید. وگرنه آمادگی عقب می‌افتد و ارکستریتور فرآیند سالم را از چرخش بیرون می‌کشد، در حالی که مقصر یک گرم‌کردن بی‌پایان بوده است.

## ۳.۴ نوع ظرف را Classpath وب انتخاب می‌کند و بستن، پورت را پس می‌دهد

اگر فقط `spring-context` باشد، معمولاً `AnnotationConfigApplicationContext` ساخته می‌شود و پورتی نیست. `POST` اصلاً شنونده ندارد. با `spring-boot-starter-web` ظرف مخصوص Servlet می‌آید و Tomcat داخل refresh شروع می‌شود. WebFlux روی Classpath و بدون MVC ظرف واکنشی می‌سازد.

آن مسیر در [java-reactive](../java-reactive/00-README.md) است. اگر هر دو پشتهٔ وب اشتباهاً حاضر باشند، Boot باید یک نوع را انتخاب کند و در لاگ هشدار بدهد. این انتخاب در `createApplicationContext` است، نه داخل کنترلر سفارش. کنترلر هرگز دعوای دو پشته را حل نمی‌کند.

با SIGTERM، قلاب خاموشی JVM بستن Context را صدا می‌زند. Destroy شدن Beanها، توقف WebServer، و آزاد شدن پورت در همین مسیر است. فصل ۸ و ۱۸ جزئیاتش را دارند. درخواست ۴۲ که وسط بستن رسیده، نباید فرض کند تراکنش باز می‌ماند. `SpringApplication.exit` برای برنامهٔ کوتاه‌عمر کد خروجی فرآیند را از `ExitCodeGenerator`ها جمع می‌کند. فروشگاه بلندعمر معمولاً با سیگنال خاموش می‌شود، نه با این خروج دستی.

## ۳.۵ آزمایش فکری

لاگ می‌گوید پورت ۸۰۸۰ اشغال است و تحلیلگر همان را ترجمه کرده. Environment ساخته شده، Beanها هم شاید ساخته شده باشند، و شکست در شروع سرور داخل refresh است. مشتری اتصال را رد می‌کند. این با نبودن URL پایگاه فرق دارد. آن یکی در آماده‌سازی Environment یا هنگام ساخت DataSource می‌میرد، پیش از شنونده.

اگر لاگ به Ready نرسد و استثنا از سازندهٔ سرویس سفارش باشد، سرور ممکن است لحظه‌ای شروع شده باشد و Boot همه را می‌بندد. فرآیند نیمه‌بالا نمی‌ماند. اگر Ready آمده و `POST /orders` پاسخ ۴۰۴ است، Startup تمام شده و مسیر یا کنترلر غایب است. آن را با شکست `run` یکی نکنید. فصل ۱ همان ۴۰۴ را از health جدا کرده است.

## ۳.۶ جمع‌بندی

`run` Environment را می‌سازد، Context را refresh می‌کند، سرور را بالا می‌آورد، Runnerها را تمام می‌کند، و بعد Ready را اعلام می‌کند. تا این زنجیره برنگردد، سفارش ۴۲ وارد متد دامنه نمی‌شود. استثنای سازندهٔ Bean مال refresh است و استثنای گرم‌کردن مال پنجرهٔ Runner.

فصل بعد داخل مرحلهٔ Environment می‌ماند. ویژگی از کجا می‌آید و کدام منبع برنده است، پیش از آنکه refresh اصلاً DataSource را بسازد.

---

[← قبلی](02-starters-bom-and-classpath-activation.md) | [فهرست](00-README.md) | [بعدی →](04-environment-propertysource-and-precedence.md)
