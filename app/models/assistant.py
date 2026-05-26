# 数字员工助手数据访问层

from app.models.db import get_connection


class AssistantRepository:
    @staticmethod
    def get_assistant_list(page=1, limit=20, keyword=""):
        offset = (page - 1) * limit
        params = []
        sql = """
            SELECT a.*, m.model_name, m.model_code
            FROM assistants a
            LEFT JOIN models m ON a.model_id = m.id
        """
        if keyword:
            sql += " WHERE a.assistant_name LIKE ? OR a.assistant_code LIKE ?"
            params.extend(["%" + keyword + "%", "%" + keyword + "%"])
        sql += " ORDER BY a.sort_order ASC, a.id ASC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        with get_connection() as conn:
            cursor = conn.execute(sql, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def get_assistant_count(keyword=""):
        params = []
        sql = "SELECT COUNT(*) as cnt FROM assistants"
        if keyword:
            sql += " WHERE assistant_name LIKE ? OR assistant_code LIKE ?"
            params.extend(["%" + keyword + "%", "%" + keyword + "%"])
        with get_connection() as conn:
            cursor = conn.execute(sql, params)
            row = cursor.fetchone()
            return row["cnt"]

    @staticmethod
    def get_assistant_by_id(assistant_id):
        with get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT a.*, m.model_name, m.model_code
                FROM assistants a
                LEFT JOIN models m ON a.model_id = m.id
                WHERE a.id = ?
                """,
                (assistant_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def get_enabled_assistants():
        with get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT a.*, m.model_name, m.model_code
                FROM assistants a
                LEFT JOIN models m ON a.model_id = m.id
                WHERE a.is_enabled = 1
                ORDER BY a.sort_order ASC, a.id ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def add_assistant(assistant_name, assistant_code, icon="fas fa-robot", prompt_template="", model_id=0, sort_order=0, is_enabled=1, api_key="", api_url="", description=""):
        with get_connection() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO assistants(assistant_name, assistant_code, icon, prompt_template, model_id, sort_order, is_enabled, api_key, api_url, description)
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (assistant_name, assistant_code, icon, prompt_template, model_id, sort_order, is_enabled, api_key, api_url, description)
                )
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False

    @staticmethod
    def update_assistant(assistant_id, assistant_name, icon, prompt_template, model_id, sort_order, is_enabled, api_key, api_url, description):
        with get_connection() as conn:
            try:
                conn.execute(
                    """
                    UPDATE assistants SET
                        assistant_name = ?,
                        icon = ?,
                        prompt_template = ?,
                        model_id = ?,
                        sort_order = ?,
                        is_enabled = ?,
                        api_key = ?,
                        api_url = ?,
                        description = ?
                    WHERE id = ?
                    """,
                    (assistant_name, icon, prompt_template, model_id, sort_order, is_enabled, api_key, api_url, description, assistant_id)
                )
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False

    @staticmethod
    def delete_assistant(assistant_id):
        with get_connection() as conn:
            try:
                conn.execute("DELETE FROM assistants WHERE id = ?", (assistant_id,))
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False

    @staticmethod
    def batch_delete_assistant(assistant_ids):
        with get_connection() as conn:
            try:
                placeholders = ",".join(["?"] * len(assistant_ids))
                conn.execute(f"DELETE FROM assistants WHERE id IN ({placeholders})", assistant_ids)
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False

    @staticmethod
    def update_sort_order(assistant_ids):
        with get_connection() as conn:
            try:
                for i, aid in enumerate(assistant_ids):
                    conn.execute("UPDATE assistants SET sort_order = ? WHERE id = ?", (i + 1, aid))
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False

    @staticmethod
    def get_usage_stats(assistant_id=None, days=7):
        params = []
        sql = """
            SELECT a.id, a.assistant_name, a.assistant_code,
                   COUNT(c.id) as call_count,
                   COALESCE(SUM(c.total_tokens), 0) as total_tokens,
                   COALESCE(SUM(c.prompt_tokens), 0) as prompt_tokens,
                   COALESCE(SUM(c.completion_tokens), 0) as completion_tokens
            FROM assistants a
            LEFT JOIN chat_history c ON a.id = c.assistant_id
        """
        if days > 0:
            sql += f" AND c.create_at >= datetime('now', '-{days} days')"
        sql += " GROUP BY a.id ORDER BY a.sort_order ASC"
        with get_connection() as conn:
            cursor = conn.execute(sql, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]


class ChatHistoryRepository:
    @staticmethod
    def save_message(user_id, assistant_id, model_id, role, content, prompt_tokens=0, completion_tokens=0, total_tokens=0):
        with get_connection() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO chat_history(user_id, assistant_id, model_id, role, content, prompt_tokens, completion_tokens, total_tokens)
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (user_id, assistant_id, model_id, role, content, prompt_tokens, completion_tokens, total_tokens)
                )
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False

    @staticmethod
    def get_history(user_id, assistant_id=None, limit=50):
        params = [user_id]
        sql = "SELECT * FROM chat_history WHERE user_id = ?"
        if assistant_id:
            sql += " AND assistant_id = ?"
            params.append(assistant_id)
        sql += " ORDER BY create_at ASC LIMIT ?"
        params.append(limit)
        with get_connection() as conn:
            cursor = conn.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def clear_history(user_id, assistant_id=None):
        with get_connection() as conn:
            try:
                if assistant_id:
                    conn.execute("DELETE FROM chat_history WHERE user_id = ? AND assistant_id = ?", (user_id, assistant_id))
                else:
                    conn.execute("DELETE FROM chat_history WHERE user_id = ?", (user_id,))
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False
