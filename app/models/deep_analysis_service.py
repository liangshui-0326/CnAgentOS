# AI深度采集分析服务
import json
from openai import OpenAI
from app.models.db import get_connection
from app.models.model_repo import ModelRepository
from app.models.watch import DeepAnalysisRepository


class DeepAnalysisService:
    @staticmethod
    def _get_default_model():
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM models WHERE is_default=1 AND is_enabled=1 LIMIT 1").fetchone()
            if not row:
                row = conn.execute("SELECT * FROM models WHERE is_enabled=1 LIMIT 1").fetchone()
            return dict(row) if row else None

    @staticmethod
    def _call_model(prompt, system_prompt="你是一个数据分析助手"):
        model = DeepAnalysisService._get_default_model()
        if not model:
            return None, 0, 0
        
        client = OpenAI(api_key=model["api_key"], base_url=model["base_url"])
        try:
            response = client.chat.completions.create(
                model=model["api_model"],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            content = response.choices[0].message.content
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
            return content, prompt_tokens, completion_tokens
        except Exception:
            return None, 0, 0

    @staticmethod
    def analyze_data(data_id, content):
        if not content or len(content) < 10:
            return False
        
        model = DeepAnalysisService._get_default_model()
        if not model:
            return False
        
        prompt = f"""请对以下文本进行深度分析，返回JSON格式：
{{
  "summary": "一句话摘要（50字以内）",
  "sentiment": "情感倾向（正面/负面/中性）",
  "keywords": ["关键词1", "关键词2", "关键词3", "关键词4", "关键词5"]
}}

待分析文本：
{content[:2000]}"""

        result, prompt_tokens, completion_tokens = DeepAnalysisService._call_model(
            prompt, 
            "你是一个专业的文本分析助手，请严格按照JSON格式返回分析结果"
        )
        
        if not result:
            return False
        
        try:
            analysis = json.loads(result)
            summary = analysis.get("summary", "")
            sentiment = analysis.get("sentiment", "中性")
            keywords = ",".join(analysis.get("keywords", []))
            total_tokens = prompt_tokens + completion_tokens
            
            DeepAnalysisRepository.save_analysis(
                data_id, summary, sentiment, keywords,
                model["id"], prompt_tokens, completion_tokens, total_tokens
            )
            return True
        except (json.JSONDecodeError, KeyError):
            return False

    @staticmethod
    def batch_analyze(data_items):
        results = []
        for item in data_items:
            data_id = item["id"]
            content = item.get("content", "") or item.get("title", "") + " " + (item.get("summary", "") or "")
            success = DeepAnalysisService.analyze_data(data_id, content)
            results.append({"id": data_id, "success": success})
        return results
