import json
import tornado.web
from app.controllers.admin_base import AdminBaseHandler
from app.models.role import RoleRepository


class AdminRoleListHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        self.render("admin_role_list.html", title="角色列表", username=self.current_user)


class AdminRoleApiHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        keyword = self.get_argument("keyword", "").strip()

        roles, total = RoleRepository.get_role_list(page, limit, keyword)

        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "code": 0,
            "msg": "",
            "count": total,
            "data": roles
        }))

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument("action", "")

        if action == "add":
            role_name = (self.get_body_argument("role_name", "") or "").strip()
            description = (self.get_body_argument("description", "") or "").strip()

            if not role_name:
                self.set_status(400)
                return self.write(json.dumps({"code": 1, "msg": "角色名称不能为空"}))

            if RoleRepository.add_role(role_name, description):
                return self.write(json.dumps({"code": 0, "msg": "新增成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "角色名称已存在"}))

        elif action == "edit":
            role_id = int(self.get_body_argument("id", 0))
            role_name = (self.get_body_argument("role_name", "") or "").strip()
            description = (self.get_body_argument("description", "") or "").strip()

            if RoleRepository.update_role(role_id, role_name, description):
                return self.write(json.dumps({"code": 0, "msg": "修改成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "修改失败，系统角色不可修改"}))

        self.write(json.dumps({"code": 1, "msg": "未知操作"}))

    @tornado.web.authenticated
    def delete(self):
        data = json.loads(self.request.body)
        ids = data.get("ids", [])

        if not ids:
            return self.write(json.dumps({"code": 1, "msg": "请选择要删除的数据"}))

        count = 0
        for role_id in ids:
            if RoleRepository.delete_role(role_id):
                count += 1

        self.write(json.dumps({"code": 0, "msg": f"成功删除{count}个角色"}))


class AdminRoleOptionsHandler(AdminBaseHandler):
    def get_login_url(self):
        return "/admin/auth/login"

    @tornado.web.authenticated
    def get(self):
        roles = RoleRepository.get_all_roles()
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "code": 0,
            "msg": "",
            "data": roles
        }))
