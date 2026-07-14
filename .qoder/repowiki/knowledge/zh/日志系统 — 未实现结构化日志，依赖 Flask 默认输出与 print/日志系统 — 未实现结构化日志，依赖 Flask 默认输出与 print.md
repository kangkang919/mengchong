---
kind: logging_system
name: 日志系统 — 未实现结构化日志，依赖 Flask 默认输出与 print
category: logging_system
scope:
    - '**'
source_files:
    - server/app.py
    - server/lib/response.py
---

经对 server/ 目录全量扫描（app.py、routes/*、services/*、lib/*、db/*），未发现任何 Python logging 模块导入、logger 实例化或结构化日志配置。后端服务当前采用以下方式输出信息：

1. **Flask 开发服务器输出**：`server/app.py` 中 `app.run(debug=False)` 使用 Flask 内置 Werkzeug 服务器的标准输出，仅记录 HTTP 请求行与状态码，无业务上下文。
2. **错误处理统一返回 JSON**：通过 `@app.errorhandler(4xx/500)` 将异常转为 `error_response()` 的 JSON 响应，但未记录堆栈到文件或外部存储。
3. **构建脚本使用 print**：根目录的 `build_full.py`、`compress_assets.py` 等工具脚本使用 `print()` 输出进度，属于一次性构建任务，非运行时日志。
4. **无日志框架集成**：requirements.txt 中未包含 `logging`, `loguru`, `structlog`, `python-json-logger` 等库；也未见 logrotate、文件轮转、集中收集等基础设施。

**结论**：该仓库在当前阶段未建立正式的日志系统，所有运行期输出均依赖控制台 stdout/stderr。若需引入结构化日志，建议从 `server/lib/logger.py` 单例入手，在 `create_app()` 中注入 logger，并在 routes/services 层按 INFO/WARN/ERROR 分级输出带 request_id、user_id 等字段的 JSON 日志。