from app.models.db import get_connection


class PermissionRepository:
    @staticmethod
    def get_function_tree():
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT id, func_name, parent_id FROM functions WHERE is_enabled=1 ORDER BY parent_id, sort_order"
            ).fetchall()
        
        tree = []
        parent_map = {}
        for row in rows:
            item = {"id": row["id"], "func_name": row["func_name"], "parent_id": row["parent_id"], "children": []}
            parent_map[row["id"]] = item
        
        for item in parent_map.values():
            if item["parent_id"] == 0:
                tree.append(item)
            else:
                parent = parent_map.get(item["parent_id"])
                if parent:
                    parent["children"].append(item)
        return tree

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

    @staticmethod
    def get_user_roles(user_id):
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT r.id, r.role_name, r.description 
                   FROM user_roles ur 
                   JOIN roles r ON ur.role_id = r.id 
                   WHERE ur.user_id=?""",
                (user_id,)
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def assign_user_roles(user_id, role_ids):
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM user_roles WHERE user_id=?", (user_id,))
                for role_id in role_ids:
                    conn.execute(
                        "INSERT OR IGNORE INTO user_roles(user_id, role_id) VALUES(?, ?)",
                        (user_id, role_id)
                    )
            return True
        except Exception:
            return False

    @staticmethod
    def check_user_permission(user_id, func_code):
        with get_connection() as conn:
            row = conn.execute(
                """SELECT COUNT(*) as cnt 
                   FROM user_roles ur 
                   JOIN role_functions rf ON ur.role_id = rf.role_id 
                   JOIN functions f ON rf.function_id = f.id 
                   WHERE ur.user_id=? AND f.func_code=?""",
                (user_id, func_code)
            ).fetchone()
        return row["cnt"] > 0 if row else False
