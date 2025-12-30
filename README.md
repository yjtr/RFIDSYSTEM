# RFID 仓库管理系统

一个基于 Flask 和 MySQL 的 RFID 仓库管理系统，包含用户登录和数据展示功能。

## 功能特性

- ✅ 用户登录认证
- ✅ 数据库连接（MySQL）
- ✅ 仓库物品信息展示
- ✅ 统计信息展示（物品总数、总库存量、类别统计）
- ✅ 响应式前端界面

## 技术栈

- **后端**: Flask (Python)
- **数据库**: MySQL
- **前端**: HTML, CSS, JavaScript
- **数据库驱动**: mysql-connector-python

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 配置数据库

创建 `.env` 文件（参考 `.env.example`），配置 MySQL 数据库连接信息：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password_here
MYSQL_DATABASE=warehouse_db
SECRET_KEY=your-secret-key-here
DEBUG=True
```

### 3. 初始化数据库

运行数据库初始化脚本，创建数据表和示例数据：

```bash
python init_database.py
```

这将创建：
- `users` 表（用户表）
- `warehouse_items` 表（仓库物品表）
- 默认管理员账号（用户名: `admin`, 密码: `admin123`）
- 示例物品数据

### 4. 启动应用

```bash
python app.py
```

应用将在 `http://localhost:5000` 启动。

## 使用说明

1. 访问 `http://localhost:5000`，系统会自动跳转到登录页面
2. 使用默认账号登录：
   - 用户名: `admin`
   - 密码: `admin123`
3. 登录成功后，可以查看：
   - 统计信息（物品总数、总库存量、类别数）
   - 仓库物品详细列表

## 项目结构

```
PythonProject24/
├── app.py                 # Flask 主应用
├── config.py              # 配置文件
├── database.py            # 数据库连接模块
├── init_database.py       # 数据库初始化脚本
├── requirements.txt       # Python 依赖
├── .env.example          # 环境变量示例
├── templates/            # HTML 模板
│   ├── login.html        # 登录页面
│   └── dashboard.html    # 数据展示页面
└── static/               # 静态资源
    ├── css/              # 样式文件
    │   ├── login.css
    │   └── dashboard.css
    └── js/               # JavaScript 文件
        ├── login.js
        └── dashboard.js
```

## API 接口

### 用户登录
- **POST** `/api/login`
- 请求体: `{ "username": "admin", "password": "admin123" }`

### 用户登出
- **POST** `/api/logout`

### 获取仓库物品列表
- **GET** `/api/warehouse/items`
- 需要登录

### 获取统计信息
- **GET** `/api/warehouse/stats`
- 需要登录

## 注意事项

1. 确保 MySQL 服务已启动
2. 确保数据库用户有创建数据库和表的权限
3. 生产环境请修改默认密码和 SECRET_KEY
4. 密码使用 MD5 加密，生产环境建议使用更安全的加密方式（如 bcrypt）

## 开发说明

- 数据库连接使用连接池管理
- 前端使用原生 JavaScript，无依赖
- 支持响应式设计，适配移动端
- 使用 Session 进行用户认证
