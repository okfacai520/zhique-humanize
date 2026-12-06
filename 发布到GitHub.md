# 推到 GitHub 的三种方式

仓库已在本地准备好并提交完成（46 个文件，一条 commit：`feat: zhique-humanize v8.1 首次开源`）。

## 方式一：给我一个 Token，我来推（最快，约 2 分钟）

1. 打开 https://github.com/settings/tokens?type=beta
2. Generate new token，名字随便写，Expiration 选 7 days
3. Repository access 选 All repositories
4. Permissions → Repository permissions → **Contents: Read and write**，再加 **Administration: Read and write**
5. 生成后把 `github_pat_...` 发我

我拿到后：建仓库 → 推送 → 设 Description 和 Topics → 打 v8.1 Release。推完你立刻在设置里撤销这个 token。

## 方式二：你自己建空仓库，我只给命令

在 https://github.com/new 建一个名为 `zhique-humanize` 的仓库，**不要**勾 "Add a README file"，然后：

```bash
cd zhique-humanize-repo
git remote add origin https://github.com/你的用户名/zhique-humanize.git
git branch -M main
git push -u origin main
```

push 时弹窗要密码，密码处填 Personal Access Token（同上，Contents 勾 Read and write）。

## 方式三：我用 gh 设备码登录（需你在浏览器输一次 8 位码）

我运行 `gh auth login --web`，得到一个一次性码，你在浏览器登录 GitHub 并输入，之后我接管建仓库与推送。刚才那个码是 `2416-A642`，已过期，需要重新生成。

---

## 建议的仓库设置（三种方式通用）

- **Description**：`把 AI 腔稿子改成第一人称口述稿，按九道闸预测腾讯朱雀检测分数（附 19 篇实测样本）`
- **Topics**：`ai-detection` `chinese-writing` `prompt-engineering` `doubao-skill` `zhique`
- **Issues**：打开，README 里已写明"最欢迎的贡献是一条实测记录"
- **Release**：首个版本 `v8.1`，正文用 README 里那张四组数据表

## 开源前已处理的事

- 删掉 `references/one_shot_playbook.md.bak`、所有 `__pycache__`
- 加了 MIT LICENSE、.gitignore、CONTRIBUTING.md
- 脚本已确认纯标准库、无绝对路径，`python3 -m py_compile` 全通过
- README 里公开了 1 处已知误判（MoviePy 篇实测 78.25%，脚本判 40–70 档），没有藏