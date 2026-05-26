# 数智大屏控制器

import json
import tornado.web
from datetime import datetime, timedelta
from app.controllers.base import BaseHandler
from app.models.db import get_connection


class DashboardHandler(BaseHandler):
    """数智大屏主页"""

    @tornado.web.authenticated
    def get(self):
        self.render("dashboard.html", title="数智大屏")


class DashboardStatsApiHandler(BaseHandler):
    """大屏统计数据API"""

    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        
        if action == "user_trend":
            data = self._get_user_trend()
        elif action == "token_rank":
            data = self._get_token_rank()
        elif action == "source_dist":
            data = self._get_source_distribution()
        elif action == "today_collect":
            data = self._get_today_collect()
        else:
            return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
        
        self.set_header("Content-Type", "application/json")
        return self.write(json.dumps({"code": 0, "data": data}))

    def _get_user_trend(self):
        """近7天用户访问量趋势"""
        result = []
        today = datetime.now()
        with get_connection() as conn:
            for i in range(6, -1, -1):
                day = (today - timedelta(days=i)).strftime("%Y-%m-%d")
                cursor = conn.execute(
                    "SELECT COUNT(*) as cnt FROM chat_history WHERE DATE(create_at) = ?",
                    (day,)
                )
                row = cursor.fetchone()
                result.append({
                    "date": day,
                    "count": row["cnt"] if row else 0
                })
        return result

    def _get_token_rank(self):
        """模型token消耗排行榜"""
        with get_connection() as conn:
            cursor = conn.execute(
                """SELECT m.model_name, 
                   SUM(ch.total_tokens) as total_tokens,
                   COUNT(ch.id) as call_count
                   FROM chat_history ch
                   LEFT JOIN models m ON ch.model_id = m.id
                   WHERE ch.model_id > 0
                   GROUP BY ch.model_id
                   ORDER BY total_tokens DESC
                   LIMIT 10"""
            )
            result = []
            for row in cursor.fetchall():
                result.append({
                    "model_name": row["model_name"] or "未知模型",
                    "total_tokens": row["total_tokens"] or 0,
                    "call_count": row["call_count"] or 0
                })
        return result

    def _get_source_distribution(self):
        """瞭望采集数据来源分布"""
        with get_connection() as conn:
            cursor = conn.execute(
                """SELECT ws.source_name, COUNT(wd.id) as count
                   FROM watch_data wd
                   LEFT JOIN watch_sources ws ON wd.source_id = ws.id
                   GROUP BY wd.source_id
                   ORDER BY count DESC"""
            )
            result = []
            for row in cursor.fetchall():
                result.append({
                    "name": row["source_name"] or "未知来源",
                    "value": row["count"] or 0
                })
        return result

    def _get_today_collect(self):
        """今日实时采集数量"""
        today = datetime.now().strftime("%Y-%m-%d")
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) as cnt FROM watch_data WHERE DATE(collected_at) = ?",
                (today,)
            )
            row = cursor.fetchone()
            return {
                "count": row["cnt"] if row else 0,
                "date": today
            }


class DashboardComponentHandler(BaseHandler):
    """组件管理页面"""

    @tornado.web.authenticated
    def get(self):
        self.render("dashboard_component.html", title="组件管理")


class DashboardComponentApiHandler(BaseHandler):
    """组件管理API"""

    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        
        if action == "list":
            data = self._get_components()
        elif action == "detail":
            cid = int(self.get_argument("id", 0))
            data = self._get_component_detail(cid)
        else:
            return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
        
        self.set_header("Content-Type", "application/json")
        return self.write(json.dumps({"code": 0, "data": data}))

    @tornado.web.authenticated
    def post(self):
        action = self.get_argument("action", "")
        
        if action == "save":
            data = self._save_component()
        elif action == "delete":
            data = self._delete_component()
        else:
            return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
        
        self.set_header("Content-Type", "application/json")
        return self.write(json.dumps(data))

    def _get_components(self):
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM dashboard_components ORDER BY sort_order ASC"
            )
            return [dict(row) for row in cursor.fetchall()]

    def _get_component_detail(self, cid):
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM dashboard_components WHERE id = ?", (cid,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def _save_component(self):
        cid = int(self.get_body_argument("id", 0))
        name = self.get_body_argument("name", "").strip()
        comp_type = self.get_body_argument("type", "").strip()
        color = self.get_body_argument("color", "#667eea").strip()
        refresh_interval = int(self.get_body_argument("refresh_interval", 30))
        sort_order = int(self.get_body_argument("sort_order", 0))
        is_enabled = self.get_body_argument("is_enabled", "1")
        is_enabled = 1 if is_enabled == "1" or is_enabled == "on" else 0
        
        if not name or not comp_type:
            return {"code": 1, "msg": "名称和类型不能为空"}
        
        with get_connection() as conn:
            if cid > 0:
                conn.execute(
                    """UPDATE dashboard_components SET 
                       name=?, type=?, color=?, refresh_interval=?, 
                       sort_order=?, is_enabled=? WHERE id=?""",
                    (name, comp_type, color, refresh_interval, sort_order, is_enabled, cid)
                )
            else:
                conn.execute(
                    """INSERT INTO dashboard_components 
                       (name, type, color, refresh_interval, sort_order, is_enabled)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (name, comp_type, color, refresh_interval, sort_order, is_enabled)
                )
        return {"code": 0, "msg": "保存成功"}

    def _delete_component(self):
        cid = int(self.get_body_argument("id", 0))
        if cid <= 0:
            return {"code": 1, "msg": "参数错误"}
        
        with get_connection() as conn:
            conn.execute("DELETE FROM dashboard_components WHERE id = ?", (cid,))
        return {"code": 0, "msg": "删除成功"}
