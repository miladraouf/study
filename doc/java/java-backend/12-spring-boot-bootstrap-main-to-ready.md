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

# ۱۲. Spring Boot Bootstrap: از main تا Ready

**هدف یادگیری:** مسیر دقیق از `public static void main` تا حالت Ready را ببینید؛ Auto-Configuration و ApplicationContext را در چرخهٔ Startup جای دهید.

**پیش‌نیاز:** فصل‌های ۹ و ۱۱. عمق کامل → [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** مراحل `SpringApplication.run` را نام می‌برید و می‌گویید سرور HTTP کی شروع به گوش‌دادن می‌کند.

---

## ۱۲.۱ نقطهٔ ورود

```java
@SpringBootApplication
public class PaymentApp {
    public static void main(String[] args) {
        SpringApplication.run(PaymentApp.class, args);
    }
}
```

`@SpringBootApplication` ترکیب `@Configuration` + `@EnableAutoConfiguration` + `@ComponentScan` است.

---

## ۱۲.۲ چرخهٔ Bootstrap (خلاصهٔ اجرایی)

```text
1. ساخت SpringApplication
2. آماده‌سازی Environment (PropertySource، Profile)
3. چاپ Banner (اختیاری)
4. ایجاد ApplicationContext مناسب (Servlet یا Reactive)
5. بارگذاری BeanDefinition + Auto-Configuration شرطی
6. Refresh Context → instantiate/inject Singletonها
7. شروع Embedded Server (اگر وب)
8. ApplicationStarted / ApplicationReady Event
```

تا قبل از Ready، Request گرفتن معمولاً معنا ندارد (مگر ترفندهای خاص).

---

## ۱۲.۳ Auto-Configuration یعنی چه؟

Boot روی Classpath نگاه می‌کند: اگر `DataSource` و Driver هست، DataSource Auto-Config ممکن است فعال شود؛ اگر کلاس نیست، خیر. شرط‌ها با `@ConditionalOn*` بیان می‌شوند.

چرخهٔ تصمیم:

```text
classpath + Property + نبودن Bean کاربر
  → Auto-Config کلاس را وارد Context می‌کند
  → Beanهای پیش‌فرض ساخته می‌شوند
```

پس «جادو» در واقع **ثبت شرطی BeanDefinition** است.

---

## ۱۲.۴ شکست Bootstrap

اگر Beanی لازم ساخته نشود یا Property اجباری نباشد:

- Context Refresh شکست می‌خورد
- Process خارج می‌شود (exit code غیرصفر)
- هیچ Readyای رخ نمی‌دهد

خواندن اولین `Caused by` در Stack مهم است ([exceptions](../exceptions/00-README.md)).

---

## ۱۲.۵ جمع‌بندی

Bootstrap یک چرخهٔ یک‌باره است؛ Request چرخهٔ تکرارشونده. فصل بعد روی عمر Beanها داخل Context تمرکز می‌کند.

---

[← قبلی](11-servlet-container-and-filter-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](13-ioc-and-bean-lifecycle.md)
