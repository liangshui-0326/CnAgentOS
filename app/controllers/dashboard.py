import json
import tornado.web
from datetime import datetime, timedelta
from app.controllers.base import BaseHandler
from app.models.db import get_connection


class DashboardHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("dashboard.html", title="数智大屏")


class DashboardStatsApiHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        if action == "user_trend":
            self.write(json.dumps({"code": 0, "data": self._get_user_trend()}))
        elif action == "token_rank":
            self.write(json.dumps({"code": 0, "data": self._get_token_rank()}))
        elif action == "source_pie":
            self.write(json.dumps({"code": 0, "data": self._get_source_pie()}))
        elif action == "today_gauge":
            self.write(json.dumps({"code": 0, "data": self._get_today_gauge()}))
        else:
            self.write(json.dumps({"code": 1, "msg": "未知操作"}))

    def _get_user_trend(self):
        conn = get_connection()
        cursor = conn.cursor()
        dates = []
        counts = []
        today = datetime.now()
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            date_str = day.strftime("%Y-%m-%d")
            dates.append(date_str)
            cursor.execute(
                "SELECT COUNT(*) FROM users WHERE DATE(create_at) = ?",
                (date_str,)
            )
            count = cursor.fetchone()[0]
            counts.append(count)
        conn.close()
        return {"dates": dates, "counts": counts}

    def _get_token_rank(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT model_name, SUM(tokens) as total_tokens FROM chat_history "
            "WHERE model_name IS NOT NULL GROUP BY model_name ORDER BY total_tokens DESC LIMIT 5"
        )
        rows = cursor.fetchall()
        conn.close()
        models = [row[0] for row in rows]
        tokens = [row[1] for row in rows]
        return {"models": models, "tokens": tokens}

    def _get_source_pie(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT source, COUNT(*) as cnt FROM watch_records "
            "WHERE source IS NOT NULL GROUP BY source ORDER BY cnt DESC"
        )
        rows = cursor.fetchall()
        conn.close()
        sources = [row[0] for row in rows]
        counts = [row[1] for row in rows]
        return {"sources": sources, "counts": counts}

    def _get_today_gauge(self):
        conn = get_connection()
        cursor = conn.cursor()
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute(
            "SELECT COUNT(*) FROM watch_records WHERE DATE(create_at) = ?",
            (today,)
        )
        count = cursor.fetchone()[0]
        conn.close()
        return {"count": count, "max": 1000}


class DashboardComponentApiHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        if action == "list":
            self.write(json.dumps({"code": 0, "data": self._get_components()}))
        elif action == "detail":
            comp_id = self.get_argument("id", "0")
            self.write(json.dumps({"code": 0, "data": self._get_component(int(comp_id))}))
        else:
            self.write(json.dumps({"code": 1, "msg": "未知操作"}))

    @tornado.web.authenticated
    def post(self):
        action = self.get_argument("action", "")
        if action == "save":
            comp_id = self.get_argument("id", "0")
            name = self.get_argument("name", "")
            comp_type = self.get_argument("type", "line")
            color = self.get_argument("color", "#667eea")
            refresh_interval = int(self.get_argument("refresh_interval", "30"))
            sort_order = int(self.get_argument("sort_order", "0"))
            is_enabled = 1 if self.get_argument("is_enabled", "1") == "1" else 0
            if int(comp_id) > 0:
                self._update_component(int(comp_id), name, comp_type, color, refresh_interval, sort_order, is_enabled)
            else:
                self._add_component(name, comp_type, color, refresh_interval, sort_order, is_enabled)
            self.write(json.dumps({"code": 0, "msg": "保存成功"}))
        elif action == "delete":
            comp_id = self.get_argument("id", "0")
            self._delete_component(int(comp_id))
            self.write(json.dumps({"code": 0, "msg": "删除成功"}))
        else:
            self.write(json.dumps({"code": 1, "msg": "未知操作"}))

    def _get_components(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM dashboard_components ORDER BY sort_order ASC")
        rows = cursor.fetchall()
        conn.close()
        components = []
        for row in rows:
            components.append({
                "id": row[0], "name": row[1], "type": row[2], "color": row[3],
                "refresh_interval": row[4], "sort_order": row[5], "is_enabled": row[6], "create_at": row[7]
            })
        return components

    def _get_component(self, comp_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM dashboard_components WHERE id = ?", (comp_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return {
                "id": row[0], "name": row[1], "type": row[2], "color": row[3],
                "refresh_interval": row[4], "sort_order": row[5], "is_enabled": row[6]
            }
        return None

    def _add_component(self, name, comp_type, color, refresh_interval, sort_order, is_enabled):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO dashboard_components (name, type, color, refresh_interval, sort_order, is_enabled) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (name, comp_type, color, refresh_interval, sort_order, is_enabled)
        )
        conn.commit()
        conn.close()

    def _update_component(self, comp_id, name, comp_type, color, refresh_interval, sort_order, is_enabled):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE dashboard_components SET name=?, type=?, color=?, refresh_interval=?, sort_order=?, is_enabled=? "
            "WHERE id=?",
            (name, comp_type, color, refresh_interval, sort_order, is_enabled, comp_id)
        )
        conn.commit()
        conn.close()

    def _delete_component(self, comp_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dashboard_components WHERE id = ?", (comp_id,))
        conn.commit()
        conn.close()


class DashboardComponentHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("dashboard_component.html", title="组件管理")
