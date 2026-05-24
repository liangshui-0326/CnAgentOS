from app.models.db import get_connection


class RoleRepository:
    @staticmethod
    def get_all_roles():
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM roles ORDER BY id"
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get_role_list(page=1, limit=20, keyword=""):
        offset = (page - 1) * limit
        with get_connection() as conn:
            if keyword:
                count_row = conn.execute(
                    "SELECT COUNT(*) as total FROM roles WHERE role_name LIKE ?",
                    (f"%{keyword}%",)
                ).fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    "SELECT * FROM roles WHERE role_name LIKE ? ORDER BY id LIMIT ? OFFSET ?",
                    (f"%{keyword}%", limit, offset)
                ).fetchall()
            else:
                count_row = conn.execute("SELECT COUNT(*) as total FROM roles").fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    "SELECT * FROM roles ORDER BY id LIMIT ? OFFSET ?",
                    (limit, offset)
                ).fetchall()
        return [dict(row) for row in rows], total

    @staticmethod
    def add_role(role_name, description=""):
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO roles(role_name, description) VALUES(?, ?)",
                    (role_name, description)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def update_role(role_id, role_name=None, description=None):
        try:
            with get_connection() as conn:
                current = conn.execute("SELECT * FROM roles WHERE id=?", (role_id,)).fetchone()
                if not current:
                    return False
                if current["is_system"] == 1:
                    return False
                data = {
                    "role_name": role_name if role_name is not None else current["role_name"],
                    "description": description if description is not None else current["description"],
                }
                conn.execute(
                    "UPDATE roles SET role_name=?, description=? WHERE id=?",
                    (data["role_name"], data["description"], role_id)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def delete_role(role_id):
        try:
            with get_connection() as conn:
                current = conn.execute("SELECT * FROM roles WHERE id=?", (role_id,)).fetchone()
                if not current:
                    return False
                if current["is_system"] == 1:
                    return False
                conn.execute("DELETE FROM roles WHERE id=?", (role_id,))
                conn.execute("DELETE FROM role_functions WHERE role_id=?", (role_id,))
                conn.execute("DELETE FROM user_roles WHERE role_id=?", (role_id,))
            return True
        except Exception:
            return False

    @staticmethod
    def get_role_by_id(role_id):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM roles WHERE id=?", (role_id,)).fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_role_functions(role_id):
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT function_id FROM role_functions WHERE role_id=?",
                (role_id,)
            ).fetchall()
        return [row["function_id"] for row in rows]

    @staticmethod
    def assign_functions(role_id, function_ids):
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM role_functions WHERE role_id=?", (role_id,))
                for func_id in function_ids:
                    conn.execute(
                        "INSERT OR IGNORE INTO role_functions(role_id, function_id) VALUES(?, ?)",
                        (role_id, func_id)
                    )
            return True
        except Exception:
            return False
