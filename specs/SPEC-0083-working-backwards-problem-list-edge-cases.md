---
spec_id: SPEC-0083
title: working-backwards 問題清單的三種少見情況
status: working
---

# working-backwards 問題清單的三種少見情況

## Problem

SPEC-0082 讓 working-backwards 先把整段對話拆成問題，再逐題討論。SPEC-0082 第三次 code-review 找到三種它沒規定的情況，使用者決定另開本 SPEC 討論（SPEC-0082 Out of Scope）：

1. 一開始只有一個問題，後來加入問題時（第 2 步插進清單，或第 8 步「繼續討論」新增問題），SPEC 要不要改成多個問題的寫法（Problem 列問題清單、每個問題在 Problem、Discussion、Solution 各有小節）。
2. 新問題被判為「無關、算新主題」、回第 1 步重問技能時，目前這份 SPEC 與正在談的問題怎麼處理。
3. 第 8 步有些問題要交接、有些只要確認結論或決定不做時，同一份 SPEC 的狀態。

已查證的事實（依 SPEC-0082 交付後的 `working-backwards/skills/working-backwards/SKILL.md`）：

- 「紀錄方式」：拆出多個問題時，Problem 先列出問題清單與順序，每個問題在 Problem、Discussion、Solution 各有小節，小節開頭用粗體「**問題 1：……**」。只有一個問題時沒有清單與小節。
- 第 2 步：和清單中問題有關（同一個產品或系統、同一批客戶、互相依賴）就插進清單；無關的算新主題，回第 1 步重問技能；判斷不出來時問使用者一題。沒有寫目前 SPEC 怎麼處理。
- 第 8 步：計畫不需要改程式碼或 repo、也不需要寫文件時，使用者確認結論後 SPEC 改為 `confirmed`；結論是不做時把 SPEC 定稿並在 Solution 寫「決定不做」；部分問題先停時，先停的問題移到 Out of Scope，SPEC 只留要交接的問題。沒有寫「交接」與「只確認結論」或「不做」混在一起時的狀態。
- spec-governance：一份 SPEC 只有一個 status；交給 ask-matt 時沿用同一份 SPEC，ask-matt 要等 SPEC `confirmed` 並收到開始執行才改程式碼。

## Solution

待討論。

## Decisions

| ID | Decision |
|---|---|
| DEC-000 | 尚無決定。 |

## Discussion

尚無。

## Pending Question

### Q-001: 一開始只有一個問題，後來加入問題時，SPEC 要怎麼改？

- **Options:**
  1. 加入第二個問題時，把 SPEC 改成多個問題的寫法：Problem 補上問題清單，原本的內容整理成「**問題 1**」的小節，新問題成為「**問題 2**」；在回覆用一行告知已改寫。代價：要搬動已寫好的內容。
  2. 原本的內容不動，只在後面加上「**問題 2**」的小節，並在 Problem 開頭補一份清單。代價：問題 1 沒有小節標示，前後寫法不一致。
  3. 不改寫，新問題另開一份 SPEC。代價：和 DEC-001（SPEC-0082）「全部記在同一份 SPEC」不一致。

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | 三種情況各有明確規則寫進 working-backwards 的 SKILL.md。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | SKILL.md 對三種情況各有一段規則，並有對應測試 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` | 交付後填寫 |

## Out of Scope

- 不改 SPEC-0082 已決定的規則（DEC-001～014）。

## Revision History

- 2026-12-22: 依 SPEC-0082 第三次 code-review 與使用者決定建立，記錄三種情況與已查證事實，提出 Q-001。
