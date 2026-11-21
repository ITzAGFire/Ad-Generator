# 📢 AI Marketing & Ad Campaign Generator

مشروع تخرج — مولّد حملات إعلانية بالذكاء الاصطناعي يدعم اللغة العربية واللهجة العراقية.

## ✨ المميزات

| الميزة | الوصف |
|----------|---------|
| **توليد متعدد المنصات** | انستغرام، فيسبوك، تيك توك، تويتر (X)، لينكدإن بضغطة واحدة |
| **اللهجة العراقية** | دعم أصيل للهجة العراقية الدارجة مع مفردات محلية |
| **نبرات متعددة** | فخم، مرح، رسمي، عاطفي، حماسي، عراقية |
| **مخطط حملة كامل** | جدول نشر تلقائي + تقسيم ميزانية ذكي + KPIs متوقعة |
| **تقييم الجودة** | تحليل 8 معايير + ملاحظات AI للتحسين |
| **قاعدة بيانات محلية** | SQLite مجاني لحفظ الحملات والبحث فيها |
| **تصدير** | JSON، CSV، تقارير نصية |
| **مجاني 100%** | يعمل محلياً وعلى Streamlit Cloud بدون تكلفة |

## 🚀 التشغيل المحلي

```bash
# 1. استنساخ المستودع
git clone <your-repo-url>
cd ai-marketing-campaign-generator

# 2. إنشاء بيئة افتراضية
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 3. تثبيت المتطلبات
pip install -r requirements.txt

# 4. إعداد مفتاح API
# أنشئ ملف .env وأضف:
echo "GEMINI_API_KEY=your_key_here" > .env

# 5. تشغيل التطبيق
streamlit run app.py
```

## ☁️ النشر على Streamlit Cloud (مجاني)

### 1. ارفع المشروع على GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

### 2. أضف Secret على Streamlit Cloud
1. اذهب إلى [share.streamlit.io](https://share.streamlit.io)
2. اضغط **New app** واختر مستودعك
3. في **Advanced settings** → **Secrets** أضف:
```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```
4. اضغط **Deploy!**

### 3. احصل على مفتاح Gemini API
- اذهب إلى [Google AI Studio](https://aistudio.google.com/apikey)
- أنشئ مفتاح API جديد (مجاني)
- انسخه وأضفه في Secrets أعلاه

## 📁 هيكل المشروع

```
ai-marketing-campaign-generator/
├── app.py                 # الواجهة الرئيسية (Streamlit)
├── generator.py           # توليد الإعلانات بـ Gemini
├── database.py            # قاعدة بيانات SQLite
├── campaign_planner.py    # مخطط الحملة (جدول + ميزانية + KPIs)
├── quality_evaluator.py   # تقييم جودة الإعلانات
├── requirements.txt       # متطلبات Python
├── .gitignore            # ملفات مستثناة
└── README.md             # هذا الملف
```

## 🛠️ التقنيات المستخدمة

- **Python 3.10+**
- **Streamlit** — واجهة ويب تفاعلية
- **Google GenAI (Gemini 2.5 Flash)** — توليد النصوص
- **SQLite** — قاعدة بيانات محلية مدمجة
- **Pandas** — معالجة البيانات والرسوم البيانية

## 📋 الخطوات المنجزة في المشروع

- ✅ **الخطوة 1**: توليد نصوص إعلانية أساسية (عنوان، نص، CTA، هاشتاغات)
- ✅ **الخطوة 2**: دعم منصات متعددة + اللهجة العراقية + نبرات متنوعة
- ✅ **الخطوة 3**: مخطط حملة كامل (جدول نشر، تقسيم ميزانية، KPIs)
- ✅ **الخطوة 4**: حفظ الحملات بـ SQLite مع بحث وتصدير
- ✅ **الخطوة 5**: (قيد التطوير) توليد صور إعلانية
- ✅ **الخطوة 6**: تقييم الجودة بـ 8 معايير + ملاحظات AI

## 🔮 خطوات مستقبلية مقترحة

- [ ] توليد صور بـ DALL-E / Stable Diffusion / Gemini Image
- [ ] A/B Testing تلقائي للإعلانات
- [ ] ربط بـ Meta Ads API / TikTok Ads API للنشر المباشر
- [ ] تقارير PDF احترافية للعملاء
- [ ] دعم لغات إضافية (إنكليزية، كردية، تركية)
- [ ] واجهة برمجة تطبيقات (REST API)

## 🎓 معلومات المشروع

- **الطالب**: [اسمك]
- **الجامعة**: [جامعة/كلية]
- **القسم**: علوم حاسوب
- **المشرف**: [اسم المشرف]
- **السنة**: 2025-2026

## 📄 الترخيص

MIT License — حر للاستخدام التعليمي والتجاري.

---

**تم التطوير بـ ❤️ باستخدام Python و Streamlit و Gemini AI**