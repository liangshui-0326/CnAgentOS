#数据库链接与建表
import os
import sqlite3

#获得项目路径的方法
def _project_root():
	return os.path.abspath(os.path.join(os.path.dirname(__file__),os.pardir,os.pardir))

#获得数据文件的路径
DB_PATH = os.path.join(_project_root(),"database","app.db")

#获得数据库链接
def get_connection():
	os.makedirs(os.path.dirname(DB_PATH),exist_ok=True)
	conn = sqlite3.connect(DB_PATH)
	conn.row_factory = sqlite3.Row
	return conn

#初始化数据库表
def init_db():
	with get_connection() as conn:
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS users(
				id integer PRIMARY KEY AUTOINCREMENT,
				username TEXT NOT NULL UNIQUE,
				password_hash TEXT NOT NULL,
				salt TEXT NOT NULL,
				create_at TEXT NOT NULL DEFAULT(datetime('now')) 
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS roles(
				id integer PRIMARY KEY AUTOINCREMENT,
				role_name TEXT NOT NULL UNIQUE,
				description TEXT DEFAULT '',
				is_system INTEGER NOT NULL DEFAULT 0,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS functions(
				id integer PRIMARY KEY AUTOINCREMENT,
				func_name TEXT NOT NULL,
				func_code TEXT NOT NULL UNIQUE,
				parent_id INTEGER NOT NULL DEFAULT 0,
				menu_url TEXT DEFAULT '',
				icon TEXT DEFAULT '',
				sort_order INTEGER NOT NULL DEFAULT 0,
				is_enabled INTEGER NOT NULL DEFAULT 1,
				description TEXT DEFAULT '',
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS role_functions(
				id integer PRIMARY KEY AUTOINCREMENT,
				role_id INTEGER NOT NULL,
				function_id INTEGER NOT NULL,
				create_at TEXT NOT NULL DEFAULT(datetime('now')),
				UNIQUE(role_id, function_id)
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS user_roles(
				id integer PRIMARY KEY AUTOINCREMENT,
				user_id INTEGER NOT NULL,
				role_id INTEGER NOT NULL,
				create_at TEXT NOT NULL DEFAULT(datetime('now')),
				UNIQUE(user_id, role_id)
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS models(
				id integer PRIMARY KEY AUTOINCREMENT,
				model_name TEXT NOT NULL,
				model_code TEXT NOT NULL UNIQUE,
				api_key TEXT NOT NULL,
				base_url TEXT NOT NULL,
				api_model TEXT NOT NULL,
				is_default INTEGER NOT NULL DEFAULT 0,
				is_enabled INTEGER NOT NULL DEFAULT 1,
				description TEXT DEFAULT '',
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS model_usage(
				id integer PRIMARY KEY AUTOINCREMENT,
				model_id INTEGER NOT NULL,
				prompt_tokens INTEGER NOT NULL DEFAULT 0,
				completion_tokens INTEGER NOT NULL DEFAULT 0,
				total_tokens INTEGER NOT NULL DEFAULT 0,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS watch_sources(
				id integer PRIMARY KEY AUTOINCREMENT,
				source_name TEXT NOT NULL,
				source_code TEXT NOT NULL UNIQUE,
				base_url TEXT NOT NULL,
				url_template TEXT NOT NULL,
				method TEXT NOT NULL DEFAULT 'GET',
				headers_config TEXT DEFAULT '{}',
				params_config TEXT DEFAULT '{}',
				item_selector TEXT DEFAULT '',
				field_rules TEXT DEFAULT '{}',
				is_enabled INTEGER NOT NULL DEFAULT 1,
				description TEXT DEFAULT '',
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS watch_data(
				id integer PRIMARY KEY AUTOINCREMENT,
				source_id INTEGER NOT NULL,
				source_name TEXT DEFAULT '',
				source_type TEXT DEFAULT 'news',
				title TEXT NOT NULL,
				url TEXT DEFAULT '',
				author TEXT DEFAULT '',
				publish_time TEXT DEFAULT '',
				content TEXT DEFAULT '',
				summary TEXT DEFAULT '',
				is_deep_processed INTEGER NOT NULL DEFAULT 0,
				collected_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS deep_analysis(
				id integer PRIMARY KEY AUTOINCREMENT,
				data_id INTEGER NOT NULL,
				summary TEXT DEFAULT '',
				sentiment TEXT DEFAULT '',
				keywords TEXT DEFAULT '',
				model_id INTEGER NOT NULL DEFAULT 0,
				prompt_tokens INTEGER NOT NULL DEFAULT 0,
				completion_tokens INTEGER NOT NULL DEFAULT 0,
				total_tokens INTEGER NOT NULL DEFAULT 0,
				analyzed_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS crawl_log(
				id integer PRIMARY KEY AUTOINCREMENT,
				source_id INTEGER NOT NULL,
				source_name TEXT DEFAULT '',
				keyword TEXT DEFAULT '',
				start_time TEXT NOT NULL,
				end_time TEXT DEFAULT '',
				total_count INTEGER NOT NULL DEFAULT 0,
				saved_count INTEGER NOT NULL DEFAULT 0,
				error_msg TEXT DEFAULT '',
				status TEXT NOT NULL DEFAULT 'running'
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS crawl_schedule(
				id integer PRIMARY KEY AUTOINCREMENT,
				source_id INTEGER NOT NULL,
				keyword TEXT NOT NULL,
				cron_expression TEXT NOT NULL,
				pages INTEGER NOT NULL DEFAULT 1,
				per_page INTEGER NOT NULL DEFAULT 10,
				is_enabled INTEGER NOT NULL DEFAULT 1,
				last_run TEXT DEFAULT '',
				next_run TEXT DEFAULT '',
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS assistants(
				id integer PRIMARY KEY AUTOINCREMENT,
				assistant_name TEXT NOT NULL,
				assistant_code TEXT NOT NULL UNIQUE,
				icon TEXT DEFAULT 'fas fa-robot',
				prompt_template TEXT NOT NULL DEFAULT '',
				model_id INTEGER NOT NULL DEFAULT 0,
				sort_order INTEGER NOT NULL DEFAULT 0,
				is_enabled INTEGER NOT NULL DEFAULT 1,
				api_key TEXT DEFAULT '',
				api_url TEXT DEFAULT '',
				description TEXT DEFAULT '',
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS chat_history(
				id integer PRIMARY KEY AUTOINCREMENT,
				user_id INTEGER NOT NULL DEFAULT 0,
				assistant_id INTEGER NOT NULL DEFAULT 0,
				model_id INTEGER NOT NULL DEFAULT 0,
				role TEXT NOT NULL DEFAULT 'user',
				content TEXT NOT NULL,
				prompt_tokens INTEGER NOT NULL DEFAULT 0,
				completion_tokens INTEGER NOT NULL DEFAULT 0,
				total_tokens INTEGER NOT NULL DEFAULT 0,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS dashboard_components(
				id integer PRIMARY KEY AUTOINCREMENT,
				name TEXT NOT NULL,
				type TEXT NOT NULL,
				color TEXT NOT NULL DEFAULT '#667eea',
				refresh_interval INTEGER NOT NULL DEFAULT 30,
				sort_order INTEGER NOT NULL DEFAULT 0,
				is_enabled INTEGER NOT NULL DEFAULT 1,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		
		# 初始化默认超级管理员角色
		cursor = conn.execute("SELECT COUNT(*) as cnt FROM roles WHERE role_name='超级管理员'")
		row = cursor.fetchone()
		if row["cnt"] == 0:
			conn.execute(
				"INSERT INTO roles(role_name, description, is_system) VALUES(?, ?, ?)",
				("超级管理员", "系统默认超级管理员角色，拥有所有权限", 1)
			)
		
		# 初始化默认功能模块
		cursor = conn.execute("SELECT COUNT(*) as cnt FROM functions")
		row = cursor.fetchone()
		if row["cnt"] == 0:
			default_functions = [
				("系统首页", "dashboard", 0, "/admin/dashboard", "fas fa-home", 1, 1, "系统首页控制台"),
				("用户管理", "user_manage", 0, "", "fas fa-users", 2, 1, "用户管理模块"),
				("用户列表", "user_list", 2, "/admin/user/list", "", 1, 1, "用户列表页面"),
				("系统设置", "system_settings", 0, "", "fas fa-cogs", 3, 1, "系统设置模块"),
				("基础设置", "base_settings", 4, "/admin/settings", "", 1, 1, "基础设置页面"),
				("功能管理", "func_manage", 0, "", "fas fa-tasks", 4, 1, "功能模块管理"),
				("功能列表", "func_list", 6, "/admin/function/list", "", 1, 1, "功能列表页面"),
				("角色管理", "role_manage", 0, "", "fas fa-user-shield", 5, 1, "角色管理模块"),
				("角色列表", "role_list", 8, "/admin/role/list", "", 1, 1, "角色列表页面"),
				("权限管理", "perm_manage", 0, "", "fas fa-key", 6, 1, "权限管理模块"),
				("权限分配", "perm_assign", 10, "/admin/permission/assign", "", 1, 1, "权限分配页面"),
				("模型管理", "model_manage", 0, "", "fas fa-brain", 7, 1, "AI模型管理模块"),
				("模型列表", "model_list", 12, "/admin/model/list", "", 1, 1, "模型列表页面"),
				("瞭望管理", "watch_manage", 0, "", "fas fa-satellite-dish", 8, 1, "智能数据采集模块"),
				("数据源管理", "watch_source", 18, "/admin/watch/source", "", 1, 1, "瞭望数据源管理"),
				("瞭望采集", "watch_collect", 18, "/admin/watch/collect", "", 2, 1, "瞭望采集控制台"),
				("数据仓库", "watch_data", 18, "/admin/watch/data", "", 3, 1, "采集数据仓库"),
				("数字员工", "agent_manage", 0, "", "fas fa-user-astronaut", 9, 1, "数字员工管理模块"),
			("助手配置", "agent_config", 24, "/admin/agent/config", "", 1, 1, "助手配置管理"),
			("数智大屏", "screen_manage", 0, "", "fas fa-tv", 10, 1, "数智大屏管理模块"),
			("大屏主页", "screen_dashboard", 30, "/dashboard", "", 1, 1, "数智大屏主页"),
			("组件管理", "screen_component", 30, "/admin/screen/component", "", 2, 1, "大屏组件管理"),
			]
			for func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, desc in default_functions:
				conn.execute(
					"INSERT INTO functions(func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, description) VALUES(?, ?, ?, ?, ?, ?, ?, ?)",
					(func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, desc)
				)
		
		# 初始化默认模型
		cursor = conn.execute("SELECT COUNT(*) as cnt FROM models")
		row = cursor.fetchone()
		if row["cnt"] == 0:
			conn.execute(
				"INSERT INTO models(model_name, model_code, api_key, base_url, api_model, is_default, is_enabled, description) VALUES(?, ?, ?, ?, ?, ?, ?, ?)",
				("DeepSeek V3", "deepseek-v3", "sk-aigc-2514632713e686bf121f3c05b0f6318011f29da7", "https://aigc-api.aitoolcore.com/api/v1", "deepseek-v3", 1, 1, "默认AI模型服务")
			)
		
		# 初始化默认瞭望数据源
		cursor = conn.execute("SELECT COUNT(*) as cnt FROM watch_sources")
		row = cursor.fetchone()
		if row["cnt"] == 0:
			import json
			headers = json.dumps({
				"Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
				"Accept-Language": "zh-CN,zh;q=0.9",
				"Cache-Control": "no-cache",
				"Pragma": "no-cache",
				"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
				"Referer": "https://news.baidu.com/"
			}, ensure_ascii=False)
			params = json.dumps({
				"rtt": "1",
				"bsst": "1",
				"cl": "2",
				"tn": "news",
				"rsv_dl": "ns_pc",
				"word": "{keyword}",
				"pn": "{page}"
			}, ensure_ascii=False)
			field_rules = json.dumps({
				"title": ".news-title a, h3 a, .result c-container h3 a",
				"url": ".news-title a[href], h3 a[href], .result c-container h3 a[href]",
				"author": ".news-source, span.c-color-gray, .source",
				"time": ".c-color-gray2, span.c-color-gray2, .time"
			}, ensure_ascii=False)
			conn.execute(
				"INSERT INTO watch_sources(source_name, source_code, base_url, url_template, method, headers_config, params_config, item_selector, field_rules, description) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
				("百度新闻", "baidu_news", "https://www.baidu.com", "/s", "GET", headers, params, ".result, .news-item, c-container", field_rules, "百度新闻搜索引擎，支持关键词和分页采集")
			)
		
		# 初始化默认数字员工助手
		cursor = conn.execute("SELECT COUNT(*) as cnt FROM assistants")
		row = cursor.fetchone()
		if row["cnt"] == 0:
			default_assistants = [
				("数据助手", "data_assistant", "fas fa-database", "你是一个专业的数据分析助手。请帮助用户分析和理解数据相关问题。回答要准确、简洁，基于数据事实。", 0, 1, "", "", "专业数据分析助手，帮助用户理解和分析数据"),
				("天气助手", "weather_assistant", "fas fa-cloud-sun", "你是一个天气查询助手。请帮助用户查询天气信息。如果用户提供了城市名，请调用天气API获取实时天气数据。", 0, 1, "", "", "天气查询助手，提供实时天气信息"),
				("新闻助手", "news_assistant", "fas fa-newspaper", "你是一个新闻助手。请帮助用户获取最新的新闻资讯。回答要客观、准确，引用可靠的新闻来源。", 0, 1, "", "", "新闻聚合助手，提供最新新闻资讯"),
				("音乐助手", "music_assistant", "fas fa-music", "你是一个音乐推荐助手。请根据用户的喜好推荐音乐，介绍歌手和歌曲背景。如果暂时没有真实接口，请返回推荐话术。", 0, 1, "", "", "音乐推荐助手，提供音乐推荐和介绍"),
				("电影助手", "movie_assistant", "fas fa-film", "你是一个电影推荐助手。请根据用户的喜好推荐电影，介绍电影剧情和评价。如果暂时没有真实接口，请返回推荐话术。", 0, 1, "", "", "电影推荐助手，提供电影推荐和介绍"),
			]
			for i, (name, code, icon, prompt, model_id, enabled, api_key, api_url, desc) in enumerate(default_assistants):
				conn.execute(
					"INSERT INTO assistants(assistant_name, assistant_code, icon, prompt_template, model_id, sort_order, is_enabled, api_key, api_url, description) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
					(name, code, icon, prompt, model_id, i + 1, enabled, api_key, api_url, desc)
				)
		
		# 为超级管理员分配所有权限
		cursor = conn.execute("SELECT id FROM roles WHERE role_name='超级管理员'")
		admin_role = cursor.fetchone()
		if admin_role:
			cursor = conn.execute("SELECT id FROM functions")
			all_funcs = cursor.fetchall()
			for func in all_funcs:
				try:
					conn.execute(
						"INSERT OR IGNORE INTO role_functions(role_id, function_id) VALUES(?, ?)",
						(admin_role["id"], func["id"])
					)
				except Exception:
					pass
		
		# 为 admin 用户分配超级管理员角色
		cursor = conn.execute("SELECT id FROM users WHERE username='admin'")
		admin_user = cursor.fetchone()
		cursor = conn.execute("SELECT id FROM roles WHERE role_name='超级管理员'")
		admin_role = cursor.fetchone()
		if admin_user and admin_role:
			try:
				conn.execute(
					"INSERT OR IGNORE INTO user_roles(user_id, role_id) VALUES(?, ?)",
					(admin_user["id"], admin_role["id"])
				)
			except Exception:
				pass
		
		conn.commit()