# 萌宠新环境安装指南（Mac 版）

> **文档状态**：🟢 现行
> **适用场景**：换新电脑 / 重装系统后，从零搭起萌宠档案的本地开发环境（含服务器验证）
> **创建日期**：2026-07-31（由旧的《新电脑快速安装 Prompt》《新电脑程序转移主人提醒》《换电脑完整迁移 Prompt》三份文档合并而来，旧文档已归档至 `doc/archive/`）
> **使用方法**：新电脑装好 Qoder 后，把本文档全文发给 Qoder，让它按流程执行

---

## 一、项目基本信息

**项目名称：** 萌宠档案（MengChong Archive）
**项目定位：** 鹦鹉养殖爱好者的鸟只档案管理工具（档案 / 繁殖追踪 / 知识库）

**技术栈：**
- 后端：Flask（本地 Python 3.12，服务器 Python 3.8，代码已做兼容）
- 前端：原生 HTML/CSS/JS（ES6+），Hash 路由，PWA
- 数据库：SQLite（单文件 `server/db/mengchong.db`）
- 图片：阿里云 OSS（WebP，缩略图 400×400 q75 / 原图最大 1080px q85）
- 登录：邮箱密码 + Magic Link 双模式（PyJWT + bcrypt，Cookie `mc-token`）
- 邮件：QQ 邮箱 SMTP（Magic Link 用）
- 部署：阿里云轻量服务器 + 宝塔面板 + Nginx

**Git 仓库（推送一律走 SSH，HTTPS 令牌已废弃）：**
- GitHub：`git@github.com:kangkang919/mengchong.git`
- Gitee：`git@gitee.com:kangkang919/mengchong.git`
- Git 用户：kangkang919 / 1243177461@qq.com

**服务器：**
- 域名：aiflowin.top ｜ IP：47.100.106.213
- SSH 用户：admin（有免密 sudo）
- 项目路径：`/www/wwwroot/aiflowin.top`
- 现行日志：`/www/wwwroot/aiflowin.top/mc_server.log`
- 详细凭证见 `doc/服务器信息（机密）.txt` 与《双项目密钥凭证地图.md》

---

## 二、迁移前备份清单（旧电脑还在时做）

- [ ] 代码已推送到 GitHub + Gitee 双平台（`git status` 干净）
- [ ] `doc/服务器信息（机密）.txt` 单独拷贝保存（不在 Git 中）
- [ ] `.env` 不用备份文件——内容统一以**服务器** `/www/wwwroot/aiflowin.top/.env` 为准，新机直接从服务器提取
- [ ] 数据库以服务器为准，需要本地副本时：
  ```bash
  scp admin@47.100.106.213:/www/wwwroot/aiflowin.top/server/db/mengchong.db ./server/db/
  ```

> ⚠️ 历史提醒：过去的 `doc/.env.backup` 因含旧密钥已于 2026-07-29 删除，**不要再创建 .env 的备份文件放进项目目录**。

---

## 三、新 Mac 安装步骤

### Phase 1：基础环境
```bash
# 1. Homebrew（没有则装）
brew --version || /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Python 3.12 + Git
brew install python@3.12 git

# 3. Git 全局配置
git config --global user.name "kangkang919"
git config --global user.email "1243177461@qq.com"

# 4. 生成 SSH 密钥并挂到 Keychain
ssh-keygen -t ed25519 -C "1243177461@qq.com"
ssh-add --apple-use-keychain ~/.ssh/id_ed25519
printf "Host *\n  AddKeysToAgent yes\n  UseKeychain yes\n  IdentityFile ~/.ssh/id_ed25519\n" >> ~/.ssh/config

# 5. 复制公钥，分别登记到 GitHub、Gitee、服务器（三处）
pbcopy < ~/.ssh/id_ed25519.pub
```

### Phase 2：克隆与配置
```bash
# 1. 克隆（路径示例：~/Documents/Project Qoder/mc）
cd ~/Documents/"Project Qoder"
git clone git@gitee.com:kangkang919/mengchong.git mc
cd mc

# 2. 配置双远程（SSH 地址）
git remote set-url origin git@github.com:kangkang919/mengchong.git
git remote add gitee git@gitee.com:kangkang919/mengchong.git 2>/dev/null || git remote set-url gitee git@gitee.com:kangkang919/mengchong.git

# 3. 从服务器提取 .env（内容含 OSS 密钥 / SMTP 授权码 / MC_JWT_SECRET）
scp admin@47.100.106.213:/www/wwwroot/aiflowin.top/.env .env

# 4. 安装依赖
python3.12 -m pip install -r server/requirements.txt
```

> ⚠️ `.env` 缺少 `MC_JWT_SECRET` 时程序会**拒绝启动**（设计如此），生成方法：`openssl rand -hex 32`。

### Phase 3：本地验证
```bash
python3.12 -m server.app    # 或 ./start.sh
```
访问 http://127.0.0.1:5000，逐项确认：
- [ ] 首页正常加载，鸟只数据可见
- [ ] 密码登录正常
- [ ] Magic Link 邮箱登录正常（发链接 → 收邮件 → 点击登录）
- [ ] 图片加载正常（OSS）
- [ ] 暗色模式切换正常

---

## 四、日常开发与部署

### 提交推送（双平台）
```bash
git add -A && git commit -m "说明"
git push gitee main
git push origin main
```

### 服务器部署（一句话）
```bash
ssh admin@47.100.106.213
cd /www/wwwroot/aiflowin.top && sudo git fetch origin && sudo git reset --hard origin/main && sudo chown -R www:www . && sudo pkill -f 'python3.8 -m server.app' && sleep 2 && sudo bash -c 'nohup python3.8 -m server.app >> mc_server.log 2>&1 &'
```

### 部署后验证
1. `curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/`（服务器上，期望 200）
2. 浏览器访问 https://aiflowin.top，测首页 / 登录 / 图片上传
3. 出问题看日志：`tail -50 /www/wwwroot/aiflowin.top/mc_server.log`

---

## 五、常见问题

| 问题 | 解决 |
|------|------|
| `ModuleNotFoundError` | `python3.12 -m pip install -r server/requirements.txt` |
| 启动时报 MC_JWT_SECRET 缺失 | `.env` 补上该项（从服务器 .env 提取，或 `openssl rand -hex 32` 生成） |
| 图片上传失败 | 检查 `.env` 的 OSS 四项配置 |
| pip 安装慢/失败 | 加国内镜像 `-i https://pypi.tuna.tsinghua.edu.cn/simple` |
| GitHub 连不上 | 先推 Gitee；GitHub 可稍后再推 |
| 部署后页面打不开 | `ps aux | grep server.app` 看进程；`tail -50 mc_server.log` 看报错 |

---

## 六、装好后第一件事

给 Qoder 发送：

```
请先阅读 doc/萌宠开发范式文档.md（开发硬约束）和 doc/萌宠项目资料索引.md（项目地图），
理解后告诉我你已准备好，我们再开始迭代。
```

---

> **维护规则**：本文档是"新环境安装"这件事的**唯一**文档。安装流程有变化只改这里，不再另开新文档。
