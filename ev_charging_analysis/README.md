# 新能源充电桩分析系统

## 项目简介
本项目实现了一个基于 FastAPI + MySQL 的新能源充电桩分析系统，包含爬虫采集、数据清洗、存储分析以及接口展示等功能模块。

## 功能模块
- **爬虫模块**：异步采集星星充电小程序数据，支持并发、重试、超时与日志记录。
- **ETL 模块**：按照标准字段映射清洗原始数据，自动识别运营商并写入 MySQL。
- **API 服务**：提供爬虫触发、数据清洗、充电站查询与统计等 RESTful 接口。
- **定时调度**：通过 APScheduler 定时运行爬虫和清洗任务，实现自动化数据更新。

## 目录结构
```
ev_charging_analysis/
├── app/
│   ├── main.py                # FastAPI入口
│   ├── routers/               # API 路由
│   ├── services/              # 业务服务
│   ├── models/                # ORM 模型
│   ├── core/                  # 配置与调度
│   └── utils/                 # 通用工具
├── requirements.txt           # 依赖列表
└── README.md                  # 项目说明
```

## 快速开始
1. 安装依赖：`pip install -r requirements.txt`
2. 启动服务：`uvicorn ev_charging_analysis.app.main:app --reload`
3. 访问接口文档：`http://127.0.0.1:8000/docs`

## 示例接口
- `POST /crawl`：提交爬虫任务
- `POST /clean`：执行数据清洗
- `GET /stations`：查询充电站列表，支持城市、运营商、空闲比例、评分筛选
- `GET /stats`：查看城市排行、平均空闲率、运营商分布

## 示例输出
```json
{
  "station_id": "12345",
  "station_name": "星星充电站（高新区）",
  "city": "苏州市",
  "operator_name": "星星充电",
  "idle_ratio": 0.6,
  "rating": 4.5,
  "address": "苏州市高新区科技大道 88 号",
  "price": {
    "elec": 1.2,
    "service": 0.8,
    "total": 2.0
  }
}
```

## 注意事项
- 首次启动会自动建表，表名为 `ev_charging_station`。
- 数据库连接信息在 `app/core/config.py` 中统一配置，可通过环境变量覆盖。
- 若需启用 AI 总结功能，可在清洗流程中接入相应模型并写入 `ai_summary`、`satisfaction` 字段。
