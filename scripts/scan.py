#!/usr/bin/env python3
"""发布前体检：公开 git 仓库前，扫描个人信息 / 密钥 / 配置泄露。

用法：
    python scan.py [仓库路径，默认当前目录]
退出码：0=全绿可发；1=有红灯（禁止发布）。

检查范围 = 工作区跟踪文件 + git 历史（作者身份）。
个人标识可在 ~/.claude/skills/发布前体检/personal.txt 维护（每行一个，如自己的邮箱/用户名/QQ号）。
"""
import os, re, subprocess, sys

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sh(args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True).stdout


def tracked_files():
    out = sh(["git", "ls-files"])
    return [f for f in out.splitlines() if f.strip()]


def load_personal():
    """用户自己的已知标识（邮箱/用户名/QQ号等），命中即红灯。"""
    p = os.path.join(SKILL_DIR, "personal.txt")
    items = []
    if os.path.isfile(p):
        for line in open(p, encoding="utf-8"):
            s = line.split("#")[0].strip()
            if s:
                items.append(s)
    return items


# ── 红灯规则（禁止内容）：命中即 block ───────────────────────────────
RED = {
    "家目录绝对路径(暴露用户名)": re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[^\\]+\\"),
    "私钥(PEM/SSH)": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "AWS Access Key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "OpenAI/Anthropic key": re.compile(r"sk-(?:ant-)?[A-Za-z0-9_-]{20,}"),
    "GitHub token": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    "Slack token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "硬编码密码/密钥赋值": re.compile(r"(?i)(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    "中国大陆身份证": re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)"),
    "中国大陆手机号": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
}

# ── 黄灯规则（提醒，不阻断）─────────────────────────────────────────
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMAIL_OK = ("noreply", "example.com", "example.org", "your-", "user@", "@email")

# ── 应被 gitignore 却被跟踪的敏感文件 ───────────────────────────────
SENSITIVE_TRACKED = re.compile(r"(^|/)(config\.json|\.env|.*\.env|.*\.db|.*\.sqlite3?|.*\.pem|.*\.key|id_rsa|\.venv)")
SKIP_SCAN = re.compile(r"\.(png|jpg|jpeg|gif|webp|mp3|mp4|m4a|wav|pdf|zip|woff2?|lock)$|\.example$|(^|/)(LICENSE|tests?/.*example|.*\.example\..*)")

# 占位符标记：匹配文本含尖括号 <…> 视为示例/文档，非真实泄露
PLACEHOLDER = re.compile(r"[<>]")


def main():
    if not os.path.isdir(os.path.join(ROOT, ".git")):
        print(f"⚠ {ROOT} 不是 git 仓库"); sys.exit(2)

    red, yellow = [], []
    personal = load_personal()
    files = tracked_files()

    # 1) 逐个跟踪文件扫红灯/个人标识/邮箱
    for f in files:
        path = os.path.join(ROOT, f)
        if SKIP_SCAN.search(f) or not os.path.isfile(path):
            continue
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for label, pat in RED.items():
            for m in pat.finditer(text):
                if PLACEHOLDER.search(m.group(0)):   # <名>/<用户名> 等占位示例，跳过
                    continue
                red.append(f"[{label}] {f}: …{m.group(0)[:50]}…")
        for token in personal:
            if token in text:
                red.append(f"[个人标识 '{token}'] {f}")
        for m in EMAIL.finditer(text):
            e = m.group(0)
            if not any(ok in e for ok in EMAIL_OK):
                yellow.append(f"[邮箱] {f}: {e}")

    # 2) 敏感文件是否被跟踪
    for f in files:
        if SENSITIVE_TRACKED.search(f):
            red.append(f"[敏感文件被跟踪] {f}（应加进 .gitignore）")

    # 3) git 历史里的提交身份（非 noreply 即黄灯；命中个人标识即红灯）
    idents = set()
    for line in sh(["git", "log", "--all", "--format=%ae%n%ce"]).splitlines():
        if line.strip():
            idents.add(line.strip())
    for e in sorted(idents):
        if any(token in e for token in personal):
            red.append(f"[提交身份=个人邮箱] {e}（git 历史里，需改 noreply + 重写历史）")
        elif "noreply" not in e and not any(ok in e for ok in EMAIL_OK):
            yellow.append(f"[提交身份非 noreply] {e}")

    # ── 报告 ──
    print("=" * 60)
    print(f"发布前体检：{ROOT}")
    print("=" * 60)
    if red:
        print(f"\n🔴 禁止发布（{len(red)} 项红灯）：")
        for r in dict.fromkeys(red):
            print("   " + r)
    if yellow:
        print(f"\n🟡 提醒（{len(set(yellow))} 项，自行判断）：")
        for y in dict.fromkeys(yellow):
            print("   " + y)
    if not red and not yellow:
        print("\n🟢 全绿，可以发布。")
    elif not red:
        print("\n🟢 无红灯，可发布（请过一眼上面的黄灯）。")
    print("=" * 60)
    sys.exit(1 if red else 0)


if __name__ == "__main__":
    main()
