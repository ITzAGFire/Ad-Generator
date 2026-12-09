import streamlit as st
import json
import pandas as pd
from datetime import datetime, timedelta
from generator import generate_ad, generate_single_ad
from database import (
    save_campaign, get_campaign, get_all_campaigns, search_campaigns,
    delete_campaign, get_stats, update_campaign_analytics, get_campaign_analytics
)
from campaign_planner import (
    create_campaign_plan, export_plan_to_csv, export_plan_to_json,
    CampaignPlan, BudgetAllocation, ScheduledPost,
    get_platform_emoji, format_currency,
    BEST_POSTING_TIMES, POSTING_FREQUENCY, CONTENT_TYPES
)
from quality_evaluator import (
    evaluate_campaign, export_quality_report, generate_ai_quality_feedback,
    CampaignQualityReport, AdQualityReport
)

st.set_page_config(
    page_title="AI Marketing & Ad Campaign Generator",
    page_icon="📢",
    layout="wide",
    initial_sidebar_state="auto"
)

# دعم العرض من اليمين لليسار للمحتوى مع الحفاظ على تموضع السيدبار الأصلي
st.markdown(
    """
    <style>
    .stApp {
        direction: ltr;
        overflow-x: hidden;
    }

    [data-testid="stMainBlockContainer"],
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarContent"] label,
    [data-testid="stSidebarContent"] p,
    [data-testid="stSidebarContent"] div,
    .platform-card,
    .campaign-list-item,
    .plan-post-card,
    .kpi-card,
    .quality-score-card {
        direction: rtl;
        text-align: right;
    }

    .platform-card {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        border-right: 4px solid #4CAF50;
    }
    .platform-card h3 {
        margin-top: 0;
        color: #1b5e20 !important;
    }
    .platform-card, .platform-card p, .platform-card div {
        color: #1f2937 !important;
    }
    .campaign-list-item, .campaign-list-item p, .campaign-list-item div,
    .plan-post-card, .plan-post-card p, .plan-post-card div,
    .kpi-card, .quality-score-card, .quality-score-card p {
        color: #1f2937 !important;
    }
    .hashtag {
        display: inline-block;
        background: #E8F5E9;
        color: #2E7D32;
        padding: 4px 10px;
        border-radius: 16px;
        margin: 2px;
        font-size: 0.85em;
    }
    .cta-button {
        background: #4CAF50;
        color: white;
        padding: 10px 24px;
        border-radius: 8px;
        font-weight: bold;
        display: inline-block;
        margin-top: 10px;
    }
    .campaign-list-item {
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 15px;
        margin: 8px 0;
        transition: box-shadow 0.2s;
    }
    .campaign-list-item:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
    }
    .stat-number { font-size: 2.5em; font-weight: bold; }
    .stat-label { font-size: 0.9em; opacity: 0.9; }
    .plan-post-card {
        background: white;
        border: 1px solid #e8e8e8;
        border-radius: 8px;
        padding: 12px;
        margin: 6px 0;
        border-right: 3px solid #667eea;
    }
    .budget-row {
        display: flex;
        justify-content: space-between;
        padding: 8px 0;
        border-bottom: 1px solid #f0f0f0;
    }
    .kpi-card {
        background: #f5f5f5;
        border-radius: 8px;
        padding: 15px;
        text-align: center;
    }
    .kpi-value { font-size: 1.8em; font-weight: bold; color: #667eea; }
    .kpi-label { font-size: 0.85em; color: #666; }
    .quality-score-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 2px solid #e0e0e0;
    }
    .quality-score-excellent { border-color: #4CAF50; }
    .quality-score-good { border-color: #8BC34A; }
    .quality-score-fair { border-color: #FFC107; }
    .quality-score-poor { border-color: #f44336; }
    .score-circle {
        width: 100px;
        height: 100px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 10px;
        font-size: 2em;
        font-weight: bold;
        color: white;
    }
    .metric-bar {
        height: 8px;
        border-radius: 4px;
        background: #e0e0e0;
        overflow: hidden;
        margin: 4px 0;
    }
    .metric-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.5s;
    }
    .strength-tag {
        background: #E8F5E9;
        color: #2E7D32;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8em;
        margin: 2px;
        display: inline-block;
    }
    .weakness-tag {
        background: #FFEBEE;
        color: #C62828;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8em;
        margin: 2px;
        display: inline-block;
    }
    .suggestion-tag {
        background: #E3F2FD;
        color: #1565C0;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8em;
        margin: 2px;
        display: inline-block;
    }

    @media (max-width: 768px) {
        h1 {
            font-size: 1.45rem !important;
            line-height: 1.4 !important;
        }
        [data-testid="stSidebar"] {
            width: 85vw !important;
            max-width: 320px !important;
        }
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# تهيئة حالة الجلسة
if "generated_results" not in st.session_state:
    st.session_state.generated_results = None
if "current_campaign_id" not in st.session_state:
    st.session_state.current_campaign_id = None
if "show_saved_campaign" not in st.session_state:
    st.session_state.show_saved_campaign = None
if "campaign_plan" not in st.session_state:
    st.session_state.campaign_plan = None
if "quality_report" not in st.session_state:
    st.session_state.quality_report = None

st.title("📢 مولّد الحملات الإعلانية بالذكاء الاصطناعي")
st.caption("AI Marketing & Ad Campaign Generator")

# تبويبات رئيسية
main_tabs = st.tabs(["🎯 توليد حملة", "📅 مخطط الحملة", "📊 تقييم الجودة", "📚 حملاتي المحفوظة", "📈 لوحة التحكم"])

# ==================== تبويب التوليد ====================
with main_tabs[0]:
    with st.sidebar:
        st.header("⚙️ إعدادات الحملة")

        product = st.text_input("اسم المنتج", placeholder="مثال: عطر ليالي بغداد", key="gen_product")
        description = st.text_area("وصف المنتج", placeholder="مثال: عطر شرقي فاخر برائحة العود والورد، يدوم 12 ساعة", height=100, key="gen_desc")
        audience = st.text_input("الجمهور المستهدف", placeholder="مثال: نساء ورجال من 25 إلى 45 سنة", key="gen_audience")

        st.divider()

        platforms = st.multiselect(
            "المنصات (اختر متعددة)",
            ["انستغرام", "فيسبوك", "تيك توك", "تويتر (X)", "لينكدإن"],
            default=["انستغرام", "تيك توك"],
            help="يمكنك اختيار عدة منصات وتوليد إعلانات مخصصة لكل واحدة بضغطة واحدة",
            key="gen_platforms"
        )

        tone = st.selectbox(
            "نبرة الإعلان",
            ["فخم وأنيق", "مرح وخفيف", "رسمي", "عاطفي", "حماسي", "عراقية"],
            index=5,
            help="النبرة 'عراقية' تستخدم اللهجة العراقية الدارجة",
            key="gen_tone"
        )

        dialect = st.radio(
            "اللهجة",
            ["العربية الفصحى", "اللهجة العراقية"],
            index=1 if tone == "عراقية" else 0,
            horizontal=True,
            key="gen_dialect"
        )

        if tone == "عراقية":
            dialect = "اللهجة العراقية"
            st.info("🇮🇶 النبرة العراقية تفرض اللهجة العراقية تلقائياً")

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            generate_btn = st.button("🚀 ولّد الحملة كاملة", type="primary", use_container_width=True, disabled=not platforms)
        with col2:
            save_btn = st.button("💾 احفظ الحملة", use_container_width=True, disabled=st.session_state.generated_results is None)

    # منطقة النتائج
    if generate_btn:
        if not product or not description or not audience:
            st.warning("⚠️ عبّي كل الحقول أولاً: الاسم، الوصف، الجمهور")
        else:
            with st.spinner(f"جاري توليد إعلانات لـ {len(platforms)} منصة..."):
                try:
                    results = generate_ad(product, description, audience, platforms, tone, dialect)
                    st.session_state.generated_results = {
                        "product": product,
                        "description": description,
                        "audience": audience,
                        "platforms": platforms,
                        "tone": tone,
                        "dialect": dialect,
                        "ads": results,
                        "timestamp": datetime.now().isoformat()
                    }
                    st.session_state.current_campaign_id = None
                    st.session_state.campaign_plan = None
                    st.session_state.quality_report = None
                    st.success(f"✅ تم توليد الحملة لـ {len(results)} منصة!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ صار خطأ: {e}")
                    st.exception(e)

    if save_btn and st.session_state.generated_results:
        data = st.session_state.generated_results
        try:
            campaign_id = save_campaign(
                data["product"], data["description"], data["audience"],
                data["platforms"], data["tone"], data["dialect"], data["ads"]
            )
            st.session_state.current_campaign_id = campaign_id
            st.success(f"✅ تم حفظ الحملة برقم: {campaign_id}")
        except Exception as e:
            st.error(f"خطأ في الحفظ: {e}")

    # عرض النتائج المولدة
    if st.session_state.generated_results:
        data = st.session_state.generated_results
        results = data["ads"]

        st.success(f"✅ حملة جاهزة: **{data['product']}** — {len(results)} منصة — نبرة: {data['tone']} — {data['dialect']}")

        tabs = st.tabs([f"📱 {p}" for p in data["platforms"]])

        for i, platform in enumerate(data["platforms"]):
            with tabs[i]:
                ad = results.get(platform, {})
                if ad:
                    st.markdown(f"""
                    <div class="platform-card">
                        <h3>{ad.get('headline', '')}</h3>
                        <p>{ad.get('body', '')}</p>
                        <div class="cta-button">{ad.get('cta', '')}</div>
                        <div style="margin-top: 15px;">
                            {''.join([f'<span class="hashtag">#{tag}</span>' for tag in ad.get('hashtags', [])])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    with st.expander("📋 انسخ النص الكامل"):
                        full_text = f"{ad.get('headline', '')}\n\n{ad.get('body', '')}\n\n{ad.get('cta', '')}\n\n{' '.join(['#'+tag for tag in ad.get('hashtags', [])])}"
                        st.code(full_text, language=None)

        # تحميل JSON
        json_str = json.dumps(results, ensure_ascii=False, indent=2)
        st.download_button(
            "💾 تحميل الحملة كـ JSON",
            json_str,
            file_name=f"campaign_{data['product'].replace(' ', '_')}.json",
            mime="application/json",
            use_container_width=True
        )

# ==================== تبويب مخطط الحملة ====================
with main_tabs[1]:
    st.header("📅 مخطط الحملة — جدول نشر وتقسيم ميزانية")

    if not st.session_state.generated_results:
        st.info("👈 ابدأ بتوليد حملة من تبويب **'توليد حملة'** أولاً، ثم ارجع لهنا لبناء الخطة.")
    else:
        data = st.session_state.generated_results
        platforms = data["platforms"]
        ads_content = data["ads"]

        st.success(f"✅ جاهز للبناء: **{data['product']}** على {len(platforms)} منصة")

        # إعدادات الخطة
        with st.expander("⚙️ إعدادات الخطة", expanded=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                start_date = st.date_input("📅 تاريخ البداية", value=datetime.now().date() + timedelta(days=1), key="plan_start")
                end_date = st.date_input("📅 تاريخ النهاية", value=datetime.now().date() + timedelta(days=30), key="plan_end")
            with col2:
                total_budget = st.number_input("💰 الميزانية الإجمالية ($)", min_value=0.0, value=1000.0, step=100.0, key="plan_budget")
                campaign_days = (end_date - start_date).days + 1
                st.caption(f"مدة الحملة: {campaign_days} يوم")
            with col3:
                st.write("**أهداف المنصات** (اختياري)")
                objectives = {}
                for p in platforms:
                    objectives[p] = st.selectbox(
                        f"{get_platform_emoji(p)} {p}",
                        ["وعي", "تفاعل", "تحويلات", "عملاء محتملين", "وصول"],
                        key=f"obj_{p}"
                    )

        # تخصيص ميزانية مخصص (اختياري)
        with st.expander("💸 تخصيص ميزانية مخصص (اختياري - اتركه فارغاً للتوزيع الذكي)"):
            st.caption("أدخل النسبة المئوية لكل منصة، المجموع يجب أن يكون 100%")
            custom_alloc = {}
            cols = st.columns(len(platforms))
            remaining = 100
            for i, p in enumerate(platforms):
                with cols[i]:
                    default_pct = round(100 / len(platforms))
                    custom_alloc[p] = st.number_input(
                        f"{get_platform_emoji(p)} {p} %",
                        min_value=0, max_value=100, value=default_pct,
                        key=f"alloc_{p}"
                    )
                    remaining -= custom_alloc[p]
            if remaining != 0:
                st.warning(f"⚠️ المجموع: {sum(custom_alloc.values())}% — يجب أن يكون 100%")
            else:
                st.success("✅ المجموع 100%")

        # تكرار النشر
        with st.expander("📝 إعدادات تكرار النشر"):
            posts_per_week = {}
            cols = st.columns(len(platforms))
            for i, p in enumerate(platforms):
                with cols[i]:
                    default_freq = POSTING_FREQUENCY.get(p, 3)
                    posts_per_week[p] = st.slider(
                        f"{get_platform_emoji(p)} {p}",
                        min_value=1, max_value=7, value=default_freq,
                        key=f"freq_{p}",
                        help=f"الأيام في الأسبوع (الافتراضي: {default_freq})"
                    )

        # زر إنشاء الخطة
        if st.button("🎯 إنشاء خطة الحملة الكاملة", type="primary", use_container_width=True):
            if remaining != 0 and sum(custom_alloc.values()) > 0:
                st.error("أصلح تخصيص الميزانية أولاً")
            elif start_date >= end_date:
                st.error("تاريخ البداية يجب أن يكون قبل تاريخ النهاية")
            else:
                with st.spinner("جاري بناء خطة الحملة..."):
                    try:
                        plan = create_campaign_plan(
                            campaign_id=st.session_state.current_campaign_id,
                            product_name=data["product"],
                            platforms=platforms,
                            ads_content=ads_content,
                            start_date=start_date.strftime("%Y-%m-%d"),
                            end_date=end_date.strftime("%Y-%m-%d"),
                            total_budget=total_budget,
                            custom_budget_allocation=custom_alloc if sum(custom_alloc.values()) == 100 else None,
                            custom_objectives=objectives,
                            posts_per_week=posts_per_week
                        )
                        st.session_state.campaign_plan = plan
                        st.success(f"✅ تم إنشاء الخطة! {len(plan.scheduled_posts)} منشور مجدول على مدار {campaign_days} يوم")
                        st.rerun()
                    except Exception as e:
                        st.error(f"خطأ: {e}")
                        st.exception(e)

        # عرض الخطة
        if st.session_state.campaign_plan:
            plan = st.session_state.campaign_plan

            st.divider()
            st.subheader(f"📋 خطة حملة: {plan.product_name}")

            # ملخص سريع
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("📅 المدة", f"{campaign_days} يوم")
            with col2:
                st.metric("💰 الميزانية", format_currency(plan.total_budget))
            with col3:
                st.metric("📝 منشورات", len(plan.scheduled_posts))
            with col4:
                st.metric("📱 منصات", len(plan.budget_allocations))

            # تبويبات الخطة
            plan_tabs = st.tabs(["💰 الميزانية", "📅 جدول النشر", "🎯 KPIs المستهدفة", "📤 تصدير"])

            # ---- تبويب الميزانية ----
            with plan_tabs[0]:
                st.subheader("💰 توزيع الميزانية")

                budget_df = pd.DataFrame([
                    {
                        "المنصة": f"{get_platform_emoji(b.platform)} {b.platform}",
                        "النسبة %": f"{b.percentage}%",
                        "المبلغ": format_currency(b.amount),
                        "الهدف": b.objective,
                        "الميزانية اليومية": format_currency(b.daily_budget)
                    }
                    for b in plan.budget_allocations
                ])
                st.dataframe(budget_df, use_container_width=True, hide_index=True)

                chart_df = pd.DataFrame([
                    {"المنصة": b.platform, "المبلغ": b.amount}
                    for b in plan.budget_allocations
                ])
                st.bar_chart(chart_df.set_index("المنصة")["المبلغ"])

                st.markdown(f"""
                <div style="background: #E8F5E9; padding: 15px; border-radius: 8px; margin-top: 10px;">
                    <strong>الإجمالي:</strong> {format_currency(sum(b.amount for b in plan.budget_allocations))}
                </div>
                """, unsafe_allow_html=True)

            # ---- تبويب جدول النشر ----
            with plan_tabs[1]:
                st.subheader("📅 جدول النشر المجدول")
                st.caption(f"إجمالي {len(plan.scheduled_posts)} منشور — مرتبة زمنياً")

                col_f1, col_f2 = st.columns(2)
                with col_f1:
                    filter_platform = st.selectbox("تصفية بالمنصة", ["الكل"] + platforms, key="filter_plat")
                with col_f2:
                    filter_status = st.selectbox("تصفية بالحالة", ["الكل", "مجدول", "منشور", "ملغي"], key="filter_status")

                filtered_posts = plan.scheduled_posts
                if filter_platform != "الكل":
                    filtered_posts = [p for p in filtered_posts if p.platform == filter_platform]
                if filter_status != "الكل":
                    filtered_posts = [p for p in filtered_posts if p.status == filter_status]

                for post in filtered_posts[:50]:
                    status_color = {"مجدول": "#2196F3", "منشور": "#4CAF50", "ملغي": "#f44336"}.get(post.status, "#999")
                    st.markdown(f"""
                    <div class="plan-post-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                            <strong>{get_platform_emoji(post.platform)} {post.platform}</strong>
                            <span style="background: {status_color}; color: white; padding: 2px 10px; border-radius: 12px; font-size: 0.75em;">{post.status}</span>
                        </div>
                        <div style="display: flex; gap: 15px; font-size: 0.9em; color: #666; margin-bottom: 8px;">
                            <span>📅 {post.date}</span>
                            <span>🕐 {post.time}</span>
                            <span>📝 {post.content_type}</span>
                        </div>
                        <div style="font-weight: 600; margin-bottom: 4px;">{post.headline}</div>
                        <div style="font-size: 0.9em; color: #555;">{post.body[:100]}{'...' if len(post.body) > 100 else ''}</div>
                        <div style="margin-top: 8px; font-size: 0.8em;">
                            {' '.join([f'<span class="hashtag">#{tag}</span>' for tag in post.hashtags[:5]])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                if len(filtered_posts) > 50:
                    st.caption(f"يتم عرض أول 50 منشور من {len(filtered_posts)} — استخدم التصفية لتقليل العدد")

            # ---- تبويب KPIs ----
            with plan_tabs[2]:
                st.subheader("🎯 مؤشرات الأداء المستهدفة (KPIs)")

                kpis = plan.kpis
                col_k1, col_k2, col_k3, col_k4 = st.columns(4)
                with col_k1:
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{kpis['total_impressions']:,}</div>
                        <div class="kpi-label">إجمالي الظهور (Impressions)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_k2:
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{kpis['total_clicks']:,}</div>
                        <div class="kpi-label">إجمالي النقرات (Clicks)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_k3:
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{kpis['total_conversions']:,}</div>
                        <div class="kpi-label">إجمالي التحويلات (Conversions)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_k4:
                    ctr = (kpis['total_clicks'] / kpis['total_impressions'] * 100) if kpis['total_impressions'] > 0 else 0
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{ctr:.2f}%</div>
                        <div class="kpi-label">معدل النقر (CTR)</div>
                    </div>
                    """, unsafe_allow_html=True)

                col_k5, col_k6, col_k7 = st.columns(3)
                with col_k5:
                    st.markdown(f"""
                    <div class="kpi-card" style="background: #FFF3E0;">
                        <div class="kpi-value" style="color: #E65100;">{kpis['estimated_cpc']}</div>
                        <div class="kpi-label">التكلفة المتوقعة للنقرة (CPC)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_k6:
                    st.markdown(f"""
                    <div class="kpi-card" style="background: #E3F2FD;">
                        <div class="kpi-value" style="color: #1565C0;">{kpis['estimated_cpm']}</div>
                        <div class="kpi-label">التكلفة المتوقعة للألف ظهور (CPM)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_k7:
                    st.markdown(f"""
                    <div class="kpi-card" style="background: #FCE4EC;">
                        <div class="kpi-value" style="color: #C2185B;">{kpis['estimated_cpa']}</div>
                        <div class="kpi-label">التكلفة المتوقعة للتحويل (CPA)</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.caption("⚠️ هذه تقديرات تقريبية مبنية على معايير صناعية عامة. النتائج الفعلية تختلف حسب جودة الإعلان، الاستهداف، والمنافسة.")

            # ---- تبويب التصدير ----
            with plan_tabs[3]:
                st.subheader("📤 تصدير الخطة")

                col_exp1, col_exp2 = st.columns(2)

                with col_exp1:
                    st.markdown("**📊 تصدير CSV (للإكسل/جوجل شيتس)**")
                    if st.button("📥 تحميل CSV", use_container_width=True):
                        try:
                            import io
                            output = io.StringIO()
                            export_plan_to_csv(plan, output)
                            csv_data = output.getvalue()
                            st.download_button(
                                "⬇️ تنزيل ملف CSV",
                                csv_data.encode('utf-8-sig'),
                                file_name=f"plan_{plan.product_name.replace(' ', '_')}_{plan.start_date}.csv",
                                mime="text/csv",
                                use_container_width=True
                            )
                            st.success("✅ جاهز للتحميل!")
                        except Exception as e:
                            st.error(f"خطأ: {e}")

                with col_exp2:
                    st.markdown("**📄 تصدير JSON (للبرمجة/النسخ الاحتياطي)**")
                    json_str = export_plan_to_json(plan)
                    st.download_button(
                        "⬇️ تنزيل JSON",
                        json_str,
                        file_name=f"plan_{plan.product_name.replace(' ', '_')}_{plan.start_date}.json",
                        mime="application/json",
                        use_container_width=True
                    )

                with st.expander("👁️ معاينة JSON"):
                    st.code(json_str[:2000] + ("..." if len(json_str) > 2000 else ""), language="json")

# ==================== تبويب تقييم الجودة ====================
with main_tabs[2]:
    st.header("📊 تقييم جودة الإعلانات")

    if not st.session_state.generated_results:
        st.info("👈 ابدأ بتوليد حملة من تبويب **'توليد حملة'** أولاً، ثم قيم جودتها هنا.")
    else:
        data = st.session_state.generated_results
        platforms = data["platforms"]
        ads_content = data["ads"]
        tone = data["tone"]
        dialect = data["dialect"]

        st.success(f"✅ جاهز للتقييم: **{data['product']}** — {len(platforms)} منصة — {tone} — {dialect}")

        col_eval1, col_eval2 = st.columns([1, 3])
        with col_eval1:
            if st.button("🔍 قيّم الجودة الآن", type="primary", use_container_width=True):
                with st.spinner("جاري تحليل جودة الإعلانات..."):
                    try:
                        report = evaluate_campaign(
                            product_name=data["product"],
                            ads_content=ads_content,
                            tone=tone,
                            dialect=dialect,
                            campaign_id=st.session_state.current_campaign_id
                        )
                        st.session_state.quality_report = report
                        st.success("✅ تم التقييم!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"خطأ في التقييم: {e}")

            if st.button("🤖 ملاحظات AI للتحسين", use_container_width=True):
                with st.spinner("جاري توليد ملاحظات ذكية..."):
                    try:
                        ai_feedback = generate_ai_quality_feedback(
                            data["product"], ads_content, tone, dialect
                        )
                        st.session_state.ai_feedback = ai_feedback
                        st.success("✅ تم!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"خطأ: {e}")

        with col_eval2:
            if st.session_state.quality_report:
                report = st.session_state.quality_report
                score = report.overall_campaign_score

                # تحديد لون الدرجة
                if score >= 8:
                    score_class = "quality-score-excellent"
                    score_bg = "linear-gradient(135deg, #4CAF50, #8BC34A)"
                    score_label = "ممتاز 🏆"
                elif score >= 6.5:
                    score_class = "quality-score-good"
                    score_bg = "linear-gradient(135deg, #8BC34A, #CDDC39)"
                    score_label = "جيد 👍"
                elif score >= 5:
                    score_class = "quality-score-fair"
                    score_bg = "linear-gradient(135deg, #FFC107, #FF9800)"
                    score_label = "مقبول ⚠️"
                else:
                    score_class = "quality-score-poor"
                    score_bg = "linear-gradient(135deg, #f44336, #FF5722)"
                    score_label = "يحتاج تحسين ❌"

                st.markdown(f"""
                <div class="quality-score-card {score_class}" style="border-image: {score_bg} 1;">
                    <div class="score-circle" style="background: {score_bg};">{score}/10</div>
                    <h3 style="margin: 5px 0;">{score_label}</h3>
                    <p style="color: #666;">{report.summary}</p>
                </div>
                """, unsafe_allow_html=True)

        st.divider()

        # عرض التقرير المفصل
        if st.session_state.quality_report:
            report = st.session_state.quality_report

            # ملخص المنصات
            st.subheader("📋 تقييم كل منصة")

            platform_cols = st.columns(len(report.platform_reports))
            for i, pr in enumerate(report.platform_reports):
                with platform_cols[i]:
                    score = pr.metrics.overall_score
                    if score >= 8:
                        badge = "🟢"
                    elif score >= 6.5:
                        badge = "🟡"
                    else:
                        badge = "🔴"

                    st.markdown(f"""
                    <div class="quality-score-card" style="border-right: 4px solid {'#4CAF50' if score >= 8 else '#FFC107' if score >= 6.5 else '#f44336'};">
                        <h4>{badge} {get_platform_emoji(pr.platform)} {pr.platform}</h4>
                        <div class="score-circle" style="width: 70px; height: 70px; font-size: 1.5em; background: {'#4CAF50' if score >= 8 else '#FFC107' if score >= 6.5 else '#f44336'};">{score}/10</div>
                    </div>
                    """, unsafe_allow_html=True)

            st.divider()

            # تفصيل كل منصة
            for pr in report.platform_reports:
                with st.expander(f"📱 {get_platform_emoji(pr.platform)} {pr.platform} — {pr.metrics.overall_score}/10", expanded=True):
                    # المقاييس كأشرطة
                    metrics = pr.metrics
                    metric_data = [
                        ("وضوح الرسالة", metrics.clarity, "#4CAF50"),
                        ("قوة الإقناع", metrics.persuasion, "#2196F3"),
                        ("ملاءمة المنصة", metrics.platform_fit, "#9C27B0"),
                        ("قوة CTA", metrics.cta_strength, "#FF9800"),
                        ("صلة الهاشتاغات", metrics.hashtag_relevance, "#00BCD4"),
                        ("اتساق النبرة", metrics.tone_consistency, "#795548"),
                        ("الصلة الثقافية", metrics.cultural_relevance, "#E91E63"),
                        ("الاكتمال", metrics.completeness, "#607D8B"),
                    ]

                    for label, value, color in metric_data:
                        st.markdown(f"""
                        <div style="margin: 8px 0;">
                            <div style="display: flex; justify-content: space-between; font-size: 0.9em;">
                                <span>{label}</span>
                                <strong>{value}/10</strong>
                            </div>
                            <div class="metric-bar">
                                <div class="metric-fill" style="width: {value*10}%; background: {color};"></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                    # نقاط القوة/الضعف/اقتراحات
                    col_s, col_w, col_g = st.columns(3)
                    with col_s:
                        st.markdown("**✅ نقاط القوة**")
                        if pr.strengths:
                            for s in pr.strengths:
                                st.markdown(f'<span class="strength-tag">{s}</span>', unsafe_allow_html=True)
                        else:
                            st.caption("لا توجد")
                    with col_w:
                        st.markdown("**❌ نقاط الضعف**")
                        if pr.weaknesses:
                            for w in pr.weaknesses:
                                st.markdown(f'<span class="weakness-tag">{w}</span>', unsafe_allow_html=True)
                        else:
                            st.caption("لا توجد")
                    with col_g:
                        st.markdown("**💡 اقتراحات التحسين**")
                        if pr.suggestions:
                            for g in pr.suggestions:
                                st.markdown(f'<span class="suggestion-tag">{g}</span>', unsafe_allow_html=True)
                        else:
                            st.caption("لا توجد")

            # ملاحظات AI
            if "ai_feedback" in st.session_state:
                st.divider()
                st.subheader("🤖 ملاحظات الذكاء الاصطناعي للتحسين")
                st.markdown(st.session_state.ai_feedback)

            # تصدير التقرير
            st.divider()
            st.subheader("📤 تصدير تقرير الجودة")

            col_exp1, col_exp2 = st.columns(2)
            with col_exp1:
                json_report = export_quality_report(report, "json")
                st.download_button(
                    "📄 تحميل JSON",
                    json_report,
                    file_name=f"quality_{report.product_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json",
                    use_container_width=True
                )
            with col_exp2:
                text_report = export_quality_report(report, "text")
                st.download_button(
                    "📝 تحميل تقرير نصي",
                    text_report,
                    file_name=f"quality_{report.product_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )

# ==================== تبويب الحملات المحفوظة ====================
with main_tabs[3]:
    st.header("📚 الحملات المحفوظة")

    col_search, col_refresh = st.columns([3, 1])
    with col_search:
        search_query = st.text_input("🔍 بحث", placeholder="اكتب اسم منتج للبحث...", key="search_campaigns")
    with col_refresh:
        if st.button("🔄 تحديث", use_container_width=True):
            st.rerun()

    if search_query:
        campaigns = search_campaigns(search_query, limit=30)
    else:
        campaigns = get_all_campaigns(limit=50)

    if not campaigns:
        st.info("لا توجد حملات محفوظة بعد. ابدأ بتوليد حملة جديدة من التبويب الأول! 🚀")
    else:
        st.caption(f"إجمالي: {len(campaigns)} حملة")

        for camp in campaigns:
            with st.container():
                platforms_str = "، ".join(json.loads(camp["platforms"]))
                created = camp["created_at"][:16].replace("T", " ")

                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                with col1:
                    st.markdown(f"**{camp['product_name']}**")
                    st.caption(f"📱 {platforms_str} | 🎭 {camp['tone']} | 🗣️ {camp['dialect']}")
                with col2:
                    st.caption(f"📅 {created}")
                with col3:
                    if st.button("👁️ عرض", key=f"view_{camp['id']}", use_container_width=True):
                        st.session_state.show_saved_campaign = camp['id']
                        st.rerun()
                with col4:
                    if st.button("🗑️", key=f"del_{camp['id']}", use_container_width=True, help="حذف الحملة"):
                        if delete_campaign(camp['id']):
                            st.success("تم الحذف")
                            st.rerun()

                st.divider()

    if st.session_state.show_saved_campaign:
        camp_data = get_campaign(st.session_state.show_saved_campaign)
        if camp_data:
            st.markdown("---")
            st.subheader(f"📄 تفاصيل الحملة: {camp_data['product_name']}")

            ads = json.loads(camp_data["generated_ads"])
            platforms = json.loads(camp_data["platforms"])

            tabs = st.tabs([f"📱 {p}" for p in platforms])
            for i, platform in enumerate(platforms):
                with tabs[i]:
                    ad = ads.get(platform, {})
                    if ad:
                        st.markdown(f"""
                        <div class="platform-card">
                            <h3>{ad.get('headline', '')}</h3>
                            <p>{ad.get('body', '')}</p>
                            <div class="cta-button">{ad.get('cta', '')}</div>
                            <div style="margin-top: 15px;">
                                {''.join([f'<span class="hashtag">#{tag}</span>' for tag in ad.get('hashtags', [])])}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("✏️ استخدم كقاعدة لحملة جديدة", use_container_width=True):
                    st.session_state.generated_results = {
                        "product": camp_data["product_name"],
                        "description": camp_data["description"],
                        "audience": camp_data["audience"],
                        "platforms": platforms,
                        "tone": camp_data["tone"],
                        "dialect": camp_data["dialect"],
                        "ads": ads,
                        "timestamp": datetime.now().isoformat()
                    }
                    st.session_state.show_saved_campaign = None
                    st.session_state.campaign_plan = None
                    st.session_state.quality_report = None
                    st.success("تم تحميل البيانات! اذهب لتبويب 'توليد حملة' للتعديل")
                    st.rerun()
            with col2:
                if st.button("❌ إغلاق", use_container_width=True):
                    st.session_state.show_saved_campaign = None
                    st.rerun()

# ==================== تبويب لوحة التحكم ====================
with main_tabs[4]:
    st.header("📈 لوحة التحكم والإحصائيات")

    stats = get_stats()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['total_campaigns']}</div>
            <div class="stat-label">إجمالي الحملات</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <div class="stat-number">{stats['unique_products']}</div>
            <div class="stat-label">منتجات فريدة</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        iraqi_count = sum(s['count'] for s in stats['by_dialect'] if 'عراقي' in s['dialect'])
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
            <div class="stat-number">{iraqi_count}</div>
            <div class="stat-label">حملات باللهجة العراقية</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        total_platforms = sum(len(json.loads(c['platforms'])) for c in get_all_campaigns(limit=1000))
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
            <div class="stat-number">{total_platforms}</div>
            <div class="stat-label">إجمالي الإعلانات المولدة</div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.subheader("📈 توزيع النبرات")
        if stats['by_tone']:
            df_tone = pd.DataFrame(stats['by_tone'])
            st.bar_chart(df_tone.set_index('tone')['count'])
        else:
            st.info("لا توجد بيانات بعد")

    with col_chart2:
        st.subheader("🗣️ توزيع اللهجات")
        if stats['by_dialect']:
            df_dialect = pd.DataFrame(stats['by_dialect'])
            st.bar_chart(df_dialect.set_index('dialect')['count'])
        else:
            st.info("لا توجد بيانات بعد")

    st.divider()

    st.subheader("🏆 أكثر تركيبات المنصات استخداماً")
    if stats['top_platform_combos']:
        for i, combo in enumerate(stats['top_platform_combos'][:5], 1):
            platforms_list = json.loads(combo['platforms'])
            platforms_str = " + ".join(platforms_list)
            st.markdown(f"**{i}.** {platforms_str} — *{combo['count']} حملة*")
    else:
        st.info("لا توجد بيانات بعد")

# ==================== قسم تجربة سريعة ====================
with st.expander("⚡ تجربة سريعة - منصة واحدة"):
    st.caption("للاختبار السريع بدون اختيار منصات متعددة")
    col1, col2 = st.columns(2)
    with col1:
        single_platform = st.selectbox("المنصة", ["انستغرام", "فيسبوك", "تيك توك", "تويتر (X)", "لينكدإن"], key="single_platform")
        single_tone = st.selectbox("النبرة", ["فخم وأنيق", "مرح وخفيف", "رسمي", "عاطفي", "حماسي", "عراقية"], key="single_tone")
    with col2:
        single_dialect = st.radio("اللهجة", ["العربية الفصحى", "اللهجة العراقية"], horizontal=True, key="single_dialect")

    quick_product = st.session_state.get("gen_product", "")
    quick_desc = st.session_state.get("gen_desc", "")
    quick_audience = st.session_state.get("gen_audience", "")

    if st.button("ولّد إعلان واحد", key="single_gen"):
        if not quick_product or not quick_desc or not quick_audience:
            st.warning("عبّي الحقول في الشريط الجانبي أولاً (تبويب توليد حملة)")
        else:
            with st.spinner("جاري التوليد..."):
                try:
                    tone_to_use = single_tone
                    dialect_to_use = single_dialect
                    if tone_to_use == "عراقية":
                        dialect_to_use = "اللهجة العراقية"
                    ad = generate_single_ad(quick_product, quick_desc, quick_audience, single_platform, tone_to_use, dialect_to_use)
                    st.markdown(f"""
                    <div class="platform-card">
                        <h3>{ad.get('headline', '')}</h3>
                        <p>{ad.get('body', '')}</p>
                        <div class="cta-button">{ad.get('cta', '')}</div>
                        <div style="margin-top: 15px;">
                            {''.join([f'<span class="hashtag">#{tag}</span>' for tag in ad.get('hashtags', [])])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"خطأ: {e}")

# Footer
st.divider()
st.caption("🎓 Credit to: Ali Mousa & Qasim Muhammed")