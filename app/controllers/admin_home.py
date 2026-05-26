# 后台管理 - 首页控制器

import tornado.web
from app.controllers.admin_base import AdminBaseHandler


class AdminDashboardHandler(AdminBaseHandler):
    """后台控制台首页"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_layout.html", title="控制台", username=self.current_user)
