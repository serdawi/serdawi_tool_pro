
# Ahmed Video Tool (FFmpeg GUI + Online Activation)

برنامج واجهة بسيط لتحويل الفيديو إلى 30FPS باستخدام FFmpeg، مع **تفعيل أونلاين** بكود.
محتاج تغيّر رابط الأكواد وتضيف ffmpeg.exe فقط، وبعدها تقدر تبني EXE وتوزعه.

---

## 1) المتطلبات
- Windows 10/11
- Python 3.10+ (لو هتبني بنفسك)
- الأدوات:
  ```bash
  pip install -r requirements.txt
  ```

## 2) حط FFmpeg
- نزل نسخة Windows جاهزة من: https://www.gyan.dev/ffmpeg/builds/
- انسخ `ffmpeg.exe` إلى المجلد: `bin/` (موجود هنا جنب البرنامج).
- تقدر تختبر أنه شغال بفتح CMD وكتابة:
  ```bash
  bin\ffmpeg.exe -version
  ```

## 3) فعّل التحقق الأونلاين
- أنشئ ملف أكواد أونلاين (GitHub Gist أو Pastebin).
- **المحتوى مثال:** (سطر لكل كود)
  ```
  12345
  VIP001:2026-12-31
  # سطور تبدأ بـ # تعتبر تعليق
  ```
- خُد رابط **RAW** للملف وحطه في `config.json` مكان `https://example.com/codes.txt`

## 4) تجربة سريعة (بدون build)
- شغّل:
  ```bash
  python main.py
  ```
- هتطلب منك النافذة كود تفعيل (لازم يكون موجود في ملف الأكواد الأونلاين).
- بعد نجاح التفعيل اختَر فيديو وهيتحول إلى 30FPS (ملف *_30fps.mp4).

## 5) بناء EXE
- ابني النسخة النهائية باستخدام PyInstaller:
  ```bash
  pyinstaller --onefile --noconsole --name AhmedVideoTool ^
    --add-binary "bin/ffmpeg.exe;bin" main.py
  ```
- الناتج هتلاقيه في `dist/AhmedVideoTool.exe`.
- وزّع الـ EXE ومعاه ملف `config.json` ومجلد `bin/ffmpeg.exe` داخل نفس الفولدر.

> لو عايز أيقونة:
> - حطها في `assets/icon.ico` ثم أضف `--icon assets/icon.ico` إلى أمر PyInstaller.

## 6) ملاحظات الأمان
- ده نظام تفعيل بسيط للتسهيل. المستخدم الخبير ممكن يحاول يتجاوزه.
- لو عايز حماية أقوى:
  - استضافة الملف على HTTPS (GitHub Gist / Raw).
  - بدلاً من قائمة أكواد، استخدم **مفتاح مميز لكل مستخدم** أو **JWT** من API بسيط.
  - تحقق في كل تشغيل (Online)، أو خزن حالة "مفعل" ليوم واحد فقط كتحسين.

## 7) تخصيص سريع
- اسم التطبيق والعرض: عدّل `app_name` في `config.json`
- قيمة FPS: عدّل `fps` (مثلاً 24 أو 30)
- صيغة الإخراج حاليًا: MP4 H.264 + AAC + faststart (أنسب للمنصات).

موفق ❤️
