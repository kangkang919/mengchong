---
kind: dependency_management
name: Python/Flask 后端依赖管理（requirements.txt + 环境变量）
category: dependency_management
scope:
    - '**'
source_files:
    - server/requirements.txt
    - server/app.py
    - client/index.html
---

## 1. 使用的系统与工具
- **包管理器**：pip，通过 `server/requirements.txt` 声明所有第三方依赖。
- **运行时**：Flask 3.0.3 作为 Web 框架，gunicorn 22.0.0 用于生产部署；Pillow 处理图片，oss2 对接阿里云 OSS，python-dotenv 读取 `.env`。
- **前端无构建系统**：client 目录为纯 HTML/CSS/JS PWA，未使用 npm/yarn/pnpm，不维护 `package.json` 或 lockfile，资源通过 `<script>` / `<link>` 直接加载，并以 `?v=版本号` 做缓存失效。

## 2. 关键文件与位置
- `server/requirements.txt` — 唯一后端依赖清单，固定到精确版本（`==`），并附带安装/启动/OSS 配置注释。
- `server/app.py` — Flask 应用工厂，导入 `flask_cors`、`flask` 等运行时依赖，体现实际运行期依赖集。
- `server/config.py` — 从环境变量读取 OSS 密钥与路径，避免硬编码。
- `client/index.html` — 前端入口，以 `?v=48` 形式引用 CSS/JS，配合 `client/version.js` 中的 `APP_VERSION` 统一控制缓存失效。

## 3. 架构与约定
- **单文件依赖清单**：整个仓库仅 `server/requirements.txt` 一个 Python 依赖声明文件，位于后端根目录，便于一次性 `pip install -r server/requirements.txt` 安装。
- **全量 pin 版本**：所有外部库均使用 `==` 锁定具体版本，保证可重现安装，但缺少 `pip-tools` / `pip-compile` 生成的 `*.txt.lock` 类锁文件。
- **环境变量注入敏感信息**：OSS 访问密钥、Bucket、Endpoint 等通过服务器环境变量注入，不在代码或 requirements 中明文出现。
- **前端零依赖**：PWA 客户端不使用任何 JS 包管理器，组件与页面均为手写原生 JS 模块（`type="module"`），由浏览器原生 ES Module 机制加载，不存在 `node_modules` 或 vendor 策略。
- **本地 SQLite 内置**：数据库使用 Python 内置 `sqlite3`，无需额外安装，降低环境复杂度。

## 4. 开发者应遵循的规则
- 新增后端依赖时，务必在 `server/requirements.txt` 中以 `==` 指定精确版本，并在顶部注释区保持安装/启动说明一致。
- 禁止将 OSS 密钥、数据库密码等敏感信息写入代码或 requirements；一律通过环境变量提供。
- 修改前端静态资源 URL 的 `?v=` 查询串时，必须同步更新 `client/version.js` 中的 `APP_VERSION`，否则 Service Worker 缓存不会失效。
- 不要在前端引入 npm 生态依赖；如需新库，优先评估是否可用原生 API 替代，或将其打包进 client 目录后以脚本标签引入。
- 生产部署使用 gunicorn（见 requirements 注释），开发环境直接用 `python server/app.py` 启动，两者依赖集合保持一致。