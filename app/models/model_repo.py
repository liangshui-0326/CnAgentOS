# 模型管理 - 数据访问层

from app.models.db import get_connection


class ModelRepository:
    @staticmethod
    def get_model_list(page=1, limit=6, keyword=""):
        offset = (page - 1) * limit
        with get_connection() as conn:
            if keyword:
                count_row = conn.execute(
                    "SELECT COUNT(*) as total FROM models WHERE model_name LIKE ? OR model_code LIKE ?",
                    (f"%{keyword}%", f"%{keyword}%")
                ).fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    "SELECT * FROM models WHERE model_name LIKE ? OR model_code LIKE ? ORDER BY id DESC LIMIT ? OFFSET ?",
                    (f"%{keyword}%", f"%{keyword}%", limit, offset)
                ).fetchall()
            else:
                count_row = conn.execute("SELECT COUNT(*) as total FROM models").fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    "SELECT * FROM models ORDER BY id DESC LIMIT ? OFFSET ?",
                    (limit, offset)
                ).fetchall()
        return [dict(row) for row in rows], total

    @staticmethod
    def add_model(model_name, model_code, api_key, base_url, api_model, is_default=0, is_enabled=1, description=""):
        try:
            with get_connection() as conn:
                if is_default == 1:
                    conn.execute("UPDATE models SET is_default=0")
                conn.execute(
                    """INSERT INTO models(model_name, model_code, api_key, base_url, api_model, is_default, is_enabled, description) 
                       VALUES(?, ?, ?, ?, ?, ?, ?, ?)""",
                    (model_name, model_code, api_key, base_url, api_model, is_default, is_enabled, description)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def update_model(model_id, model_name=None, api_key=None, base_url=None, api_model=None, is_default=None, is_enabled=None, description=None):
        try:
            with get_connection() as conn:
                current = conn.execute("SELECT * FROM models WHERE id=?", (model_id,)).fetchone()
                if not current:
                    return False
                data = {
                    "model_name": model_name if model_name is not None else current["model_name"],
                    "api_key": api_key if api_key is not None else current["api_key"],
                    "base_url": base_url if base_url is not None else current["base_url"],
                    "api_model": api_model if api_model is not None else current["api_model"],
                    "is_default": is_default if is_default is not None else current["is_default"],
                    "is_enabled": is_enabled if is_enabled is not None else current["is_enabled"],
                    "description": description if description is not None else current["description"],
                }
                if is_default == 1:
                    conn.execute("UPDATE models SET is_default=0 WHERE id!=?", (model_id,))
                conn.execute(
                    """UPDATE models SET model_name=?, api_key=?, base_url=?, api_model=?, is_default=?, is_enabled=?, description=? 
                       WHERE id=?""",
                    (data["model_name"], data["api_key"], data["base_url"], data["api_model"], data["is_default"], data["is_enabled"], data["description"], model_id)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def delete_model(model_id):
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM models WHERE id=?", (model_id,))
            return True
        except Exception:
            return False

    @staticmethod
    def get_model_by_id(model_id):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM models WHERE id=?", (model_id,)).fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_default_model():
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM models WHERE is_default=1 AND is_enabled=1").fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_enabled_models():
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM models WHERE is_enabled=1 ORDER BY is_default DESC, id ASC").fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def record_usage(model_id, prompt_tokens, completion_tokens, total_tokens):
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO model_usage(model_id, prompt_tokens, completion_tokens, total_tokens) VALUES(?, ?, ?, ?)",
                    (model_id, prompt_tokens, completion_tokens, total_tokens)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def get_usage_stats(model_id):
        with get_connection() as conn:
            row = conn.execute(
                """SELECT COUNT(*) as call_count, 
                          SUM(prompt_tokens) as total_prompt, 
                          SUM(completion_tokens) as total_completion, 
                          SUM(total_tokens) as total_tokens 
                   FROM model_usage WHERE model_id=?""",
                (model_id,)
            ).fetchone()
        if row:
            return {
                "call_count": row["call_count"] or 0,
                "total_prompt": row["total_prompt"] or 0,
                "total_completion": row["total_completion"] or 0,
                "total_tokens": row["total_tokens"] or 0,
            }
        return {"call_count": 0, "total_prompt": 0, "total_completion": 0, "total_tokens": 0}
