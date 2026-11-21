"""
وحدة قاعدة البيانات - حفظ واسترجاع الحملات الإعلانية
SQLite محلي، مجاني تماماً، لا يحتاج سيرفر
"""
import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

DB_PATH = Path(__file__).parent / "campaigns.db"

def get_connection():
    """الحصول على اتصال بقاعدة البيانات"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # إرجاع النتائج كقاموس
    return conn

def init_db():
    """إنشاء الجداول إذا لم تكن موجودة"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            description TEXT,
            audience TEXT,
            platforms TEXT,  -- JSON array
            tone TEXT,
            dialect TEXT,
            generated_ads TEXT,  -- JSON object
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS campaign_analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER,
            platform TEXT,
            impressions INTEGER DEFAULT 0,
            clicks INTEGER DEFAULT 0,
            conversions INTEGER DEFAULT 0,
            spend REAL DEFAULT 0.0,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (campaign_id) REFERENCES campaigns (id)
        )
    """)

    # فهارس للبحث السريع
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_campaigns_product ON campaigns(product_name)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_campaigns_created ON campaigns(created_at)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_campaign ON campaign_analytics(campaign_id)")

    conn.commit()
    conn.close()

def save_campaign(
    product_name: str,
    description: str,
    audience: str,
    platforms: List[str],
    tone: str,
    dialect: str,
    generated_ads: Dict
) -> int:
    """حفظ حملة جديدة، ترجع الـ ID"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO campaigns (product_name, description, audience, platforms, tone, dialect, generated_ads, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        product_name,
        description,
        audience,
        json.dumps(platforms, ensure_ascii=False),
        tone,
        dialect,
        json.dumps(generated_ads, ensure_ascii=False),
        datetime.now().isoformat()
    ))

    campaign_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return campaign_id

def get_campaign(campaign_id: int) -> Optional[Dict]:
    """جلب حملة بالـ ID"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM campaigns WHERE id = ?", (campaign_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None

def get_all_campaigns(limit: int = 50, offset: int = 0) -> List[Dict]:
    """جلب جميع الحملات مع ترقيم الصفحات"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, product_name, platforms, tone, dialect, created_at
        FROM campaigns
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """, (limit, offset))

    rows = cursor.fetchall()
    conn.close()

    campaigns = []
    for row in rows:
        campaigns.append({
            "id": row["id"],
            "product_name": row["product_name"],
            "platforms": json.loads(row["platforms"]),
            "tone": row["tone"],
            "dialect": row["dialect"],
            "created_at": row["created_at"]
        })
    return campaigns

def search_campaigns(query: str, limit: int = 20) -> List[Dict]:
    """البحث في الحملات بالاسم أو الوصف"""
    conn = get_connection()
    cursor = conn.cursor()

    search_term = f"%{query}%"
    cursor.execute("""
        SELECT id, product_name, platforms, tone, dialect, created_at
        FROM campaigns
        WHERE product_name LIKE ? OR description LIKE ?
        ORDER BY created_at DESC
        LIMIT ?
    """, (search_term, search_term, limit))

    rows = cursor.fetchall()
    conn.close()

    campaigns = []
    for row in rows:
        campaigns.append({
            "id": row["id"],
            "product_name": row["product_name"],
            "platforms": json.loads(row["platforms"]),
            "tone": row["tone"],
            "dialect": row["dialect"],
            "created_at": row["created_at"]
        })
    return campaigns

def delete_campaign(campaign_id: int) -> bool:
    """حذف حملة"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM campaigns WHERE id = ?", (campaign_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

def update_campaign_analytics(campaign_id: int, platform: str, impressions: int = 0, clicks: int = 0, conversions: int = 0, spend: float = 0.0):
    """تحديث/إضافة تحليلات لحملة"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO campaign_analytics (campaign_id, platform, impressions, clicks, conversions, spend)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (campaign_id, platform, impressions, clicks, conversions, spend))

    conn.commit()
    conn.close()

def get_campaign_analytics(campaign_id: int) -> List[Dict]:
    """جلب تحليلات حملة"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT platform, SUM(impressions) as total_impressions,
               SUM(clicks) as total_clicks, SUM(conversions) as total_conversions,
               SUM(spend) as total_spend
        FROM campaign_analytics
        WHERE campaign_id = ?
        GROUP BY platform
    """, (campaign_id,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def get_stats() -> Dict:
    """إحصائيات عامة للوحة التحكم"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM campaigns")
    total_campaigns = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(DISTINCT product_name) as unique_products FROM campaigns")
    unique_products = cursor.fetchone()["unique_products"]

    cursor.execute("""
        SELECT tone, COUNT(*) as count
        FROM campaigns
        GROUP BY tone
        ORDER BY count DESC
    """)
    tone_stats = [dict(row) for row in cursor.fetchall()]

    cursor.execute("""
        SELECT dialect, COUNT(*) as count
        FROM campaigns
        GROUP BY dialect
    """)
    dialect_stats = [dict(row) for row in cursor.fetchall()]

    cursor.execute("""
        SELECT platforms, COUNT(*) as count
        FROM campaigns
        GROUP BY platforms
        ORDER BY count DESC
        LIMIT 10
    """)
    platform_combos = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return {
        "total_campaigns": total_campaigns,
        "unique_products": unique_products,
        "by_tone": tone_stats,
        "by_dialect": dialect_stats,
        "top_platform_combos": platform_combos
    }

# تهيئة قاعدة البيانات عند الاستيراد
init_db()

if __name__ == "__main__":
    # اختبار سريع
    print("اختبار قاعدة البيانات...")
    stats = get_stats()
    print(f"إجمالي الحملات: {stats['total_campaigns']}")
    print("تم تهيئة قاعدة البيانات بنجاح ✅")