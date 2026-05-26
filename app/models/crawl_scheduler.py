# 定时采集调度器

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.models.watch import CrawlScheduleRepository, WatchSourceRepository
from app.models.watch_collector import WatchCollector
from app.models.watch import WatchDataRepository, CrawlLogRepository

scheduler = BackgroundScheduler()

def execute_crawl_task(schedule_id):
    """执行单个定时采集任务"""
    schedule = CrawlScheduleRepository.get_schedule_by_id(schedule_id)
    if not schedule or not schedule.get("is_enabled"):
        return
    
    source_id = schedule["source_id"]
    keyword = schedule["keyword"]
    pages = schedule.get("pages", 1)
    per_page = schedule.get("per_page", 10)
    
    source = WatchSourceRepository.get_source_by_id(source_id)
    if not source:
        return
    
    # 创建日志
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
        # 更新最后执行时间
        from datetime import datetime
        CrawlScheduleRepository.update_schedule(schedule_id, last_run=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    except Exception as e:
        CrawlLogRepository.fail_log(log_id, str(e))

def load_schedules():
    """加载所有启用的定时任务到调度器"""
    # 清除现有任务
    scheduler.remove_all_jobs()
    
    schedules = CrawlScheduleRepository.get_all_enabled()
    for schedule in schedules:
        cron_expr = schedule.get("cron_expression", "")
        if not cron_expr:
            continue
        
        try:
            # 解析cron表达式: minute hour day month day_of_week
            parts = cron_expr.split()
            if len(parts) == 5:
                trigger = CronTrigger(
                    minute=parts[0],
                    hour=parts[1],
                    day=parts[2],
                    month=parts[3],
                    day_of_week=parts[4]
                )
                scheduler.add_job(
                    execute_crawl_task,
                    trigger=trigger,
                    args=[schedule["id"]],
                    id=f"crawl_{schedule['id']}",
                    replace_existing=True
                )
        except Exception as e:
            print(f"加载定时任务 {schedule['id']} 失败: {e}")
    
    print(f"已加载 {len(schedules)} 个定时采集任务")

def start_scheduler():
    """启动调度器"""
    if not scheduler.running:
        load_schedules()
        scheduler.start()
        print("定时采集调度器已启动")

def stop_scheduler():
    """停止调度器"""
    if scheduler.running:
        scheduler.shutdown()
        print("定时采集调度器已停止")

def reload_schedules():
    """重新加载调度任务（在添加/修改/删除任务后调用）"""
    if scheduler.running:
        load_schedules()
