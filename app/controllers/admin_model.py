# 后台管理 - 模型管理控制器

import json
import tornado.web
import tornado.gen
from tornado.iostream import StreamClosedError
from app.controllers.admin_base import AdminBaseHandler
from app.models.model_repo import ModelRepository
from openai import AsyncOpenAI


class AdminModelListHandler(AdminBaseHandler):
    """模型列表页面"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_model_list.html", title="模型列表", username=self.current_user)


class AdminModelApiHandler(AdminBaseHandler):
    """模型管理 API 接口"""
    
    @tornado.web.authenticated
    def get(self):
        """获取模型列表或统计数据"""
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "stats":
            model_id = int(self.get_argument("model_id", 0))
            stats = ModelRepository.get_usage_stats(model_id)
            return self.write(json.dumps({
                "code": 0,
                "msg": "",
                "data": stats
            }))
        
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 6))
        keyword = self.get_argument("keyword", "").strip()
        
        models, total = ModelRepository.get_model_list(page, limit, keyword)
        
        return self.write(json.dumps({
            "code": 0,
            "msg": "",
            "count": total,
            "data": models
        }))
    
    @tornado.web.authenticated
    def post(self):
        """新增/编辑模型"""
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "add":
            model_name = (self.get_body_argument("model_name", "") or "").strip()
            model_code = (self.get_body_argument("model_code", "") or "").strip()
            api_key = (self.get_body_argument("api_key", "") or "").strip()
            base_url = (self.get_body_argument("base_url", "") or "").strip()
            api_model = (self.get_body_argument("api_model", "") or "").strip()
            is_default = int(self.get_body_argument("is_default", 0))
            is_enabled = int(self.get_body_argument("is_enabled", 1))
            description = (self.get_body_argument("description", "") or "").strip()
            
            if not model_name or not model_code or not api_key or not base_url or not api_model:
                return self.write(json.dumps({"code": 1, "msg": "请填写完整信息"}))
            
            success = ModelRepository.add_model(model_name, model_code, api_key, base_url, api_model, is_default, is_enabled, description)
            if success:
                return self.write(json.dumps({"code": 0, "msg": "新增成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "模型编码已存在"}))
        
        elif action == "edit":
            model_id = int(self.get_body_argument("id", 0))
            model_name = self.get_body_argument("model_name", None)
            api_key = self.get_body_argument("api_key", None)
            base_url = self.get_body_argument("base_url", None)
            api_model = self.get_body_argument("api_model", None)
            is_default = self.get_body_argument("is_default", None)
            is_enabled = self.get_body_argument("is_enabled", None)
            description = self.get_body_argument("description", None)
            
            if not model_id:
                return self.write(json.dumps({"code": 1, "msg": "模型ID不能为空"}))
            
            if is_default is not None:
                is_default = int(is_default)
            if is_enabled is not None:
                is_enabled = int(is_enabled)
            
            success = ModelRepository.update_model(model_id, model_name, api_key, base_url, api_model, is_default, is_enabled, description)
            if success:
                return self.write(json.dumps({"code": 0, "msg": "修改成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "修改失败"}))
        
        return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
    
    @tornado.web.authenticated
    def delete(self):
        """删除模型"""
        body = json.loads(self.request.body.decode())
        model_id = body.get("id", 0)
        self.set_header("Content-Type", "application/json")
        
        if not model_id:
            return self.write(json.dumps({"code": 1, "msg": "模型ID不能为空"}))
        
        success = ModelRepository.delete_model(model_id)
        if success:
            return self.write(json.dumps({"code": 0, "msg": "删除成功"}))
        else:
            return self.write(json.dumps({"code": 1, "msg": "删除失败"}))


class AdminModelTestStreamHandler(AdminBaseHandler):
    """模型测试 SSE 流式响应接口"""
    
    @tornado.web.authenticated
    async def post(self):
        model_id = int(self.get_body_argument("id", 0))
        message = (self.get_body_argument("message", "") or "").strip()
        
        if not model_id or not message:
            self.set_header("Content-Type", "application/json")
            self.write(json.dumps({"code": 1, "msg": "请选择模型并输入测试消息"}))
            return
        
        model = ModelRepository.get_model_by_id(model_id)
        if not model:
            self.set_header("Content-Type", "application/json")
            self.write(json.dumps({"code": 1, "msg": "模型不存在"}))
            return
        
        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Connection", "keep-alive")
        self.set_header("X-Accel-Buffering", "no")
        
        full_reply = ""
        prompt_tokens = 0
        completion_tokens = 0
        total_tokens = 0
        
        try:
            client = AsyncOpenAI(
                api_key=model["api_key"],
                base_url=model["base_url"]
            )
            
            stream = await client.chat.completions.create(
                model=model["api_model"],
                messages=[{"role": "user", "content": message}],
                max_tokens=2000,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_reply += content
                    event_data = json.dumps({"type": "chunk", "content": content}, ensure_ascii=False)
                    self.write(f"data: {event_data}\n\n")
                    await self.flush()
                
                if hasattr(chunk, 'usage') and chunk.usage:
                    prompt_tokens = chunk.usage.prompt_tokens
                    completion_tokens = chunk.usage.completion_tokens
                    total_tokens = chunk.usage.total_tokens
            
            if not total_tokens and full_reply:
                prompt_tokens = len(message)
                completion_tokens = len(full_reply)
                total_tokens = prompt_tokens + completion_tokens
            
            ModelRepository.record_usage(model_id, prompt_tokens, completion_tokens, total_tokens)
            
            done_data = json.dumps({
                "type": "done",
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens
            }, ensure_ascii=False)
            self.write(f"data: {done_data}\n\n")
            await self.flush()
            
        except StreamClosedError:
            pass
        except Exception as e:
            error_data = json.dumps({"type": "error", "message": str(e)}, ensure_ascii=False)
            self.write(f"data: {error_data}\n\n")
            await self.flush()
