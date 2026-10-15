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

# ۸. مختصات و هویت پروژه در POM

**هدف یادگیری:** Artifact را با مختصات یکتا بشناسید و فیلدهایی را که هویت‌اند از فیلدهایی که فقط ساخت را تنظیم می‌کنند جدا کنید.

**پیش‌نیاز:** [فصل ۷](07-install-jdk-wrapper-and-first-project.md)

**خروجی پایان فصل:** برای یک وابستگی و برای خود پروژه، `groupId` و `artifactId` و `version` و در صورت وجود `classifier` را بخوانید و مسیر تقریبی داخل مخزن را بگویید.

---

## ۸.۱ مختصات، نام فایل روی دسکتاپ نیست

Maven هر Artifact را با مختصات (Coordinates) پیدا می‌کند:

| جزء | نقش | مثال |
|---|---|---|
| `groupId` | خانواده یا سازمان | `com.example.billing` |
| `artifactId` | نام این مصنوع در آن خانواده | `billing-core` |
| `version` | نسخهٔ منتشرشده | `1.4.2` |
| `packaging` یا `type` | شکل فایل | `jar`، `pom`، `war` |
| `classifier` | گونهٔ اضافه از همان ساخت | `sources`، `javadoc` |

هویت روزمره سه‌تایی است: `groupId:artifactId:version`. نوع پیش‌فرض `jar` است. Classifier وقتی لازم است که از یک نسخه چند فایل داشته باشید: خود JAR، JAR سورس، JAR جاوا‌داک.

تغییر `artifactId` یعنی Artifact دیگری. مخزن قبلی آن را به نام جدید پیدا نمی‌کند. تغییر `version` یعنی انتشار تازه. جزئیات Snapshot در [فصل ۲۲](22-publishing-snapshots-and-releases.md).

## ۸.۲ نام فایل خروجی

برای نسخهٔ معمولی، نام JAR چیزی شبیه این است:

```text
billing-core-1.4.2.jar
```

الگو تقریباً `artifactId-version[-classifier].packaging` است. `groupId` داخل نام فایل نیست؛ داخل **مسیر** مخزن است:

```text
com/example/billing/billing-core/1.4.2/billing-core-1.4.2.jar
```

به همین دلیل دو گروه مختلف می‌توانند `artifactId` یکسان داشته باشند. تشخیص فقط با نام JAR روی دیسک ناقص است.

## ۸.۳ `groupId` از والد ارث می‌رسد

در پروژهٔ چندماژوله اغلب فرزند `groupId` و `version` را نمی‌نویسد و از والد می‌گیرد. این یعنی فایل `pom.xml` فرزند به‌تنهایی هویت کامل را نشان نمی‌دهد تا POM مؤثر ساخته شود. اگر فقط با چشم فرزند را می‌خوانید، ممکن است نسخه را «خالی» ببینید در حالی که Build نسخه دارد. [فصل ۱۴](14-effective-pom-inheritance-and-super-pom.md) و [فصل ۱۵](15-multi-module-and-reactor.md).

## ۸.۴ packaging نوع ساخت است

| packaging | معنی برای Build |
|---|---|
| `jar` | خروجی JAR؛ پیش‌فرض |
| `war` | بستهٔ وب با چیدمان `WEB-INF` |
| `pom` | خود این پروژه Artifact کدی نیست؛ والد یا مجتمع‌کننده یا BOM است |
| `maven-plugin` | این پروژه یک Plugin برای Maven است |

`packaging` تعیین می‌کند کدام Goalها به‌صورت پیش‌فرض به فازها وصل شوند. پروژهٔ `pom` فاز `compile` به معنی ترجمهٔ `src/main/java` ندارد، چون سورس اصلی جزو قرارداد این نوع نیست. اگر کد را آنجا بگذارید و packaging را `pom` بگذارید، تعجب می‌کنید که کلاسی ساخته نشده.

Maven ۴ نوع `bom` را هم برای صورتحساب وابستگی جدا از والد اضافه کرده است. در خط ۳٫۹ مردم BOM را با `packaging` برابر `pom` منتشر می‌کنند. [فصل ۱۷](17-versions-bom-and-dependency-management.md).

## ۸.۵ نسخه‌ای که می‌سازید و نسخه‌ای که مصرف می‌کنید

در POM دو جای «نسخه» هست که باید با چشم جدا شوند:

- نسخهٔ **همین** پروژه: `<version>` بالای POM.
- نسخهٔ **وابستگی‌ها:** داخل `<dependencies>`.

بالا بردن نسخهٔ JUnit، نسخهٔ محصول شما را عوض نمی‌کند. بالا بردن `<version>` محصول، بدون ساخت و انتشار مجدد، مصرف‌کننده‌ها را عوض نمی‌کند. آن‌ها هنوز نسخهٔ قبلی را از مخزن Resolve می‌کنند.

## ۸.۶ Snapshot یک قرارداد مخزن است نه فقط یک رشته

نسخه‌ای که با `-SNAPSHOT` تمام شود، مثلاً `1.5.0-SNAPSHOT`، یعنی «هنوز منتشرِ ثابت نیست». مخزن اجازه دارد به‌جای آن، ساخت‌های تازه‌تر همان مختصات را بدهد. نسخهٔ بدون این پسوند باید تغییرناپذیر بماند: همان مختصات، همان بایت‌ها. اگر Release را با همان شماره دوباره و با محتوای دیگر آپلود کنید، مصرف‌کننده‌هایی که فایل را کش کرده‌اند با شما اختلاف پیدا می‌کنند. قواعد در [فصل ۲۲](22-publishing-snapshots-and-releases.md).

## ۸.۷ فیلدهایی که هویت نیستند

این‌ها در POM مهم‌اند ولی مختصات مخزن نیستند:

- `name` و `description` و `url` برای انسان و سایت پروژه؛
- `properties` برای مقدارهای قابل‌رجوع با `${...}`؛
- `dependencies` برای ساخت؛
- `build` و `plugins` برای نحوهٔ ساخت.

دو پروژه می‌توانند وابستگی یکسان داشته باشند و Artifactهای متفاوت باشند، چون مختصات خودشان فرق دارد. برعکس، عوض کردن فقط `name` هیچ مسیر تازه‌ای در مخزن نمی‌سازد.

## ۸.۸ تمرین

از یک POM واقعی این‌ها را بنویسید:

1. مختصات خود پروژه.
2. مختصات سه وابستگی مستقیم.
3. حدس مسیر فایل یکی از آن‌ها زیر `.m2/repository`.
4. آیا نسخهٔ خود پروژه `SNAPSHOT` است یا Release.

اگر حدس مسیر را با واقعیت پوشه مقایسه کنید، مخزن از حالت جعبهٔ سیاه خارج می‌شود. [فصل ۱۲](12-repositories-local-central-install-deploy.md).

---

**قبلی:** [۷. نصب و اولین پروژه](07-install-jdk-wrapper-and-first-project.md)  
**بعدی:** [۹. چیدمان پوشه‌ها](09-standard-directory-layout.md)
