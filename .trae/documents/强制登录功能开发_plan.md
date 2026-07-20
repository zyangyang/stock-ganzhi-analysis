# 私有内部站强制登录功能开发计划

## 一、项目现状分析

### 1.1 当前技术栈

| 层 | 技术 |
|----|------|
| 后端 | FastAPI + Python |
| 数据库 | SQLite |
| 前端 | 原生 HTML + Tailwind CSS + JavaScript |
| 前端服务 | 独立静态文件服务器 (Python SimpleHTTPRequestHandler) |
| 后端端口 | 8001 |
| 前端端口 | 8080 |

### 1.2 现有文件结构

```
f:\danpiao-prediction\
├── app\
│   ├── main.py              # FastAPI 主入口
│   ├── routers\
│   │   ├── stocks.py        # 股票路由
│   │   ├── bazi.py          # 八字路由
│   │   └── stats.py         # 统计路由
│   ├── core\
│   │   ├── errors.py
│   │   └── helpers.py
│   └── models\
│       └── schemas.py
├── database\
│   └── connection.py        # 数据库连接管理
├── frontend\
│   ├── index.html           # 首页
│   └── danpiao.html         # 数据页
├── static\
│   └── js\api-client.js
├── Scripts\
│   └── init_database.py     # 数据库初始化脚本
├── pyproject.toml           # 项目依赖
├── start_frontend.py        # 前端静态服务器
├── start_backend.py
└── stocks.db                # SQLite 数据库
```

### 1.3 现有页面

| 页面 | 路径 | 状态 |
|------|------|------|
| 首页 | `frontend/index.html` | 需修改 |
| 数据页 | `frontend/danpiao.html` | 需修改 |

---

## 二、需求确认

### 2.1 已确认的设计决策

1. **服务架构**：FastAPI 统一提供服务（前端页面通过后端挂载）
2. **认证方案**：JWT Token 认证
3. **联系我们页**：暂不需要创建

### 2.2 核心需求清单

| 模块 | 需求 | 优先级 |
|------|------|--------|
| 全站强制登录 | 所有页面必须登录才能访问 | P0 |
| 登录页 /login | 用户名+密码登录，无注册/忘记密码 | P0 |
| 管理员后台 /admin | 用户管理（增删改查、禁用/启用、重置密码） | P0 |
| 用户权限 | 普通用户 vs 管理员，禁用账号提示 | P0 |
| 合规文案 | 风险提示、页脚声明 | P1 |
| 搜索引擎屏蔽 | noindex/nofollow meta 标签 | P1 |
| 密码加密 | bcrypt | P0 |

---

## 三、架构设计

### 3.1 认证流程

```
用户访问页面
    ↓
前端检查 localStorage 中的 token
    ↓
    ┌─ 无 token ─→ 重定向到 /login
    └─ 有 token ─→ 调用 /auth/me 验证
                        ↓
                   ┌─ 有效 ─→ 正常访问
                   └─ 无效/过期 ─→ 清除 token，重定向 /login
```

### 3.2 数据模型

#### users 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PRIMARY KEY | 自增主键 |
| username | TEXT UNIQUE NOT NULL | 用户名 |
| password_hash | TEXT NOT NULL | bcrypt 加密后的密码 |
| role | TEXT NOT NULL DEFAULT 'user' | 角色：'admin' 或 'user' |
| status | TEXT NOT NULL DEFAULT 'active' | 状态：'active' 或 'disabled' |
| remark | TEXT | 备注 |
| created_at | TEXT NOT NULL | 创建时间（ISO 格式） |
| updated_at | TEXT | 更新时间 |

### 3.3 API 设计

#### 认证相关

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /auth/login | 登录，返回 JWT token | 公开 |
| POST | /auth/logout | 登出（前端清除 token） | 已登录 |
| GET | /auth/me | 获取当前用户信息 | 已登录 |

#### 管理员相关

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /admin/users | 获取用户列表 | 管理员 |
| POST | /admin/users | 创建用户 | 管理员 |
| PUT | /admin/users/{id}/status | 切换用户状态（启用/禁用） | 管理员 |
| PUT | /admin/users/{id}/password | 重置用户密码 | 管理员 |
| DELETE | /admin/users/{id} | 删除用户 | 管理员 |

#### 页面路由

| 路径 | 对应文件 | 权限 |
|------|----------|------|
| / | frontend/index.html | 已登录 |
| /index.html | frontend/index.html | 已登录 |
| /danpiao.html | frontend/danpiao.html | 已登录 |
| /login | frontend/login.html | 公开 |
| /login.html | frontend/login.html | 公开 |
| /admin | frontend/admin.html | 管理员 |
| /admin.html | frontend/admin.html | 管理员 |

### 3.4 JWT Token 结构

```json
{
  "sub": "user_id",
  "username": "admin",
  "role": "admin",
  "exp": 1780238623
}
```

---

## 四、实施步骤

### 阶段一：数据库与基础模块

#### 1. 更新 pyproject.toml 依赖

**文件**：`pyproject.toml`

新增依赖：
```
bcrypt>=4.0.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
```

#### 2. 创建数据库迁移脚本

**文件**：`Scripts/add_users_table.py`

创建 `users` 表结构。

#### 3. 创建认证工具模块

**文件**：`app/core/auth.py`

功能：
- 密码哈希（bcrypt）
- JWT Token 生成与验证
- 密码验证

#### 4. 创建 Pydantic 模型

**文件**：`app/models/schemas.py`（修改）

新增模型：
- `UserLogin`
- `UserCreate`
- `UserResponse`
- `Token`
- `TokenData`

---

### 阶段二：后端 API 开发

#### 5. 创建认证路由

**文件**：`app/routers/auth.py`

实现：
- `POST /auth/login` - 登录接口
- `GET /auth/me` - 获取当前用户

#### 6. 创建管理员路由

**文件**：`app/routers/admin.py`

实现：
- `GET /admin/users` - 用户列表
- `POST /admin/users` - 创建用户
- `PUT /admin/users/{id}/status` - 切换状态
- `PUT /admin/users/{id}/password` - 重置密码
- `DELETE /admin/users/{id}` - 删除用户

#### 7. 修改主入口

**文件**：`app/main.py`（修改）

修改内容：
- 挂载前端静态文件目录（frontend/）
- 添加页面路由（/、/login、/admin 等）
- 包含 auth 和 admin 路由

---

### 阶段三：前端页面开发

#### 8. 创建认证工具脚本

**文件**：`static/js/auth.js`

功能：
- `getToken()` - 获取 token
- `setToken()` - 保存 token
- `clearToken()` - 清除 token
- `checkAuth()` - 检查登录状态
- `redirectToLogin()` - 重定向到登录页
- `apiFetch()` - 带 token 的 fetch 封装

#### 9. 创建登录页面

**文件**：`frontend/login.html`

功能：
- 用户名、密码输入框
- 登录按钮
- 登录错误提示
- 底部合规文案
- noindex/nofollow meta 标签

#### 10. 创建管理员后台页面

**文件**：`frontend/admin.html`

功能：
- 用户列表展示（用户名、状态、创建时间、备注）
- 操作按钮（禁用/启用、重置密码、删除）
- 新增用户表单
- 登录检查 + 管理员权限检查
- 退出登录按钮
- noindex/nofollow meta 标签

#### 11. 修改首页

**文件**：`frontend/index.html`（修改）

修改内容：
- 添加登录检查（未登录跳转 /login）
- 添加退出登录按钮
- 添加合规文案（页脚更新）
- 添加 noindex/nofollow meta 标签
- 引入 auth.js

#### 12. 修改数据页

**文件**：`frontend/danpiao.html`（修改）

修改内容：
- 添加登录检查（未登录跳转 /login）
- 添加退出登录按钮
- 更新页脚合规文案
- 确认顶部风险提示已存在（需求中要求）
- 添加 noindex/nofollow meta 标签
- 引入 auth.js
- API 请求使用带 token 的 fetch

---

### 阶段四：初始化与验证

#### 13. 创建管理员初始化脚本

**文件**：`Scripts/init_admin.py`

功能：
- 创建默认管理员账号
- 用户名：`admin`
- 密码：`admin123`（首次登录后建议修改）
- 支持命令行参数自定义用户名密码

#### 14. 验证与测试

测试清单：
- [ ] 未登录访问首页 → 跳转 /login
- [ ] 未登录访问数据页 → 跳转 /login
- [ ] 未登录访问 /admin → 跳转 /login
- [ ] 普通用户登录 → 可访问首页和数据页
- [ ] 普通用户访问 /admin → 提示无权限
- [ ] 管理员登录 → 可访问所有页面
- [ ] 禁用账号登录 → 提示"账号已被禁用"
- [ ] 管理员可创建用户
- [ ] 管理员可禁用/启用用户
- [ ] 管理员可重置密码
- [ ] 管理员可删除用户
- [ ] 退出登录 → 清除 token，跳转登录页
- [ ] Token 过期 → 自动跳转登录页
- [ ] 所有页面有 noindex/nofollow
- [ ] 合规文案正确显示
- [ ] 密码使用 bcrypt 加密存储

---

## 五、文件变更清单

### 5.1 新增文件

| 路径 | 说明 |
|------|------|
| `app/core/auth.py` | 认证工具（密码哈希、JWT） |
| `app/routers/auth.py` | 认证路由 |
| `app/routers/admin.py` | 管理员路由 |
| `frontend/login.html` | 登录页 |
| `frontend/admin.html` | 管理员后台页 |
| `static/js/auth.js` | 前端认证工具 |
| `Scripts/add_users_table.py` | 数据库迁移脚本 |
| `Scripts/init_admin.py` | 管理员初始化脚本 |

### 5.2 修改文件

| 路径 | 修改内容 |
|------|----------|
| `pyproject.toml` | 新增 bcrypt、python-jose、passlib 依赖 |
| `app/main.py` | 添加页面路由、挂载静态文件、包含新路由 |
| `app/models/schemas.py` | 新增用户相关 Pydantic 模型 |
| `frontend/index.html` | 登录检查、退出按钮、合规文案、noindex |
| `frontend/danpiao.html` | 登录检查、退出按钮、合规文案、noindex、API 鉴权 |
| `Scripts/init_database.py` | 可选：添加 users 表到初始化脚本 |

### 5.3 停用文件

| 路径 | 说明 |
|------|------|
| `start_frontend.py` | 不再需要独立前端服务器（统一由 FastAPI 提供） |

---

## 六、风险与注意事项

### 6.1 风险点

| 风险 | 缓解措施 |
|------|----------|
| JWT Secret 泄露 | 使用环境变量配置，不硬编码 |
| Token 被盗用 | 设置合理的过期时间（建议 24 小时） |
| 默认管理员密码 | 初始化脚本提示修改，首次登录强制修改（可选增强） |
| SQL 注入 | 使用参数化查询（SQLite 已支持） |

### 6.2 环境变量

需要在 `.env` 中新增：

```
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
```

### 6.3 敏感词检查

确保所有页面不包含：
- ❌ "推荐"
- ❌ "热门"
- ❌ "选股"

---

## 七、实施顺序

1. **数据库**：创建 users 表 → 初始化脚本
2. **依赖**：安装 bcrypt、python-jose
3. **后端核心**：auth.py → schemas.py
4. **后端路由**：auth.py → admin.py → main.py
5. **前端工具**：auth.js
6. **前端页面**：login.html → admin.html
7. **现有页面改造**：index.html → danpiao.html
8. **测试验证**

---

## 八、验收标准

- [ ] 所有页面必须登录才能访问
- [ ] 登录页功能正常
- [ ] 管理员后台功能完整
- [ ] 账号禁用功能有效
- [ ] 合规文案正确显示
- [ ] 搜索引擎被屏蔽
- [ ] 密码加密存储
- [ ] 无敏感词出现
