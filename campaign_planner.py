"""
مخطط الحملة - جدول نشر وتقسيم ميزانية
مجاني تماماً، يعمل محلياً
"""
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

class PlatformType(Enum):
    INSTAGRAM = "انستغرام"
    FACEBOOK = "فيسبوك"
    TIKTOK = "تيك توك"
    TWITTER = "تويتر (X)"
    LINKEDIN = "لينكدإن"

# أفضل أوقات النشر لكل منصة (بالتوقيت المحلي للمنطقة العربية)
BEST_POSTING_TIMES = {
    "انستغرام": ["10:00", "14:00", "19:00", "21:00"],
    "فيسبوك": ["09:00", "13:00", "17:00", "20:00"],
    "تيك توك": ["11:00", "15:00", "19:00", "22:00"],
    "تويتر (X)": ["08:00", "12:00", "16:00", "20:00"],
    "لينكدإن": ["08:00", "10:00", "13:00", "16:00"],
}

# تكرار النشر المقترح لكل منصة (أيام في الأسبوع)
POSTING_FREQUENCY = {
    "انستغرام": 5,      # 5 أيام في الأسبوع
    "فيسبوك": 4,        # 4 أيام
    "تيك توك": 6,       # 6 أيام (يحتاج استمرارية)
    "تويتر (X)": 7,     # يومي
    "لينكدإن": 3,       # 3 أيام (أيام عمل)
}

# أنواع المحتوى لكل منصة
CONTENT_TYPES = {
    "انستغرام": ["بوست صورة", "ريلز", "ستوري", "كاروسيل", "لايف"],
    "فيسبوك": ["بوست نصي", "بوست صورة", "فيديو", "فعالية", "استطلاع"],
    "تيك توك": ["فيديو قصير", "دويت", "ستيتش", "لايف", "تحدي"],
    "تويتر (X)": ["تغريدة", "ثريد", "استطلاع", "مساحة", "فيديو"],
    "لينكدإن": ["مقال", "بوست مهني", "صورة", "فيديو", "وثيقة"],
}

@dataclass
class ScheduledPost:
    """منشور مجدول"""
    id: str
    platform: str
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    content_type: str
    headline: str
    body: str
    cta: str
    hashtags: List[str]
    status: str = "مجدول"  # مجدول، منشور، ملغي
    notes: str = ""

@dataclass
class BudgetAllocation:
    """تخصيص ميزانية"""
    platform: str
    percentage: float
    amount: float
    objective: str  # وعي، تفاعل، تحويلات
    daily_budget: float = 0.0

@dataclass
class CampaignPlan:
    """خطة حملة كاملة"""
    campaign_id: Optional[int]
    product_name: str
    start_date: str
    end_date: str
    total_budget: float
    budget_allocations: List[BudgetAllocation]
    scheduled_posts: List[ScheduledPost]
    kpis: Dict[str, float]  # مؤشرات الأداء المستهدفة
    notes: str = ""

def generate_posting_schedule(
    platforms: List[str],
    start_date: str,
    end_date: str,
    ads_content: Dict,
    posts_per_week: Optional[Dict[str, int]] = None
) -> List[ScheduledPost]:
    """
    توليد جدول نشر تلقائي للحملة
    """
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    total_days = (end - start).days + 1

    if posts_per_week is None:
        posts_per_week = {p: POSTING_FREQUENCY.get(p, 3) for p in platforms}

    scheduled_posts = []
    post_counter = 0

    for platform in platforms:
        if platform not in ads_content:
            continue

        ad = ads_content[platform]
        frequency = posts_per_week.get(platform, 3)
        best_times = BEST_POSTING_TIMES.get(platform, ["12:00", "18:00"])
        content_types = CONTENT_TYPES.get(platform, ["بوست"])

        # حساب عدد المنشورات لكل منصة
        weeks = max(1, total_days / 7)
        total_posts_platform = int(weeks * frequency)

        # توزيع المنشورات على الأيام
        days_interval = max(1, total_days // total_posts_platform) if total_posts_platform > 0 else total_days

        for i in range(total_posts_platform):
            post_date = start + timedelta(days=i * days_interval)
            if post_date > end:
                break

            # تنويع نوع المحتوى والأوقات
            content_type = content_types[i % len(content_types)]
            post_time = best_times[i % len(best_times)]

            # تنويع المحتوى قليلاً لكل منشور
            headline_variations = [
                ad.get('headline', ''),
                f"🔥 {ad.get('headline', '')}",
                f"✨ {ad.get('headline', '')}",
                f"💡 {ad.get('headline', '')}",
            ]

            scheduled_posts.append(ScheduledPost(
                id=f"{platform}_{post_counter}",
                platform=platform,
                date=post_date.strftime("%Y-%m-%d"),
                time=post_time,
                content_type=content_type,
                headline=headline_variations[i % len(headline_variations)],
                body=ad.get('body', ''),
                cta=ad.get('cta', ''),
                hashtags=ad.get('hashtags', []),
                notes=f"منشور رقم {i+1} من {total_posts_platform} لـ {platform}"
            ))
            post_counter += 1

    # ترتيب حسب التاريخ والوقت
    scheduled_posts.sort(key=lambda p: (p.date, p.time))
    return scheduled_posts

def allocate_budget(
    platforms: List[str],
    total_budget: float,
    objectives: Optional[Dict[str, str]] = None,
    custom_allocation: Optional[Dict[str, float]] = None
) -> List[BudgetAllocation]:
    """
    تقسيم الميزانية على المنصات
    """
    if custom_allocation:
        # تخصيص مخصص من المستخدم
        allocations = []
        for platform in platforms:
            pct = custom_allocation.get(platform, 0)
            amount = total_budget * pct / 100
            days = 30  # افتراضي 30 يوم
            allocations.append(BudgetAllocation(
                platform=platform,
                percentage=pct,
                amount=round(amount, 2),
                objective=objectives.get(platform, "وعي") if objectives else "وعي",
                daily_budget=round(amount / days, 2) if days > 0 else 0
            ))
        return allocations

    # توزيع ذكي افتراضي بناءً على طبيعة المنصة
    default_weights = {
        "انستغرام": 30,
        "فيسبوك": 25,
        "تيك توك": 25,
        "تويتر (X)": 10,
        "لينكدإن": 10,
    }

    # وزن فقط للمنصات المختارة
    selected_weights = {p: default_weights.get(p, 10) for p in platforms}
    total_weight = sum(selected_weights.values())

    allocations = []
    campaign_days = 30  # افتراضي

    for platform in platforms:
        weight = selected_weights[platform]
        pct = (weight / total_weight) * 100
        amount = total_budget * pct / 100

        # تحديد الهدف الافتراضي لكل منصة
        default_objectives = {
            "انستغرام": "وعي وتفاعل",
            "فيسبوك": "تحويلات",
            "تيك توك": "وعي ووصول",
            "تويتر (X)": "تفاعل ونقاش",
            "لينكدإن": "عملاء محتملون (B2B)",
        }

        allocations.append(BudgetAllocation(
            platform=platform,
            percentage=round(pct, 1),
            amount=round(amount, 2),
            objective=objectives.get(platform, default_objectives.get(platform, "وعي")) if objectives else default_objectives.get(platform, "وعي"),
            daily_budget=round(amount / campaign_days, 2)
        ))

    return allocations

def generate_kpis(platforms: List[str], total_budget: float) -> Dict[str, float]:
    """
    توليد مؤشرات أداء مستهدفة (KPIs) بناءً على المنصات والميزانية
    """
    # معايير تقريبية لكل منصة (لكل 100 دولار)
    benchmarks = {
        "انستغرام": {"impressions_per_100": 15000, "clicks_per_100": 300, "conversions_per_100": 15},
        "فيسبوك": {"impressions_per_100": 12000, "clicks_per_100": 250, "conversions_per_100": 20},
        "تيك توك": {"impressions_per_100": 25000, "clicks_per_100": 200, "conversions_per_100": 10},
        "تويتر (X)": {"impressions_per_100": 8000, "clicks_per_100": 150, "conversions_per_100": 5},
        "لينكدإن": {"impressions_per_100": 5000, "clicks_per_100": 100, "conversions_per_100": 8},
    }

    kpis = {
        "total_impressions": 0,
        "total_clicks": 0,
        "total_conversions": 0,
        "estimated_cpc": 0,
        "estimated_cpm": 0,
        "estimated_cpa": 0,
    }

    for platform in platforms:
        bench = benchmarks.get(platform, {"impressions_per_100": 10000, "clicks_per_100": 200, "conversions_per_100": 10})
        # نفترض توزيع متساوي للميزانية للحساب التقريبي
        platform_budget = total_budget / len(platforms) if platforms else 0
        multiplier = platform_budget / 100

        kpis["total_impressions"] += bench["impressions_per_100"] * multiplier
        kpis["total_clicks"] += bench["clicks_per_100"] * multiplier
        kpis["total_conversions"] += bench["conversions_per_100"] * multiplier

    # تقريب
    kpis["total_impressions"] = round(kpis["total_impressions"])
    kpis["total_clicks"] = round(kpis["total_clicks"])
    kpis["total_conversions"] = round(kpis["total_conversions"])

    if kpis["total_clicks"] > 0:
        kpis["estimated_cpc"] = round(total_budget / kpis["total_clicks"], 2)
    if kpis["total_impressions"] > 0:
        kpis["estimated_cpm"] = round((total_budget / kpis["total_impressions"]) * 1000, 2)
    if kpis["total_conversions"] > 0:
        kpis["estimated_cpa"] = round(total_budget / kpis["total_conversions"], 2)

    return kpis

def create_campaign_plan(
    campaign_id: Optional[int],
    product_name: str,
    platforms: List[str],
    ads_content: Dict,
    start_date: str,
    end_date: str,
    total_budget: float,
    custom_budget_allocation: Optional[Dict[str, float]] = None,
    custom_objectives: Optional[Dict[str, str]] = None,
    posts_per_week: Optional[Dict[str, int]] = None
) -> CampaignPlan:
    """
    إنشاء خطة حملة كاملة
    """
    budget_allocations = allocate_budget(platforms, total_budget, custom_objectives, custom_budget_allocation)
    scheduled_posts = generate_posting_schedule(platforms, start_date, end_date, ads_content, posts_per_week)
    kpis = generate_kpis(platforms, total_budget)

    return CampaignPlan(
        campaign_id=campaign_id,
        product_name=product_name,
        start_date=start_date,
        end_date=end_date,
        total_budget=total_budget,
        budget_allocations=budget_allocations,
        scheduled_posts=scheduled_posts,
        kpis=kpis
    )

def export_plan_to_csv(plan: CampaignPlan, filepath: str):
    """تصدير الخطة لملف CSV"""
    import csv
    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        # رأس الصفحة
        writer.writerow(["خطة حملة:", plan.product_name])
        writer.writerow(["الفترة:", f"{plan.start_date} إلى {plan.end_date}"])
        writer.writerow(["الميزانية الإجمالية:", f"{plan.total_budget:,.2f} دولار"])
        writer.writerow([])
        writer.writerow(["تخصيص الميزانية"])
        writer.writerow(["المنصة", "النسبة %", "المبلغ", "الهدف", "الميزانية اليومية"])
        for b in plan.budget_allocations:
            writer.writerow([b.platform, f"{b.percentage}%", f"{b.amount:,.2f}", b.objective, f"{b.daily_budget:,.2f}"])
        writer.writerow([])
        writer.writerow(["جدول النشر"])
        writer.writerow(["التاريخ", "الوقت", "المنصة", "نوع المحتوى", "العنوان", "الحالة"])
        for p in plan.scheduled_posts:
            writer.writerow([p.date, p.time, p.platform, p.content_type, p.headline, p.status])
        writer.writerow([])
        writer.writerow(["مؤشرات الأداء المستهدفة (KPIs)"])
        for k, v in plan.kpis.items():
            writer.writerow([k, v])

def export_plan_to_json(plan: CampaignPlan) -> str:
    """تصدير الخطة كـ JSON"""
    data = asdict(plan)
    # تحويل Enum إلى string
    return json.dumps(data, ensure_ascii=False, indent=2)

def import_plan_from_json(json_str: str) -> CampaignPlan:
    """استيراد خطة من JSON"""
    data = json.loads(json_str)
    # إعادة بناء الكائنات
    data['budget_allocations'] = [BudgetAllocation(**b) for b in data['budget_allocations']]
    data['scheduled_posts'] = [ScheduledPost(**p) for p in data['scheduled_posts']]
    return CampaignPlan(**data)

# دوال مساعدة للواجهة
def get_platform_emoji(platform: str) -> str:
    emojis = {
        "انستغرام": "📸",
        "فيسبوك": "📘",
        "تيك توك": "🎵",
        "تويتر (X)": "🐦",
        "لينكدإن": "💼",
    }
    return emojis.get(platform, "📱")

def format_currency(amount: float) -> str:
    return f"{amount:,.2f} $"

if __name__ == "__main__":
    # اختبار سريع
    test_ads = {
        "انستغرام": {"headline": "عطر ليالي بغداد", "body": "رائحة تأسر القلوب", "cta": "اطلب الآن", "hashtags": ["عطور", "بغداد"]},
        "تيك توك": {"headline": "جرب العطر", "body": "أفضل عطر بالعراق", "cta": "اشترِ الآن", "hashtags": ["عطور", "تيك توك"]},
    }

    plan = create_campaign_plan(
        campaign_id=1,
        product_name="عطر ليالي بغداد",
        platforms=["انستغرام", "تيك توك"],
        ads_content=test_ads,
        start_date="2025-01-15",
        end_date="2025-02-15",
        total_budget=1000
    )

    print(f"الخطة: {plan.product_name}")
    print(f"الميزانية: {plan.total_budget}")
    print(f"عدد المنشورات: {len(plan.scheduled_posts)}")
    print(f"KPIs: {plan.kpis}")
    print("\n✅ مخطط الحملة يعمل بنجاح!")