# GitHub 公开仓库与 Zenodo 持久 DOI 操作指南

> 本地仓库已完全就绪：分支 `main`，3 个提交，87 个跟踪文件，工作区干净。
> 路径：`...\new-chat-6\hcc-ecology-reproducible`。
> 公开推送与 Zenodo 归档必须使用你本人的账号登录，助手无法代替完成账号授权。下面给出可直接照做的步骤；你回来后也可以让我通过浏览器接管协助执行。

## 一、为什么必须公开 + 生成 DOI

主流期刊在投稿时即要求分析代码有可访问的版本库链接和持久标识符（DOI）。本地仓库或仅本地打包的 zip 不满足"可访问、可追溯、可引用"的要求；Zenodo 会为某个固定版本（release）生成不可变 DOI，与 GitHub 的持续更新解耦，便于审稿人核验与后续引用。

## 二、方案 A：纯 git + Git Credential Manager（当前环境已具备，推荐）

### 1. 在 GitHub 网页创建空仓库
- 登录 https://github.com → 右上角 `+` → `New repository`。
- 名称建议 `hcc-ecology-reproducible`；选择 **Public**。
- **不要**勾选 "Add a README"、.gitignore 或 license（本地已有，避免冲突）→ `Create repository`。
- 记下仓库地址，形如 `https://github.com/<你的用户名>/hcc-ecology-reproducible`。

### 2. 关联远程并推送（在 PowerShell 执行）
将 `<USER>` 替换为你的 GitHub 用户名：

```powershell
$repo = "C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible"
git -C $repo remote add origin "https://github.com/<USER>/hcc-ecology-reproducible.git"
git -C $repo push -u origin main
```

- 首次推送时系统已配置的 Git Credential Manager 会弹出浏览器窗口，登录 GitHub 并授权即可；凭据会被安全保存，之后推送无需再登录。
- 成功后刷新 GitHub 页面即可看到全部代码、表格与提交历史。

> 若 `remote add` 提示已存在，用 `git -C $repo remote set-url origin "<新地址>"` 覆盖。

## 三、方案 B：GitHub CLI（gh）一键完成（可选）

本次 `gh` 的静默安装未成功，如需要可改用交互方式安装：`winget install --id GitHub.cli`（在弹出的安装界面按提示完成），随后：

```powershell
gh auth login          # 按提示选择 GitHub.com → HTTPS → 浏览器登录
gh repo create hcc-ecology-reproducible --public --source $repo --push
```

## 四、在 Zenodo 生成持久 DOI

1. 访问 https://zenodo.org ，用 **GitHub 账号登录（Log in with GitHub）**，首次按提示授权 Zenodo 访问。
2. 登录后进入 https://zenodo.org/account/settings/github/ ，会列出你的 GitHub 仓库；找到 `hcc-ecology-reproducible`，把右侧开关 **打开（On）**。
3. 回到 GitHub 该仓库 → `Releases` → `Draft a new release`：
   - `Choose a tag` 输入 `v0.2.0` → `Create new tag`；标题可填 `v0.2.0 analysis archive`；发布（`Publish release`）。
4. Zenodo 监测到该 release 后会自动归档，几分钟内生成一条记录，页面顶部显示 **DOI**，形如 `10.5281/zenodo.XXXXXXX`。
5. 之后每次新建 release，Zenodo 都会生成该版本 DOI；同时 Zenodo 会提供一个"概念 DOI"（concept DOI）指向所有版本，可在文中引用概念 DOI。

## 五、把 DOI 回填到仓库与手稿

1. `CITATION.cff`：将 `10.5281/ZENODO-PLACEHOLDER` 替换为真实 DOI，并把 `repository-code` 的 `your-org` 替换为真实路径。
2. `README.md` 的 Citation 部分写入真实链接。
3. 手稿 **Data availability**：把 "the DOI being minted and inserted before submission" 改为真实 DOI 与 GitHub URL。
4. 提交并推送：`git -C $repo add -A`；`git -C $repo commit -m "Add public repository and Zenodo DOI"`；`git -C $repo push`。

## 六、不使用 GitHub 的替代方案（不推荐）

若暂不建 GitHub 仓库，可登录 Zenodo 后直接 `New Upload` 上传仓库 zip 归档，同样能生成 DOI，但缺少在线版本浏览、issue 与版本化能力，审稿体验不如 GitHub + Zenodo 组合。

## 七、合规提醒

- 仓库只包含代码、小型衍生表、provenance 与文档；大体积原始数据通过下载脚本按需获取，未纳入 git。
- 受控的 CLCA 原始数据**不得**上传公开仓库，仅以 accession 与受控访问说明引用。
- 确认仓库内不含任何未公开的患者个人信息、机构内部文件或令牌（token）；推送前检查 `.gitignore` 已生效。
