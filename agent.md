# 项目说明（FastAPI + SQLite3）
## 项目目标

实现一个轻量用户管理系统后端服务，支持：

- 创建用户
- 分页查询用户列表
- 查询用户详情
- 更新用户信息
- 软删除用户

并满足：

- 统一响应结构：`code + message + data`
- 统一错误语义：`422/404/409/500`（参数校验/不存在/冲突/服务端异常）
- 软删除不影响历史数据，且被删除用户在“有效集合”中不可见

## 项目结构说明（当前仓库）

```
Demo/
├─ main.py          # FastAPI 应用、middleware、路由挂载、异常处理注册、启动时初始化 DB
├─ controller.py    # 路由层：参数声明、调用 service、返回统一响应
├─ service.py       # 业务层：异常语义（404/409）、组合 model 与校验语义
├─ model.py         # 数据访问层：sqlite SQL（增/查/改/删）
├─ schema.py        # Pydantic Schema：请求/响应模型与字段约束
├─ database.py      # sqlite 连接与初始化/迁移（users 表 + 索引）
├─ responses.py     # 统一响应封装与统一异常处理
├─ requirements.txt # Python 依赖
└─ README.md        # 启动与 API 验证（含边界条件）
```

## 表结构与约定

`users` 表核心字段：

- `id`: 自增主键
- `username`: 用户名（有效用户内唯一）
- `email`: 邮箱（有效用户内唯一）
- `full_name`: 可选
- `created_at / updated_at / deleted_at`: `DATETIME`

软删除约定：

- **有效用户**：`deleted_at IS NULL`
- 删除时写入 `deleted_at`，并更新 `updated_at`
- 列表/详情/更新/删除均基于“有效用户集合”

## API 设计

- `POST /user`：创建用户
- `GET /user?page=&page_size=`：分页查询（`page>=1`，`1<=page_size<=100`）
- `GET /user/{user_id}`：详情（不存在或已删除：404）
- `PUT /user/{user_id}`：更新（空 body `{}`：返回当前数据；冲突：409）
- `DELETE /user/{user_id}`：软删除（重复删除：404）

## 拆解系统
    初始化 FastAPI 项目
    接入 sqlite3 数据库
    设计用户表并设计FastAPI系统结构
    实现 5 个核心接口
    使用 http://127.0.0.1:8000/docs#/ swagger文档验证
    补充 README、agent使用说明

## AI 如何协助
    协助验证测试要点（边界条件）
    辅助生成部分代码(如统一接口响应封装)
    协助测试项目代码是否满足目标功能使用
    协助归纳 README 与交付文档说明

## 验证要点（边界条件）

- 创建重复 `username/email` → 409
- 用户名不符合规则（非字母数字下划线、长度不在 3-32）→ 422
- `page=0` 或 `page_size=0` 或 `page_size>100` → 422
- 超大页码 → `items=[]`，`total` 正常
- 已软删除用户的详情/更新/删除 → 404

## 本项目的本地验证方式

以 `README.md` 的步骤为准（Swagger + curl）
