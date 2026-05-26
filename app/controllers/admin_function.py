import json
import tornado.web
from app.controllers.admin_base import AdminBaseHandler
from app.models.function import FunctionRepository


class AdminFunctionListHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        self.render("admin_function_list.html", title="功能列表", username=self.current_user)


class AdminFunctionApiHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        keyword = self.get_argument("keyword", "").strip()

        functions, total = FunctionRepository.get_function_list(page, limit, keyword)

        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "code": 0,
            "msg": "",
            "count": total,
            "data": functions
        }))

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument("action", "")

        if action == "add":
            func_name = (self.get_body_argument("func_name", "") or "").strip()
            func_code = (self.get_body_argument("func_code", "") or "").strip()
            parent_id = int(self.get_body_argument("parent_id", 0) or 0)
            menu_url = (self.get_body_argument("menu_url", "") or "").strip()
            icon = (self.get_body_argument("icon", "") or "").strip()
            sort_order = int(self.get_body_argument("sort_order", 0) or 0)
            is_enabled = int(self.get_body_argument("is_enabled", 1) or 1)
            description = (self.get_body_argument("description", "") or "").strip()

            if not func_name or not func_code:
                self.set_status(400)
                return self.write(json.dumps({"code": 1, "msg": "功能名称和编码不能为空"}))

            if FunctionRepository.add_function(func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, description):
                return self.write(json.dumps({"code": 0, "msg": "新增成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "功能编码已存在"}))

        elif action == "edit":
            func_id = int(self.get_body_argument("id", 0))
            func_name = (self.get_body_argument("func_name", "") or "").strip()
            func_code = (self.get_body_argument("func_code", "") or "").strip()
            parent_id = int(self.get_body_argument("parent_id", 0) or 0)
            menu_url = (self.get_body_argument("menu_url", "") or "").strip()
            icon = (self.get_body_argument("icon", "") or "").strip()
            sort_order = int(self.get_body_argument("sort_order", 0) or 0)
            is_enabled = int(self.get_body_argument("is_enabled", 1) or 1)
            description = (self.get_body_argument("description", "") or "").strip()

            if FunctionRepository.update_function(func_id, func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, description):
                return self.write(json.dumps({"code": 0, "msg": "修改成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "修改失败"}))

        self.write(json.dumps({"code": 1, "msg": "未知操作"}))

    @tornado.web.authenticated
    def delete(self):
        data = json.loads(self.request.body)
        ids = data.get("ids", [])

        if not ids:
            return self.write(json.dumps({"code": 1, "msg": "请选择要删除的数据"}))

        count = 0
        for func_id in ids:
            if FunctionRepository.delete_function(func_id):
                count += 1

        self.write(json.dumps({"code": 0, "msg": f"成功删除{count}个功能"}))


class AdminFunctionTreeHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        tree = FunctionRepository.get_function_tree()
        parents = FunctionRepository.get_parent_functions()

        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "code": 0,
            "msg": "",
            "data": tree,
            "parents": parents
        }))
