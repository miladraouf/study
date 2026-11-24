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

# ۷. تزریق وابستگی: Constructor، Setter و Field

**هدف یادگیری:** سه سبک Dependency Injection (تزریق وابستگی) را روی مرحلهٔ `populateBean` مقایسه کنید و بدانید وابستگی اجباری کی شکست Startup می‌دهد.

**پیش‌نیاز:** فصل ۶. چرخهٔ کامل Bean در فصل ۸ است. خلاصهٔ IoC در [java-backend](../java-backend/00-README.md) (فصل ۱۳).

**خروجی پایان فصل:** برای یک سرویس، تزریق سازنده می‌نویسید، حلقهٔ وابستگی را تشخیص می‌دهید، و می‌گویید چرا فیلد `@Autowired` در تست ساده `new` تهی می‌ماند.

---

## ۷.۱ تزریق یعنی چه لحظه‌ای

IoC یعنی کلاس، همکارش را `new` نمی‌کند؛ Container می‌سازد و می‌دهد. ترتیب داخل ساخت یک Bean:

```text
instantiate (سازنده)
  → populate (فیلد و Setter)
  → initialize (@PostConstruct و ...)
```

وابستگی سازنده قبل از برگشت شیء حل می‌شود. اگر Bean همکار نباشد، شیء ناقص به Context نمی‌رسد و Startup می‌شکند. این شکست زود و خواناست.

وابستگی فیلد بعد از سازندهٔ بی‌آرگومان تزریق می‌شود. شیء لحظه‌ای وجود دارد که فیلد هنوز null است. اگر سازنده یا initializer فیلد را بخواند، NullPointerException می‌بینید.

---

## ۷.۲ سه سبک

```java
@Service
public class OrderService {
    private final Pricing pricing;
    private final Inventory inventory;

    public OrderService(Pricing pricing, Inventory inventory) {
        this.pricing = pricing;
        this.inventory = inventory;
    }
}
```

از Boot ۲ به بعد، اگر کلاس فقط یک سازنده داشته باشد، `@Autowired` لازم نیست. چند سازنده یعنی باید یکی را `@Autowired` کنید.

| سبک | لحظه | اجباری بودن | قابلیت `final` | تست با `new` |
|-----|------|-------------|----------------|--------------|
| Constructor | قبل از اتمام ساخت | پیش‌فرض اجباری | بله | آسان |
| Setter | populate | با `@Autowired(required=false)` اختیاری | خیر | متوسط |
| Field | populate | پیش‌فرض اجباری | خیر | بدون Container شکست می‌خورد |

Setter برای وابستگی اختیاری یا چرخهٔ نادر چارچوب مناسب است، نه برای هر همکار اجباری.

تزریق فیلد در کد تولید پنهان می‌کند که شیء بدون Container قابل ساختن سالم نیست. ابزار تست مجبور می‌شود Reflection کند.

---

## ۷.۳ حلقهٔ وابستگی

A در سازنده به B نیاز دارد و B در سازنده به A. Container نمی‌تواند هیچ‌کدام را تمام کند چون هر دو منتظر شیء کامل دیگری‌اند. Boot ۳ این حلقه را به‌طور پیش‌فرض رد می‌کند.

```text
OrderService سازنده → PaymentService
PaymentService سازنده → OrderService
        ↓
BeanCurrentlyInCreationException
```

راه‌های درست، به ترتیب ترجیح:

1. شکستن طراحی: استخراج همکار سوم که هر دو به آن وابسته‌اند نه به هم.
2. تزریق `ObjectProvider<PaymentService>` تا گرفتن Bean به بعد از ساخت موکول شود.
3. فقط در مهاجرت موقت: `spring.main.allow-circular-references=true`. این پرچم طراحی بد را زنده نگه می‌دارد.

Setter حلقه را «کار می‌کند» چون شیء نیمه‌ساخته زودتر در Cache تک‌نمونه قرار می‌گیرد و طرف دیگر ارجاع ناتمام می‌گیرد. این رفتار منبع باگ‌های مقداردهی اولیه است.

---

## ۷.۴ چند Bean از یک نوع

اگر دو `Pricing` باشد، سازنده بدون راهنما می‌شکند: `NoUniqueBeanDefinitionException`.

```java
public OrderService(@Qualifier("standardPricing") Pricing pricing) { }
```

`@Primary` یکی را پیش‌فرض می‌کند. Qualifier صریح در مرزهای مهم خواناتر از Primary پنهان است. نام پارامتر سازنده اگر با نام Bean یکی باشد و پارامتر `-parameters` کامپایلر روشن باشد، گاهی به‌عنوان نام Qualifier عمل می‌کند. به این رفتار تکیه نکنید مگر تیم فلگ کامپایلر را تضمین کند.

---

## ۷.۵ `@Bean` و پارامتر متد

```java
@Configuration
class ShopConfig {
    @Bean
    OrderService orderService(Pricing pricing, Inventory inventory) {
        return new OrderService(pricing, inventory);
    }
}
```

پارامترهای `@Bean` همان تزریق سازنده‌اند، فقط Container قبل از صدازدن متد آن‌ها را حل می‌کند. داخل بدنه دوباره `new Pricing()` نکنید؛ وگرنه دو نمونه خواهید داشت: یکی داخل Context و یکی خارج از چرخهٔ Destroy و AOP.

متد `@Bean` روی کلاس `@Configuration` (کامل، نه Lite) از طریق CGLIB پروکسی می‌شود تا فراخوانی `otherBean()` داخل همین کلاس همان Singleton را برگرداند. اگر کلاس فقط `@Component` باشد و متد `@Bean` داشته باشید، این تضمین ضعیف‌تر است. برای تعریف Bean، `@Configuration` را جدی بگیرید.

---

## ۷.۶ دام‌ها

- **`new OrderService(...)` داخل Controller.** آن نمونه Bean نیست؛ `@Transactional` و `@PreAuthorize` روی آن اعمال نمی‌شود چون پروکسی Container دورش نیست (فصل ۱۹ و [java-persistence](../java-persistence/00-README.md)).
- **وابستگی به پیاده‌سازی مشخص به‌جای Interface.** تست و جایگزینی Auto-Config سخت می‌شود. جایی که یک پیاده‌سازی بیشتر نیست، کلاس مشخص عیب نیست.
- **گرفتن `ApplicationContext` برای `getBean` پراکنده.** این Service Locator است و ترتیب ساخت را از امضای سازنده پنهان می‌کند. فقط در نقطهٔ یکپارچه‌سازی چارچوب قابل دفاع است.

---

## ۷.۷ چک‌لیست

- [ ] وابستگی اجباری را در سازنده و به‌صورت `final` می‌گیرم.
- [ ] می‌دانم فیلد `@Autowired` هنگام اجرای سازنده هنوز پر نشده است.
- [ ] حلقهٔ سازنده را با پرچم سراسری درمان نمی‌کنم.
- [ ] برای چند Bean هم‌نوع از `@Qualifier` یا `@Primary` استفاده می‌کنم.

---

## ۷.۸ جمع‌بندی

تزریق سازنده شکست را به Startup می‌آورد و شیء را کامل تحویل می‌دهد. فصل بعد همان شیء را از Construct تا Destroy قدم‌به‌قدم دنبال می‌کند.

---

[← قبلی](06-project-structure-and-everyday-conventions.md) | [فهرست](00-README.md) | [بعدی →](08-bean-lifecycle-construct-to-destroy.md)
