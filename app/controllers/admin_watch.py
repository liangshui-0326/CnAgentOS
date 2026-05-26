# 后台管理 - 瞭望管理控制器

import json
import csv
import io
import tornado.web
from app.controllers.admin_base import AdminBaseHandler
from app.models.watch import WatchSourceRepository, WatchDataRepository, DeepAnalysisRepository, CrawlLogRepository, CrawlScheduleRepository
from app.models.watch_collector import WatchCollector
from app.models.deep_analysis_service import DeepAnalysisService
from app.models.crawl_scheduler import reload_schedules


class AdminWatchSourceHandler(AdminBaseHandler):
    """瞭望数据源管理页面"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_watch_source.html", title="数据源管理", username=self.current_user)


class AdminWatchSourceApiHandler(AdminBaseHandler):
    """瞭望数据源 API 接口"""
    
    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "list":
            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 20))
            keyword = self.get_argument("keyword", "").strip()
            sources, total = WatchSourceRepository.get_source_list(page, limit, keyword)
            return self.write(json.dumps({"code": 0, "msg": "", "count": total, "data": sources}))
        
        elif action == "enabled":
            sources = WatchSourceRepository.get_all_enabled_sources()
            return self.write(json.dumps({"code": 0, "msg": "", "data": sources}))
        
        return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
    
    @tornado.web.authenticated
    def post(self):
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "add":
            source_name = (self.get_body_argument("source_name", "") or "").strip()
            source_code = (self.get_body_argument("source_code", "") or "").strip()
            base_url = (self.get_body_argument("base_url", "") or "").strip()
            url_template = (self.get_body_argument("url_template", "") or "").strip()
            method = (self.get_body_argument("method", "GET") or "GET").strip()
            headers_config = (self.get_body_argument("headers_config", "{}") or "{}").strip()
            params_config = (self.get_body_argument("params_config", "{}") or "{}").strip()
            item_selector = (self.get_body_argument("item_selector", "") or "").strip()
            field_rules = (self.get_body_argument("field_rules", "{}") or "{}").strip()
            is_enabled = int(self.get_body_argument("is_enabled", 1))
            description = (self.get_body_argument("description", "") or "").strip()
            
            if not source_name or not source_code or not base_url or not url_template:
                return self.write(json.dumps({"code": 1, "msg": "请填写必填信息"}))
            
            success = WatchSourceRepository.add_source(source_name, source_code, base_url, url_template, method, headers_config, params_config, item_selector, field_rules, is_enabled, description)
            if success:
                return self.write(json.dumps({"code": 0, "msg": "新增成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "数据源编码已存在"}))
        
        elif action == "edit":
            source_id = int(self.get_body_argument("id", 0))
            if not source_id:
                return self.write(json.dumps({"code": 1, "msg": "数据源ID不能为空"}))
            
            kwargs = {}
            for field in ["source_name", "base_url", "url_template", "method", "headers_config", "params_config", "item_selector", "field_rules", "description"]:
                val = self.get_body_argument(field, None)
                if val is not None:
                    kwargs[field] = val.strip()
            
            is_enabled = self.get_body_argument("is_enabled", None)
            if is_enabled is not None:
                kwargs["is_enabled"] = int(is_enabled)
            
            success = WatchSourceRepository.update_source(source_id, **kwargs)
            if success:
                return self.write(json.dumps({"code": 0, "msg": "修改成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "修改失败"}))
        
        return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
    
    @tornado.web.authenticated
    def delete(self):
        body = json.loads(self.request.body.decode())
        source_id = body.get("id", 0)
        self.set_header("Content-Type", "application/json")
        
        if not source_id:
            return self.write(json.dumps({"code": 1, "msg": "数据源ID不能为空"}))
        
        success = WatchSourceRepository.delete_source(source_id)
        if success:
            return self.write(json.dumps({"code": 0, "msg": "删除成功"}))
        else:
            return self.write(json.dumps({"code": 1, "msg": "删除失败"}))


class AdminWatchCollectHandler(AdminBaseHandler):
    """瞭望采集页面"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_watch_collect.html", title="瞭望采集", username=self.current_user)


class AdminWatchCollectApiHandler(AdminBaseHandler):
    """瞭望采集 API 接口"""
    
    @tornado.web.authenticated
    def post(self):
        self.set_header("Content-Type", "application/json")
        
        source_id = int(self.get_body_argument("source_id", 0))
        keyword = (self.get_body_argument("keyword", "") or "").strip()
        pages = int(self.get_body_argument("pages", 1))
        per_page = int(self.get_body_argument("per_page", 10))
        
        if not source_id or not keyword:
            return self.write(json.dumps({"code": 1, "msg": "请选择数据源并输入关键词"}))
        
        source = WatchSourceRepository.get_source_by_id(source_id)
        if not source:
            return self.write(json.dumps({"code": 1, "msg": "数据源不存在"}))
        
        log_id = CrawlLogRepository.create_log(source_id, source["source_name"], keyword)
        
        try:
            items = WatchCollector.collect(source, keyword, pages, per_page)
            saved_count = 0
            for item in items:
                title = item.get("title", "")
                url = item.get("url", "")
                author = item.get("author", "")
                publish_time = item.get("time", "")
                content = item.get("content", "")
                summary = item.get("summary", "")
                
                if WatchDataRepository.save_data(source_id, source["source_name"], title, url, author, publish_time, content, summary):
                    saved_count += 1
            
            CrawlLogRepository.complete_log(log_id, len(items), saved_count)
            
            return self.write(json.dumps({
                "code": 0,
                "msg": f"采集完成，共获取 {len(items)} 条数据，成功保存 {saved_count} 条",
                "data": {"total": len(items), "saved": saved_count}
            }))
        except Exception as e:
            CrawlLogRepository.fail_log(log_id, str(e))
            return self.write(json.dumps({"code": 1, "msg": f"采集失败：{str(e)}"}))


class AdminWatchDataHandler(AdminBaseHandler):
    """数据仓库页面"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_watch_data.html", title="数据仓库", username=self.current_user)


class AdminWatchDataApiHandler(AdminBaseHandler):
    """数据仓库 API 接口"""
    
    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "export_csv":
            return self._export_csv()
        elif action == "export_json":
            return self._export_json()
        elif action == "analysis":
            data_id = int(self.get_argument("id", 0))
            if not data_id:
                return self.write(json.dumps({"code": 1, "msg": "数据ID不能为空"}))
            analysis = DeepAnalysisRepository.get_analysis_by_data_id(data_id)
            return self.write(json.dumps({"code": 0, "data": analysis}))
        
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        keyword = self.get_argument("keyword", "").strip()
        source_id = int(self.get_argument("source_id", 0))
        
        data_list, total = WatchDataRepository.get_data_list(page, limit, keyword, source_id)
        return self.write(json.dumps({"code": 0, "msg": "", "count": total, "data": data_list}))
    
    @tornado.web.authenticated
    def post(self):
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "deep_analyze":
            ids = self.get_body_argument("ids", "")
            if not ids:
                return self.write(json.dumps({"code": 1, "msg": "请选择要分析的数据"}))
            
            data_ids = [int(x) for x in ids.split(",") if x.strip()]
            if not data_ids:
                return self.write(json.dumps({"code": 1, "msg": "请选择要分析的数据"}))
            
            data_items = WatchDataRepository.get_data_by_ids(data_ids)
            if not data_items:
                return self.write(json.dumps({"code": 1, "msg": "未找到数据"}))
            
            results = DeepAnalysisService.batch_analyze(data_items)
            success_count = sum(1 for r in results if r["success"])
            
            if success_count > 0:
                WatchDataRepository.mark_deep_processed(data_ids)
            
            return self.write(json.dumps({
                "code": 0,
                "msg": f"分析完成，成功 {success_count}/{len(results)} 条",
                "data": results
            }))
        
        return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
    
    @tornado.web.authenticated
    def delete(self):
        body = json.loads(self.request.body.decode())
        self.set_header("Content-Type", "application/json")
        
        ids = body.get("ids", [])
        if not ids:
            return self.write(json.dumps({"code": 1, "msg": "请选择要删除的数据"}))
        
        if len(ids) == 1:
            success = WatchDataRepository.delete_data(ids[0])
        else:
            success = WatchDataRepository.batch_delete_data(ids)
        
        if success:
            return self.write(json.dumps({"code": 0, "msg": "删除成功"}))
        else:
            return self.write(json.dumps({"code": 1, "msg": "删除失败"}))
    
    def _export_csv(self):
        keyword = self.get_argument("keyword", "").strip()
        source_id = int(self.get_argument("source_id", 0))
        
        data_list, _ = WatchDataRepository.get_data_list(1, 10000, keyword, source_id)
        
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "来源", "标题", "URL", "作者", "发布时间", "内容摘要", "采集时间"])
        
        for item in data_list:
            writer.writerow([
                item["id"],
                item["source_name"],
                item["title"],
                item["url"],
                item["author"],
                item["publish_time"],
                (item["summary"] or item["content"] or "")[:200],
                item["collected_at"]
            ])
        
        self.set_header("Content-Type", "text/csv; charset=utf-8-sig")
        self.set_header("Content-Disposition", "attachment; filename=watch_data.csv")
        self.write(output.getvalue())
    
    def _export_json(self):
        keyword = self.get_argument("keyword", "").strip()
        source_id = int(self.get_argument("source_id", 0))
        
        data_list, _ = WatchDataRepository.get_data_list(1, 10000, keyword, source_id)
        
        self.set_header("Content-Type", "application/json; charset=utf-8")
        self.set_header("Content-Disposition", "attachment; filename=watch_data.json")
        self.write(json.dumps(data_list, ensure_ascii=False, indent=2))


class AdminCrawlLogHandler(AdminBaseHandler):
    """采集日志页面"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_crawl_log.html", title="采集日志", username=self.current_user)


class AdminCrawlLogApiHandler(AdminBaseHandler):
    """采集日志 API 接口"""
    
    @tornado.web.authenticated
    def get(self):
        self.set_header("Content-Type", "application/json")
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        
        log_list, total = CrawlLogRepository.get_log_list(page, limit)
        return self.write(json.dumps({"code": 0, "msg": "", "count": total, "data": log_list}))


class AdminCrawlScheduleHandler(AdminBaseHandler):
    """定时采集管理页面"""
    
    @tornado.web.authenticated
    def get(self):
        self.render("admin_crawl_schedule.html", title="定时采集", username=self.current_user)


class AdminCrawlScheduleApiHandler(AdminBaseHandler):
    """定时采集 API 接口"""
    
    @tornado.web.authenticated
    def get(self):
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "list":
            page = int(self.get_argument("page", 1))
            limit = int(self.get_argument("limit", 20))
            schedule_list, total = CrawlScheduleRepository.get_schedule_list(page, limit)
            return self.write(json.dumps({"code": 0, "msg": "", "count": total, "data": schedule_list}))
        
        elif action == "detail":
            schedule_id = int(self.get_argument("id", 0))
            if not schedule_id:
                return self.write(json.dumps({"code": 1, "msg": "任务ID不能为空"}))
            schedule = CrawlScheduleRepository.get_schedule_by_id(schedule_id)
            if schedule:
                return self.write(json.dumps({"code": 0, "data": schedule}))
            return self.write(json.dumps({"code": 1, "msg": "任务不存在"}))
        
        return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
    
    @tornado.web.authenticated
    def post(self):
        action = self.get_argument("action", "")
        self.set_header("Content-Type", "application/json")
        
        if action == "add":
            source_id = int(self.get_body_argument("source_id", 0))
            keyword = (self.get_body_argument("keyword", "") or "").strip()
            cron_expression = (self.get_body_argument("cron_expression", "") or "").strip()
            pages = int(self.get_body_argument("pages", 1))
            per_page = int(self.get_body_argument("per_page", 10))
            
            if not source_id or not keyword or not cron_expression:
                return self.write(json.dumps({"code": 1, "msg": "请填写完整信息"}))
            
            success = CrawlScheduleRepository.add_schedule(source_id, keyword, cron_expression, pages, per_page)
            if success:
                reload_schedules()
                return self.write(json.dumps({"code": 0, "msg": "添加成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "添加失败"}))
        
        elif action == "edit":
            schedule_id = int(self.get_body_argument("id", 0))
            if not schedule_id:
                return self.write(json.dumps({"code": 1, "msg": "任务ID不能为空"}))
            
            kwargs = {}
            for field in ["keyword", "cron_expression", "pages", "per_page", "is_enabled"]:
                val = self.get_body_argument(field, None)
                if val is not None:
                    kwargs[field] = val.strip() if isinstance(val, str) else int(val)
            
            success = CrawlScheduleRepository.update_schedule(schedule_id, **kwargs)
            if success:
                reload_schedules()
                return self.write(json.dumps({"code": 0, "msg": "修改成功"}))
            else:
                return self.write(json.dumps({"code": 1, "msg": "修改失败"}))
        
        return self.write(json.dumps({"code": 1, "msg": "未知操作"}))
    
    @tornado.web.authenticated
    def delete(self):
        body = json.loads(self.request.body.decode())
        schedule_id = body.get("id", 0)
        self.set_header("Content-Type", "application/json")
        
        if not schedule_id:
            return self.write(json.dumps({"code": 1, "msg": "任务ID不能为空"}))
        
        success = CrawlScheduleRepository.delete_schedule(schedule_id)
        if success:
            reload_schedules()
            return self.write(json.dumps({"code": 0, "msg": "删除成功"}))
        else:
            return self.write(json.dumps({"code": 1, "msg": "删除失败"}))
