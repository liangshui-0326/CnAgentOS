# 后台管理 - 数字员工助手管理控制器

import json
import tornado.web
import tornado.gen
from app.controllers.admin_base import AdminBaseHandler
from app.models.assistant import AssistantRepository, ChatHistoryRepository
from app.models.model_repo import ModelRepository


class AdminAssistantConfigHandler(AdminBaseHandler):
    """助手配置页面"""

    @tornado.web.authenticated
    def get(self):
        self.render("admin_assistant.html", title="助手配置", username=self.current_user)


class AdminAssistantApiHandler(AdminBaseHandler):
    """助手管理 API 接口"""

    @tornado.web.authenticated
    def get(self):
        """获取助手列表"""
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")

        if action == "stats":
            days = int(self.get_argument("days", 7))
            stats = AssistantRepository.get_usage_stats(days=days)
            return self.write(json.dumps({"code": 0, "msg": "success", "data": stats}))

        if action == "enabled":
            assistants = AssistantRepository.get_enabled_assistants()
            return self.write(json.dumps({"code": 0, "msg": "success", "data": assistants}))

        if action == "detail":
            assistant_id = int(self.get_argument("id", 0))
            assistant = AssistantRepository.get_assistant_by_id(assistant_id)
            if assistant:
                return self.write(json.dumps({"code": 0, "msg": "success", "data": assistant}))
            return self.write(json.dumps({"code": 1, "msg": "助手不存在"}))

        keyword = self.get_argument("keyword", "").strip()
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        assistants = AssistantRepository.get_assistant_list(page, limit, keyword)
        count = AssistantRepository.get_assistant_count(keyword)
        return self.write(json.dumps({"code": 0, "msg": "success", "data": assistants, "count": count}))

    @tornado.web.authenticated
    def post(self):
        """新增或编辑助手"""
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")

        if action == "sort":
            try:
                body = json.loads(self.request.body.decode())
                assistant_ids = body.get("ids", [])
                if AssistantRepository.update_sort_order(assistant_ids):
                    return self.write(json.dumps({"code": 0, "msg": "排序更新成功"}))
                return self.write(json.dumps({"code": 1, "msg": "排序更新失败"}))
            except Exception as e:
                return self.write(json.dumps({"code": 1, "msg": str(e)}))

        assistant_name = self.get_body_argument("assistant_name", "").strip()
        assistant_code = self.get_body_argument("assistant_code", "").strip()
        icon = self.get_body_argument("icon", "fas fa-robot").strip()
        prompt_template = self.get_body_argument("prompt_template", "").strip()
        model_id = int(self.get_body_argument("model_id", 0))
        sort_order = int(self.get_body_argument("sort_order", 0))
        is_enabled = int(self.get_body_argument("is_enabled", 1))
        api_key = self.get_body_argument("api_key", "").strip()
        api_url = self.get_body_argument("api_url", "").strip()
        description = self.get_body_argument("description", "").strip()

        if not assistant_name or not assistant_code:
            return self.write(json.dumps({"code": 1, "msg": "名称和编码不能为空"}))

        edit_id = self.get_body_argument("id", "")
        if edit_id:
            if AssistantRepository.update_assistant(int(edit_id), assistant_name, icon, prompt_template, model_id, sort_order, is_enabled, api_key, api_url, description):
                return self.write(json.dumps({"code": 0, "msg": "修改成功"}))
            return self.write(json.dumps({"code": 1, "msg": "修改失败"}))
        else:
            if AssistantRepository.add_assistant(assistant_name, assistant_code, icon, prompt_template, model_id, sort_order, is_enabled, api_key, api_url, description):
                return self.write(json.dumps({"code": 0, "msg": "新增成功"}))
            return self.write(json.dumps({"code": 1, "msg": "新增失败，编码可能已存在"}))

    @tornado.web.authenticated
    def delete(self):
        """删除助手"""
        self.set_header("Content-Type", "application/json")
        try:
            body = json.loads(self.request.body.decode())
            ids = body.get("ids", [])
            if not ids:
                return self.write(json.dumps({"code": 1, "msg": "请选择要删除的助手"}))
            if AssistantRepository.batch_delete_assistant(ids):
                return self.write(json.dumps({"code": 0, "msg": f"成功删除 {len(ids)} 个助手"}))
            return self.write(json.dumps({"code": 1, "msg": "删除失败"}))
        except Exception as e:
            return self.write(json.dumps({"code": 1, "msg": str(e)}))


class AdminAssistantUsageHandler(AdminBaseHandler):
    """助手调用统计页面"""

    @tornado.web.authenticated
    def get(self):
        days = int(self.get_argument("days", 7))
        stats = AssistantRepository.get_usage_stats(days=days)
        self.render("admin_assistant_usage.html", title="助手调用统计", username=self.current_user, stats=stats, days=days)
