---
name: 发布前体检
description: 把 git 仓库公开（push 到公开 GitHub / 发版）之前，扫描个人信息、密钥、敏感配置泄露，红灯就别发。当用户要把仓库设为公开、上传 GitHub、发布开源、或问"提交前要不要抹个人信息"时使用。
---

# 发布前体检

公开任何 git 仓库前的最后一道闸。防止把**个人信息 / 密钥 / 敏感配置**推到公开仓库。
（缘起：一次把 `/Users/<用户名>/…` 绝对路径、QQ 邮箱提交身份推到了公开仓库。）

## 何时用

- 用户要 `gh repo create --public`、把仓库改公开、上传 GitHub、开源发布
- 用户问"提交前要不要处理个人信息""会不会泄露隐私"
- 任何 link2note 之类公开 skill 发版前

## 怎么用

```bash
python ~/.claude/skills/发布前体检/scripts/scan.py [仓库路径，默认当前目录]
```
退出码 0=全绿可发；1=有红灯，**不准发**。

发现红灯时：先把内容抹掉/占位/移进 .gitignore；若 PII 已在历史里，需重写历史（`git commit --amend --reset-author` 或新建 orphan 单提交）再 `git push --force`。

## 禁止内容（🔴 红灯，命中即拦）

1. **家目录绝对路径**——`/Users/<用户名>/`、`/home/<用户名>/`、`C:\Users\<用户名>\`（暴露用户名 + 目录结构）
2. **私钥**——PEM / OpenSSH / RSA / EC PRIVATE KEY
3. **云服务密钥/Token**——AWS AKIA、OpenAI/Anthropic `sk-`/`sk-ant-`、GitHub `ghp_/gho_/...`、Slack `xox*`
4. **硬编码密码/密钥赋值**——`password=`/`secret=`/`api_key=`/`token=` 后跟引号串
5. **中国大陆身份证号 / 手机号**
6. **你自己的已知标识**——见下方 `personal.txt`（邮箱/用户名/QQ号），命中即红
7. **敏感文件被 git 跟踪**——`config.json`/`.env`/`*.db`/`*.pem`/`*.key`/`id_rsa`/`.venv*`（应进 .gitignore）
8. **git 历史里提交身份 = 你的个人邮箱**（需改 noreply 并重写历史）

## 提醒（🟡 黄灯，自行判断，不阻断）

- 文件里出现**真实邮箱**（非 noreply / example）
- **提交身份非 noreply**（普通邮箱，可能愿意公开，自行决定）

## 治本①：设 noreply 提交身份（避免暴露真实邮箱）

提交时 git 会盖上本机配置的邮箱，公开仓库里谁都看得到。用 GitHub 的 **noreply 邮箱**（`<id>+<用户名>@users.noreply.github.com`）即可：GitHub 仍认得是你、贡献记录照常，但外人扒不到你的真实邮箱。

```bash
python ~/.claude/skills/发布前体检/scripts/setup_identity.py                 # 只显示你的 noreply 邮箱
python ~/.claude/skills/发布前体检/scripts/setup_identity.py --apply-global  # 设为全局（所有仓库以后都用它）
python ~/.claude/skills/发布前体检/scripts/setup_identity.py --apply-local   # 只设当前仓库
```
脚本自动读当前登录的 GitHub 账号算出 noreply，**谁用都对自己账号生效，不含写死的个人信息**。
（某私有/公司仓库要用真实邮箱，可在那仓库内 `git config user.email "真邮箱"` 单独覆盖。）

## personal.txt（你的已知标识，让体检精准命中）

把自己的邮箱/用户名/手机号等填进 `~/.claude/skills/发布前体检/personal.txt`（从 `personal.txt.example` 复制），命中即红灯。
- 该文件含隐私，已被本 skill 的 `.gitignore` 忽略；**分享 skill 时只会带走 `personal.txt.example` 模板，不会泄露你的信息**。
- 没有 personal.txt 也能用——通用规则（家目录路径、密钥、身份证/手机号等）照样查。

## 配套建议

- 仓库根 `.gitignore` 常备：`config.json`、`.env`、`.venv*/`、`*.db`、`.DS_Store`
- 想自动化：把 `scan.py` 接成 `pre-push` git hook（push 前自动跑，红灯拒绝 push）

## 分享给别人

整个 `发布前体检/` 文件夹可直接拷给别人 / 放公开仓库——`.gitignore` 已确保**你的 `personal.txt` 不会被带走**，对方复制 `personal.txt.example` 填自己的即可。`setup_identity.py` 对任何人都按各自的 GitHub 账号生效。
