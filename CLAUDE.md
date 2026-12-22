# 專案規則

## 執行環境
- 這台電腦用 py 啟動 Python（Python 3.10.11），所有指令和說明都用 py，不要用 python。程式要相容 Python 3.10。

## 全域規則
- 不要執行 git add / commit / push / merge / checkout / reset，只能用 git status、git diff 查看，我自己 commit。
- 程式碼註解、文件、報告裡不要出現 Claude、AI 生成、Co-Authored-By 等字樣。
- Python 註解用 # 逐行寫，不要用三引號 docstring 寫函式或類別說明。
- 不要 fine-tune 任何模型，只用預訓練權重推論。
- 不要修改熱量和營養的計算邏輯。
- 原本的首頁、搜尋、結果、詳情頁的版面和樣式都不要改。
- 每完成一部分都要跑 python -m unittest discover -s tests -t .，全部通過才繼續；新功能要補測試（用假編碼器，不下載模型）。
  - 這台電腦實際執行：`py -m unittest discover -s tests -t .`
- 有衝突或需要我決定的，先不改，記到 docs/TODO.md。
- CHANGES.md 的新段落標題用日期加內容（例如「2026-12-22：資料集照片匯入、聊天問答頁」），不要用版本號。
