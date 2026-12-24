# 猫狗识别物种 + 宠物店展示平台

微信小程序 + FastAPI 后端。图片识别用 DeepSeek `deepseek-v4-flash-vision-exp`，向量化用阿里云百炼 `text-embedding-v3`，向量检索用 Redis RedisSearch，关系数据存 MySQL，识别结果流式返回。

## 目录结构

```
pet-species-platform/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI 入口
│   │   ├── config.py         # 配置（改这里的 MySQL/Redis 地址与 key）
│   │   ├── db.py             # MySQL + Redis 连接
│   │   ├── models.py         # SQLAlchemy ORM
│   │   ├── schemas.py        # Pydantic
│   │   ├── deps.py           # 鉴权依赖
│   │   ├── api/              # auth / recognize / species / store / favorite
│   │   └── services/         # llm / embedding / rag / cache
│   ├── scripts/
│   │   ├── init_db.sql       # 建表
│   │   ├── seed_data.py      # 灌物种+宠物店示例数据
│   │   └── build_rag.py      # 向量化建库
│   └── requirements.txt
├── miniprogram/              # 微信小程序
└── 猫狗识别宠物店平台_设计方案.md
```

## 环境准备

1. **MySQL 8**：`mysql -u root -p < backend/scripts/init_db.sql`
2. **Redis Stack**（含 RedisSearch 模块）：
   ```bash
   docker run -d --name redis-stack -p 6379:6379 redis/redis-stack-server:latest
   ```
3. **API Key**（两个都需要）：
   - `DASHSCOPE_API_KEY`：阿里云百炼（开通 text-embedding-v3）
   - `DEEPSEEK_API_KEY`：DeepSeek 平台

## 配置

编辑 `backend/app/config.py`，改 MySQL/Redis 地址；API key 用环境变量：

```bash
# Windows PowerShell
$env:DASHSCOPE_API_KEY="sk-xxx"
$env:DEEPSEEK_API_KEY="sk-xxx"

# Linux / macOS
export DASHSCOPE_API_KEY="sk-xxx"
export DEEPSEEK_API_KEY="sk-xxx"
```

## 运行后端

```bash
cd backend
pip install -r requirements.txt

python -m scripts.seed_data     # 1. 灌示例数据（需 MySQL 已建表）
python -m scripts.build_rag     # 2. 向量化建库（需 Redis Stack + 百炼 key）

uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 运行小程序

1. 微信开发者工具导入 `miniprogram/` 目录（appid 可先用测试号）。
2. 改 `miniprogram/app.js` 里的 `baseUrl` 为后端地址（真机需局域网 IP 或已备案 https 域名）。
3. 详情设置里勾选「不校验合法域名」（开发阶段）。

## 主要接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/v1/auth/login` | 微信登录 |
| POST | `/api/v1/upload` | 上传图片，返回 image_id |
| POST | `/api/v1/recognize` | SSE 流式识别 + RAG 介绍 |
| GET | `/api/v1/species/{name}` | 名称查物种 |
| POST | `/api/v1/species/describe` | 外貌描述查候选 |
| GET | `/api/v1/stores/nearby` | 附近宠物店 |
| GET | `/api/v1/stores/{id}` | 店铺详情+宠物+店主评价 |
| GET/POST/DELETE | `/api/v1/favorites` | 收藏 |

## 说明

- 物种/宠物图片 `image_url` 目前为占位图，替换成真实图片 URL 即可。
- 宠物店坐标为上海示例，可改 `scripts/seed_data.py` 中的经纬度。
- 识别流程：上传 → DeepSeek 视觉识别 → 百炼向量化 → RedisSearch KNN 检索 → DeepSeek 流式生成。
