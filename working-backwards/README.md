# Working Backwards

使用者不會選、看不懂，或不懂這個領域時，換個方式問，讓他答得出來。有兩種用途：

- **中途卡住一題**：ask-matt 或其他技能問到一半，說「不會選」、「看不懂」，或「用 working-backwards 問我這一題」。它只換方式問這一題，推出答案並說明理由，你同意後回到原本的下一題。ask-matt 要靠技能描述自己想到換用，不保證每次都會；沒有換時，直接說要用 working-backwards 就好。
- **不懂該怎麼選**：用 Amazon 的 Working Backwards（逆向工作法）做出 SPEC。先把整段對話拆成幾個問題，再依序寫新聞稿（客戶、標題、痛點）、問 FAQ，最後往回推出計畫。只問你答得出來的事，專業的選擇由 AI 決定，交接前列成一張表給你確認；要花錢、有風險或之後很難改的，會當場問你。

全程一次只問一題。中途卡住的一題記在目前的 SPEC；第二種用途拆出的每個問題記在目前專案 `specs/` 裡自己的 SPEC。需要改程式碼或 repo 時，交給 `mattpocock-skills:ask-matt` 沿用那個問題的 SPEC；需要寫文件時，交給 `doc-coauthoring`。

技能本體只有一份：[skills/working-backwards/SKILL.md](skills/working-backwards/SKILL.md)。

## 需求

- Claude Code（目前不支援 Codex）。
- 已安裝 `mattpocock-skills` 外掛：紀錄由其中的 `spec-governance` 管理。
- Python 3.11 以上。

## 安裝

下載或 clone 整個 repo，保留 `working-backwards/` 底下的 `scripts/` 與 `skills/`，以及 repo 根目錄的 `discussion-picker-hook/`。

- **Windows：** 雙擊 **Install Working Backwards.cmd**。
- **Linux 桌面：** 雙擊 **Install Working Backwards.desktop**（必要時先設為可執行並允許啟動）。
- **終端機：** 在 repo 根目錄執行：

```sh
sh "working-backwards/Install Working Backwards.sh" install
```

安裝程式會做這些事：

| 項目 | 位置 |
| --- | --- |
| 技能 | `~/.claude/skills/working-backwards/` |
| 保留的版本與安裝紀錄 | `~/.working-backwards/` |

安裝程式本身不寫 hook。0.1.0 版寫入的 working-backwards 提醒 hook 會在安裝、切換或解除安裝時移除，其他 hook 不動。`settings.json` 不是合法 JSON 時，安裝程式會停止，不做任何變更。

裝完後，安裝程式會檢查 repo 根目錄的 `discussion-picker-hook/` 是否已安裝。它是每則訊息的提醒：工程請求先用 ask-matt，新的討論先問要用 working-backwards、ask-matt 還是 doc-coauthoring。沒裝的話會問你要不要裝，用的是同一份內容裡的 discussion-picker-hook，不另外下載；沒有人可以回答時只印一行提示。不管你回答什麼，working-backwards 都已安裝完成。

## 版本、切換與解除安裝

在 repo 根目錄執行（Windows 把 `python3` 換成 `py -3`）：

```sh
python3 working-backwards/scripts/install.py list
python3 working-backwards/scripts/install.py switch 0.1.0
python3 working-backwards/scripts/install.py rollback
python3 working-backwards/scripts/install.py uninstall
```

- `uninstall` 移除技能與 0.1.0 版的舊 hook，保留 `~/.working-backwards/` 裡的版本，之後可以再 `switch`。
- 你改過的技能檔案會被保留：安裝程式發現內容被修改時會停止。
- `--version MAJOR.MINOR.PATCH` 或 `--version latest` 會從 GitHub 的 `working-backwards@版本` tag 下載；`--source PATH` 使用本機套件；`--home PATH` 改用其他家目錄（測試用）。

## 發佈

本套件登記在根目錄的 `release-packages.json`，有自己的 changesets、`CHANGELOG.md`、Version PR 分支 `plugin-release/working-backwards`、發佈分支 `working-backwards-release` 與 `working-backwards@X.Y.Z` tag。發佈內容只有技能、安裝程式與啟動器，不含外掛 manifest，也不登記到 marketplace。

```sh
python working-backwards/scripts/release.py check
python working-backwards/scripts/release.py assemble
python working-backwards/scripts/release.py validate
```

改動技能或安裝程式時，在 `.changeset/` 加一份 changeset 並更新 `release-intent.json`。
