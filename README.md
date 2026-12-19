# موقع أخبار Blox Fruits (يتحدث تلقائياً)

## الملفات
- `index.html`: الصفحة.
- `data/manual.json`: الأخبار المختارة (تعدّلها أنت أو تطلب مني).
- `data/auto.json`: يكتبه السكربت تلقائياً، لا تعدله.
- `scripts/fetch_news.py`: يسحب الأخبار من RSS.
- `.github/workflows/update-news.yml`: يشغّل السكربت كل 6 ساعات.

## التركيب (مرة وحدة، والأسهل من كمبيوتر)
1. سجّل في github.com وسوّ حساب.
2. New repository: الاسم blox-news، اختر Public، ثم Create.
3. Add file ثم Upload files: اسحب كل محتويات المجلد (مع مجلد .github المخفي)، ثم Commit changes.
   لو ما انرفع مجلد .github: Add file ثم Create new file، اكتب المسار `.github/workflows/update-news.yml` والصق محتوى الملف.
4. Settings ثم Pages: Source = Deploy from a branch، Branch = main و / (root)، ثم Save.
5. تبويب Actions: افتح update-news ثم Run workflow لتجربة أول تشغيل.
6. رابط موقعك: https://اسم-حسابك.github.io/blox-news/

## الصيانة
- خبر جديد مهم: عدّل data/manual.json (أيقونة القلم في GitHub)، أو ابعتلي الخبر وأكتب لك السطر.
- إضافة قناة يوتيوب: أضف سطرها في FEEDS داخل scripts/fetch_news.py.
- إذا ما تحدثت الصفحة بعد التشغيل: Actions ثم Run workflow مرة ثانية، وانتظر دقيقة أو دقيقتين.
- GitHub يوقف الجدولة بعد 60 يوم بدون أي نشاط في المشروع، فادخل وشغّلها يدوياً كل فترة.
