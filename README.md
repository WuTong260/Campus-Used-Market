# 校园二手物品交易小平台

> 基于 Python Flask + MySQL + Bootstrap 5 的校园二手交易平台，适合实训项目开发。

## 📚 项目介绍

本项目是一个完整的校园二手物品交易平台，包含用户注册登录、商品发布浏览、订单管理、图片上传等核心功能。

### 主要功能

| 模块 | 功能 |
|------|------|
| **用户模块** | 注册、登录、登出、查看个人信息 |
| **商品模块** | 发布商品、浏览/搜索/筛选商品、商品详情查看 |
| **管理模块** | 修改商品、下架/上架商品、删除商品 |
| **订单模块** | 购买商品、查看我的订单、确认/取消订单 |

---

## 🛠 技术栈

| 技术 | 说明 |
|------|------|
| **后端** | Python 3 + Flask |
| **数据库** | MySQL + SQLAlchemy ORM |
| **前端** | HTML5 + CSS3 + JavaScript (ES6+) |
| **UI框架** | Bootstrap 5 (CDN) |
| **图片上传** | 本地文件系统存储 |
| **认证方式** | Flask Session + Cookie |

---

## 📁 项目结构

```
Campus Used Market/
├── app.py                  # Flask 应用入口
├── config.py               # 配置文件（不上传 GitHub）
├── config_example.py       # 配置模板（上传 GitHub）
├── requirements.txt        # Python 依赖
├── schema.sql              # 数据库建表脚本
├── .gitignore              # Git 忽略配置
│
├── models.py               # 数据库模型
├── routes/                 # API 路由模块
│   ├── __init__.py
│   ├── auth.py            # 用户认证
│   ├── goods.py           # 商品浏览
│   ├── manage.py          # 商品管理
│   └── order.py           # 订单管理
│
├── templates/              # HTML 页面
│   ├── index.html          # 首页（商品列表）
│   ├── login.html          # 登录页
│   ├── register.html      # 注册页
│   ├── detail.html         # 商品详情页
│   ├── publish.html        # 发布商品页
│   ├── dashboard.html      # 我的商品管理页
│   └── orders.html         # 订单管理页
│
├── static/                 # 静态资源
│   ├── css/style.css       # 自定义样式
│   ├── js/api.js          # API 交互模块
│   └── uploads/            # 上传的图片（不上传 GitHub）
│
└── utils/                  # 工具模块
    ├── __init__.py
    ├── decorators.py       # 登录验证装饰器
    └── responses.py        # 统一响应格式
```

---

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- MySQL 5.7+ / MySQL 8.0+
- phpStudy 或其他 MySQL 集成环境（可选）

### 2. 克隆项目

```bash
git clone <你的仓库地址>
cd Campus-Used-Market
```

### 3. 创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate
```

### 4. 安装依赖

```bash
pip install -r requirements.txt
```

### 5. 配置数据库

**方式一：复制配置模板**

```bash
copy config_example.py config.py
```

然后编辑 `config.py`，修改数据库连接信息：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://你的用户名:你的密码@localhost:3306/campus_market?charset=utf8mb4'
```

**方式二：设置环境变量**

```bash
# Windows
set DATABASE_URL=mysql+pymysql://用户名:密码@localhost:3306/campus_market?charset=utf8mb4
set SECRET_KEY=你的随机密钥

# Linux/Mac
export DATABASE_URL=mysql+pymysql://用户名:密码@localhost:3306/campus_market?charset=utf8mb4
export SECRET_KEY=你的随机密钥
```

### 6. 创建数据库

在 MySQL 中执行：

```sql
CREATE DATABASE campus_market DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

或者在 phpStudy 中：
1. 打开 phpStudy → 数据库
2. 新建数据库 `campus_market`，字符集选择 `utf8mb4`

### 7. 启动项目

```bash
python app.py
```

看到以下输出表示启动成功：

```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

打开浏览器访问：**http://127.0.0.1:5000**

---

## 📖 功能测试流程

### 1. 注册账号

1. 访问 http://127.0.0.1:5000/register
2. 填写用户名、学号、密码进行注册

### 2. 登录

1. 访问 http://127.0.0.1:5000/login
2. 使用用户名或学号登录

### 3. 发布商品

1. 点击导航栏「发布商品」
2. 填写商品名称、选择分类、设置价格
3. 可以上传商品图片（支持 JPG/PNG/GIF）
4. 点击发布

### 4. 浏览商品

1. 返回首页查看商品列表
2. 点击分类标签筛选商品
3. 使用搜索框搜索商品名称

### 5. 购买商品

1. 点击商品卡片进入详情页
2. 点击「立即购买」
3. 填写联系方式和留言
4. 提交订单

### 6. 管理订单

1. 点击「我的订单」
2. 作为买家查看买到的商品
3. 作为卖家查看卖出的商品
4. 卖家可确认或取消订单

### 7. 商品管理

1. 点击「我的商品」
2. 修改商品信息（名称、价格、图片等）
3. 下架/上架商品
4. 删除商品

---

## 🌐 API 接口文档

### 用户模块 `/api/auth`

| 接口 | 方法 | 参数 | 说明 |
|------|------|------|------|
| `/api/auth/register` | POST | username, password, student_id | 用户注册 |
| `/api/auth/login` | POST | login_key, password | 用户登录 |
| `/api/auth/logout` | POST | - | 用户登出 |
| `/api/auth/me` | GET | - | 获取当前用户信息 |

### 商品模块 `/api/goods`

| 接口 | 方法 | 参数 | 说明 |
|------|------|------|------|
| `/api/goods/publish` | POST | name, category_id, price, content, image_url | 发布商品 |
| `/api/goods/list` | GET | category_id, keyword, status, page, per_page | 商品列表 |
| `/api/goods/detail/<id>` | GET | - | 商品详情 |
| `/api/goods/categories` | GET | - | 获取所有分类 |

### 管理模块 `/api/manage`

| 接口 | 方法 | 参数 | 说明 |
|------|------|------|------|
| `/api/manage/update/<id>` | PUT | name, category_id, price, content, image_url | 修改商品 |
| `/api/manage/take_off/<id>` | PUT | - | 下架商品 |
| `/api/manage/delete/<id>` | DELETE | - | 删除商品 |
| `/api/manage/my_goods` | GET | status | 我的商品列表 |

### 订单模块 `/api/order`

| 接口 | 方法 | 参数 | 说明 |
|------|------|------|------|
| `/api/order/create` | POST | goods_id, contact, message | 创建订单 |
| `/api/order/my_buy` | GET | - | 我买到的订单 |
| `/api/order/my_sell` | GET | - | 我卖出的订单 |
| `/api/order/<id>/confirm` | PUT | - | 确认订单 |
| `/api/order/<id>/cancel` | PUT | - | 取消订单 |

### 文件上传 `/api/upload`

| 接口 | 方法 | 参数 | 说明 |
|------|------|------|------|
| `/api/upload` | POST | file (multipart/form-data) | 上传图片 |

---

## 📄 页面路由

| URL | 页面 | 说明 |
|-----|------|------|
| `/` | index.html | 首页（商品列表） |
| `/login` | login.html | 登录页 |
| `/register` | register.html | 注册页 |
| `/goods/<id>` | detail.html | 商品详情页 |
| `/publish` | publish.html | 发布商品页 |
| `/dashboard` | dashboard.html | 我的商品管理页 |
| `/orders` | orders.html | 订单管理页 |

---

## 🔐 安全特性

1. **密码加密存储** - 使用 werkzeug.security 进行 SHA-256 加密
2. **Session 认证** - 服务器端 session，客户端只持有 session_id
3. **防越权操作** - 商品管理需验证归属，订单操作需验证买卖家身份
4. **参数校验** - 所有用户输入都经过校验和清洗
5. **XSS 防护** - HTML 转义防止跨站脚本攻击

---

## ⚠️ 上传 GitHub 注意事项

### 敏感文件说明

以下文件**不会**被上传到 GitHub（已加入 `.gitignore`）：

| 文件/目录 | 原因 |
|----------|------|
| `config.py` | 包含数据库密码 |
| `static/uploads/` | 用户上传的图片 |
| `flask_session/` | Session 文件 |
| `__pycache__/` | Python 缓存 |

### 配置模板

`config_example.py` 是配置模板，上传到 GitHub 后，其他用户需要：

1. 复制 `config_example.py` 为 `config.py`
2. 修改数据库连接信息
3. 修改 `SECRET_KEY` 为随机字符串

---

## 🎨 页面预览

### 首页
- 导航栏：Logo、搜索框、登录状态、发布商品入口
- 分类筛选栏：支持按分类标签筛选
- 商品卡片：展示图片、名称、分类、价格、发布时间

### 商品详情页
- 商品大图
- 价格、状态、分类、发布时间
- 商品描述
- 卖家信息（用户名、学号）
- 立即购买按钮

### 订单管理页
- 我买到的订单（待确认/交易完成/已取消）
- 我卖出的订单（可确认/取消）
- 状态标签样式区分

---

## 📝 开发说明

### 数据库自动初始化

首次启动时，Flask 会自动：
1. 创建所有数据表
2. 插入默认分类（书籍、数码、生活用品、运动装备）

### 静态文件

- CSS 和 JS 文件存放在 `static/` 目录
- 上传的图片存放在 `static/uploads/` 目录

### 模板文件

所有 HTML 页面使用 Jinja2 模板语法，通过 `render_template()` 渲染。

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

本项目仅供学习交流使用。