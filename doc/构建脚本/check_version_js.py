#!/usr/bin/env python3
"""version.js 静态断言卡口 —— 防止 SW importScripts SyntaxError 缺陷回潮。

背景（client/qa/regression-sw-version-fix-report.md §5 遗留建议的落地）：
- client/version.js 必须保持「纯普通脚本」形态：Service Worker 通过
  importScripts('version.js') 加载，不支持 ESM 语法；真实代码行一旦出现
  import/export，SW 注册会在解析阶段直接抛 SyntaxError，页面打不开。
- 该缺陷曾真实发生一次（三浏览器打不开），靠手工 QA 才定位。本脚本把
  回归报告建议的静态断言变成发布前可机械执行的卡口。

断言内容（剔除全部注释后）：
  1. 不得出现 import / export 关键字（字符串字面量内的不算）；
  2. 必须存在 APP_VERSION 声明（var APP_VERSION = '...'）。

用法（项目根目录）：
    python doc/构建脚本/check_version_js.py            # 检查 client/version.js
    python doc/构建脚本/check_version_js.py <任意文件>  # 检查指定文件（用于构造违规样本自测）

退出码：0=通过，1=违规。发布前 bump 版本号后运行一次即可。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def strip_comments(src: str) -> str:
    """逐字符扫描，剔除块注释与行注释，保留字符串字面量内容。"""
    out: list[str] = []
    i, n = 0, len(src)
    state = "code"  # code | line_comment | block_comment | string
    quote = ""
    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if state == "code":
            if ch == "/" and nxt == "/":
                state = "line_comment"
                i += 2
                continue
            if ch == "/" and nxt == "*":
                state = "block_comment"
                i += 2
                continue
            if ch in ("'", '"', "`"):
                state = "string"
                quote = ch
            out.append(ch)
        elif state == "line_comment":
            if ch == "\n":
                state = "code"
                out.append(ch)
        elif state == "block_comment":
            if ch == "*" and nxt == "/":
                state = "code"
                i += 2
                continue
            if ch == "\n":
                out.append(ch)  # 保留换行以维持行号
        elif state == "string":
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(nxt)
                i += 2
                continue
            if ch == quote:
                state = "code"
        i += 1
    return "".join(out)


def check(path: Path) -> list[str]:
    """返回违规描述列表；空列表 = 通过。"""
    if not path.exists():
        return [f"文件不存在：{path}"]
    src = path.read_text(encoding="utf-8")
    code = strip_comments(src)
    problems: list[str] = []

    # 断言 1：真实代码行不得含 import/export 关键字（按单词边界匹配）
    for ln, line in enumerate(code.splitlines(), start=1):
        for kw in ("import", "export"):
            if re.search(rf"\b{kw}\b", line):
                problems.append(f"第 {ln} 行真实代码含 `{kw}` 关键字：{line.strip()}")

    # 断言 2：必须存在 APP_VERSION 声明
    if not re.search(r"\bvar\s+APP_VERSION\s*=", code):
        problems.append("未找到 `var APP_VERSION = ...` 声明（单一版本真相丢失）")

    return problems


def main() -> int:
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
    else:
        target = Path(__file__).resolve().parents[2] / "client" / "version.js"

    problems = check(target)
    if problems:
        print(f"❌ version.js 卡口未通过：{target}")
        for p in problems:
            print(f"   - {p}")
        return 1

    print(f"✅ version.js 卡口通过：{target}")
    print("   （无 import/export 真实代码行，APP_VERSION 声明存在）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
