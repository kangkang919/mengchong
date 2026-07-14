---
kind: error_handling
name: Flask 统一错误处理与 JSON 响应约定
category: error_handling
scope:
    - '**'
source_files:
    - server/app.py
    - server/lib/response.py
---

## 1. 采用的体系/模式
后端基于 Flask，通过 @app.errorhandler 注册全局 HTTP 异常处理器，将 400/404/405/500 等异常统一转换为 JSON 格式返回。所有业务响应走 server/lib/response.py 提供的 success/error_response/bad_request/not_found/server_error 辅助函数，遵循 { code, data, message } 三元约定：code=0 表示成功，非 0 为业务/参数错误；HTTP 状态码仅用于粗粒度分类（4xx/5xx）。前端 PWA 客户端未使用框架级错误拦截器，API 调用由 client/js/api.js 自行处理网络与业务错误码。

## 2. 核心文件与位置
- server/app.py：Flask 应用工厂，集中注册蓝图、SPA 静态托管以及 @app.errorhandler(400|404|405|500) 全局错误处理器。
- server/lib/response.py：统一 JSON 响应构造器与快捷错误构造方法，定义前后端共享的响应契约。
- server/routes/*.py：各业务蓝图路由层，按约定通过 response.success / response.bad_request / response.not_found 等返回结果。
- server/services/*.py：服务层抛出 Python 异常或返回错误信息，由路由层捕获并转为统一 JSON。
- client/js/api.js：前端 API 封装，负责解析后端 { code, message } 并在 UI 层提示用户。

## 3. 架构与约定
分层职责：服务层关注业务规则校验和数据访问异常，路由层负责把异常映射到统一的 JSON 响应；应用层（app.py）兜底处理未捕获的 HTTP 异常。
错误码设计：code 字段承载业务错误码（如 400 参数错误、404 资源不存在、500 服务器内部错误），message 提供人类可读描述；HTTP 状态码与 code 保持一致，便于网关/代理直接透传。
降级策略：OSS 上传失败时通过 except Exception 捕获并回退本地存储（见 server/lib/oss_client.py），体现优雅降级和不中断主流程的错误处理思路。
SPA 兼容：404 处理器对 / 与未知路径返回 index.html，使 SPA Hash 路由正常工作，同时 API 前缀下的 404 仍返回 JSON。

## 4. 开发者应遵守的规则
不要直接 jsonify 裸字典：统一通过 lib.response 的 success/error_response/bad_request/not_found/server_error 返回，保证结构一致。
业务异常上抛、路由层转换：服务层可 raise 自定义异常或直接返回错误信息，路由层负责捕获并包装成统一 JSON；避免在路由中散落 try/except。
保持 code 与 HTTP 状态码一致：例如参数错误用 code=400, http_status=400，资源不存在用 code=404, http_status=404。
对外只暴露 message：data 仅在成功时携带有效载荷，错误时置 None，前端据此判断是否展示错误提示。
外部依赖异常要捕获并降级：如 OSS 不可用时回退本地存储，不应让第三方库异常直接冒泡到全局 errorhandler。
前端以 code 为准：api.js 应根据 code !== 0 判定失败，并以 message 作为用户可见文案。