import json
import tornado.web
from app.controllers.admin_base import AdminBaseHandler
from app.models.permission import PermissionRepository
from app.models.role import RoleRepository
from app.models.function import FunctionRepository


class AdminPermissionAssignHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        self.render("admin_permission_assign.html", title="权限分配", username=self.current_user)


class AdminPermissionApiHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")

        if action == "tree":
            tree = FunctionRepository.get_function_tree()
            return self.write(json.dumps({
                "code": 0,
                "msg": "",
                "data": tree
            }))

        elif action == "roles":
            roles = RoleRepository.get_all_roles()
            return self.write(json.dumps({
                "code": 0,
                "msg": "",
                "data": roles
            }))

        elif action == "role_functions":
            role_id = int(self.get_argument("role_id", 0))
            func_ids = PermissionRepository.get_role_functions(role_id)
            return self.write(json.dumps({
                "code": 0,
                "msg": "",
                "data": func_ids
            }))

        self.write(json.dumps({"code": 1, "msg": "未知操作"}))

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument("action", "")

        if action == "assign":
            role_id = int(self.get_body_argument("role_id", 0))
            function_ids_str = self.get_body_argument("function_ids", "[]")
            function_ids = json.loads(function_ids_str)

            if PermissionRepository.assign_functions(role_id, function_ids):
                return self.write(json.dumps({"code": 0, "msg": "权限分配成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "权限分配失败"}))

        self.write(json.dumps({"code": 1, "msg": "未知操作"}))
