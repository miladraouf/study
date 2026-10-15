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

# دستهٔ Cursor و AI tooling

کار روزمره با Cursor، سفارشی‌سازی Agent، و اجرای موازی بدون تداخل.

بازگشت به [فهرست کل](../00-README.md).

| مجموعه | خلاصه |
|--------|--------|
| [cursor](cursor/00-README.md) | مبانی تا Expert محصول Cursor |
| [cursor-mobile](cursor-mobile/00-README.md) | کار از موبایل، خانه و بیرون شرکت |
| [skill-rule-hook](skill-rule-hook/00-README.md) | نوشتن Skill، Rule و Hook |
| [parallel-agents](parallel-agents/00-README.md) | چند Agent روی یک پروژه بدون تداخل فایل |

## ترتیب پیشنهادی داخل دسته

1. `cursor` (پایهٔ مشترک)
2. `skill-rule-hook` برای سفارشی‌سازی پایدار
3. `parallel-agents` وقتی چند نویسندهٔ موازی دارید
4. `cursor-mobile` وقتی مسیر Remote/Mobile مهم است
