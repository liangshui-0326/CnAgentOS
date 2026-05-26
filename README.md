# CnAgentOS - AI智能瞭望和问数系统

## 项目概述

CnAgentOS 是一个基于 Tornado 框架构建的 B/S 架构 Web 应用系统，定位为 **AI智能瞭望和智能问数系统**。项目采用经典的 **MVC（Model-View-Controller）** 分层架构设计，使用 Python 3.11 作为主要开发语言，SQLite3 作为轻量级关系型数据库。

### 系统定位
- **智能瞭望**：提供数据监控、预警、态势感知等能力
- **智能问数**：支持自然语言查询、数据分析、报表生成等 AI 驱动的数据交互功能

---

## 技术栈

### 后端技术

| 层级 | 技术 | 版本/说明 |
|------|------|-----------|
| **后端框架** | Tornado | 6.5.1 - 异步非阻塞 Web 框架 |
| **编程语言** | Python | 3.11 |
| **数据库** | SQLite3 | 内置轻量级关系型数据库 |
| **虚拟环境** | venv | Python 3.11 内置虚拟环境管理 |

### 前端技术

| 层级 | 技术 | 版本/说明 |
|------|------|-----------|
| **标记语言** | HTML5 | 模板引擎使用 Tornado Template |
| **样式表** | CSS3 | 基础样式重置与自定义 |
| **脚本语言** | JavaScript | ES6+ 客户端交互逻辑 |
| **UI 框架** | Layui | 2.13.6 - 国产模块化前端 UI 框架（本地化） |
| **UI 框架** | Bootstrap | 5.3.8 - 响应式前端组件库（本地化） |
| **图标库** | FontAwesome | 5.15.4 - 矢量图标库（本地化） |

**前端组件本地化说明**：
- 所有前端组件必须本地化引用，禁止使用互联网 CDN
- Layui 路径：`app/stastic/layui/layui-v2.13.6/layui/`
- Bootstrap 路径：`app/stastic/bootstrap/bootstrap-5.3.8-dist/`
- FontAwesome 路径：`app/stastic/fontawesome/fontawesome-free-5.15.4-web/`
- Layui 官方文档：https://layui.dev/docs/2/

---

## 项目目录结构

```
CnAgentOS/
├── app.py                          # 程序主入口（服务器容器+应用本体）
├── test.py                         # 测试脚本（模型层/数据库功能验证）
├── app.md                          # 项目目录结构说明文档
├── requirements.md                 # 需求文档（需求跟踪与开发计划）
├── README.md                       # 项目说明文档（本文件）
├── app/                            # MVC 业务代码主包
│   ├── __init__.py                 # Python 包标识文件
│   ├── controllers/                # 控制层（MVC 中的 C）
│   │   ├── __init__.py             # 控制层包标识
│   │   ├── base.py                 # 基础 Handler 类（统一登录态处理）
│   │   ├── auth.py                 # 认证相关控制器（登录/注册/退出）
│   │   └── home.py                 # 后台首页控制器
│   ├── models/                     # 模型层（MVC 中的 M）
│   │   ├── __init__.py             # 模型层包标识
│   │   ├── db.py                   # 数据库连接与建表逻辑
│   │   └── user.py                 # 用户相关数据访问对象（UserRepository）
│   ├── stastic/                    # 静态资源目录（View 中的静态资产）
│   │   ├── css/
│   │   │   └── base.css            # 基础样式表（CSS Reset + 自定义样式）
│   │   ├── js/
│   │   │   └── base.js             # 基础 JavaScript 脚本
│   │   ├── dist/                   # 前端组件压缩包（原始文件）
│   │   │   ├── layui-v2.13.6.zip
│   │   │   ├── bootstrap-5.3.8-dist.zip
│   │   │   └── fontawesome-free-5.15.4-web.zip
│   │   ├── layui/                  # Layui UI 框架（已解压）
│   │   │   └── layui-v2.13.6/
│   │   │       └── layui/
│   │   │           ├── css/layui.css
│   │   │           ├── font/       # 图标字体文件
│   │   │           └── layui.js
│   │   ├── bootstrap/              # Bootstrap UI 框架（已解压）
│   │   │   └── bootstrap-5.3.8-dist/
│   │   │       ├── css/            # Bootstrap CSS 文件
│   │   │       └── js/             # Bootstrap JS 文件
│   │   └── fontawesome/            # FontAwesome 图标库（已解压）
│   │       └── fontawesome-free-5.15.4-web/
│   │           ├── css/            # FontAwesome CSS 文件
│   │           ├── js/             # FontAwesome JS 文件
│   │           ├── webfonts/       # 字体文件
│   │           └── svgs/           # SVG 图标
│   └── templates/                  # 视图层模板（MVC 中的 V）
│       ├── base.html               # 基础模板（页面骨架）
│       ├── index.html              # 后台首页模板
│       ├── login.html              # 登录页模板
│       └── register.html           # 注册页模板（当前为空）
├── database/                       # SQLite 数据库文件目录
│   └── app.db                      # 当前自动生成的 SQLite 数据库文件
└── venv/                           # Python 3.11 虚拟环境空间
```

---

## 架构设计详解

### 整体架构：MVC + B/S

```
┌─────────────────────────────────────────────────────────────┐
│                        B/S 架构                              │
│  Browser (浏览器) ←→ HTTP ←→ Server (Tornado HTTPServer)    │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                     MVC 分层架构                              │
│                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐      │
│  │  View (视图) │←──→│Controller   │←──→│ Model (模型)│      │
│  │  templates/  │    │controllers/ │    │  models/    │      │
│  │  stastic/    │    │*.py         │    │  *.py       │      │
│  └─────────────┘    └─────────────┘    └─────────────┘      │
│                                                             │
│  View: HTML模板 + CSS样式 + JS脚本                           │
│  Controller: Tornado RequestHandler 子类                    │
│  Model: 数据访问层 + 业务逻辑层                               │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    数据持久层                                 │
│                  SQLite3 (app.db)                            │
└─────────────────────────────────────────────────────────────┘
```

### 请求处理流程

```
用户请求 → Tornado HTTPServer → URL路由匹配 → Controller Handler
                                              ↓
                                    参数校验 & 业务逻辑处理
                                              ↓
                                    调用 Model 层操作数据
                                              ↓
                                    渲染 View 模板 / 重定向
                                              ↓
                                    返回 HTTP 响应给浏览器
```

---

## 核心模块详细说明

### 1. 程序入口 [app.py](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/app.py)

**职责**：
- 服务器容器初始化与启动
- Tornado Application 配置与路由注册
- 数据库初始化检查
- HTTP 服务监听

**关键配置**：

```python
settings = dict(
    template_path=os.path.join(base_url, "app", "templates"),  # 模板路径
    static_path=os.path.join(base_url, "app", "static"),       # 静态资源路径
    cookie_secret="demo-cookie-secret-change-me",              # Cookie 加密密钥
    login_url="/auth/login",                                    # 未登录跳转 URL
    xsrf_cookies=True,                                          # 启用 XSRF 防护
    debug=True,                                                 # 调试模式
    autoreload=True                                             # 自动重载
)
```

**路由映射表**：

| URL 路径 | Handler | 说明 |
|----------|---------|------|
| `/` | `IndexHandler` | 后台首页（需登录） |
| `/login` | `LoginHandler` | 登录页（兼容旧路径） |
| `/auth/login` | `LoginHandler` | 登录页（GET渲染 / POST验证） |
| `/auth/logout` | `LogoutHandler` | 退出登录 |

**服务启动参数**：
- 端口：`10086`
- 进程数：自动根据 CPU 核心数启动（`server.start()` 无参数）

---

### 2. 控制层（Controllers）

#### 2.1 基础 Handler [base.py](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/app/controllers/base.py)

**类**：`BaseHandler` 继承自 `tornado.web.RequestHandler`

**核心功能**：
- 统一的用户认证机制
- 通过 `get_current_user()` 方法读取安全 Cookie 判断登录状态
- 配合 `@tornado.web.authenticated` 装饰器实现自动登录拦截

```python
def get_current_user(self):
    username = self.get_secure_cookie("username")
    if not username:
        return None
    return username.decode('utf-8')
```

**设计意图**：
- 所有需要登录态的 Handler 都应继承 `BaseHandler`
- 当 `get_current_user()` 返回 `None` 时，`@authenticated` 装饰器自动跳转到 `login_url` 配置的地址

---

#### 2.2 认证控制器 [auth.py](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/app/controllers/auth.py)

**LoginHandler** - 登录处理

| HTTP 方法 | 功能 | 说明 |
|-----------|------|------|
| `GET` | 渲染登录页 | 渲染 `login.html` 模板，传递 `title` 和 `error` 参数 |
| `POST` | 处理登录请求 | 校验用户名密码，写入 secure cookie，跳转到首页 |

**登录流程**：
```
1. 接收表单参数：username, password
2. 参数非空校验 → 失败则返回错误信息
3. 调用 UserRepository.verify_user() 验证凭据 → 失败则返回错误
4. 验证通过 → 写入 secure cookie（username）
5. 重定向到首页 /
```

**LogoutHandler** - 退出处理

| HTTP 方法 | 功能 | 说明 |
|-----------|------|------|
| `GET` | 清除 Cookie 并跳转 | 清除 username cookie，重定向到登录页 |
| `POST` | 清除 Cookie 并跳转 | 同上（支持表单 POST 退出） |

**安全特性**：
- XSRF 防护：通过 `{% module xsrf_form_html() %}` 在表单中嵌入 token
- 安全 Cookie：使用 `set_secure_cookie()` 加密存储用户标识

---

#### 2.3 首页控制器 [home.py](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/app/controllers/home.py)

**IndexHandler** - 后台首页

```python
class IndexHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("index.html", title="后台", username=self.current_user)
```

**特性**：
- 使用 `@authenticated` 装饰器，未登录用户自动跳转到登录页
- 渲染 `index.html` 模板，传递当前登录用户名

---

### 3. 模型层（Models）

#### 3.1 数据库层 [db.py](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/app/models/db.py)

**核心函数**：

| 函数 | 功能 | 说明 |
|------|------|------|
| `_project_root()` | 获取项目根目录 | 通过相对路径计算 |
| `get_connection()` | 获取数据库连接 | 自动创建目录，返回 `sqlite3.Row` 工厂连接 |
| `init_db()` | 初始化数据库表 | 创建 `users` 表（IF NOT EXISTS） |

**数据库路径**：`database/app.db`

**users 表结构**：

```sql
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    create_at TEXT NOT NULL DEFAULT(datetime('now'))
)
```

**字段说明**：

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| `username` | TEXT | NOT NULL UNIQUE | 用户名（唯一） |
| `password_hash` | TEXT | NOT NULL | PBKDF2-HMAC-SHA256 加密后的密码哈希 |
| `salt` | TEXT | NOT NULL | 密码加盐值（16字节随机，hex编码存储） |
| `create_at` | TEXT | NOT NULL DEFAULT | 创建时间（自动填充） |

**扩展性设计**：
- `get_connection()` 返回标准 `sqlite3.Connection` 对象
- 使用 `conn.row_factory = sqlite3.Row` 支持字典式字段访问
- 架构预留扩展 MySQL/PostgreSQL 的能力

---

#### 3.2 用户模型 [user.py](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/app/models/user.py)

**类**：`UserRepository` - 用户数据访问对象

**核心方法**：

| 方法 | 类型 | 功能 | 返回值 |
|------|------|------|--------|
| `create_user(username, password)` | static | 创建新用户 | `bool`（成功/失败） |
| `get_user_by_username(username)` | static | 根据用户名查询用户 | `Row` 对象或 `None` |
| `verify_user(username, password)` | static | 验证用户名和密码 | `bool`（成功/失败） |

**密码加密机制**：

```python
def _hash_password(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return dk.hex()
```

- **算法**：PBKDF2-HMAC-SHA256
- **迭代次数**：100,000 次
- **盐值**：16 字节随机值（`secrets.token_bytes(16)`）
- **存储格式**：哈希值 hex 字符串

**安全最佳实践**：
- 使用 `secrets` 模块生成密码学安全的随机盐值
- 高迭代次数增加暴力破解成本
- 参数化查询防止 SQL 注入

---

### 4. 视图层（Views）

#### 4.1 模板引擎

使用 **Tornado Template** 引擎，支持以下特性：
- 模板继承：`{% extends "base.html" %}`
- 块定义：`{% block body %}{% end %}`
- 条件渲染：`{% if error %}...{% end %}`
- 变量输出：`{{ title }}`、`{{ username }}`
- XSRF Token：`{% module xsrf_form_html() %}`
- 静态资源引用：`{{ static_url('css/base.css') }}`

#### 4.2 模板文件

**base.html** - 基础模板（页面骨架）

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <link rel="stylesheet" href="{{ static_url('css/base.css')}}">
    <script src="{{ static_url('js/base.js') }}"></script>
</head>
<body>
    <div class="container">
        {% block body %}{% end %}
    </div>
</body>
</html>
```

**设计模式**：模板继承模式，所有子模板通过 `{% extends %}` 继承基础布局

---

**login.html** - 登录页模板

```html
{% extends "base.html" %}
{% block body %}
<h3>登录</h3>
{% if error %}
<div class="error">{{ error }}</div>
{% end %}
<form method="post" action="/auth/login">
    <input name="username">
    <input name="password">
    <button type="submit">登录admin</button>
    {% module xsrf_form_html() %}
</form>
{% end %}
```

**特性**：
- 继承 `base.html`
- 条件显示错误信息
- 包含 XSRF Token 防护
- POST 提交到 `/auth/login`

---

**index.html** - 后台首页模板

```html
{% extends "base.html" %}
{% block body %}
<h3>后台页面</h3>
<form action="/auth/logout" method="post">
    {% module xsrf_form_html() %}
    <button type="submit">退出</button>
</form>
<div>{{ username }}</div>
{% end %}
```

**特性**：
- 显示当前登录用户名
- 提供退出登录按钮

---

**register.html** - 注册页模板

> 当前状态：空文件（预留）

---

#### 4.3 静态资源

**base.css** - 基础样式表

```css
/* 基础重置 */
* {
    margin: 0;
    padding: 0;
}
html, body {
    height: 100%;
    width: 100%;
}
.error {
    color: red;
}
```

**base.js** - 基础 JavaScript

```javascript
console.log("加载了JS")
```

> 注意：静态资源目录名为 `stastic`（非标准拼写），但在 `app.py` 中配置的路径为 `static`，当前可能存在路径不一致的问题。

---

### 5. 测试脚本 [test.py](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/test.py)

**功能**：模型层功能验证脚本

**测试用例**：
1. 数据库初始化 `init_db()`
2. 创建用户 `UserRepository.create_user()`
3. 查询用户 `UserRepository.get_user_by_username()`
4. 登录验证 `UserRepository.verify_user()` - 正确密码
5. 登录验证 `UserRepository.verify_user()` - 错误密码

**使用方式**：
```bash
python test.py
```

---

## 已实现功能清单

### ✅ 已完成

| 功能模块 | 状态 | 说明 |
|----------|------|------|
| 用户登录 | ✅ 已验证通过 | 用户名+密码验证，secure cookie 会话管理 |
| 登录态管理 | ✅ 已实现 | `@authenticated` 装饰器自动拦截未登录请求 |
| 退出登录 | ✅ 已实现 | 清除 Cookie 并重定向 |
| 密码安全存储 | ✅ 已实现 | PBKDF2-HMAC-SHA256 + 随机盐值 |
| XSRF 防护 | ✅ 已实现 | 全站启用 XSRF Cookie 和表单 Token |
| 数据库自动初始化 | ✅ 已实现 | 服务启动时自动检查并创建表 |
| 基础模板系统 | ✅ 已实现 | 模板继承、变量渲染、条件渲染 |
| 静态资源服务 | ✅ 已配置 | CSS/JS 静态文件服务 |

### ⏳ 待开发（预留）

| 功能模块 | 状态 | 说明 |
|----------|------|------|
| 用户注册 | 🔲 预留 | `register.html` 模板已创建但为空 |
| AI 智能瞭望 | 🔲 未开始 | 核心业务功能 |
| AI 智能问数 | 🔲 未开始 | 核心业务功能 |
| 数据可视化 | 🔲 未开始 | 图表/报表展示 |
| 权限管理 | 🔲 未开始 | 角色/权限控制 |

---

## 安全机制

### 1. XSRF/CSRF 防护
- 全局启用：`xsrf_cookies=True`
- 表单嵌入：`{% module xsrf_form_html() %}`
- 所有 POST 请求自动验证 Token

### 2. 密码安全
- PBKDF2-HMAC-SHA256 算法
- 100,000 次迭代
- 16 字节随机盐值
- 明文密码永不存储

### 3. 会话管理
- 安全 Cookie：`set_secure_cookie()`
- Cookie 加密密钥：`cookie_secret`（生产环境需更换）
- 退出时主动清除 Cookie

### 4. SQL 注入防护
- 全部使用参数化查询：`conn.execute("... WHERE username = ?", (username,))`

---

## 运行指南

### 环境准备

```bash
# 1. 进入项目目录
cd CnAgentOS

# 2. 激活虚拟环境（Windows PowerShell）
.\venv\Scripts\Activate.ps1

# 3. 安装依赖（如未安装）
pip install tornado==6.5.1
```

### 启动服务

```bash
python app.py
```

**启动输出**：
```
====== server 启动成功 ====== 端口：10086 ======
```

### 访问地址

| 功能 | URL |
|------|-----|
| 首页 | http://localhost:10086/ |
| 登录页 | http://localhost:10086/auth/login |
| 退出 | http://localhost:10086/auth/logout |

### 测试数据初始化

```bash
python test.py
```

默认测试账号（根据 test.py 脚本）：
- 用户名：`admin` / `admin1` / `admin2`
- 密码：`123456`

---

## 开发规范与约定

### 代码组织原则

1. **一个业务模块一个文件**：如 `auth.py`、`home.py`
2. **Handler 职责单一**：仅负责接收请求、校验参数、调用 Model、渲染 View
3. **Model 封装数据访问**：业务逻辑与数据访问集中在 Model 层
4. **View 仅负责展示**：模板中避免复杂逻辑

### 命名约定

| 类型 | 规范 | 示例 |
|------|------|------|
| Handler 类 | `XxxHandler` | `LoginHandler`, `IndexHandler` |
| Model 类 | `XxxRepository` | `UserRepository` |
| 模板文件 | 小写下划线 | `login.html`, `base.html` |
| 静态文件 | 小写下划线 | `base.css`, `base.js` |

### 路由规范

- 认证相关：`/auth/*`
- 业务相关：按模块划分
- 首页：`/`

---

## 扩展建议

### 短期扩展方向

1. **完善注册功能**：实现 `RegisterHandler` 和 `register.html` 模板
2. **修复静态资源路径**：统一 `stastic` 目录名或修改 `app.py` 配置
3. **更换 Cookie 密钥**：生产环境使用强随机密钥
4. **增加日志系统**：记录用户操作和系统异常

### 中长期扩展方向

1. **数据库迁移**：从 SQLite 迁移至 MySQL/PostgreSQL
2. **AI 能力集成**：接入大语言模型实现智能问数
3. **数据可视化**：引入 ECharts/D3.js 等图表库
4. **权限系统**：基于角色的访问控制（RBAC）
5. **API 接口**：RESTful API 支持前后端分离

---

## 已知问题与注意事项

1. **静态资源路径不一致**：
   - 实际目录名：`app/stastic/`
   - 配置路径：`app/static`
   - 影响：CSS/JS 可能无法正常加载

2. **Cookie 密钥为示例值**：
   - 当前值：`demo-cookie-secret-change-me`
   - 建议：生产环境必须更换为强随机密钥

3. **register.html 为空文件**：
   - 注册功能尚未实现
   - 模板文件已预留

4. **无生产级错误处理**：
   - 当前处于开发调试模式（`debug=True`）
   - 生产环境需关闭调试模式并添加错误页面

---

## 前端组件使用指南

### Layui 2.13.6

**引入方式**（在 HTML 模板中）：
```html
<link rel="stylesheet" href="{{ static_url('layui/layui-v2.13.6/layui/css/layui.css') }}">
<script src="{{ static_url('layui/layui-v2.13.6/layui/layui.js') }}"></script>
```

**常用模块**：
- `layer` - 弹层组件
- `table` - 数据表格
- `form` - 表单组件
- `laydate` - 日期选择器
- `element` - 导航/面包屑/进度条

**官方文档**：https://layui.dev/docs/2/

### Bootstrap 5.3.8

**引入方式**：
```html
<link rel="stylesheet" href="{{ static_url('bootstrap/bootstrap-5.3.8-dist/css/bootstrap.min.css') }}">
<script src="{{ static_url('bootstrap/bootstrap-5.3.8-dist/js/bootstrap.bundle.min.js') }}"></script>
```

**常用组件**：
- 栅格系统（Grid）
- 按钮、卡片、模态框
- 导航栏、表单
- 响应式工具类

### FontAwesome 5.15.4

**引入方式**：
```html
<link rel="stylesheet" href="{{ static_url('fontawesome/fontawesome-free-5.15.4-web/css/all.min.css') }}">
```

**使用示例**：
```html
<i class="fas fa-home"></i>        <!-- 实心图标 -->
<i class="far fa-user"></i>        <!-- 轮廓图标 -->
<i class="fab fa-github"></i>      <!-- 品牌图标 -->
```

**使用规范**：
- 所有前端组件必须本地化引用
- 禁止使用互联网 CDN 资源
- 静态资源统一从 `app/stastic/` 目录加载

---

## 后续开发指引

本 README 文档旨在为后续 AI 智能瞭望和问数系统的开发提供完整的架构参考。开发前请确认：

1. 理解 MVC 分层架构及各层职责
2. 熟悉 Tornado 框架的路由、Handler、模板机制
3. 掌握现有认证流程和会话管理方式
4. 了解数据库结构和用户模型设计
5. 熟悉 Layui/Bootstrap/FontAwesome 本地化组件的使用

**相关文档**：
- [需求文档 requirements.md](file:///c:/Users/16506/Desktop/ex5.15/day4/CnAgentOS/requirements.md) - 需求跟踪与开发计划
- [Layui 官方文档](https://layui.dev/docs/2/) - 前端组件使用指南

收到具体开发需求后，将按照现有架构规范进行功能扩展和代码实现。
