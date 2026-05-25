import tornado.web
from app.controllers.base import BaseHandler

class IndexHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        path = self.request.path
        if path.startswith('/admin'):
            self.render("admin_layout.html", title="后台", current_user=self.current_user)
        else:
            self.render("index.html", title="后台", username=self.current_user)