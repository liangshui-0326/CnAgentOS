# 后台管理 - 用户管理控制器

import json
import tornado.web
from app.controllers.admin_base import AdminBaseHandler
from app.models.user import UserRepository
from app.models.role import RoleRepository
from app.models.permission import PermissionRepository


class AdminUserListHandler(AdminBaseHandler):
    """用户列表页面"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_user_list.html", title="用户列表", username=self.current_user)


class AdminUserApiHandler(AdminBaseHandler):
    """用户管理 API 接口"""
    
    @tornado.web.authenticated
    def get(self):
        """获取用户列表（分页）"""
        action = self.get_argument("action", "")
        
        if action == "roles":
            roles = RoleRepository.get_all_roles()
            self.set_header("Content-Type", "application/json")
            return self.write(json.dumps({
                "code": 0,
                "msg": "",
                "data": roles
            }))
        
        elif action == "user_roles":
            user_id = int(self.get_argument("user_id", 0))
            user_roles = PermissionRepository.get_user_roles(user_id)
            self.set_header("Content-Type", "application/json")
            return self.write(json.dumps({
                "code": 0,
                "msg": "",
                "data": user_roles
            }))
        
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        keyword = self.get_argument("keyword", "").strip()
        
        users, total = UserRepository.get_user_list(page, limit, keyword)
        
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps({
            "code": 0,
            "msg": "",
            "count": total,
            "data": users
        }))
    
    @tornado.web.authenticated
    def post(self):
        """新增/编辑用户"""
        action = self.get_argument("action", "")
        
        if action == "add":
            username = (self.get_body_argument("username", "") or "").strip()
            password = self.get_body_argument("password", "")
            role_id = self.get_body_argument("role_id", "")
            
            if not username or not password:
                return self.write(json.dumps({"code": 1, "msg": "用户名和密码不能为空"}))
            
            if len(username) < 2 or len(username) > 20:
                return self.write(json.dumps({"code": 1, "msg": "用户名长度必须在2-20个字符之间"}))
            
            if len(password) < 6:
                return self.write(json.dumps({"code": 1, "msg": "密码长度不能少于6位"}))
            
            success = UserRepository.create_user(username, password)
            if success:
                user = UserRepository.get_user_by_username(username)
                if user and role_id:
                    PermissionRepository.assign_user_roles(user["id"], [int(role_id)])
                return self.write(json.dumps({"code": 0, "msg": "新增成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "用户名已存在"}))
        
        elif action == "edit":
            user_id = int(self.get_body_argument("id", 0))
            password = self.get_body_argument("password", "")
            role_id = self.get_body_argument("role_id", "")
            
            if not user_id:
                return self.write(json.dumps({"code": 1, "msg": "用户ID不能为空"}))
            
            if user_id == 1:
                if not password:
                    return self.write(json.dumps({"code": 1, "msg": "请输入新密码"}))
                if len(password) < 6:
                    return self.write(json.dumps({"code": 1, "msg": "密码长度不能少于6位"}))
                success = UserRepository.update_user(user_id, password)
                if success:
                    return self.write(json.dumps({"code": 0, "msg": "密码修改成功"}))
                else:
                    return self.write(json.dumps({"code": 1, "msg": "密码修改失败"}))
            
            if password and len(password) < 6:
                return self.write(json.dumps({"code": 1, "msg": "密码长度不能少于6位"}))
            
            success = UserRepository.update_user(user_id, password if password else None)
            if success:
                if role_id:
                    PermissionRepository.assign_user_roles(user_id, [int(role_id)])
                return self.write(json.dumps({"code": 0, "msg": "修改成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "修改失败"}))
        
        return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
    
    @tornado.web.authenticated
    def delete(self):
        """删除用户（支持单个和批量）"""
        body = json.loads(self.request.body.decode())
        ids = body.get("ids", [])
        
        if not ids:
            return self.write(json.dumps({"code": 1, "msg": "请选择要删除的用户"}))
        
        if 1 in ids:
            return self.write(json.dumps({"code": 1, "msg": "不能删除管理员账号"}))
        
        count = UserRepository.delete_users(ids)
        if count > 0:
            return self.write(json.dumps({"code": 0, "msg": f"成功删除{count}个用户"}))
        else:
            return self.write(json.dumps({"code": 1, "msg": "删除失败"}))
