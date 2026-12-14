# Working Backwards

用 Amazon 的 Working Backwards（逆向工作法）引導討論：先寫新聞稿（客戶、標題、痛點），再問 FAQ，最後才往回推出計畫。全程一次只問一題，每個答案都記錄在目前專案 `specs/` 的同一份 SPEC。需要改程式碼或 repo 時，交給 `mattpocock-skills:ask-matt` 沿用同一份 SPEC。

技能本體只有一份：[skills/working-backwards/SKILL.md](skills/working-backwards/SKILL.md)。

## 需求

- Claude Code（目前不支援 Codex）。
- 已安裝 `mattpocock-skills` 外掛：紀錄由其中的 `spec-governance` 管理。
- Python 3.9 以上。

## 安裝

下載或 clone 整個 repo，保留 `working-backwards/` 底下的 `scripts/` 與 `skills/`。

- **Windows：** 雙擊 **Install Working Backwards.cmd**。
- **Linux 桌面：** 雙擊 **Install Working Backwards.desktop**（必要時先設為可執行並允許啟動）。
- **終端機：** 在 repo 根目錄執行：

```sh
sh "working-backwards/Install Working Backwards.sh" install
```

安裝程式會做兩件事：

| 項目 | 位置 |
| --- | --- |
| 技能 | `~/.claude/skills/working-backwards/` |
| 每則訊息的提醒 hook | `~/.claude/settings.json` 的 `hooks.UserPromptSubmit` |
| 保留的版本與安裝紀錄 | `~/.working-backwards/` |

hook 只會印出一段英文提醒：每次新的討論開始時，先問你要用 working-backwards 還是 ask-matt。安裝程式只增刪自己這一個 hook，不讀、不改、不刪你的其他 hook（包括你自己加的 ask-matt 提醒）。`settings.json` 不是合法 JSON 時，安裝程式會停止，不做任何變更。

## 版本、切換與解除安裝

在 repo 根目錄執行（Windows 把 `python3` 換成 `py -3`）：

```sh
python3 working-backwards/scripts/install.py list
python3 working-backwards/scripts/install.py switch 0.1.0
python3 working-backwards/scripts/install.py rollback
python3 working-backwards/scripts/install.py uninstall
```

- `uninstall` 移除技能與 hook，保留 `~/.working-backwards/` 裡的版本，之後可以再 `switch`。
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
