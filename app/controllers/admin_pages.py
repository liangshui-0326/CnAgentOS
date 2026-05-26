# 后台管理 - 页面内容控制器（用于iframe加载）

import tornado.web
from app.controllers.admin_base import AdminBaseHandler


class AdminDashboardPageHandler(AdminBaseHandler):
    """后台控制台页面内容（iframe加载）"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_dashboard.html", title="控制台", username=self.current_user)


class AdminUserListPageHandler(AdminBaseHandler):
    """用户列表页面内容（iframe加载）"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_user_list.html", title="用户列表", username=self.current_user)


class AdminSettingsPageHandler(AdminBaseHandler):
    """基础设置页面内容（iframe加载）"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_settings.html", title="基础设置", username=self.current_user)
