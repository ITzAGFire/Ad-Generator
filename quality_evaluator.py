"""
مقيّم جودة الإعلانات - للتقرير النهائي والتحسين
مجاني تماماً، يعمل محلياً مع Gemini
"""
import json
import re
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from generator import client

@dataclass
class QualityMetrics:
    """مقاييس الجودة لإعلان واحد"""
    # درجات من 1-10
    clarity: float          # وضوح الرسالة
    persuasion: float       # قوة الإقناع
    platform_fit: float     # ملاءمة المنصة
    cta_strength: float     # قوة Call to Action
    hashtag_relevance: float # صلة الهاشتاغات
    tone_consistency: float # اتساق النبرة
    cultural_relevance: float # الصلة الثقافية (خاصة للهجة العراقية)
    completeness: float     # اكتمال العناصر المطلوبة

    @property
    def overall_score(self) -> float:
        """المعدل العام"""
        scores = [
            self.clarity, self.persuasion, self.platform_fit,
            self.cta_strength, self.hashtag_relevance,
            self.tone_consistency, self.cultural_relevance, self.completeness
        ]
        return round(sum(scores) / len(scores), 1)

    def to_dict(self) -> Dict:
        return asdict(self)

@dataclass
class AdQualityReport:
    """تقرير جودة كامل لإعلان"""
    platform: str
    headline: str
    body: str
    cta: str
    hashtags: List[str]
    metrics: QualityMetrics
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    evaluated_at: str

@dataclass
class CampaignQualityReport:
    """تقرير جودة حملة كاملة"""
    campaign_id: Optional[int]
    product_name: str
    platform_reports: List[AdQualityReport]
    overall_campaign_score: float
    summary: str
    generated_at: str

# معايير التقييم لكل منصة
PLATFORM_CRITERIA = {
    "انستغرام": {
        "max_hashtags": 30,
        "optimal_hashtags": (5, 15),
        "visual_focus": True,
        "emoji_expected": True,
        "storytelling": False,
        "cta_style": "direct_action",
    },
    "فيسبوك": {
        "max_hashtags": 10,
        "optimal_hashtags": (3, 7),
        "visual_focus": False,
        "emoji_expected": True,
        "storytelling": True,
        "cta_style": "conversational",
    },
    "تيك توك": {
        "max_hashtags": 10,
        "optimal_hashtags": (3, 8),
        "visual_focus": True,
        "emoji_expected": True,
        "storytelling": False,
        "cta_style": "urgent_fun",
        "hook_critical": True,
    },
    "تويتر (X)": {
        "max_hashtags": 5,
        "optimal_hashtags": (2, 4),
        "visual_focus": False,
        "emoji_expected": False,
        "storytelling": False,
        "cta_style": "concise",
        "char_limit": 280,
    },
    "لينكدإن": {
        "max_hashtags": 5,
        "optimal_hashtags": (3, 5),
        "visual_focus": False,
        "emoji_expected": False,
        "storytelling": True,
        "cta_style": "professional",
    },
}

# كلمات قوة للإقناع
POWER_WORDS_AR = {
    "عاجل": ["الآن", "فوراً", "هسه", "بسرعة", "لا تفوت"],
    "ندرة": ["محدود", "حصري", "نادر", "آخر فرصة", "كمية قليلة"],
    "ثقة": ["مضمون", "مجرب", "أصلي", "معتمد", "ضمان"],
    "فائدة": ["وفر", "اكسب", "احصل", "استفد", "حسّن"],
    "عاطفة": ["أحب", "استمتع", "سعادة", "راحة", "ثقة"],
}

# كلمات للهجة العراقية
IRAQI_DIALECT_MARKERS = [
    "والله", "شكو ماكو", "زين", "بسمة", "هسه", "چي", "شلون", "وين", "شنو",
    "تراك", "عيب", "ماكو", "أحسن", "مرة", "وياك", "وياي", "دكة", "قعدة",
    "ماشي", "طيب", "بالله", "والله", "خلاص", "يا هلا", "أهلين"
]

def evaluate_single_ad(
    platform: str,
    headline: str,
    body: str,
    cta: str,
    hashtags: List[str],
    tone: str,
    dialect: str
) -> AdQualityReport:
    """تقييم إعلان واحد بكل المقاييس"""

    criteria = PLATFORM_CRITERIA.get(platform, {})
    strengths = []
    weaknesses = []
    suggestions = []

    # 1. الوضوح (Clarity)
    clarity_score = 10.0
    total_text = f"{headline} {body} {cta}"
    word_count = len(total_text.split())

    if word_count < 10:
        clarity_score -= 2
        weaknesses.append("النص قصير جداً، قد لا يوصل الرسالة كاملة")
        suggestions.append("أضف تفاصيل أكثر عن المنتج/العرض")
    elif word_count > 200 and platform == "تويتر (X)":
        clarity_score -= 1
        weaknesses.append("النص طويل لحدود تويتر (280 حرف)")
        suggestions.append("اختصر النص ليناسب حد 280 حرف")

    # تحقق من وجود فعل أمر في CTA
    action_verbs = ["اشتر", "اطلب", "سجل", "حمل", "اكتشف", "جرب", "تواصل", "احجز", "اضغط", "زر", "ابدا"]
    has_action = any(verb in cta for verb in action_verbs)
    if not has_action:
        clarity_score -= 1.5
        weaknesses.append("CTA لا يحتوي على فعل أمر واضح")
        suggestions.append("استخدم أفعالاً مثل: اشترِ الآن، سجّل، اكتشف، جرب مجاناً")

    clarity_score = max(1, min(10, clarity_score))
    if clarity_score >= 8:
        strengths.append("رسالة واضحة ومباشرة")

    # 2. قوة الإقناع (Persuasion)
    persuasion_score = 5.0  # قاعدة

    # كلمات قوة
    power_count = 0
    for category, words in POWER_WORDS_AR.items():
        for word in words:
            if word in total_text:
                power_count += 1
                if category not in [w.split(":")[0] for w in strengths]:
                    strengths.append(f"يستخدم كلمات {category}: {word}")

    persuasion_score += min(power_count * 0.8, 3)

    # فائدة واضحة
    benefit_words = ["وفر", "احصل", "استفد", "تحسن", "أفضل", "أسرع", "أسهل", "أقوى"]
    if any(w in total_text for w in benefit_words):
        persuasion_score += 1
        strengths.append("يبرز فائدة واضحة للمستخدم")

    # دليل اجتماعي / ثقة
    trust_words = ["مضمون", "مجرب", "آلاف", "عملاء", "تقييم", "نجوم", "معتمد"]
    if any(w in total_text for w in trust_words):
        persuasion_score += 1
        strengths.append("يحتوي على عناصر ثقة/دليل اجتماعي")

    persuasion_score = max(1, min(10, persuasion_score))
    if persuasion_score < 6:
        weaknesses.append("قوة الإقناع متوسطة، يمكن تعزيزها")
        suggestions.append("أضف كلمات قوة (الآن، حصري، مضمون، وفر، اكسب)")

    # 3. ملاءمة المنصة (Platform Fit)
    platform_fit_score = 7.0

    # طول النص مناسب؟
    if platform == "تويتر (X)":
        char_count = len(total_text)
        if char_count <= 280:
            platform_fit_score += 2
            strengths.append("يناسب حد 280 حرف في تويتر")
        else:
            platform_fit_score -= 3
            weaknesses.append(f"يتجاوز حد تويتر ({char_count} > 280 حرف)")
            suggestions.append("اختصر العنوان والنص والـ CTA")

    elif platform == "انستغرام":
        if criteria.get("emoji_expected") and any(ord(c) > 127 for c in "😀🎉🔥✨💯👌🚀💚❤️🌟" if c in total_text):
            platform_fit_score += 1
            strengths.append("يستخدم إيموجي مناسبة لإنستغرام")
        elif criteria.get("emoji_expected"):
            platform_fit_score -= 1
            suggestions.append("أضف إيموجي لزيادة التفاعل على إنستغرام")

    elif platform == "تيك توك":
        # Hook في أول سطر
        first_line = body.split('\n')[0] if body else headline
        hook_words = ["انتظر", "شوف", "لا تفوت", "سر", "خطأ", "حقيقي", "صدمة", "مفاجأة"]
        if any(w in first_line for w in hook_words):
            platform_fit_score += 2
            strengths.append("يحتوي على Hook قوي في البداية (مهم لتيك توك)")
        else:
            platform_fit_score -= 1
            weaknesses.append("يفتقر لـ Hook قوي في أول 3 ثواني")
            suggestions.append("ابدأ بـ: 'انتظر لا تمر...' أو 'سر لا يعرفه أحد...'")

    elif platform == "لينكدإن":
        professional_words = ["خبرة", "مهني", "استراتيجية", "نمو", "أعمال", "شراكة", "قيمة", "حل"]
        if any(w in total_text for w in professional_words):
            platform_fit_score += 1
            strengths.append("لغة مهنية مناسبة للينكدإن")
        else:
            suggestions.append("أضف مصطلحات مهنية أكثر (استراتيجية، نمو، قيمة، شراكة)")

    platform_fit_score = max(1, min(10, platform_fit_score))

    # 4. قوة CTA
    cta_strength_score = 5.0

    if has_action:
        cta_strength_score += 2
    if any(w in cta.lower() for w in ["الآن", "فوراً", "هسه", "اليوم", "محدود"]):
        cta_strength_score += 1.5
        strengths.append("CTA يخلق إلحاحاً (Urgency)")
    if len(cta.split()) <= 5:
        cta_strength_score += 1
        strengths.append("CTA مختصر ومباشر")
    elif len(cta.split()) > 10:
        cta_strength_score -= 1
        weaknesses.append("CTA طويل جداً")
        suggestions.append("اختصر CTA لأقل من 5 كلمات")

    # تحقق من رابط/تعليمات
    if any(w in cta for w in ["رابط", "لينك", "bio", "الوصف", "تعليقات", "رسالة"]):
        cta_strength_score += 1
        strengths.append("CTA يوجه للمكان الصحيح")

    cta_strength_score = max(1, min(10, cta_strength_score))

    # 5. صلة الهاشتاغات
    hashtag_relevance_score = 7.0
    hashtag_count = len(hashtags)

    optimal_min, optimal_max = criteria.get("optimal_hashtags", (3, 7))
    if optimal_min <= hashtag_count <= optimal_max:
        hashtag_relevance_score += 2
        strengths.append(f"عدد هاشتاغات مثالي ({hashtag_count})")
    elif hashtag_count < optimal_min:
        hashtag_relevance_score -= 1
        weaknesses.append(f"قليل من الهاشتاغات ({hashtag_count}، المثالي {optimal_min}-{optimal_max})")
        suggestions.append(f"أضف {optimal_min - hashtag_count} هاشتاغات ذات صلة")
    elif hashtag_count > criteria.get("max_hashtags", 15):
        hashtag_relevance_score -= 2
        weaknesses.append(f"كثير من الهاشتاغات ({hashtag_count})، قد يبدو سبام")
        suggestions.append("قلل الهاشتاغات للأكثر صلة فقط")

    # جودة الهاشتاغات (ليست عامة جداً)
    generic_tags = ["حب", "حياة", "سعادة", "جمال", "انستغرام", "تيك توك", "فولو", "لايك"]
    specific_count = sum(1 for h in hashtags if h not in generic_tags and len(h) > 3)
    if specific_count / max(hashtag_count, 1) > 0.6:
        hashtag_relevance_score += 1
        strengths.append("هاشتاغات محددة ومتعلقة بالمنتج")
    else:
        suggestions.append("استبدل الهاشتاغات العامة (حب، حياة) بأخرى خاصة بمنتجك/مجالك")

    hashtag_relevance_score = max(1, min(10, hashtag_relevance_score))

    # 6. اتساق النبرة
    tone_consistency_score = 8.0  # افتراضي عالٍ لأن الـ prompt يفرضها

    tone_markers = {
        "فخم وأنيق": ["فاخر", "رفيع", "أنيق", "حصري", "ملكي", "أصيل"],
        "مرح وخفيف": ["مرح", "ضحك", "سعيد", "خفيف", "ممتع", "😄", "😂"],
        "رسمي": ["نود", "يسرنا", "نعلن", "بناءً على", "وفقاً", "نؤكد"],
        "عاطفي": ["أحب", "قلب", "شعور", "ذكريات", "حنين", "دافئ", "روح"],
        "حماسي": ["قوة", "تحدي", "انتصار", "بطل", "أسطورة", "لا يُوقف", "💪", "🔥"],
    }

    expected_markers = tone_markers.get(tone, [])
    if expected_markers:
        found = sum(1 for m in expected_markers if m in total_text)
        if found == 0:
            tone_consistency_score -= 2
            weaknesses.append(f"النبرة '{tone}' غير واضحة في النص")
            suggestions.append(f"أضف كلمات مثل: {', '.join(expected_markers[:3])}")
        elif found >= 2:
            strengths.append(f"النبرة '{tone}' واضحة ومتسقة")

    tone_consistency_score = max(1, min(10, tone_consistency_score))

    # 7. الصلة الثقافية (لللهجة العراقية)
    cultural_relevance_score = 5.0

    if dialect == "اللهجة العراقية":
        iraqi_found = sum(1 for m in IRAQI_DIALECT_MARKERS if m in total_text)
        if iraqi_found >= 3:
            cultural_relevance_score = 10
            strengths.append("لهجة عراقية أصيلة وغنية بالمفردات المحلية")
        elif iraqi_found >= 1:
            cultural_relevance_score = 7
            strengths.append("يحتوي على مفردات عراقية")
            suggestions.append("أضف المزيد من المفردات: والله، شكو ماكو، زين، هسه، چي")
        else:
            cultural_relevance_score = 3
            weaknesses.append("النص لا يعكس اللهجة العراقية رغم اختيارها")
            suggestions.append("أعد التوليد مع تأكيد اللهجة العراقية، أو أضف مفردات محلية يدوياً")
    else:
        cultural_relevance_score = 8  # درجة افتراضية للفصحى
        strengths.append("لغة فصحى سليمة")

    cultural_relevance_score = max(1, min(10, cultural_relevance_score))

    # 8. الاكتمال
    completeness_score = 10.0
    missing = []
    if not headline or len(headline.strip()) < 5:
        missing.append("عنوان")
        completeness_score -= 3
    if not body or len(body.strip()) < 20:
        missing.append("نص الإعلان")
        completeness_score -= 3
    if not cta or len(cta.strip()) < 5:
        missing.append("CTA")
        completeness_score -= 2
    if not hashtags or len(hashtags) < 3:
        missing.append("هاشتاغات كافية")
        completeness_score -= 2

    if missing:
        weaknesses.append(f"عناصر ناقصة: {', '.join(missing)}")
    else:
        strengths.append("جميع العناصر المطلوبة موجودة ومكتملة")

    completeness_score = max(1, min(10, completeness_score))

    # تجميع المقاييس
    metrics = QualityMetrics(
        clarity=round(clarity_score, 1),
        persuasion=round(persuasion_score, 1),
        platform_fit=round(platform_fit_score, 1),
        cta_strength=round(cta_strength_score, 1),
        hashtag_relevance=round(hashtag_relevance_score, 1),
        tone_consistency=round(tone_consistency_score, 1),
        cultural_relevance=round(cultural_relevance_score, 1),
        completeness=round(completeness_score, 1),
    )

    return AdQualityReport(
        platform=platform,
        headline=headline,
        body=body,
        cta=cta,
        hashtags=hashtags,
        metrics=metrics,
        strengths=strengths,
        weaknesses=weaknesses,
        suggestions=suggestions,
        evaluated_at=datetime.now().isoformat()
    )

def evaluate_campaign(
    product_name: str,
    ads_content: Dict,
    tone: str,
    dialect: str,
    campaign_id: Optional[int] = None
) -> CampaignQualityReport:
    """تقييم حملة كاملة عبر جميع المنصات"""

    platform_reports = []

    for platform, ad in ads_content.items():
        if isinstance(ad, dict) and ad:
            report = evaluate_single_ad(
                platform=platform,
                headline=ad.get('headline', ''),
                body=ad.get('body', ''),
                cta=ad.get('cta', ''),
                hashtags=ad.get('hashtags', []),
                tone=tone,
                dialect=dialect
            )
            platform_reports.append(report)

    # معدل الحملة الإجمالي
    if platform_reports:
        overall_score = round(sum(r.metrics.overall_score for r in platform_reports) / len(platform_reports), 1)
    else:
        overall_score = 0

    # ملخص شامل
    all_strengths = []
    all_weaknesses = []
    for r in platform_reports:
        all_strengths.extend(r.strengths)
        all_weaknesses.extend(r.weaknesses)

    # أكثر نقاط القوة تكراراً
    from collections import Counter
    top_strengths = [s for s, _ in Counter(all_strengths).most_common(3)]
    top_weaknesses = [w for w, _ in Counter(all_weaknesses).most_common(3)]

    summary_parts = []
    if top_strengths:
        summary_parts.append("نقاط القوة: " + "، ".join(top_strengths))
    if top_weaknesses:
        summary_parts.append("يحتاج تحسين: " + "، ".join(top_weaknesses))

    summary = " | ".join(summary_parts) if summary_parts else "حملة متوازنة"

    return CampaignQualityReport(
        campaign_id=campaign_id,
        product_name=product_name,
        platform_reports=platform_reports,
        overall_campaign_score=overall_score,
        summary=summary,
        generated_at=datetime.now().isoformat()
    )

def generate_ai_quality_feedback(
    product_name: str,
    ads_content: Dict,
    tone: str,
    dialect: str
) -> str:
    """توليد ملاحظات نوعية بالذكاء الاصطناعي للتحسين"""

    # بناء سياق للإعلانات
    ads_summary = ""
    for platform, ad in ads_content.items():
        if isinstance(ad, dict):
            ads_summary += f"\n--- {platform} ---\n"
            ads_summary += f"عنوان: {ad.get('headline', '')}\n"
            ads_summary += f"نص: {ad.get('body', '')}\n"
            ads_summary += f"CTA: {ad.get('cta', '')}\n"
            ads_summary += f"هاشتاغات: {', '.join(ad.get('hashtags', []))}\n"

    prompt = f"""أنت خبير تسويق رقمي ومحاضر في كتابة الإعلانات.
قيّم جودة الحملة التالية وقدم ملاحظات بناءة للتحسين:

المنتج: {product_name}
النبرة: {tone}
اللهجة: {dialect}

الإعلانات المولدة:
{ads_summary}

المطلوب:
1. تقييم عام من 10 للحملة
2. أفضل 3 نقاط قوة
3. أهم 3 نقاط ضعف تحتاج تحسين
4. 3 نصائح عملية محددة للتحسين (ليست عامة)
5. أي مشاكل في اللهجة العراقية (إذا مختارة)

اكتب بالعربية، بأسلوب مهني بناء، نقاط واضحة."""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        return f"تعذر توليد الملاحظات بالذكاء الاصطناعي: {e}"

def export_quality_report(report: CampaignQualityReport, format: str = "json") -> str:
    """تصدير تقرير الجودة"""
    data = {
        "campaign_id": report.campaign_id,
        "product_name": report.product_name,
        "overall_score": report.overall_campaign_score,
        "summary": report.summary,
        "generated_at": report.generated_at,
        "platforms": []
    }

    for pr in report.platform_reports:
        data["platforms"].append({
            "platform": pr.platform,
            "metrics": pr.metrics.to_dict(),
            "overall_score": pr.metrics.overall_score,
            "strengths": pr.strengths,
            "weaknesses": pr.weaknesses,
            "suggestions": pr.suggestions,
        })

    if format == "json":
        return json.dumps(data, ensure_ascii=False, indent=2)
    else:
        # تنسيق نصي للتقرير
        lines = [
            f"# تقرير جودة الحملة: {report.product_name}",
            f"التاريخ: {report.generated_at[:16]}",
            f"النتيجة الإجمالية: {report.overall_campaign_score}/10",
            f"الملخص: {report.summary}",
            "",
        ]
        for pr in report.platform_reports:
            lines.append(f"## {pr.platform} — {pr.metrics.overall_score}/10")
            lines.append(f"- الوضوح: {pr.metrics.clarity}/10")
            lines.append(f"- الإقناع: {pr.metrics.persuasion}/10")
            lines.append(f"- ملاءمة المنصة: {pr.metrics.platform_fit}/10")
            lines.append(f"- قوة CTA: {pr.metrics.cta_strength}/10")
            lines.append(f"- صلة الهاشتاغات: {pr.metrics.hashtag_relevance}/10")
            lines.append(f"- اتساق النبرة: {pr.metrics.tone_consistency}/10")
            lines.append(f"- الصلة الثقافية: {pr.metrics.cultural_relevance}/10")
            lines.append(f"- الاكتمال: {pr.metrics.completeness}/10")
            if pr.strengths:
                lines.append(f"✅ نقاط القوة: {', '.join(pr.strengths)}")
            if pr.weaknesses:
                lines.append(f"❌ نقاط الضعف: {', '.join(pr.weaknesses)}")
            if pr.suggestions:
                lines.append(f"💡 اقتراحات: {', '.join(pr.suggestions)}")
            lines.append("")
        return "\n".join(lines)

if __name__ == "__main__":
    # اختبار سريع
    test_ads = {
        "انستغرام": {
            "headline": "عطر ليالي بغداد — سحر العود والورد 🌹",
            "body": "عطر شرقي فاخر يدوم 12 ساعة، رائحة تأسر القلوب وتترك أثراً لا يُنسى. جربه الآن واغمر حواسك بالفخامة.",
            "cta": "اطلب الآن واحصل على توصيل مجاني!",
            "hashtags": ["عطور", "عود", "ورد", "فخامة", "بغداد", "عطر_شرقي", "توصيل_مجاني"]
        },
        "تيك توك": {
            "headline": "هذا العصر يغير حياتك! 🔥",
            "body": "شوف ليش الجميع يتكلم عن عطر ليالي بغداد... سر الرائحة اللي تدوم 12 ساعة كاملة!",
            "cta": "اضغط الرابط بالوصف واطلب نسختك قبل نفاد الكمية!",
            "hashtags": ["عطور", "تيك_توك", "عود", "فضيحة", "توصية", "عطر_اليوم"]
        }
    }

    report = evaluate_campaign("عطر ليالي بغداد", test_ads, "عراقية", "اللهجة العراقية", 1)
    print(f"النتيجة الإجمالية: {report.overall_campaign_score}/10")
    print(f"الملخص: {report.summary}")
    print("\n--- تفاصيل المنصات ---")
    for pr in report.platform_reports:
        print(f"\n{pr.platform}: {pr.metrics.overall_score}/10")
        print(f"  نقاط القوة: {pr.strengths}")
        print(f"  نقاط الضعف: {pr.weaknesses}")
        print(f"  اقتراحات: {pr.suggestions}")

    print("\n--- تقرير نصي ---")
    print(export_quality_report(report, "text"))

    print("\n--- ملاحظات AI ---")
    ai_feedback = generate_ai_quality_feedback("عطر ليالي بغداد", test_ads, "عراقية", "اللهجة العراقية")
    print(ai_feedback)