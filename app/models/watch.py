# 瞭望管理 - 数据访问层

import json
from app.models.db import get_connection


class WatchSourceRepository:
    @staticmethod
    def get_source_list(page=1, limit=20, keyword=""):
        offset = (page - 1) * limit
        with get_connection() as conn:
            if keyword:
                count_row = conn.execute(
                    "SELECT COUNT(*) as total FROM watch_sources WHERE source_name LIKE ? OR source_code LIKE ?",
                    (f"%{keyword}%", f"%{keyword}%")
                ).fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    "SELECT * FROM watch_sources WHERE source_name LIKE ? OR source_code LIKE ? ORDER BY id DESC LIMIT ? OFFSET ?",
                    (f"%{keyword}%", f"%{keyword}%", limit, offset)
                ).fetchall()
            else:
                count_row = conn.execute("SELECT COUNT(*) as total FROM watch_sources").fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    "SELECT * FROM watch_sources ORDER BY id DESC LIMIT ? OFFSET ?",
                    (limit, offset)
                ).fetchall()
        return [dict(row) for row in rows], total

    @staticmethod
    def get_all_enabled_sources():
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM watch_sources WHERE is_enabled=1 ORDER BY id"
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def add_source(source_name, source_code, base_url, url_template, method="GET", headers_config="{}", params_config="{}", item_selector="", field_rules="{}", is_enabled=1, description=""):
        try:
            with get_connection() as conn:
                conn.execute(
                    """INSERT INTO watch_sources(source_name, source_code, base_url, url_template, method, headers_config, params_config, item_selector, field_rules, is_enabled, description) 
                       VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (source_name, source_code, base_url, url_template, method, headers_config, params_config, item_selector, field_rules, is_enabled, description)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def update_source(source_id, **kwargs):
        try:
            with get_connection() as conn:
                current = conn.execute("SELECT * FROM watch_sources WHERE id=?", (source_id,)).fetchone()
                if not current:
                    return False
                fields = ["source_name", "base_url", "url_template", "method", "headers_config", "params_config", "item_selector", "field_rules", "is_enabled", "description"]
                updates = []
                values = []
                for f in fields:
                    if f in kwargs and kwargs[f] is not None:
                        updates.append(f"{f}=?")
                        values.append(kwargs[f])
                    else:
                        updates.append(f"{f}=?")
                        values.append(current[f])
                values.append(source_id)
                sql = f"UPDATE watch_sources SET {', '.join(updates)} WHERE id=?"
                conn.execute(sql, values)
            return True
        except Exception:
            return False

    @staticmethod
    def delete_source(source_id):
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM watch_sources WHERE id=?", (source_id,))
            return True
        except Exception:
            return False

    @staticmethod
    def get_source_by_id(source_id):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM watch_sources WHERE id=?", (source_id,)).fetchone()
        return dict(row) if row else None


class WatchDataRepository:
    @staticmethod
    def get_data_list(page=1, limit=20, keyword="", source_id=0):
        offset = (page - 1) * limit
        conditions = []
        params = []
        if keyword:
            conditions.append("(title LIKE ? OR author LIKE ? OR content LIKE ?)")
            params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])
        if source_id:
            conditions.append("source_id=?")
            params.append(source_id)
        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
        with get_connection() as conn:
            count_row = conn.execute(
                f"SELECT COUNT(*) as total FROM watch_data{where_clause}", params
            ).fetchone()
            total = count_row["total"]
            rows = conn.execute(
                f"SELECT * FROM watch_data{where_clause} ORDER BY id DESC LIMIT ? OFFSET ?",
                params + [limit, offset]
            ).fetchall()
        return [dict(row) for row in rows], total

    @staticmethod
    def save_data(source_id, source_name, title, url="", author="", publish_time="", content="", summary="", source_type="news"):
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO watch_data(source_id, source_name, source_type, title, url, author, publish_time, content, summary) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (source_id, source_name, source_type, title, url, author, publish_time, content, summary)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def mark_deep_processed(data_ids):
        try:
            with get_connection() as conn:
                placeholders = ",".join(["?"] * len(data_ids))
                conn.execute(f"UPDATE watch_data SET is_deep_processed=1 WHERE id IN ({placeholders})", data_ids)
            return True
        except Exception:
            return False

    @staticmethod
    def get_data_by_ids(data_ids):
        with get_connection() as conn:
            placeholders = ",".join(["?"] * len(data_ids))
            rows = conn.execute(f"SELECT * FROM watch_data WHERE id IN ({placeholders})", data_ids).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def delete_data(data_id):
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM watch_data WHERE id=?", (data_id,))
            return True
        except Exception:
            return False

    @staticmethod
    def batch_delete_data(data_ids):
        try:
            with get_connection() as conn:
                placeholders = ",".join(["?"] * len(data_ids))
                conn.execute(f"DELETE FROM watch_data WHERE id IN ({placeholders})", data_ids)
            return True
        except Exception:
            return False


class DeepAnalysisRepository:
    @staticmethod
    def save_analysis(data_id, summary, sentiment, keywords, model_id=0, prompt_tokens=0, completion_tokens=0, total_tokens=0):
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO deep_analysis(data_id, summary, sentiment, keywords, model_id, prompt_tokens, completion_tokens, total_tokens) VALUES(?, ?, ?, ?, ?, ?, ?, ?)",
                    (data_id, summary, sentiment, keywords, model_id, prompt_tokens, completion_tokens, total_tokens)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def get_analysis_by_data_id(data_id):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM deep_analysis WHERE data_id=? ORDER BY id DESC LIMIT 1", (data_id,)).fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_analysis_list(data_ids):
        with get_connection() as conn:
            placeholders = ",".join(["?"] * len(data_ids))
            rows = conn.execute(f"SELECT * FROM deep_analysis WHERE data_id IN ({placeholders})", data_ids).fetchall()
        return [dict(row) for row in rows]


class CrawlLogRepository:
    @staticmethod
    def create_log(source_id, source_name, keyword):
        from datetime import datetime
        with get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO crawl_log(source_id, source_name, keyword, start_time, status) VALUES(?, ?, ?, ?, 'running')",
                (source_id, source_name, keyword, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )
            return cursor.lastrowid

    @staticmethod
    def update_log(log_id, total_count=0, saved_count=0, error_msg="", status="completed"):
        from datetime import datetime
        try:
            with get_connection() as conn:
                conn.execute(
                    "UPDATE crawl_log SET end_time=?, total_count=?, saved_count=?, error_msg=?, status=? WHERE id=?",
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), total_count, saved_count, error_msg, status, log_id)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def complete_log(log_id, total_count, saved_count):
        return CrawlLogRepository.update_log(log_id, total_count, saved_count, status="completed")

    @staticmethod
    def fail_log(log_id, error_msg):
        return CrawlLogRepository.update_log(log_id, 0, 0, error_msg, status="error")

    @staticmethod
    def get_log_list(page=1, limit=20):
        offset = (page - 1) * limit
        with get_connection() as conn:
            count_row = conn.execute("SELECT COUNT(*) as total FROM crawl_log").fetchone()
            total = count_row["total"]
            rows = conn.execute(
                "SELECT * FROM crawl_log ORDER BY id DESC LIMIT ? OFFSET ?",
                (limit, offset)
            ).fetchall()
        return [dict(row) for row in rows], total


class CrawlScheduleRepository:
    @staticmethod
    def get_all_enabled():
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM crawl_schedule WHERE is_enabled=1 ORDER BY id"
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def add_schedule(source_id, keyword, cron_expression, pages=1, per_page=10):
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO crawl_schedule(source_id, keyword, cron_expression, pages, per_page) VALUES(?, ?, ?, ?, ?)",
                    (source_id, keyword, cron_expression, pages, per_page)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def update_schedule(schedule_id, **kwargs):
        try:
            with get_connection() as conn:
                fields = ["keyword", "cron_expression", "pages", "per_page", "is_enabled", "last_run", "next_run"]
                updates = []
                values = []
                for f in fields:
                    if f in kwargs and kwargs[f] is not None:
                        updates.append(f"{f}=?")
                        values.append(kwargs[f])
                if updates:
                    values.append(schedule_id)
                    sql = f"UPDATE crawl_schedule SET {', '.join(updates)} WHERE id=?"
                    conn.execute(sql, values)
            return True
        except Exception:
            return False

    @staticmethod
    def delete_schedule(schedule_id):
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM crawl_schedule WHERE id=?", (schedule_id,))
            return True
        except Exception:
            return False

    @staticmethod
    def get_schedule_list(page=1, limit=20):
        offset = (page - 1) * limit
        with get_connection() as conn:
            count_row = conn.execute("SELECT COUNT(*) as total FROM crawl_schedule").fetchone()
            total = count_row["total"]
            rows = conn.execute(
                "SELECT cs.*, ws.source_name FROM crawl_schedule cs LEFT JOIN watch_sources ws ON cs.source_id=ws.id ORDER BY cs.id DESC LIMIT ? OFFSET ?",
                (limit, offset)
            ).fetchall()
        return [dict(row) for row in rows], total

    @staticmethod
    def get_schedule_by_id(schedule_id):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT cs.*, ws.source_name FROM crawl_schedule cs LEFT JOIN watch_sources ws ON cs.source_id=ws.id WHERE cs.id=?",
                (schedule_id,)
            ).fetchone()
        return dict(row) if row else None
