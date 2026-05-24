from app.models.db import get_connection


class FunctionRepository:
    @staticmethod
    def get_all_functions():
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM functions ORDER BY parent_id, sort_order"
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get_parent_functions():
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT id, func_name FROM functions WHERE parent_id=0 ORDER BY sort_order"
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get_function_list(page=1, limit=20, keyword=""):
        offset = (page - 1) * limit
        with get_connection() as conn:
            if keyword:
                count_row = conn.execute(
                    "SELECT COUNT(*) as total FROM functions WHERE func_name LIKE ? OR func_code LIKE ?",
                    (f"%{keyword}%", f"%{keyword}%")
                ).fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    """SELECT f.*, p.func_name as parent_name 
                       FROM functions f 
                       LEFT JOIN functions p ON f.parent_id = p.id 
                       WHERE f.func_name LIKE ? OR f.func_code LIKE ? 
                       ORDER BY f.parent_id, f.sort_order LIMIT ? OFFSET ?""",
                    (f"%{keyword}%", f"%{keyword}%", limit, offset)
                ).fetchall()
            else:
                count_row = conn.execute("SELECT COUNT(*) as total FROM functions").fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    """SELECT f.*, p.func_name as parent_name 
                       FROM functions f 
                       LEFT JOIN functions p ON f.parent_id = p.id 
                       ORDER BY f.parent_id, f.sort_order LIMIT ? OFFSET ?""",
                    (limit, offset)
                ).fetchall()
        return [dict(row) for row in rows], total

    @staticmethod
    def add_function(func_name, func_code, parent_id=0, menu_url="", icon="", sort_order=0, is_enabled=1, description=""):
        try:
            with get_connection() as conn:
                conn.execute(
                    """INSERT INTO functions(func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, description) 
                       VALUES(?, ?, ?, ?, ?, ?, ?, ?)""",
                    (func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, description)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def update_function(func_id, func_name=None, func_code=None, parent_id=None, menu_url=None, icon=None, sort_order=None, is_enabled=None, description=None):
        try:
            with get_connection() as conn:
                current = conn.execute("SELECT * FROM functions WHERE id=?", (func_id,)).fetchone()
                if not current:
                    return False
                data = {
                    "func_name": func_name if func_name is not None else current["func_name"],
                    "func_code": func_code if func_code is not None else current["func_code"],
                    "parent_id": parent_id if parent_id is not None else current["parent_id"],
                    "menu_url": menu_url if menu_url is not None else current["menu_url"],
                    "icon": icon if icon is not None else current["icon"],
                    "sort_order": sort_order if sort_order is not None else current["sort_order"],
                    "is_enabled": is_enabled if is_enabled is not None else current["is_enabled"],
                    "description": description if description is not None else current["description"],
                }
                conn.execute(
                    """UPDATE functions SET func_name=?, func_code=?, parent_id=?, menu_url=?, icon=?, sort_order=?, is_enabled=?, description=? 
                       WHERE id=?""",
                    (data["func_name"], data["func_code"], data["parent_id"], data["menu_url"], data["icon"], data["sort_order"], data["is_enabled"], data["description"], func_id)
                )
            return True
        except Exception:
            return False

    @staticmethod
    def delete_function(func_id):
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM functions WHERE id=?", (func_id,))
                conn.execute("DELETE FROM role_functions WHERE function_id=?", (func_id,))
            return True
        except Exception:
            return False

    @staticmethod
    def get_function_by_id(func_id):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM functions WHERE id=?", (func_id,)).fetchone()
        return dict(row) if row else None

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
