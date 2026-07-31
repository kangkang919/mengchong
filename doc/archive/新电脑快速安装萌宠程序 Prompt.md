> 📦 **历史归档（2026-07-31 冻结）**：Windows 旧电脑专用，已作废。文中"Magic Link 待办"已于 07-17 完成，doc/.env.backup、doc/邮箱登录系统方案介绍.md 均不存在。新机安装请用《萌宠新环境安装指南（Mac版）》。

# 新电脑快速安装萌宠程序 Prompt

> **适用场景：** 新电脑安装完 Qoder 后，复制此文档内容给 Qoder，快速理解项目并开启迭代
> **最后更新：** 2026-07-13
> **项目版本：** v49（文件整理版）

---

## 一、项目基本信息

**项目名称：** 萌宠档案（MengChong Archive）

**项目定位：** 鹦鹉养殖爱好者的鸟只档案管理工具，记录鸟只信息、繁殖追踪、知识库管理。

**技术栈：**
- 后端：Flask（Python 3.8+）
- 前端：原生 HTML/CSS/JS（ES6+），Hash 路由，PWA 支持
- 数据库：SQLite（单文件）
- 图片存储：阿里云 OSS
- 部署：阿里云轻量服务器 + 宝塔面板 + Nginx

**项目路径：** `D:\Project Qoder\mc`

---

## 二、目录结构说明

```
D:\Project Qoder\mc\
├── client/              # 前端代码（HTML/CSS/JS）
│   ├── assets/          # 静态资源（图片/图标）
│   ├── css/             # 样式文件（variables.css 是设计系统核心）
│   ├── js/              # JavaScript 代码
│   │   ├── components/  # 组件（card/modal/state-view 等）
│   │   └── pages/       # 页面（home/bird-form/knowledge 等）
│   ├── index.html       # 主页面
│   ├── sw.js            # Service Worker（PWA）
│   └── version.js       # 版本号（单一来源，改版本只改这里）
│
├── server/              # 后端代码（Python/Flask）
│   ├── db/              # SQLite 数据库
│   ├── lib/             # 工具库（OSS 客户端/图片处理）
│   ├── routes/          # API 路由
│   ├── services/        # 业务逻辑
│   ├── app.py           # Flask 应用入口
│   └── config.py        # 配置（从.env 读取）
│
├── doc/                 # 项目文档（核心！）
│   ├── 萌宠开发范式文档.md     # 开发硬约束（必读！）
│   ├── 萌宠交互设计规范文档.md # UI/UX 规范
│   ├── 萌宠项目资料索引.md     # 项目目录索引
│   ├── 待验收项清单.md         # 当前待验收功能
│   ├── 待办事项清单.md         # 待开发事项
│   ├── 服务器信息（机密）.txt  # 服务器凭证
│   ├── .env.backup            # 环境变量备份
│   ├── QA截图/                # QA 测试截图归档
│   ├── UED截图/               # UED 设计截图归档
│   ├── 参考素材/              # 图标/头像等参考素材
│   ├── 构建脚本/              # 历史构建/压缩脚本
│   └── deliverables/          # 交付文档（软件公司产出）
│
└── web/                 # 设计稿和交互稿（参考用）
```

---

## 三、环境要求

### Python 版本
- **要求：** Python 3.8+（推荐 3.8-3.12）
- **检查：** `python --version`
- **注意：** 服务器使用 Python 3.8，本地建议保持一致

### 依赖安装
```bash
cd "D:\Project Qoder\mc"
pip install flask pillow oss2 python-dotenv PyJWT bcrypt
```

### Git 配置
```bash
git config --global user.name "kangkang919"
git config --global user.email "1243177461@qq.com"
```

---

## 四、本地开发流程

### 1. 克隆代码
```bash
cd "D:\Project Qoder"
git clone https://gitee.com/kangkang919/mengchong.git mc
cd mc
```

### 2. 配置环境变量
```bash
# 复制备份文件
copy doc\.env.backup .env
```

### 3. 启动服务
```bash
python -m server.app
```
**访问：** http://127.0.0.1:5000

### 4. 修改代码后的流程
1. 修改代码
2. 刷新浏览器（`Ctrl+Shift+R` 强制刷新）
3. 测试功能
4. 提交代码：
   ```bash
   git add -A
   git commit -m "修改说明"
   git push gitee main
   ```

---

## 五、服务器部署流程

### 部署指令（一句话）
```bash
cd /www/wwwroot/aiflowin.top && sudo git fetch origin && sudo git reset --hard origin/main && sudo chown -R www:www . && sudo pkill -f 'python3.8 -m server.app' && sleep 2 && sudo rm -f server.log && sudo touch server.log && sudo chown admin:admin server.log && sudo nohup python3.8 -m server.app >> server.log 2>&1 &
```

### 部署后验证
1. 访问 https://aiflowin.top
2. 测试首页加载
3. 测试鸟只添加/编辑/删除
4. 测试图片上传

---

## 六、Git 双平台同步

### 远程仓库
- **GitHub：** `https://github.com/kangkang919/mengchong.git`
- **Gitee：** `https://gitee.com/kangkang919/mengchong.git`

### 添加双远程
```bash
git remote add github https://github.com/kangkang919/mengchong.git
git remote add gitee https://gitee.com/kangkang919/mengchong.git
```

### 推送到双平台
```bash
git push github main
git push gitee main
```

---

## 七、核心开发规范

### 1. 版本号管理
- **单一来源：** `client/version.js` 的 `APP_VERSION`
- **同步更新：** `index.html` 中所有 `?v=` 参数
- **示例：** 改版本为 v49，则 version.js 和 index.html 都要改成 `?v=49`

### 2. CSS 变量（设计系统）
- **文件：** `client/css/variables.css`
- **规则：** 所有颜色必须用变量，禁止硬编码 hex/rgb
- **示例：** 用 `var(--text-dark)` 而不是 `#103a5e`

### 3. 图片处理
- **格式：** 统一 WebP
- **压缩：** 方案 A（激进压缩）
  - 缩略图：400x400，质量 75%
  - 原图：最大 1080px，质量 85%
- **存储：** 阿里云 OSS，服务器本地缓存 1 天

### 4. 字体策略
- **使用系统字体栈**（0 下载，即时渲染）
- **文件：** `client/css/fonts.css`
- **不再加载** NotoSansSC 字体文件

### 5. API 请求
- **封装：** `client/js/api.js`
- **超时：** 15 秒
- **基础路径：** `/api`

---

## 八、常见问题

### Q1: 本地启动报错 `ModuleNotFoundError`
**A:** 安装依赖：`pip install flask pillow oss2 python-dotenv PyJWT bcrypt`

### Q2: 图片上传失败
**A:** 检查 `.env` 文件中的 OSS 配置是否正确

### Q3: 部署后页面加载慢
**A:** 
1. 检查服务器日志：`tail -50 /www/wwwroot/aiflowin.top/server.log`
2. 检查 OSS 是否可用
3. 强制刷新浏览器：`Ctrl+Shift+R`

### Q4: Git 推送失败
**A:** 
- GitHub 推送失败：使用 Gitee 镜像
- 权限问题：检查 SSH 密钥或改用 HTTPS

### Q5: 数据库锁死
**A:** 重启服务：`sudo pkill -f 'python3.8 -m server.app' && sleep 2 && sudo nohup python3.8 -m server.app >> server.log 2>&1 &`

---

## 九、下一步行动

### 当前进度
- ✅ Phase 0-5 完成（基础功能 + 后端开发）
- ✅ UX 优化 18 项完成 16 项（第 5 组暂缓）
- ✅ 性能优化完成（字体/图片/缓存）
- ✅ 用户认证系统（密码登录 + 修改密码）
- ✅ 文件整理（截图/素材/脚本归档到 doc/ 子文件夹）

### 待办事项
- ⬜ Magic Link 邮箱链接登录（参考 doc/邮箱登录系统方案介绍.md，SMTP 已配置）
- ⬜ UX 优化第 5 组（下拉刷新/滚动指示器）
- ⬜ 更多功能迭代（见 `doc/待办事项清单.md`）

### 开始开发
1. 阅读 `doc/萌宠开发范式文档.md`（硬约束）
2. 查看 `doc/待验收项清单.md`（当前任务）
3. 开始编码！

---

**提示：** 复制此文档内容给新电脑的 Qoder，说"请阅读并理解这个项目，准备开始开发"。
