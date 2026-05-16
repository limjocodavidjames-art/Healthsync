"""
admin_controller.py
Mirrors all Flask admin API routes:
  GET  /api/dashboard-data
  GET  /api/activities
  POST /api/update-stat
  GET  /api/announcements
  POST /api/announcements
  PUT  /api/announcements/<id>
  DEL  /api/announcements/<id>
"""

from datetime import datetime
from app.services.supabase_client import supabase


# ─────────────────────────────────────────────
#  Dashboard stats
# ─────────────────────────────────────────────
def get_dashboard_stats():
    """
    Mirrors GET /api/dashboard-data
    Reads live counts from Supabase tables.
    Returns dict with total_patients, active_cases,
    inventory_items, todays_visits.
    """
    try:
        patients = supabase.table("patients").select("user_id", count="exact").execute()
        cases = (
            supabase.table("patients")
            .select("user_id", count="exact")
            .eq("status", "active")
            .execute()
        )
        inventory = (
            supabase.table("inventory").select("item_id", count="exact").execute()
        )

        today = datetime.now().strftime("%Y-%m-%d")
        visits = (
            supabase.table("visits")
            .select("id", count="exact")
            .eq("visit_date", today)
            .execute()
        )

        return True, {
            "total_patients": patients.count or 0,
            "active_cases": cases.count or 0,
            "inventory_items": inventory.count or 0,
            "todays_visits": visits.count or 0,
        }
    except Exception as e:
        return False, str(e)


def update_dashboard_stat(stat_name, value):
    """
    Mirrors POST /api/update-stat
    Updates a single stat row in dashboard_stats table.
    """
    valid = {"total_patients", "active_cases", "inventory_items", "todays_visits"}
    if stat_name not in valid:
        return False, "Invalid stat name."

    try:
        supabase.table("dashboard_stats").upsert(
            {
                "stat_name": stat_name,
                "value": int(value),
            }
        ).execute()
        return True, "Stat updated."
    except Exception as e:
        return False, str(e)


# ─────────────────────────────────────────────
#  Activities
# ─────────────────────────────────────────────
def get_activities(limit=10):
    """Mirrors GET /api/activities"""
    try:
        res = (
            supabase.table("activities")
            .select("*")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return True, res.data or []
    except Exception as e:
        return False, str(e)


def add_activity(text, activity_type="blue"):
    """Logs a new activity row. Types: blue, green, yellow, red."""
    try:
        supabase.table("activities").insert(
            {
                "text": text,
                "type": activity_type,
            }
        ).execute()
        return True, "Activity logged."
    except Exception as e:
        return False, str(e)


# ─────────────────────────────────────────────
#  Announcements
# ─────────────────────────────────────────────
def get_announcements():
    """Mirrors GET /api/announcements"""
    try:
        res = (
            supabase.table("announcements").select("*").order("id", desc=True).execute()
        )
        return True, res.data or []
    except Exception as e:
        return False, str(e)


def create_announcement(title, priority, author, category, content):
    """Mirrors POST /api/announcements"""
    try:
        new_ann = {
            "title": title,
            "priority": priority,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "author": author,
            "category": category,
            "content": content,
        }
        res = supabase.table("announcements").insert(new_ann).execute()
        return True, res.data[0]
    except Exception as e:
        return False, str(e)


def update_announcement(announcement_id, title, priority, author, category, content):
    """Mirrors PUT /api/announcements/<id>"""
    try:
        existing = (
            supabase.table("announcements")
            .select("id")
            .eq("id", announcement_id)
            .execute()
        )
        if not existing.data:
            return False, "Announcement not found."

        supabase.table("announcements").update(
            {
                "title": title,
                "priority": priority,
                "author": author,
                "category": category,
                "content": content,
            }
        ).eq("id", announcement_id).execute()

        return True, "Announcement updated."
    except Exception as e:
        return False, str(e)


def delete_announcement(announcement_id):
    """Mirrors DELETE /api/announcements/<id>"""
    try:
        existing = (
            supabase.table("announcements")
            .select("id")
            .eq("id", announcement_id)
            .execute()
        )
        if not existing.data:
            return False, "Announcement not found."

        supabase.table("announcements").delete().eq("id", announcement_id).execute()
        return True, "Announcement deleted."
    except Exception as e:
        return False, str(e)
