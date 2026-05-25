# 前台 - 智能对话控制器

import json
import tornado.web
import tornado.gen
from tornado.iostream import StreamClosedError
from app.controllers.base import BaseHandler
from app.models.assistant import AssistantRepository, ChatHistoryRepository
from app.models.model_repo import ModelRepository
from openai import AsyncOpenAI


class ChatHandler(BaseHandler):
    """智能对话页面"""

    @tornado.web.authenticated
    def get(self):
        self.render("chat.html", title="智能对话", username=self.current_user)


class ChatSendHandler(BaseHandler):
    """发送消息 - SSE流式响应"""

    @tornado.web.authenticated
    async def post(self):
        assistant_id = int(self.get_body_argument("assistant_id", 0))
        content = self.get_body_argument("content", "").strip()

        if not assistant_id or not content:
            self.set_header("Content-Type", "application/json")
            return self.write(json.dumps({"code": 1, "msg": "参数错误"}))

        assistant = AssistantRepository.get_assistant_by_id(assistant_id)
        if not assistant:
            self.set_header("Content-Type", "application/json")
            return self.write(json.dumps({"code": 1, "msg": "助手不存在"}))

        model_id = assistant["model_id"]
        if not model_id:
            model_id = self._get_default_model_id()
        if not model_id:
            self.set_header("Content-Type", "application/json")
            return self.write(json.dumps({"code": 1, "msg": "未配置可用模型"}))

        model = ModelRepository.get_model_by_id(model_id)
        if not model:
            self.set_header("Content-Type", "application/json")
            return self.write(json.dumps({"code": 1, "msg": "模型不存在"}))

        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Connection", "keep-alive")
        self.set_header("X-Accel-Buffering", "no")

        messages = []
        if assistant["prompt_template"]:
            messages.append({"role": "system", "content": assistant["prompt_template"]})

        history = ChatHistoryRepository.get_history(0, assistant_id, limit=20)
        for h in history:
            messages.append({"role": h["role"], "content": h["content"]})

        messages.append({"role": "user", "content": content})

        try:
            client = AsyncOpenAI(api_key=model["api_key"], base_url=model["base_url"])
            stream = await client.chat.completions.create(
                model=model["api_model"],
                messages=messages,
                stream=True
            )

            full_response = ""
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    delta = chunk.choices[0].delta.content
                    full_response += delta
                    try:
                        self.write(f"data: {json.dumps({'content': delta}, ensure_ascii=False)}\n\n")
                        await self.flush()
                    except StreamClosedError:
                        break

            prompt_tokens = 0
            completion_tokens = 0
            total_tokens = 0
            try:
                usage_resp = await client.chat.completions.create(
                    model=model["api_model"],
                    messages=messages,
                    stream=False
                )
                if usage_resp.usage:
                    prompt_tokens = usage_resp.usage.prompt_tokens
                    completion_tokens = usage_resp.completion_tokens
                    total_tokens = usage_resp.usage.total_tokens
            except Exception:
                pass

            ChatHistoryRepository.save_message(0, assistant_id, model_id, "user", content)
            ChatHistoryRepository.save_message(0, assistant_id, model_id, "assistant", full_response, prompt_tokens, completion_tokens, total_tokens)

            try:
                self.write(f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n")
                await self.flush()
            except StreamClosedError:
                pass

        except Exception as e:
            try:
                self.write(f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n")
                await self.flush()
            except StreamClosedError:
                pass

    def _get_default_model_id(self):
        models = ModelRepository.get_enabled_models()
        for m in models:
            if m.get("is_default"):
                return m["id"]
        return models[0]["id"] if models else 0


class ChatHistoryApiHandler(BaseHandler):
    """获取对话历史"""

    @tornado.web.authenticated
    def get(self):
        self.set_header("Content-Type", "application/json")
        assistant_id = int(self.get_argument("assistant_id", 0))
        limit = int(self.get_argument("limit", 50))
        history = ChatHistoryRepository.get_history(0, assistant_id if assistant_id else None, limit)
        return self.write(json.dumps({"code": 0, "msg": "success", "data": history}))


class ChatClearHandler(BaseHandler):
    """清空对话历史"""

    @tornado.web.authenticated
    def post(self):
        self.set_header("Content-Type", "application/json")
        assistant_id = int(self.get_argument("assistant_id", 0))
        if ChatHistoryRepository.clear_history(0, assistant_id if assistant_id else None):
            return self.write(json.dumps({"code": 0, "msg": "已清空"}))
        return self.write(json.dumps({"code": 1, "msg": "清空失败"}))
