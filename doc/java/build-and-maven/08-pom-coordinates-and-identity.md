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

**هدف یادگیری:** آرتیفکت را با مختصات یکتا بشناسید و فیلدهایی را که هویت‌اند از فیلدهایی که فقط ساخت را تنظیم می‌کنند جدا کنید.

**پیش‌نیاز:** [فصل ۷](07-install-jdk-wrapper-and-first-project.md)

**خروجی پایان فصل:** برای یک وابستگی و برای خود پروژه، groupId و artifactId و version و در صورت وجود classifier را بخوانید و مسیر تقریبی داخل مخزن را بگویید.

---

## ۸.۱ مختصات نام فایل روی میز نیست

میون هر آرتیفکت را با مختصات پیدا می‌کند. groupId خانواده یا سازمان مثل com.example.billing. artifactId نام این مصنوع در آن خانواده مثل billing-core. version نسخهٔ منتشرشده مثل ۱.۴.۲. packaging یا type شکل فایل jar یا pom یا war. classifier گونهٔ اضافه از همان ساخت مثل sources یا javadoc. هویت روزمره سه‌تایی groupId:artifactId:version است. نوع پیش‌فرض jar است. classifier وقتی لازم است که از یک نسخه چند فایل داشته باشید. تغییر artifactId یعنی آرتیفکت دیگری. مخزن قبلی آن را به نام جدید پیدا نمی‌کند. تغییر version یعنی انتشار تازه. جزئیات Snapshot در [فصل ۲۲](22-publishing-snapshots-and-releases.md). نام JAR چیزی شبیه billing-core-1.4.2.jar است. الگو تقریباً artifactId-version و اختیاری classifier و packaging. groupId داخل نام فایل نیست داخل مسیر مخزن است. com/example/billing/billing-core/1.4.2/... به همین دلیل دو گروه مختلف می‌توانند artifactId یکسان داشته باشند. تشخیص فقط با نام JAR روی دیسک ناقص است. ماژول هستهٔ صورتحساب فروشگاه را این‌طور در مخزن شرکت پیدا می‌کنید نه با جست‌وجوی نام فایل روی میز.

در پروژهٔ چندماژوله اغلب فرزند groupId و version را نمی‌نویسد و از والد می‌گیرد. فایل pom فرزند به‌تنهایی هویت کامل را نشان نمی‌دهد تا POM مؤثر ساخته شود. اگر فقط با چشم فرزند را می‌خوانید ممکن است نسخه را خالی ببینید در حالی که ساخت نسخه دارد. [فصل ۱۴](14-effective-pom-inheritance-and-super-pom.md) و [فصل ۱۵](15-multi-module-and-reactor.md). packaging نوع ساخت است. jar خروجی JAR پیش‌فرض. war بستهٔ وب با WEB-INF. pom خود این پروژه آرتیفکت کدی نیست والد یا مجتمع‌کننده یا BOM است. maven-plugin این پروژه یک افزونه برای میون است. packaging تعیین می‌کند کدام Goalها به‌صورت پیش‌فرض به فازها وصل شوند. پروژهٔ pom فاز compile به معنی ترجمهٔ src/main/java ندارد. اگر کد را آنجا بگذارید و packaging را pom بگذارید تعجب می‌کنید که کلاسی ساخته نشده. میون ۴ نوع bom را هم برای صورتحساب وابستگی جدا از والد اضافه کرده. در خط ۳.۹ مردم BOM را با packaging برابر pom منتشر می‌کنند. [فصل ۱۷](17-versions-bom-and-dependency-management.md).

## ۸.۲ نسخهٔ محصول را با نسخهٔ وابستگی قاطی نکنید

در POM دو جای نسخه هست. نسخهٔ همین پروژه بالای POM. نسخهٔ وابستگی‌ها داخل dependencies. بالا بردن نسخهٔ JUnit نسخهٔ محصول شما را عوض نمی‌کند. بالا بردن version محصول بدون ساخت و انتشار مجدد مصرف‌کننده‌ها را عوض نمی‌کند. آن‌ها هنوز نسخهٔ قبلی را از مخزن Resolve می‌کنند. نسخه‌ای که با SNAPSHOT تمام شود مثل ۱.۵.۰-SNAPSHOT یعنی هنوز منتشر ثابت نیست. مخزن اجازه دارد به‌جای آن ساخت‌های تازه‌تر همان مختصات را بدهد. نسخهٔ بدون این پسوند باید تغییرناپذیر بماند. همان مختصات همان بایت‌ها. اگر Release را با همان شماره دوباره و با محتوای دیگر آپلود کنید مصرف‌کننده‌هایی که فایل را کش کرده‌اند با شما اختلاف پیدا می‌کنند. قواعد در [فصل ۲۲](22-publishing-snapshots-and-releases.md). name و description و url برای انسان. properties برای مقدار قابل‌رجوع. dependencies برای ساخت. build و plugins برای نحوهٔ ساخت. این‌ها مختصات مخزن نیستند. دو پروژه می‌توانند وابستگی یکسان داشته باشند و آرتیفکت‌های متفاوت باشند چون مختصات خودشان فرق دارد. برعکس عوض کردن فقط name هیچ مسیر تازه‌ای در مخزن نمی‌سازد. تمرین: مختصات خود پروژه و سه وابستگی مستقیم را بنویسید، مسیر یکی را زیر .m2 حدس بزنید، ببینید SNAPSHOT است یا Release. [فصل ۱۲](12-repositories-local-central-install-deploy.md).

## ۸.۳ جمع‌بندی

هویت سه‌تایی است و مسیر مخزن از groupId می‌آید. packaging نوع ساخت را عوض می‌کند. Snapshot قرارداد مخزن است. فصل بعد هر فایل را در پوشه‌ای می‌گذارد که میون بدون تنظیم اضافه ببیند.

---

**قبلی:** [۷. نصب و اولین پروژه](07-install-jdk-wrapper-and-first-project.md)  
**بعدی:** [۹. چیدمان پوشه‌ها](09-standard-directory-layout.md)
