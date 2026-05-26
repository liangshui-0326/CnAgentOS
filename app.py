#程序主入口
#承担服务器容器和程序作用
#服务器容器：提供http容器服务，程序放置于该容器中运行
#程序：本体-智能瞭望与智能问数系统
import os
import tornado.ioloop
import tornado.web
from tornado.httpserver import HTTPServer

#from app.controllers.base import BaseHandler
#引入auth-controllers层
from app.controllers.auth import LoginHandler, LogoutHandler
from app.controllers.home import IndexHandler
from app.controllers.chat import ChatHandler, ChatSendHandler, ChatHistoryApiHandler, ChatClearHandler
#引入后台管理-controllers层
from app.controllers.admin_auth import AdminLoginHandler, AdminLogoutHandler
from app.controllers.admin_home import AdminDashboardHandler
from app.controllers.admin_user import AdminUserListHandler, AdminUserApiHandler
from app.controllers.admin_pages import AdminDashboardPageHandler, AdminUserListPageHandler, AdminSettingsPageHandler
from app.controllers.admin_function import AdminFunctionListHandler, AdminFunctionApiHandler, AdminFunctionTreeHandler
from app.controllers.admin_role import AdminRoleListHandler, AdminRoleApiHandler, AdminRoleOptionsHandler
from app.controllers.admin_permission import AdminPermissionAssignHandler, AdminPermissionApiHandler
from app.controllers.admin_model import AdminModelListHandler, AdminModelApiHandler, AdminModelTestStreamHandler
from app.controllers.admin_watch import AdminWatchSourceHandler, AdminWatchSourceApiHandler, AdminWatchCollectHandler, AdminWatchCollectApiHandler, AdminWatchDataHandler, AdminWatchDataApiHandler, AdminCrawlLogHandler, AdminCrawlLogApiHandler, AdminCrawlScheduleHandler, AdminCrawlScheduleApiHandler
from app.controllers.admin_assistant import AdminAssistantConfigHandler, AdminAssistantApiHandler, AdminAssistantUsageHandler
from app.controllers.dashboard import DashboardHandler, DashboardStatsApiHandler, DashboardComponentHandler, DashboardComponentApiHandler
#引入db-model层
from app.models.db import init_db
from app.models.crawl_scheduler import start_scheduler

# class HealthHandler(tornado.web.RequestHandler):
# 	def get(self):
# 		self.write({"status":"ok"})

# class LoginHandler(tornado.web.RequestHandler):
#     def get(self):
#         self.write(f"""
#             <h3>模拟登录验证测试BaseHandler</h3>
#             <form method="post">
#                 {self.xsrf_form_html()}
#                 <button type="submit">登录admin</button>
#             </form>
#         """)

#     def post(self):
#         next_url = self.get_argument("next", "/private")
#         self.set_secure_cookie("username", "admin")
#         # 写完安全的cookie以后，跳转到目标地址
#         self.redirect(next_url)

# class PrivateHandler(BaseHandler):
#     @tornado.web.authenticated
#     def get(self):
#         self.write(self.current_user)


def make_app():
    # return tornado.web.Application([
    #     ("/abc",HealthHandler),
    #     ("/login.jsp",HealthHandler),
    #     ("/",HealthHandler),
    #     ("/login.php",HealthHandler)
    # ],debug=True)
    # return tornado.web.Application([
    #     (r"/",LoginHandler),
    #     (r"/login",LoginHandler),
    #     (r"/abc",HealthHandler),
    #     (r"/private",PrivateHandler)
    # ],
    # cookie_secret="demo-cookie-secret-change-me",
    # login_url="/",
    # xsrf_cookies=True,
    # debug=True
    # )
    base_url = os.path.dirname(os.path.abspath(__file__))
    settings = dict(
        #预留view层的内容配置
        template_path=os.path.join(base_url,"app","templates"),
        static_path=os.path.join(base_url,"app","stastic"),
        cookie_secret="demo-cookie-secret-change-me",
        login_url="/auth/login",
        xsrf_cookies=True,
        debug=True,
        autoreload=True
    )
    return tornado.web.Application([
        # 前台路由
        (r"/", IndexHandler),
        (r"/login", LoginHandler),
        (r"/auth/login", LoginHandler),
        (r"/auth/logout", LogoutHandler),
        (r"/chat", ChatHandler),
        (r"/api/chat/send", ChatSendHandler),
        (r"/api/chat/history", ChatHistoryApiHandler),
        (r"/api/chat/clear", ChatClearHandler),
        # 后台管理路由
        (r"/admin/auth/login", AdminLoginHandler),
        (r"/admin/auth/logout", AdminLogoutHandler),
        (r"/admin", AdminDashboardHandler),
        # 后台页面内容路由（iframe加载）
        (r"/admin/dashboard", AdminDashboardPageHandler),
        (r"/admin/user/list", AdminUserListPageHandler),
        (r"/admin/settings", AdminSettingsPageHandler),
        (r"/admin/function/list", AdminFunctionListHandler),
        (r"/admin/role/list", AdminRoleListHandler),
        (r"/admin/permission/assign", AdminPermissionAssignHandler),
        (r"/admin/model/list", AdminModelListHandler),
        (r"/admin/watch/source", AdminWatchSourceHandler),
        (r"/admin/watch/collect", AdminWatchCollectHandler),
        (r"/admin/watch/data", AdminWatchDataHandler),
        (r"/admin/watch/log", AdminCrawlLogHandler),
        (r"/admin/watch/schedule", AdminCrawlScheduleHandler),
        (r"/admin/agent/config", AdminAssistantConfigHandler),
        (r"/admin/agent/usage", AdminAssistantUsageHandler),
        (r"/dashboard", DashboardHandler),
        (r"/admin/screen/component", DashboardComponentHandler),
        # 后台API路由
        (r"/admin/api/user", AdminUserApiHandler),
        (r"/admin/api/function", AdminFunctionApiHandler),
        (r"/admin/api/function/tree", AdminFunctionTreeHandler),
        (r"/admin/api/role", AdminRoleApiHandler),
        (r"/admin/api/role/options", AdminRoleOptionsHandler),
        (r"/admin/api/permission", AdminPermissionApiHandler),
        (r"/admin/api/model", AdminModelApiHandler),
        (r"/admin/api/model/test", AdminModelTestStreamHandler),
        (r"/admin/api/watch/source", AdminWatchSourceApiHandler),
        (r"/admin/api/watch/collect", AdminWatchCollectApiHandler),
        (r"/admin/api/watch/data", AdminWatchDataApiHandler),
        (r"/admin/api/watch/log", AdminCrawlLogApiHandler),
        (r"/admin/api/watch/schedule", AdminCrawlScheduleApiHandler),
        (r"/admin/api/assistant", AdminAssistantApiHandler),
        (r"/dashboard/api/stats", DashboardStatsApiHandler),
        (r"/dashboard/api/component", DashboardComponentApiHandler),
    ], **settings)
    
if __name__=="__main__":
    #启动服务之前，检查并初始化数据库表
    init_db()
    app = make_app()
    server = HTTPServer(app)
    server.listen(10086)
    #自动CPU核心数
    server.start()
    
    # 启动定时采集调度器
    start_scheduler()
    
    print("====== server 启动成功 ====== 端口：10086 ======",flush=True)
    tornado.ioloop.IOLoop.current().start()