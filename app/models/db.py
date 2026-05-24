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
			]
			for func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, desc in default_functions:
				conn.execute(
					"INSERT INTO functions(func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, description) VALUES(?, ?, ?, ?, ?, ?, ?, ?)",
					(func_name, func_code, parent_id, menu_url, icon, sort_order, is_enabled, desc)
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