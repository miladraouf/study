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

# ۱۳. اجرای چیزی که ساخته‌اید

**هدف یادگیری:** بعد از ساخت موفق، فرایند اپلیکیشن را آگاهانه شروع کنید و بفهمید چرا خیلی از شکست‌های اجرا به میون برنمی‌گردند.

**پیش‌نیاز:** [فصل ۱۲](12-repositories-local-central-install-deploy.md)

**خروجی پایان فصل:** یک JAR با Main-Class بسازید، فرق java -jar و exec:java و دکمهٔ IDE را بگویید، و Classpath هر کدام را حدس بزنید.

---

## ۱۳.۱ ساخت تمام شده و اجرا هنوز شروع نشده

BUILD SUCCESS یعنی فرایند مربوط به میون با کد خروج صفر تمام شده است. هیچ پورت گوش نمی‌دهد مگر افزونه‌ای صریحاً سرور را در همان ساخت بالا آورده باشد که در ساخت معمولی عجیب و شکننده است. برای Run یک فرمان جدید می‌خواهید. آن فرمان JVM تازه است. MAVEN_OPTS روی آن اثری ندارد. راه‌انداز وقتی jar- می‌بیند Manifest را می‌خواند. برای نقطهٔ ورود Jar Plugin باید mainClass را بداند. بعد از package با java -jar. Classpath این حالت همان JAR است به‌اضافهٔ ورودی‌های Class-Path در Manifest اگر خودتان ساخته باشید. وابستگی‌های compile که در .m2 هستند خودکار کنار jar- نمی‌آیند. Gson داخل کد شما در این حالت یعنی ClassNotFoundException در Runtime با ساخت سبز. این رفتار غلط میون نیست. قرارداد java -jar همین است و در [فصل ۳](03-java-javac-class-jar-and-launcher.md) بدون میون هم دیده شد. سرویس سفارش اگر فقط JAR نازک را روی سرور بگذارد بدون lib وابستگی، سفارش مشتری ۴۲ با ClassNotFoundException می‌میرد در حالی که ساخت شبانه سبز بوده.

اگر Manifest ندارید یا وابستگی بیرون از JAR است با cp صریح. با وابستگی باید JARهای لازم را هم اضافه کنید. ساختن این فهرست با دست همان درد [فصل ۵](05-why-a-build-tool-exists.md) است. راه‌های رسمی‌تر خروجی classpath از Dependency Plugin، JAR چاق، یا توزیع با پوشهٔ lib کنار اسکریپت. [فصل ۲۰](20-packaging-and-runtime-classpath.md). تا آن فصل اگر فقط می‌خواهید در توسعه برنامه را ببینید exec:java کوتاه‌تر است. Exec Plugin کلاس main را با Classpath ساخت اجرا می‌کند. جایگزین package نیست. آنچه می‌بینید stdout همان Run است. وقتی Process برگردد دوباره در پوسته هستید. اگر برنامه سرور باشد و برنگردد Runtime هنوز زنده است. قطع کردنش ساخت را خراب نکرده Run را متوقف کرده. exec:java برای تولید معمولاً روش انتشار نیست. روی سرور میون نصب نمی‌کنید تا برنامه بالا بیاید. آرتیفکت را اجرا می‌کنید.

## ۱۳.۲ IDE غنی است و تست بالا بودن سرویس نیست

IDE معمولاً classpath خودش را از روی classpath حل‌شدهٔ میون می‌سازد شامل compile و runtime و main را با آن اجرا می‌کند. به همین دلیل IDE کار می‌کند و java -jar نه. وقتی رفتار IDE و JAR فرق دارد فرمان مؤثر IDE را بنویسید، آیا jar- بوده یا cp بلند، و آیا همان target/classes بوده نه JAR بسته‌بندی‌شده. اجرای از classes حتی می‌تواند با resourceهای کپی‌نشده در JAR نهایی فرق داشته باشد. mvn test کلاس‌هایی را اجرا می‌کند که Surefire پیدا کند در fork پیش‌فرض یک JVM جدا با Test classpath. سبز بودنش شرط لازم کیفیت است و معادل بالا بودن سرویس نیست. Failsafe برای تست یکپارچه به فاز integration-test وصل می‌شود. اگر کسی افزونه را به فاز وصل نکرده باشد mvn verify آن تست‌ها را اجرا نمی‌کند و باز هم BUILD SUCCESS می‌دهد. نبود خروجی تست را با موفقیت منطقی عوض نکنید. [فصل ۱۶](16-plugins-that-do-the-work.md). آرگومان خط فرمان مال main است. پروفایل میون فقط اگر در همان فرمان mvn باشد روی ساخت اثر دارد نه روی java یک ساعت بعد. [فصل ۱۸](18-profiles-properties-and-filtering.md). تمرین: بدون mainClass خطای Manifest، با mainClass اجرا، وابستگی واقعی و ClassNotFound با jar-، همان با exec:java که کلاس را پیدا می‌کند. چهار قدم فشردهٔ کل این مجموعه‌اند.

## ۱۳.۳ جمع‌بندی

ساخت موفق اجرا نیست. java -jar فقط JAR را می‌بیند. IDE و exec Classpath ساخت را می‌دهند. فصل بعد POM روی دیسک را از POM مؤثر جدا می‌کند.

---

**قبلی:** [۱۲. مخزن محلی و راه دور](12-repositories-local-central-install-deploy.md)  
**بعدی:** [۱۴. POM مؤثر و وراثت](14-effective-pom-inheritance-and-super-pom.md)
