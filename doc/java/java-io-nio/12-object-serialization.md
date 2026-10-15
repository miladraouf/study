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

# ۱۲. Serialization با Object Stream

**هدف یادگیری:** مدل Serialization پیش‌فرض جاوا را بفهمید (`Serializable`، `serialVersionUID`، `ObjectOutputStream`/`ObjectInputStream`)، نقش `transient` و متدهای سفارشی را بدانید، و خطرات امنیتی Deserialization را در سطح مفهومی بشناسید.

**پیش‌نیاز:** [فصل ۱۱ — DataInput/DataOutput](11-datainput-dataoutput-and-binary.md)؛ آشنایی با کلاس و Interface.

**خروجی پایان فصل:** یک Object ساده را Serialize/Deserialize می‌کنید؛ می‌دانید چه وقت `serialVersionUID` لازم است؛ و می‌توانید بگویید چرا برای API عمومی معمولاً JSON یا Protobuf بهتر از Java Serialization است.

---

## ۱۲.۱ Serializable چیست؟

`java.io.Serializable` یک Marker Interface است: می‌گوید «این نوع اجازه دارد توسط سازوکار پیش‌فرض Serialization جاوا به جریان بایت تبدیل شود». فیلدهای غیر`static` و غیر`transient` به‌صورت پیش‌فرض نوشته می‌شوند (با قواعد Inheritance و Referenced Objectها).

```java
public final class UserProfile implements Serializable {
    @Serial
    private static final long serialVersionUID = 1L;

    private final String name;
    private final int age;
    private transient String passwordHash; // Serialize نمی‌شود

    public UserProfile(String name, int age, String passwordHash) {
        this.name = name;
        this.age = age;
        this.passwordHash = passwordHash;
    }
}
```

اگر کلاس `Serializable` نباشد و سعی کنید بنویسید → `NotSerializableException` (گاهی از فیلد تو در تو).

## ۱۲.۲ serialVersionUID

موقع Deserialize، JVM سازگاری Stream با کلاس فعلی را با یک شماره نسخهٔ سریال چک می‌کند. اگر `serialVersionUID` صریح ننویسید، کامپایلر/ابزار یک مقدار پیش‌فرض بر اساس ساختار کلاس می‌سازد — هر تغییر کوچک فیلد ممکن است UID را عوض کند و Deserialize قدیمی fail شود.

قانون عملی:

- برای هر کلاس `Serializable` که روی دیسک یا شبکه نگه می‌دارید، **UID صریح** بگذارید.
- با تغییر ناسازگار Schema، UID را عمداً عوض کنید یا مهاجرت داده طراحی کنید.

## ۱۲.۳ ObjectOutputStream و ObjectInputStream

```java
Path path = Path.of("profile.ser");

UserProfile original = new UserProfile("Mina", 30, "secret");
try (ObjectOutputStream out = new ObjectOutputStream(
        new BufferedOutputStream(Files.newOutputStream(path)))) {
    out.writeObject(original);
}

try (ObjectInputStream in = new ObjectInputStream(
        new BufferedInputStream(Files.newInputStream(path)))) {
    UserProfile restored = (UserProfile) in.readObject();
    // passwordHash بعد از Deserialize معمولاً null است (transient)
}
```

گراف Object (ارجاع‌های تودرتو، لیست، حلقهٔ ارجاع) توسط مکانیزم Handle مدیریت می‌شود؛ یک نمونهٔ مشترک دو بار به‌صورت کامل نوشته نمی‌شود.

`readObject` ممکن است `ClassNotFoundException` هم بدهد — کلاس باید روی Classpath باشد.

## ۱۲.۴ transient و وضعیت موقت

فیلدهای `transient` در Serialization پیش‌فرض نوشته نمی‌شوند: پسورد، Cache، Socket، Thread، یا هر چیزی که بعد از Load باید دوباره ساخته شود.

بعد از Deserialize می‌توانید با متدهای خصوصی سفارشی مقداردهی کنید (بخش بعد) یا Lazy Init در Getter.

## ۱۲.۵ writeObject / readObject سفارشی

برای کنترل دقیق Layout یا اعتبارسنجی:

```java
public final class Account implements Serializable {
    @Serial
    private static final long serialVersionUID = 1L;

    private String id;
    private BigDecimal balance;

    @Serial
    private void writeObject(ObjectOutputStream out) throws IOException {
        out.defaultWriteObject();
        // فیلدهای اضافهٔ دستی در صورت نیاز
    }

    @Serial
    private void readObject(ObjectInputStream in)
            throws IOException, ClassNotFoundException {
        in.defaultReadObject();
        if (id == null || balance == null || balance.signum() < 0) {
            throw new InvalidObjectException("corrupt account");
        }
    }
}
```

متدهای `writeReplace` / `readResolve` برای Proxy یا Singleton Pattern در Serialization پیشرفته‌تر به کار می‌روند — اینجا فقط بدانید وجود دارند.

## ۱۲.۶ Externalizable (اشاره)

`Externalizable` کنترل کامل بایت‌ها را به `writeExternal` / `readExternal` می‌دهد؛ سازندهٔ بدون‌آرگومان لازم است. انعطاف بیشتر، مسئولیت بیشتر، و سازگاری سخت‌تر. برای اکثر پروژه‌ها یا Schema صریح (`Data*` / Protobuf) یا Serialization پیش‌فرض با دقت کافی است — نه لزوماً Externalizable.

```java
public final class Point implements Externalizable {
    private int x, y;

    public Point() {} // لازم برای Externalizable

    @Override
    public void writeExternal(ObjectOutput out) throws IOException {
        out.writeInt(x);
        out.writeInt(y);
    }

    @Override
    public void readExternal(ObjectInput in) throws IOException {
        x = in.readInt();
        y = in.readInt();
    }
}
```

## ۱۲.۷ ریسک امنیتی Deserialization (سطح بالا)

Deserialization از منبع **غیرقابل‌اعتماد** یکی از کلاس‌های خطرناک آسیب‌پذیری در اکوسیستم جاوا بوده است: جریان بایت می‌تواند باعث ساخته شدن گراف Objectهایی شود که در Static Initializer یا متدهای خاص، رفتار ناخواسته دارند (مفهوماً «اجرای منطق هنگام بازسازی Object»).

اصول دفاعی (بدون جزئیات Exploit):

- هرگز بایت Serializeشده از کاربر، اینترنت باز، یا صف پیام تأییدنشده را مستقیم `readObject` نکنید.
- اگر مجبورید، از فیلتر Deserialization (از جاوا ۹ به بعد `ObjectInputFilter`) برای محدود کردن کلاس‌های مجاز استفاده کنید.
- ترجیح: فرمت‌های داده‌ای بدون کد اجرایی همراه — JSON، CBOR، Protobuf — با Schema و Validation.
- Serialization جاوا بیشتر برای Cache داخلی، Session در محیط کنترل‌شده، یا Persistence کوتاه‌عمر هم‌نسخه مناسب است — نه قرارداد عمومی API.

> این فصل عمداً Payload یا زنجیرهٔ حمله ارائه نمی‌دهد. هدف فقط آگاهی برای انتخاب معماری امن است.

## ۱۲.۸ چه وقت از Java Serialization استفاده نکنیم؟

| نیاز | پیشنهاد |
|------|---------|
| API عمومی REST/gRPC | JSON / Protobuf |
| ذخیرهٔ بلندمدت بین نسخه‌ها | Schema نسخه‌دار صریح |
| تبادل بین زبان‌ها | فرمت زبان‌خنثی |
| داده از کاربر | هرگز Object Stream خام |
| Cache درون‌فرایندی هم‌نسخه | گاهی Serialization قابل قبول است |

جاوا Serialization: سریع برای نمونهٔ اولیه، شکننده برای تکامل Schema، و از نظر امنیتی حساس.

## ۱۲.۹ دام‌های رایج

- فراموش کردن `serialVersionUID` و شکستن سازگاری با یک Refactor بی‌گناه.
- Serialize کردن چیزی که نباید (رمز، Handle بومی، Thread).
- فرض اینکه بعد از Deserialize، Invariant سازنده دوباره اجرا شده — سازندهٔ معمولی ممکن است صدا زده نشود؛ اعتبارسنجی در `readObject` مهم است.
- استفاده از `.ser` به‌عنوان فرمت تبادل تیمی بدون مستند Schema.
- نادیده گرفتن هشدار امنیتی در Code Review وقتی `ObjectInputStream` روی ورودی خارجی است.

---

**قبلی:** [۱۱. DataInput / DataOutput و فرمت باینری](11-datainput-dataoutput-and-binary.md)  
**بعدی:** [۱۳. RandomAccessFile و دسترسی موقعیتی](13-random-access-file.md)
