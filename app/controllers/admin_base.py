# 后台管理 - 基础 Handler

import tornado.web

class AdminBaseHandler(tornado.web.RequestHandler):
    """后台管理基础Handler，提供后台登录态验证"""
    
    def get_login_url(self):
        return "/admin/auth/login"
    
    def get_current_user(self):
        username = self.get_secure_cookie("admin_username")
        if not username:
            return None
        return username.decode('utf-8')
