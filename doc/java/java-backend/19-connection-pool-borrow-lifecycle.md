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

# ۱۹. Connection Pool و چرخهٔ امانت اتصال

**هدف یادگیری:** بفهمید Connection Pool (استخر اتصال) چرا وجود دارد؛ Borrow/Return چیست؛ و Leak چطور سرویس را خفه می‌کند.

**پیش‌نیاز:** فصل ۱۸. Sizing → [backend-capacity](../../architecture/backend-capacity/00-README.md). عمق Hikari → [java-persistence](../java-persistence/00-README.md).

**خروجی پایان فصل:** می‌گویید چرا `getConnection` بدون `close` زیر بار Timeout می‌دهد.

---

## ۱۹.۱ چرا Pool؟

باز کردن TCP+احراز هویت DB گران است. Pool تعدادی Connection واقعی نگه می‌دارد و به درخواست‌ها **امانت** می‌دهد.

```text
Request نیاز به DB دارد
  → pool.borrow()  // ممکن است منتظر بماند
  → کار SQL
  → connection.close() روی Proxy → return به Pool
```

---

## ۱۹.۲ چرخهٔ امانت

| حالت | معنی |
|------|------|
| Idle در Pool | آمادهٔ امانت |
| Active / Borrowed | در دست یک واحد کار |
| Evicted | به خاطر اعتبارسنجی/زمان از بین رفته |
| Leak مشکوک | بیش از حد طولانی Borrow شده |

HikariCP در Boot پیش‌فرض رایج است؛ `maximumPoolSize` سقف امانت هم‌زمان است نه «هرچه بیشتر بهتر».

---

## ۱۹.۳ رابطه با Threadها

اگر ۱۰۰ Thread درخواست داشته باشید و Pool=۱۰، نوداده‌ای‌ها روی Borrow صف می‌کشند. Transaction طولانی = امانت طولانی = گرسنگی دیگران.

قانون ذهنی: عمر امانت ≈ عمر واحد کار DB؛ I/O خارجی را وسط Transaction باز نگذارید.

---

## ۱۹.۴ علائم Leak

- `Connection is not available` / timeout Borrow
- تعداد Active در متریک به سقف چسبیده
- بعد از ترافیک، Idle برنمی‌گردد

علت رایج: فراموش `close`، Exception قبل از Return، نگه داشتن Connection در فیلد.

---

## ۱۹.۵ جمع‌بندی

Pool منبع محدود اشتراکی است. فصل بعد مرز Transaction را روی همین Connection می‌گذارد.

---

[← قبلی](18-raw-jdbc-connection-statement-resultset.md) | [فهرست](00-README.md) | [بعدی →](20-transactions-boundary-propagation-commit-rollback.md)
