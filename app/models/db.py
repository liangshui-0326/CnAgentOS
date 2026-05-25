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
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS roles(
				id integer PRIMARY KEY AUTOINCREMENT,
				name TEXT NOT NULL UNIQUE,
				description TEXT,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS permissions(
				id integer PRIMARY KEY AUTOINCREMENT,
				name TEXT NOT NULL UNIQUE,
				description TEXT,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS role_permissions(
				id integer PRIMARY KEY AUTOINCREMENT,
				role_id INTEGER NOT NULL,
				permission_id INTEGER NOT NULL,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS user_roles(
				id integer PRIMARY KEY AUTOINCREMENT,
				user_id INTEGER NOT NULL,
				role_id INTEGER NOT NULL,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS models(
				id integer PRIMARY KEY AUTOINCREMENT,
				name TEXT NOT NULL UNIQUE,
				api_key TEXT NOT NULL,
				api_url TEXT NOT NULL,
				model_name TEXT NOT NULL,
				is_enabled INTEGER NOT NULL DEFAULT 1,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS assistants(
				id integer PRIMARY KEY AUTOINCREMENT,
				name TEXT NOT NULL,
				description TEXT,
				model_id INTEGER NOT NULL,
				prompt TEXT,
				is_enabled INTEGER NOT NULL DEFAULT 1,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS chat_history(
				id integer PRIMARY KEY AUTOINCREMENT,
				user_id INTEGER NOT NULL,
				assistant_id INTEGER,
				model_name TEXT,
				tokens INTEGER DEFAULT 0,
				message TEXT,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
		conn.execute(
			"""
			CREATE TABLE IF NOT EXISTS watch_records(
				id integer PRIMARY KEY AUTOINCREMENT,
				source TEXT,
				content TEXT,
				user_id INTEGER,
				create_at TEXT NOT NULL DEFAULT(datetime('now'))
				)
			"""
			)
