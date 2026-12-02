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

**خروجی پایان فصل:** برای کلاینت موجودی می‌گویید سازنده چه کاری نباید بکند، `@PostConstruct` کی همکار را می‌بیند، و چرا `kill -9` موجودی باز را نمی‌بندد.

---

## ۸.۱ تعریف شیء نیست و نمونه داخل refresh ساخته می‌شود

قبل از هر شیء، BeanDefinition هست. نام، کلاس، Scope، و وابستگی‌ها. Component Scan و `@Bean` و Auto-Configuration فقط تعریف را ثبت می‌کنند. ساخت نمونهٔ Singleton غیر Lazy داخل `refresh` است. فصل ۳ همان refresh را در مسیر `run` گذاشت. تا این ساخت تمام نشود، مشتری ۴۲ سرویس زنده ندارد.

مسیر عملی این است. اول نمونه‌سازی با سازنده. بعد پر کردن ویژگی‌ها، همان تزریق فیلد و Setter فصل ۷. بعد رابط‌های Aware، مثل نام Bean و خود Context.

بعد `postProcessBeforeInitialization`. بعد `@PostConstruct` یا `InitializingBean.afterPropertiesSet`. بعد `postProcessAfterInitialization`، که اغلب پروکسی را همین‌جا می‌سازد. سپس Bean آمادهٔ استفاده است.

در خاموشی، `@PreDestroy` یا `DisposableBean.destroy` می‌آید و Bean از Context حذف می‌شود. ترتیب دقیق Awareها با نسخه جابه‌جا می‌شود. قرارداد عملی ثابت است. تا پیش از `@PostConstruct` فرض نکنید Context کامل را دیده‌اید. تا بعد از پس‌پردازش پایانی فرض نکنید شیء داخل ظرف همان شیء خام شماست. ممکن است پروکسی باشد و فراخوانی روی `this` از آن رد نشود.

## ۸.۲ قلاب بعد از تزریق است و سازنده هنوز جای شبکه نیست

`@PostConstruct` بعد از تزریق است. خواندن فیلد `final` امن است و فراخوانی همکار مجاز، چون این Bean ثبت شده است. استثنا از این متد یعنی شکست Startup برای همان Bean. فرآیند به Ready نمی‌رسد و سفارش پذیرفته نمی‌شود.

`InitializingBean` همان نقش را با وابستگی به API اسپرینگ دارد. برای دامنه Annotation کافی است. برای زیرساخت کتابخانه، رابط صریح‌تر است چون به اسکن Annotation وابسته نیست.

سازنده فقط چک آرگومان و انتساب `final` را برمی‌دارد. تماس شبکه و خواندن Bean دیگری که هنوز ساخته نشده مال اینجاست نه. `@PostConstruct` برای بررسی پیکربندی و ثبت‌نام سبک است، نه حلقهٔ بی‌پایان و نه انتظار برای سرویس بیرونی بدون مهلت. `ApplicationRunner` گرمایش را بعد از آماده شدن کل Context انجام می‌دهد و مال هر درخواست نیست. `@PreDestroy` منبع متعلق به همین Bean را می‌بندد، نه یک تراکنش طولانی که خاموشی را قفل کند.

اگر ساختن کلاینت HTTP ممکن است بشکند، شکست در `@PostConstruct` یا در متد کارخانهٔ `@Bean` هنوز Startup را متوقف می‌کند، ولی شیء نیمه‌ساخته کمتر در فیلدها می‌ماند. `SmartLifecycle.start` بعد از آماده شدن Context است و با `phase` ترتیب می‌گیرد. کامپوننتی که باید بعد از DataSource بالا بیاید از فاز استفاده می‌کند، نه از شانس ترتیب نام Bean. وگرنه موجودی پیش از استخر اتصال گرم می‌شود و اولین `POST` خطای اتصال می‌بیند در حالی که health شاید سبز شده باشد.

## ۸.۳ فقط مالک ظرف Destroy را صدا می‌زند و پروکسی بعد از init سر جایش می‌نشیند

`@PreDestroy` وقتی صدا زده می‌شود که ظرف خودش Bean را ببندد. `context.close`، توقف برنامه، یا تمام شدن Scope درخواست در فصل ۱۵. شیئی که با `new` ساخته‌اید این قلاب را نمی‌گیرد. Prototype هم پیش‌فرض Destroy را دنبال نمی‌کند، چون مالک نمونه شما هستید، مگر Callback جدا ثبت کنید. `kill -9` قلاب JVM را اجرا نمی‌کند. کلاینت HTTP باز می‌ماند تا خود سیستم‌عامل سوکت را جمع کند.

در خاموشی عادی، Context اول پذیرش ترافیک را متوقف می‌کند. خاموشی آرام در فصل ۱۸ است. بعد Beanها را معکوس ترتیب ساخت می‌بندد. اگر `@PreDestroy` قفل بگیرد، توقف Pod طول می‌کشد و در نهایت SIGKILL می‌آید. سفارش ۴۲ که وسط این پنجره رسیده نباید فرض کند تراکنش تا آخر commit می‌شود.

هر BeanPostProcessor تقریباً همهٔ Beanها را لمس می‌کند. `AutowiredAnnotationBeanPostProcessor` تزریق را کامل می‌کند. `AnnotationAwareAspectJAutoProxyCreator` بعد از init پروکسی می‌سازد و همان را به‌جای شیء خام در کش Singleton می‌گذارد. همکار را اگر در سازنده یا `@PostConstruct` بگیرید و او قبلاً پروکسی شده باشد، پروکسی است.

فراخوانی روی `this` داخل خود کلاس هرگز از پروکسی رد نمی‌شود. این نکته در `@Transactional` حیاتی است و مجموعهٔ [java-persistence](../java-persistence/00-README.md) آن را باز می‌کند. BeanPostProcessor نباید به Bean معمولی زود وابسته باشد. ترتیب کارخانه به‌هم می‌ریزد و هشدار early reference می‌آید.

اگر لاگ سازنده هست و لاگ `@PostConstruct` نیست و برنامه مرده، بین populate و init بگردید. محتمل است استثنای تزریق، یک پس‌پردازش پیش از init، یا شکست در Aware. اگر سازنده هم در لاگ نیست، مشکل در نمونه‌سازی است. استثنای خود سازنده یا نبود همکار. این تفکیک از خواندن تصادفی پشته مؤثرتر است.

## ۸.۴ جمع‌بندی

BeanDefinition شیء نیست. شیء سرویس موجودی در refresh ساخته می‌شود، بعد از init قابل استفاده است، و فقط با بستن مالک ظرف تمیز جمع می‌شود. کار شبکه در سازنده شیء نیمه‌ساخته می‌سازد. پروکسی اغلب بعد از init جای خام را می‌گیرد.

فصل بعد از همین Bean آماده، مسیر Mapping کنترلر را شروع می‌کند تا `POST /orders` به متد درست برسد، نه به ۴۰۴.

---

[← قبلی](07-dependency-injection-styles.md) | [فهرست](00-README.md) | [بعدی →](09-rest-controllers-mapping-and-binding.md)
