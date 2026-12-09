import json
import os
import streamlit as st
from openai import OpenAI

# قراءة مفتاح Groq من Streamlit secrets أو متغيرات البيئة أو وضعه مباشرة للتجربة
api_key = None
try:
    if hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
        api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

if not api_key:
    api_key = os.environ.get("GROQ_API_KEY")

# تهيئة عميل Groq
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=api_key
)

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
- تراكيب: "هذا حلو", "عيب عليكم", "ماكو أحسن منه"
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

المطلوب لكل منصة على حدة (أجب بتنسيق JSON صحيح تماماً بدون أي نص إضافي خارجه):
{{
  "انستغرام": {{"headline": "...", "body": "...", "cta": "...", "hashtags": ["tag1", "tag2"]}},
  "فيسبوك": {{"headline": "...", "body": "...", "cta": "...", "hashtags": ["tag1", "tag2"]}}
}}"""

def generate_ad(product, description, audience, platforms, tone, dialect="العربية الفصحى"):
    prompt = build_prompt(product, description, audience, platforms, tone, dialect)
    
    response = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=[
            {"role": "system", "content": "أنت مساعد ذكي متخصص في التسويق وكتابة الإعلانات. تجيب دائماً بتنسيق JSON حصراً بدون أي نصوص إضافية."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        response_format={"type": "json_object"}
    )
    
    text = response.choices[0].message.content.strip()
    return json.loads(text)

def generate_single_ad(product, description, audience, platform, tone, dialect="العربية الفصحى"):
    result = generate_ad(product, description, audience, [platform], tone, dialect)
    return result.get(platform, {})