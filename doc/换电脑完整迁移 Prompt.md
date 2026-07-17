# 萌宠档案 — 换电脑迁移指令

> **使用方法：** 换新电脑时，将此文档全文发给 Qoder。Qoder 会先问你问题，收集完信息后执行迁移。
> **最后更新：** 2026-07-13

---

## 一、我要做什么

我要把「萌宠档案」项目从旧电脑迁移到新电脑。请你帮我完成全部迁移工作。

请你先阅读以下所有信息，然后**按「第四节」的问题清单逐一问我**，收集完所有答案后再开始执行。

---

## 二、项目基本信息

**项目名称：** 萌宠档案（MengChong Archive）
**项目定位：** 鹦鹉养殖爱好者的鸟只档案管理工具

**技术栈：**
- 后端：Flask（Python），依赖见 `server/requirements.txt`
- 前端：原生 HTML/CSS/JS（ES6+），Hash 路由，PWA
- 数据库：SQLite（单文件 `server/db/mengchong.db`）
- 图片存储：阿里云 OSS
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

**敏感文件（不在 Git 中，需手动迁移）：**
- `.env` — 环境变量（OSS 密钥等）
- `doc/服务器信息（机密）.txt` — 服务器凭证
- `doc/.env.backup` — 环境变量备份

---

## 三、项目目录结构

```
mc/
├── client/              # 前端（HTML/CSS/JS + PWA）
├── server/              # 后端（Flask + SQLite）
│   ├── db/              # 数据库文件
│   ├── routes/          # API 路由
│   ├── services/        # 业务逻辑
│   ├── lib/             # 工具库（OSS/图片处理）
│   ├── app.py           # Flask 入口
│   └── config.py        # 配置（从 .env 读取）
├── doc/                 # 项目文档（核心！）
│   ├── 萌宠开发范式文档.md      # 开发硬约束
│   ├── 萌宠项目资料索引.md      # 项目目录索引
│   ├── 服务器信息（机密）.txt   # 服务器凭证（勿传 Git！）
│   ├── .env.backup             # 环境变量备份（勿传 Git！）
│   └── ...                     # 其他文档和归档子文件夹
├── web/                 # 设计稿（参考用）
├── 交互背景图/           # 背景图素材
├── .env                 # 环境变量（勿传 Git！）
├── .gitignore
└── start.bat            # 本地启动脚本
```

---

## 四、需要你回答的问题

收到此 Prompt 后，请逐一问我以下问题，**等我全部回答后再执行**：

### Q1：新电脑系统
> 新电脑是 macOS 还是 Windows？（影响路径格式、启动方式、Python 安装方式）

### Q2：项目路径
> 新项目放在哪个目录？
> - Windows 示例：`D:\Project Qoder\mc`
> - macOS 示例：`~/Projects/mc`

### Q3：旧电脑项目位置
> 旧电脑上项目文件夹的完整路径是什么？（默认 `D:\Project Qoder\mc`）

### Q4：旧电脑 Git 状态
> 旧电脑上是否有未提交的代码变更？是否需要先提交并推送？

### Q5：数据库备份
> 是否需要从服务器下载最新数据库到本地？

### Q6：服务器凭证完整性
> `doc/服务器信息（机密）.txt` 里的密码/授权码是否已填写完整？是否需要补充？

### Q7：.env 备份
> `doc/.env.backup` 是否是最新的？

### Q8：新电脑已安装的软件
> 新电脑上已安装哪些？（Python / Git / Qoder / 其他）

### Q9：是否需要从旧电脑手动拷贝文件
> 核心代码通过 Git 克隆即可获得。但 `.env` 和 `doc/服务器信息（机密）.txt` 不在 Git 里，是否需要从旧电脑手动拷贝？

### Q10：迁移后的开发优先级
> 迁移完成后，第一件事是做什么？（继续开发新功能 / 先验证一切正常 / 其他）

---

## 五、执行流程

收集完所有答案后，按以下阶段逐步执行，每步完成后告诉我进度：

### Phase 1：旧电脑收尾
1. 检查旧电脑 Git 状态（`git status`）
2. 如有未提交变更 → `git add -A` → `git commit` → 推送到双平台
3. 如需要 → 从服务器下载最新数据库

### Phase 2：新电脑环境搭建
1. 确认/安装 Python（确认版本）
2. 确认/安装 Git
3. 配置 Git 全局用户信息
4. 确认/安装 Qoder

### Phase 3：项目迁移
1. 克隆代码到新电脑指定路径
2. 安装 Python 依赖：`pip install -r server/requirements.txt`
3. 配置 .env（从备份复制或手动创建）
4. 配置双平台 Git remote（如克隆自单一平台）
5. 本地启动测试
6. 验证功能正常

### Phase 4：服务器验证
1. SSH 连接服务器
2. 拉取最新代码并重启服务
3. 验证线上功能正常

### Phase 5：文档更新
1. 更新 `doc/萌宠项目资料索引.md` 中的项目路径（如变更）
2. 更新 `doc/新电脑快速安装萌宠程序 Prompt.md` 中的路径信息（如变更）
3. 更新 `doc/新电脑程序转移主人提醒.md` 中的路径信息（如变更）

---

## 六、注意事项

1. **敏感文件绝对不能上传 Git：** `.env`、`doc/服务器信息（机密）.txt`、`doc/.env.backup`
2. **服务器操作需要 sudo：** 所有服务器命令前加 `sudo`
3. **部署后必须验证：** 访问 https://aiflowin.top 确认功能正常
4. **Python 启动方式：** `python -m server.app`（不是 `python server/app.py`）
5. **macOS 注意：** 路径用 `~` 而非盘符，启动脚本是 `.sh` 而非 `.bat`

---

**Qoder，请说"我已阅读完所有信息"，然后开始逐一提问第四节的 10 个问题。**
