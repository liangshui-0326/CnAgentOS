# 后台管理 - 认证相关 controller（登录/退出）

import tornado.web
import tornado.escape
from app.controllers.base import BaseHandler
from app.models.user import UserRepository


class AdminLoginHandler(BaseHandler):
    """后台登录处理"""
    
    def get(self):
        # 如果已登录，直接跳转到后台首页
        if self.current_user:
            return self.redirect("/admin")
        self.render("admin_login.html", title="管理后台登录", error=None)

    def post(self):
        username = (self.get_body_argument("username", "") or "").strip()
        password = self.get_body_argument("password", "")
        
        if not username or not password:
            self.set_status(400)
            return self.render("admin_login.html", title="管理后台登录", error="用户名或密码不能为空")

        if not UserRepository.verify_user(username, password):
            self.set_status(401)
            return self.render("admin_login.html", title="管理后台登录", error="用户名或密码错误")

        # 写入后台专用的 secure cookie
        self.set_secure_cookie("admin_username", username)
        self.redirect("/admin")


class AdminLogoutHandler(BaseHandler):
    """后台退出登录"""
    
    def get(self):
        self.clear_cookie("admin_username")
        self.redirect("/admin/auth/login")

    def post(self):
        self.clear_cookie("admin_username")
        self.redirect("/admin/auth/login")
