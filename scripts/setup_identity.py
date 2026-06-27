#!/usr/bin/env python3
"""设置 git 提交身份为 GitHub noreply 邮箱，避免提交时暴露真实邮箱。

通用：自动读取当前登录的 GitHub 账号（gh api user）算出其 noreply 邮箱，
谁用都对自己的账号生效，不含任何写死的个人信息。

用法：
    python setup_identity.py                 # 只显示，不改动（默认安全）
    python setup_identity.py --apply-global  # 设成全局身份（所有仓库）
    python setup_identity.py --apply-local   # 只设当前仓库
"""
import json, subprocess, sys, os


def gh_user():
    try:
        out = subprocess.run(["gh", "api", "user"], capture_output=True, text=True, check=True).stdout
        d = json.loads(out)
        return d["login"], d.get("id")
    except Exception:
        return None, None


def main():
    login, uid = gh_user()
    if not login:
        print("⚠ 未检测到已登录的 gh CLI。请先 `gh auth login`，")
        print("  或手动设：git config --global user.email \"<用户名>@users.noreply.github.com\"")
        sys.exit(2)

    # 标准 noreply：<id>+<login>@users.noreply.github.com（带 ID 最保险）
    noreply = f"{uid}+{login}@users.noreply.github.com" if uid else f"{login}@users.noreply.github.com"

    print("=" * 60)
    print("GitHub noreply 提交身份")
    print("=" * 60)
    print(f"  用户名      : {login}")
    print(f"  noreply 邮箱: {noreply}")
    print(f"  当前全局邮箱: {subprocess.run(['git','config','--global','user.email'], capture_output=True, text=True).stdout.strip() or '(未设)'}")

    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "--apply-global":
        subprocess.run(["git", "config", "--global", "user.name", login], check=True)
        subprocess.run(["git", "config", "--global", "user.email", noreply], check=True)
        print("\n✅ 已设为【全局】身份，以后所有仓库的提交都用 noreply。")
        print("   （某私有/公司仓库要用真实邮箱，可在那个仓库内 git config user.email \"真邮箱\" 覆盖）")
    elif mode == "--apply-local":
        if not os.path.isdir(".git"):
            print("\n⚠ 当前目录不是 git 仓库，--apply-local 无效。"); sys.exit(2)
        subprocess.run(["git", "config", "user.name", login], check=True)
        subprocess.run(["git", "config", "user.email", noreply], check=True)
        print("\n✅ 已设为【当前仓库】身份。")
    else:
        print("\n（仅显示。要应用：）")
        print("  全局：python setup_identity.py --apply-global")
        print("  本仓：python setup_identity.py --apply-local")
    print("=" * 60)


if __name__ == "__main__":
    main()
