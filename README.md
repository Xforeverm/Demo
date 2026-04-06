## FastAPI + SQLite3 轻量用户管理系统

AI 工具：Cursor

使用模型：Composer 2 

AI 参与环节：
- 代码生成与整理
- 本地测试验证辅助
- README文档编写

### 统一响应格式

所有接口返回：

- **code**: 0 表示成功；非 0 表示错误（通常等于 HTTP 状态码）
- **message**: 文本消息
- **data**: 结果数据（可为 `null`）

### 启动

安装依赖

```bash
pip install -r requirements.txt
```

启动服务：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Swagger(FastAPI自带)：

- `http://127.0.0.1:8000/docs`

### API 验证流程（含边界条件）

> 以下示例以 `http://127.0.0.1:8000` 为基准。

#### 1) 创建用户

```bash
curl -s -X POST "http://127.0.0.1:8000/user" ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"alice_01\",\"email\":\"alice01@example.com\",\"full_name\":\"Alice\"}"
```

边界：

- **用户名非法**（含空格/中文/特殊符号）：应返回 422
- **username/email 重复**：应返回 409

#### 2) 分页查询

```bash
curl -s "http://127.0.0.1:8000/user?page=1&page_size=10"
```

边界：

- **page=0** 或 **page_size=0**：422
- **page_size>100**：422
- **超大 page**：返回空 `items`，`total` 正常

#### 3) 查询详情

```bash
curl -s "http://127.0.0.1:8000/user/1"
```

边界：

- **不存在 id**：404
- **已软删除 id**：404

#### 4) 更新用户

```bash
curl -s -X PUT "http://127.0.0.1:8000/user/1" ^
  -H "Content-Type: application/json" ^
  -d "{\"full_name\":\"Alice Zhang\"}"
```

边界：

- **更新为已存在的 username/email**：409
- **空 body `{}`**：视为“无字段变更”，返回当前用户数据（200）
- **更新不存在/已删除用户**：404

#### 5) 软删除

```bash
curl -s -X DELETE "http://127.0.0.1:8000/user/1"
```

边界：

- **重复删除同一用户**：第二次应返回 404（因为已不在 active 集合）

