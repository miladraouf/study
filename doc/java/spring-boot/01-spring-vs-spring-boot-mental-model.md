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

# ۱. Spring در برابر Spring Boot و مدل ذهنی پشته

**هدف یادگیری:** تفاوت Spring Framework و Spring Boot را روی مسیر اجرا ببینید؛ بدانید کدام رفتار از Container، کدام از Auto-Configuration (پیکربندی خودکار) و کدام از کد شماست.

**پیش‌نیاز:** آشنایی روزمره با کلاس جاوا و یک‌بار اجرای پروژهٔ Spring Boot. مدل لایه‌ها در [java-backend](../java-backend/00-README.md) (فصل ۱) پیش‌زمینهٔ مفیدی است.

**خروجی پایان فصل:** برای یک رفتار مشاهده‌شده می‌گویید منبع آن Framework است، Boot است، یا کد دامنه؛ و پشته را از `main` تا Bean روی کاغذ می‌کشید.

---

## ۱.۱ دو لایه که اغلب یکی دیده می‌شوند

Spring Framework یک IoC Container (ظرف وارونگی کنترل) است: Bean را تعریف می‌کند، Dependency (وابستگی) را تزریق می‌کند، و برای وب DispatcherServlet را در اختیار می‌گذارد. بدون Boot هم می‌توان Context ساخت؛ فقط باید خودتان DataSource، Jackson، Tomcat و ده‌ها Bean را ثبت کنید.

Spring Boot روی همان Framework یک Opinionated Setup (راه‌اندازی با پیش‌فرض‌های قوی) می‌گذارد:

1. Classpath را می‌بیند.
2. Auto-Configuration را شرطی فعال می‌کند.
3. Embedded Server (سرور توکار) را بالا می‌آورد.
4. ApplicationContext (بافت برنامه) را تا حالت Ready می‌رساند.

Boot جایگزین IoC نیست. اگر `@Component` را نفهمید، Starter مشکل را حل نمی‌کند.

```text
کد شما (@Service، @RestController)
        │
        ▼
Spring Boot (Starter، Auto-Config، Embedded Server، Actuator)
        │
        ▼
Spring Framework (BeanFactory، MVC، AOP، Environment)
        │
        ▼
JDK + Servlet API + کتابخانه‌های Classpath
```

---

## ۱.۲ همان کار، دو نقطهٔ ورود

نقطهٔ ورود Boot تقریباً همیشه این است:

```java
@SpringBootApplication
public class ShopApplication {
    public static void main(String[] args) {
        SpringApplication.run(ShopApplication.class, args);
    }
}
```

`@SpringBootApplication` سه Annotation را جمع می‌کند:

| Annotation | اثر روی چرخه |
|------------|----------------|
| `@SpringBootConfiguration` | این کلاس خودش یک `@Configuration` است |
| `@EnableAutoConfiguration` | کلاس‌های Auto-Configuration واجد شرط را وارد Context می‌کند |
| `@ComponentScan` | از پکیج همین کلاس به پایین، Stereotypeها را ثبت می‌کند |

معادل ذهنی بدون Boot (ساده‌شده و ناقص برای تولید) این است که خودتان `AnnotationConfigApplicationContext` بسازید، `@Bean`ها را بنویسید و سرور را دستی Start کنید. Boot همین کار را با پیش‌فرض انجام می‌دهد؛ جزئیات `run` در فصل ۳ است.

---

## ۱.۳ سه پرسش قبل از هر تصمیم

قبل از تغییر یک رفتار این سه را جدا کنید:

1. **این رفتار از کد من است، از Auto-Configuration، یا از Starter؟** وجود `spring-boot-starter-web` روی Classpath، Tomcat و Jackson را نامزد فعال‌شدن می‌کند. نوشتن `@Bean DataSource` یعنی شما تصمیم Auto-Config را پس می‌زنید.
2. **این Bean چه Scopeای دارد و کی Destroy می‌شود؟** پیش‌فرض Singleton است و با بستن Context از بین می‌رود (فصل ۸ و ۱۵).
3. **Request الان در کدام لایه است؟** Filter، Interceptor، Controller Advice، یا Controller. مسیر کامل در فصل ۱۲ و ۱۳ است. هویت امنیتی جای دیگری است: [spring-security](../spring-security/00-README.md).

اگر این سه قاطی شوند، «جادوی Boot» بهانه‌ای برای حدس زدن می‌شود.

---

## ۱.۴ چه چیزی داخل Boot نیست

| موضوع | صاحب واقعی | ارجاع |
|--------|------------|--------|
| SQL، Pool، `@Transactional` | JDBC / JPA + Proxy تراکنش | [java-persistence](../java-persistence/00-README.md) |
| Authentication و Authorization | SecurityFilterChain | [spring-security](../spring-security/00-README.md) |
| WebFlux و Event Loop | پشتهٔ Reactive | [java-reactive](../java-reactive/00-README.md) |
| Heap، GC، Thread مدل JVM | HotSpot | [java-internals](../java-internals/00-README.md) |

Boot برای این‌ها Starter و Auto-Config دارد، ولی چرخهٔ حیات آن‌ها در همان مجموعه‌هاست. مثلاً `spring-boot-starter-data-jpa` فقط DataSource و EntityManager را آماده می‌کند؛ Flush و Lazy همچنان مال JPA هستند.

---

## ۱.۵ آزمایش فکری

یک سرویس بالا می‌آید و `/health` پاسخ ۲۰۰ می‌دهد، ولی `GET /orders` خطای ۴۰۴ می‌دهد. محتمل‌ترین لایه‌ها را جدا کنید:

1. Process و پورت (سرور بالا آمده؛ پس Embedded Server زنده است).
2. Controller اسکن نشده (پکیج خارج از `@SpringBootApplication`).
3. Security مسیر را بسته، ولی آن معمولاً ۴۰۱/۴۰۳ است نه ۴۰۴.
4. Mapping اشتباه است؛ DispatcherServlet اصلاً Handler پیدا نکرده.

پاسخ آموزشی: ۴۰۴ یعنی Request به سرور رسیده و HandlerMapping چیزی جور نکرده. اول اسکن پکیج و `@RequestMapping` را ببینید، نه JVM را.

---

## ۱.۶ چک‌لیست

- [ ] می‌توانم بگویم Boot کدام سه کار را روی Framework اضافه می‌کند.
- [ ] `@SpringBootApplication` را به سه Annotation سازنده‌اش تجزیه می‌کنم.
- [ ] برای یک Bean می‌پرسم: کد من، Auto-Config، یا Starter؟
- [ ] می‌دانم داده و امنیت در این مجموعه فقط ارجاع می‌شوند.

---

## ۱.۷ جمع‌بندی

Spring Framework ظرف و مدل برنامه‌نویسی است. Spring Boot راه‌اندازی تکرارشوندهٔ همان ظرف را استاندارد می‌کند. از فصل بعد می‌بینیم Starter و BOM دقیقاً چه چیزی را روی Classpath می‌گذارند و چه چیزی را فقط «نامزد» فعال‌شدن می‌کنند.

---

[فهرست](00-README.md) | [بعدی →](02-starters-bom-and-classpath-activation.md)
