# discussion-picker-hook

在 Claude Code 的 `~/.claude/settings.json` 寫入一個 `UserPromptSubmit` hook。每則訊息送出時，它提醒 Claude 兩件事：

1. 每則工程請求先呼叫 `mattpocock-skills:ask-matt`，並遵循它的 SPEC 流程。
2. 每次新的討論開始時，先問使用者要用 working-backwards、ask-matt 還是 doc-coauthoring。

只支援 Claude Code，不支援 Codex。

## 安裝

working-backwards、doc-coauthoring 和 governed-engineering-skills 的安裝程式裝完後，會檢查這個 hook。已經裝了就印出 `discussion-picker-hook is already installed:` 和設定檔路徑；沒裝的話會問你要不要裝；你同意，就用同一份內容裡的本套件安裝，不另外下載。沒有人可以回答時（例如自動化腳本），只印一行提示。

也可以從 repo 直接執行：

```sh
python discussion-picker-hook/scripts/install.py install
python discussion-picker-hook/scripts/install.py status
python discussion-picker-hook/scripts/install.py uninstall
```

## 行為

- 只寫入一個 hook；重複安裝不會重複寫入，也不動其他設定與其他 hook。
- 安裝時，會自動移除內容與已知版本完全相同的舊 ask-matt 提醒 hook，並告訴你移除了哪一個。內容不同的 hook 不動。
- 移除時只刪掉本套件寫入的 hook。
- 設定檔不是有效的 JSON 時，停止並保留原檔。
