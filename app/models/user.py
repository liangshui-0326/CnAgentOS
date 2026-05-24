import hashlib
import secrets
import sqlite3

from app.models.db import get_connection

#获得加密方法
def _hash_password(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return dk.hex()

#用户对象类
class UserRepository:
    @staticmethod
    def create_user(username: str, password: str) -> bool:
        salt = secrets.token_bytes(16)
        password_hash = _hash_password(password, salt)

        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO users(username, password_hash, salt) VALUES(?, ?, ?)",
                    (username, password_hash, salt.hex())
                )
            return True
        except sqlite3.IntegrityError:
            return False

    #通过用户名检索用户信息
    @staticmethod
    def get_user_by_username(username: str):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT id, username, password_hash, salt FROM users WHERE username = ?",
                (username,)
            ).fetchone()
        return row
        
    #验证用户名和密码
    @staticmethod
    def verify_user(username: str, password: str) -> bool:
        row = UserRepository.get_user_by_username(username)
        if not row:
            return False

        salt = bytes.fromhex(row["salt"])
        return _hash_password(password, salt) == row["password_hash"]

    #获取用户列表（分页）
    @staticmethod
    def get_user_list(page: int = 1, limit: int = 20, keyword: str = ""):
        offset = (page - 1) * limit
        with get_connection() as conn:
            if keyword:
                count_row = conn.execute(
                    "SELECT COUNT(*) as total FROM users WHERE username LIKE ?",
                    (f"%{keyword}%",)
                ).fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    """SELECT u.id, u.username, u.create_at, 
                              GROUP_CONCAT(r.role_name, ',') as roles
                       FROM users u 
                       LEFT JOIN user_roles ur ON u.id = ur.user_id 
                       LEFT JOIN roles r ON ur.role_id = r.id 
                       WHERE u.username LIKE ? 
                       GROUP BY u.id ORDER BY u.id DESC LIMIT ? OFFSET ?""",
                    (f"%{keyword}%", limit, offset)
                ).fetchall()
            else:
                count_row = conn.execute("SELECT COUNT(*) as total FROM users").fetchone()
                total = count_row["total"]
                rows = conn.execute(
                    """SELECT u.id, u.username, u.create_at, 
                              GROUP_CONCAT(r.role_name, ',') as roles
                       FROM users u 
                       LEFT JOIN user_roles ur ON u.id = ur.user_id 
                       LEFT JOIN roles r ON ur.role_id = r.id 
                       GROUP BY u.id ORDER BY u.id DESC LIMIT ? OFFSET ?""",
                    (limit, offset)
                ).fetchall()
        
        users = []
        for row in rows:
            users.append({
                "id": row["id"],
                "username": row["username"],
                "create_at": row["create_at"],
                "roles": row["roles"] if row["roles"] else "未分配"
            })
        return users, total

    #更新用户信息
    @staticmethod
    def update_user(user_id: int, password: str = None) -> bool:
        try:
            with get_connection() as conn:
                if password:
                    salt = secrets.token_bytes(16)
                    password_hash = _hash_password(password, salt)
                    conn.execute(
                        "UPDATE users SET password_hash=?, salt=? WHERE id=?",
                        (password_hash, salt.hex(), user_id)
                    )
            return True
        except Exception:
            return False

    #删除用户（支持批量）
    @staticmethod
    def delete_users(ids: list) -> int:
        if not ids:
            return 0
        placeholders = ",".join(["?"] * len(ids))
        with get_connection() as conn:
            cursor = conn.execute(
                f"DELETE FROM users WHERE id IN ({placeholders})",
                ids
            )
            conn.commit()
            return cursor.rowcount