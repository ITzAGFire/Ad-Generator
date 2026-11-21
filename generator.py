from google import genai
import json

client = genai.Client()

PLATFORM_STYLES = {
    "انستغرام": "بصري، إيموجي، هاشتاغات كثيرة، ستوري/ريلز ستايل",
    "فيسبوك": "نص أطول، تفاعل مع التعليقات، مجموعات، فعاليات",
    "تيك توك": "سريع، ترند، صوت/موسيقى، Hook في أول 3 ثواني",
    "تويتر (X)": "مختصر 280 حرف، ثريد، ترند، نقاش",
    "لينكدإن": "مهني، قيمة مضافة، خبرة، شبكة علاقات",
}

TONE_INSTRUCTIONS = {
    "فخم وأنيق": "كلمات راقية، صور ذهنية فاخرة، هدوء وثقة",
    "مرح وخفيف": "خفة ظل، نكت، إيموجي، طاقة إيجابية",
    "رسمي": "مصطلحات مهنية، هيكل منظم، مصداقية",
    "عاطفي": "قصة، شعور، تواصل إنساني، ذكريات",
    "حماسي": "طاقة عالية، فعل، تحدي، إنجاز",
    "عراقية": "لهجة عراقية أصيلة، مفردات محلية (والله، شكو ماكو، زين، بسمة، هسه، چي)، قرب للناس، دعابة خفيفة",
}

def build_prompt(product, description, audience, platforms, tone, dialect="العربية الفصحى"):
    platforms_str = "، ".join(platforms)
    platform_details = "\n".join([f"- {p}: {PLATFORM_STYLES.get(p, '')}" for p in platforms])
    tone_instruction = TONE_INSTRUCTIONS.get(tone, "")

    dialect_instruction = ""
    if dialect == "اللهجة العراقية":
        dialect_instruction = """
ملاحظة مهمة: اكتب باللهجة العراقية الدارجة الأصيلة. استخدم مفردات مثل:
- والله، شكو ماكو، زين، بسمة، هسه، چي، شلون، وين، شنو
- تراكيب: "هذا حلو sekali"، "عيب عليكم"، "ماكو أحسن منه"
- أسلوب قريب للناس، بسيط، فيه دعابة خفيفة ودفء
- تجنب الفصحى تماماً، اكتب كأنك تتكلم مع صديق في المقهى"""
    elif dialect == "العربية الفصحى":
        dialect_instruction = "اكتب بالعربية الفصحى السليمة، لغة رصينة ومهنية."

    return f"""أنت خبير تسويق رقمي محترف، خبير بالمنصات العربية والعراقية.
اكتب إعلانات للمنتج التالي مخصصة لكل منصة:

- اسم المنتج: {product}
- الوصف: {description}
- الجمهور المستهدف: {audience}
- المنصات المطلوبة: {platforms_str}
- نبرة الإعلان: {tone} — {tone_instruction}
- اللهجة: {dialect}{dialect_instruction}

تفاصيل أسلوب كل منصة:
{platform_details}

المطلوب لكل منصة على حدة:
1. عنوان جذاب (سطر واحد، مناسب لحدود المنصة)
2. نص الإعلان (3-5 أسطر، يراعي أسلوب المنصة)
3. Call to Action واضح ومباشر
4. 5-7 هاشتاغات مناسبة ومنتشرة

الرد بتنسيق JSON فقط:
{{
  "انستغرام": {{"headline": "", "body": "", "cta": "", "hashtags": []}},
  "فيسبوك": {{"headline": "", "body": "", "cta": "", "hashtags": []}},
  ...
}}"""

def generate_ad(product, description, audience, platforms, tone, dialect="العربية الفصحى"):
    prompt = build_prompt(product, description, audience, platforms, tone, dialect)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    text = response.text.strip()
    # تنظيف JSON من markdown إن وجد
    if text.startswith("```json"):
        text = text[7:-3].strip()
    elif text.startswith("```"):
        text = text[3:-3].strip()
    return json.loads(text)

def generate_single_ad(product, description, audience, platform, tone, dialect="العربية الفصحى"):
    """توليد إعلان لمنصة واحدة (للاستخدام البسيط)"""
    result = generate_ad(product, description, audience, [platform], tone, dialect)
    return result.get(platform, {})

if __name__ == "__main__":
    try:
        result = generate_ad(
            product="عطر ليالي بغداد",
            description="عطر شرقي فاخر برائحة العود والورد، يدوم 12 ساعة",
            audience="نساء ورجال من 25 إلى 45 سنة",
            platforms=["انستغرام", "تيك توك"],
            tone="عراقية",
            dialect="اللهجة العراقية",
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as e:
        print("الخطأ:", type(e).__name__)
        print(e)