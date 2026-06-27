<div align="center">

# 发布前体检 · pre-publish-check

**公开 git 仓库前的最后一道闸：扫描个人信息 / 密钥 / 敏感配置泄露，红灯就别发。**

*Scan for leaked personal info, secrets & sensitive config before you make a git repo public.*

![Claude Code Skill](https://img.shields.io/badge/Claude_Code-Skill-D97706?style=flat-square)
![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

</div>

---

> 缘起：一次把 `/Users/<用户名>/…` 绝对路径和真实邮箱的提交身份推到了公开仓库——现成的密钥扫描工具默认都不抓这些。于是把这条教训固化成一个可复用的 skill。

## 它查什么

**🔴 红灯（禁止发布）**
- 家目录绝对路径 `/Users/<名>/`、`/home/<名>/`、`C:\Users\<名>\`（暴露用户名）
- 私钥（PEM/OpenSSH）、云服务密钥（AWS / OpenAI / Anthropic / GitHub / Slack token）
- 硬编码密码/密钥赋值
- 身份证号 / 手机号
- 你自己的已知标识（`personal.txt` 自定义）
- 敏感文件被 git 跟踪（`config.json`/`.env`/`*.db`/`*.pem`/`.venv*`）
- **git 历史里的个人邮箱提交身份**

**🟡 黄灯（提醒）**：文件里的真实邮箱、非 noreply 的提交身份

## 用法

```bash
# 体检（工作区 + git 历史）；退出码 1 = 有红灯，别发
python scripts/scan.py [仓库路径，默认当前目录]

# 顺手设 GitHub noreply 提交身份，避免暴露真实邮箱（自动按你的账号生成）
python scripts/setup_identity.py                 # 只显示
python scripts/setup_identity.py --apply-global   # 全局生效
```

## 安装（Claude Code skill）

```bash
git clone https://github.com/rose-for-future/pre-publish-check.git ~/.claude/skills/pre-publish-check
cp ~/.claude/skills/pre-publish-check/personal.txt.example ~/.claude/skills/pre-publish-check/personal.txt
# 编辑 personal.txt 填上你自己的邮箱/用户名/手机号
```
在 Claude Code 里要公开仓库前说一句"做发布前体检"即可触发。

## 隐私

`personal.txt`（你的真实标识）已被 `.gitignore` 忽略——**别人 clone 只拿到 `personal.txt.example` 模板，不会泄露你的信息**。`setup_identity.py` 对任何人按各自 GitHub 账号生效，不含写死的个人数据。

## License

MIT
