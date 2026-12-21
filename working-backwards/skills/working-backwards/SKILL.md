---
name: working-backwards
description: 用 Amazon 的 Working Backwards（逆向工作法）引導討論：先寫新聞稿（客戶、標題、痛點），再問 FAQ，最後才往回推出計畫，全程一次只問一題並記錄在同一份 SPEC。每次新的討論開始時先問使用者要用 working-backwards、ask-matt 還是 doc-coauthoring；使用者選 working-backwards 時使用本技能。適用於產品、策略、決策、提案、學習與不熟悉專案的探索；簡短的事實問答不適用。需要已安裝 mattpocock-skills。
---

# Working Backwards 討論流程

從「做完之後的樣子」往回推：先確定為誰做、成功長什麼樣子、現在有多痛，再用 FAQ 逼出最難的問題，最後才決定要不要做、怎麼做。

## 規則

- **一次只問一題**。每一題都提供編號選項，使用者也可以自己寫答案。
- **每個答案都寫進同一份 SPEC**，寫完才問下一題。
- 回覆用使用者的語言。
- 簡短的事實問答直接回答，不建 SPEC，也不走本流程。
- 本技能不負責工程實作。要改程式碼或 repo 時，交給 `mattpocock-skills:ask-matt`，由它接著用同一份 SPEC。

## 紀錄方式

本技能需要已安裝 `mattpocock-skills`，並依 `mattpocock-skills:spec-governance` 的規則在目前專案的 `specs/` 建立或延續 `SPEC-####-<slug>.md`：

- 開始討論時依 spec-governance 的範本建立 SPEC（`status: working`）；同一個主題繼續討論時延續同一份 SPEC。
- 每題問之前先寫進 SPEC 的 **Pending Question**；使用者回答後，把答案寫進 **Discussion**、更新 **Decisions**，才問下一題。
- 新聞稿（客戶、標題、痛點）寫在 **Problem**。
- FAQ 的問題與答案寫在 **Discussion**。
- 往回推的計畫寫在 **Solution**。

如果 `mattpocock-skills:spec-governance` 無法使用，告訴使用者需要先安裝 `mattpocock-skills`，然後停止；不改用其他格式或位置存紀錄。

## 流程

依照以下順序進行，不跳步。

### 1. 選技能

新的討論開始時（新 session 的第一則訊息，或使用者換了新主題），先問使用者：這次要用 working-backwards、ask-matt 還是 doc-coauthoring？

1. **working-backwards**：先釐清為誰做、成功長什麼樣子，再往回推要不要做、怎麼做。
2. **ask-matt**：直接當成工程變更，從規格與實作細節開始。
3. **doc-coauthoring**：直接開始寫一份給讀者看的文件。

選 ask-matt 時，交給 `mattpocock-skills:ask-matt`；選 doc-coauthoring 時，交給 `doc-coauthoring`；兩者都讓本技能結束。選 working-backwards 時，建立 SPEC 並記下題目，繼續下一步。

### 2. 客戶

問：誰最會因為這件事受影響？依題目列出可能的客戶當選項，允許複選。

### 3. 標題

新聞稿只能有一個主要客戶。為主要候選客戶各寫一個新聞稿標題，請使用者挑出最像他想要的結果。被挑中的就是主角，其餘記為次要客戶。上一步只選了一個客戶時，改為請使用者挑出最貼切的成功樣貌。

寫進 Problem：標題與成功標準。

### 4. 痛點

問：客戶現在遇到這個問題的實際情況？選項從「常遇到、很痛」到「沒遇過、只是預防」。如果現在不痛，要在下一步的 FAQ 中追問為什麼現在要做。

### 5. FAQ

問最尖銳的問題，每次一題，至少一題，題數依情況。優先順序：

1. 新聞稿留下的漏洞（例如不痛卻要做、成本與收益不相稱）。
2. 風險與相依（其中一部分卡住會怎樣、先後順序）。
3. 怎麼衡量成功。

每個選項都寫出它的代價。

### 6. 往回推的計畫

從成功的那一刻往回推，每一步寫出「要先完成什麼」，再照時間順序列成計畫，寫進 Solution。

### 7. 交接或結束

計畫出現會改到程式碼或 repo 的步驟，或需要寫一份文件時，問使用者，不自動交接：

1. **交給 ask-matt**：交給 `mattpocock-skills:ask-matt`，沿用同一份 SPEC，從工程細節繼續。
2. **交給 doc-coauthoring 寫成文件**：交給 `doc-coauthoring`，並把已經談過的讀者（主要客戶）、目的（標題）與成功樣貌一起帶過去，doc-coauthoring 不再重問這些。
3. **先停在這裡**：SPEC 維持 working，當作待辦。
4. **繼續用 working-backwards 討論**：還有想問的 FAQ。

計畫不需要改程式碼或 repo、也不需要寫文件時，請使用者確認結論，再依 spec-governance 把 SPEC 改為 `status: confirmed`。

討論的結論是不做時，請使用者確認後把 SPEC 定稿，在 Solution 寫明「決定不做」與理由，沒有實作範圍。使用者選擇先停在這裡時，SPEC 維持 working。
