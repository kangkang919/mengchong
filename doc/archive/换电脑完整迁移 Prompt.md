> 📦 **历史归档（2026-07-31 冻结）**：Windows → MacBook Pro M3 迁移已于 2026-07-29 完成，本一次性指令使命结束。文中 doc/.env.backup、doc/mengchong.db 已不存在。新机安装请用《萌宠新环境安装指南（Mac版）》。

# 萌宠档案 — MacBook Pro M3 迁移指令

> **使用方法：** 在新 Mac 上打开 Qoder，将此文档全文发给 Qoder。Qoder 会按流程逐步执行迁移。
> **目标机器：** MacBook Pro M3 / 16 寸 / 32GB / 512GB / macOS Tahoe 26.5.1
> **最后更新：** 2026-07-17

---

## 一、我要做什么

我要把「萌宠档案」项目从旧 Windows 电脑迁移到新 MacBook Pro M3。请帮我完成全部迁移工作，包括环境搭建、代码克隆、配置恢复、本地验证、服务器验证。

---

## 二、项目基本信息

**项目名称：** 萌宠档案（MengChong Archive）
**项目定位：** 鹦鹉养殖爱好者的鸟只档案管理工具

**技术栈：**
- 后端：Flask（Python 3.12），依赖见 `server/requirements.txt`
- 前端：原生 HTML/CSS/JS（ES6+），Hash 路由，PWA
- 数据库：SQLite（单文件 `server/db/mengchong.db`）
- 图片存储：阿里云 OSS（全部图片已在 OSS，无本地 uploads 依赖）
- 邮件：QQ 邮箱 SMTP（Magic Link 登录用）
- 部署：阿里云轻量服务器 + 宝塔面板 + Nginx

**Git 仓库：**
- GitHub：https://github.com/kangkang919/mengchong.git
- Gitee：https://gitee.com/kangkang919/mengchong.git
- Git 用户：kangkang919 / 1243177461@qq.com

**服务器：**
- 域名：aiflowin.top
- IP：47.100.106.213
- SSH 用户：admin
- 项目路径：/www/wwwroot/aiflowin.top
- 详细凭证见项目内 `doc/服务器信息（机密）.txt`

**敏感文件（不在 Git 中，需手动配置）：**
- `.env` — 环境变量（OSS 密钥 + SMTP 授权码），内容见下方
- `doc/服务器信息（机密）.txt` — 服务器凭证
- `doc/.env.backup` — 环境变量备份
- `doc/mengchong.db` — 数据库归档副本

---

## 三、.env 文件内容（从服务器提取，2026-07-17 最新）

```
OSS_ACCESS_KEY_ID=<从服务器 /www/wwwroot/aiflowin.top/.env 获取>
OSS_ACCESS_KEY_SECRET=<从服务器 /www/wwwroot/aiflowin.top/.env 获取>
OSS_BUCKET=mengc
OSS_ENDPOINT=oss-cn-beijing.aliyuncs.com

SMTP_USER=184345297@qq.com
SMTP_PASS=<从服务器 /www/wwwroot/aiflowin.top/.env 获取>
```

> ️ 此内容仅限迁移配置使用，严禁上传 Git 或分享给第三方。

---

## 四、项目目录结构

```
mc/
├── client/              # 前端（HTML/CSS/JS + PWA）
├── server/              # 后端（Flask + SQLite）
│   ├── db/              # 数据库文件（mengchong.db）
│   ├── routes/          # API 路由
│   ├── services/        # 业务逻辑
│   ├── lib/             # 工具库（OSS/图片处理/邮件）
│   ├── app.py           # Flask 入口
│   └── config.py        # 配置（从 .env 读取）
├── doc/                 # 项目文档（核心！）
│   ├── 萌宠开发范式文档.md      # 开发硬约束
│   ├── 萌宠项目资料索引.md      # 项目目录索引
│   ├── 换电脑完整迁移 Prompt.md # 本文档
│   ├── 服务器信息（机密）.txt   # 服务器凭证（勿传 Git！）
│   ├── .env.backup             # 环境变量备份（勿传 Git！）
│   ├── mengchong.db            # 数据库归档副本
│   ├── QA截图/                  # 测试截图归档
│   ├── UED截图/                 # 设计稿截图归档
│   ├── 参考素材/                # 图标/头像素材
│   ├── 构建脚本/                # 历史构建脚本
│   └── deliverables/            # 交付文档
├── web/                 # 设计稿（参考用）
├── 交互背景图/           # 背景图素材
├── .env                 # 环境变量（勿传 Git！）
├── .gitignore
├── start.bat            # 本地启动脚本（Windows，Mac 用 start.sh）
└── start.sh             # 本地启动脚本（Mac，迁移时创建）
```

---

## 五、迁移前确认清单（已确认）

| # | 确认项 | 状态 | 说明 |
|---|--------|------|------|
| 1 | `.env` 内容已从服务器提取 | ✅ | OSS + SMTP 配置齐全 |
| 2 | 本地 uploads 图片 | ✅ 无需处理 | 服务器 uploads 目录不存在，全部图片已在 OSS |
| 3 | 数据库归档 | ✅ 已完成 | `doc/mengchong.db` 已从服务器复制 |
| 4 | 旧电脑保留 | ✅ 保留 1 周 | 用户自行格式化 |
| 5 | Python 版本 | ✅ 3.12 | Mac 装最新版，代码兼容 |
| 6 | SSH 密钥方案 | ✅ ed25519 + Keychain | Mac 标准方案 |
| 7 | Qoder | ⬜ 需安装 | macOS Apple Silicon 版 |
| 8 | Homebrew | ❓ 待检测 | 迁移流程第一步会检测 |
| 9 | 宝塔面板 | ❓ 待验证 | 迁移流程会包含验证步骤 |

---

## 六、需要你回答的问题

收到此 Prompt 后，请逐一问我以下问题，**等我全部回答后再执行**：

### Q1：项目路径
> 新项目放在 Mac 上哪个目录？
> - 默认建议：`~/Projects/mc`
> - 或者你有其他偏好路径？

### Q2：Homebrew 状态
> 请在新 Mac 终端执行 `brew --version`，把结果告诉我。
> - 如果有版本号 → 已安装，跳过安装步骤
> - 如果提示 command not found → 我帮你安装

### Q3：Qoder 安装
> 请从 https://qoder.com/download 下载 macOS (Apple Silicon) 版本并安装。
> 安装完成后告诉我。

### Q4：SSH Key 生成
> 请在新 Mac 终端执行：
> ```bash
> ssh-keygen -t ed25519 -C "1243177461@qq.com"
> ```
> 然后执行：
> ```bash
> cat ~/.ssh/id_ed25519.pub
> ```
> 把输出的公钥内容发给我，我帮你配置到 GitHub/Gitee。

### Q5：迁移后第一件事
> 环境搭好后，第一件事做什么？
> - A. 验证本地能启动、能登录、能看到数据（推荐）
> - B. 继续开发新功能
> - C. 其他

### Q6：旧电脑 Git 状态
> 旧电脑上是否有未提交的代码变更？（如果旧电脑还能用，建议先 `git push` 确保最新）

---

## 七、执行流程

收集完所有答案后，按以下阶段逐步执行：

### Phase 1：环境检测与安装
1. 检测 Homebrew：`brew --version`
   - 未安装 → 执行 `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
2. 安装 Python 3.12：`brew install python@3.12`
3. 确认 Python 可用：`python3.12 --version`
4. 安装 Git（如未装）：`brew install git`
5. 配置 Git 全局信息：
   ```bash
   git config --global user.name "kangkang919"
   git config --global user.email "1243177461@qq.com"
   ```
6. 配置 SSH Key + Keychain：
   ```bash
   # 将 SSH Key 添加到 macOS Keychain
   ssh-add --apple-use-keychain ~/.ssh/id_ed25519
   # 配置 SSH 自动使用 Keychain
   echo "Host *\n  AddKeysToAgent yes\n  UseKeychain yes\n  IdentityFile ~/.ssh/id_ed25519" >> ~/.ssh/config
   ```

### Phase 2：项目克隆与配置
1. 创建项目目录：`mkdir -p <用户指定路径>`
2. 克隆代码：
   ```bash
   cd <用户指定路径>/..
   git clone https://gitee.com/kangkang919/mengchong.git mc
   cd mc
   ```
3. 配置双平台 remote：
   ```bash
   git remote set-url origin https://github.com/kangkang919/mengchong.git
   git remote set-url gitee https://gitee.com/kangkang919/mengchong.git
   # 如 gitee remote 不存在：
   git remote add gitee https://gitee.com/kangkang919/mengchong.git
   ```
4. 创建 `.env` 文件（内容见第三节）
5. 创建 `doc/.env.backup`（同上内容）
6. 安装 Python 依赖：
   ```bash
   python3.12 -m pip install -r server/requirements.txt
   ```
7. 创建 Mac 启动脚本 `start.sh`：
   ```bash
   #!/bin/bash
   cd "$(dirname "$0")"
   python3.12 -m server.app
   ```
   ```bash
   chmod +x start.sh
   ```

### Phase 3：本地验证
1. 启动服务：`./start.sh`（或 `python3.12 -m server.app`）
2. 浏览器访问 `http://localhost:5000`
3. 验证项：
   - [ ] 首页正常加载
   - [ ] 密码登录功能正常
   - [ ] Magic Link 邮箱登录功能正常（发送链接 → 收邮件 → 点击登录）
   - [ ] 鸟只数据可见（从服务器数据库归档）
   - [ ] 图片加载正常（OSS）
   - [ ] 暗色模式切换正常
4. 停止服务：`Ctrl+C`

### Phase 4：服务器验证
1. SSH 连接服务器：`ssh admin@47.100.106.213`
2. 拉取最新代码并重启：
   ```bash
   cd /www/wwwroot/aiflowin.top && sudo git fetch origin && sudo git reset --hard origin/main && sudo chown -R www:www . && sudo pkill -f 'python3.8 -m server.app' && sleep 2 && sudo rm -f server.log && sudo touch server.log && sudo chown admin:admin server.log && sudo nohup python3.8 -m server.app >> server.log 2>&1 & sleep 3 && ps aux | grep 'server.app' | grep -v grep && curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/
   ```
3. 浏览器访问 https://aiflowin.top 验证线上功能
4. 验证宝塔面板可访问（如需要）

### Phase 5：文档更新
1. 更新 `doc/萌宠项目资料索引.md` 中的项目路径
2. 更新 `doc/新电脑快速安装萌宠程序 Prompt.md` 中的路径信息
3. 更新 `doc/新电脑程序转移主人提醒.md` 中的路径信息

---

## 八、注意事项

1. **敏感文件绝对不能上传 Git：** `.env`、`doc/服务器信息（机密）.txt`、`doc/.env.backup`
2. **服务器操作需要 sudo：** 所有服务器命令前加 `sudo`
3. **部署后必须验证：** 访问 https://aiflowin.top 确认功能正常
4. **Python 启动方式：** `python3.12 -m server.app`（不是 `python server/app.py`）
5. **Mac 路径规范：** 使用 `~` 而非盘符，路径分隔符 `/`
6. **启动脚本：** Mac 用 `start.sh`（已创建），Windows 用 `start.bat`
7. **Python 版本差异：** Mac 本地用 3.12，服务器用 3.8，代码已做兼容
8. **图片全部在 OSS：** 无需处理本地 uploads 目录
9. **旧电脑过渡期：** 保留 1 周，确认新电脑一切正常后再格式化
10. **数据库归档：** `doc/mengchong.db` 为迁移时快照，后续定期从服务器更新

---

**Qoder，请说"我已阅读完所有信息"，然后开始逐一提问第六节的 6 个问题。**
