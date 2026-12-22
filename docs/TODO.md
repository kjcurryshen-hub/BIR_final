# 待決定事項

需要決定或有衝突的地方先照下面的做法處理，沒有改動其他行為。已經確認的項目在最後的「已確認」。

## 照片

1. **逐張審核照片**：`py tools/photo_review.py --serve` 開啟 `docs/photo_review.html`（1,300 張，標紅 221 張，標紅的優先看；例如客家粄條有兩張是頒獎活動、麻辣鍋有飲料和人像）。勾選標錯的照片後按「匯出排除清單」寫入 `data/photo_exclude.txt`，再執行 `py tools/import_dataset.py apply --unknown-per-class 3 --rebuild-index` 和 `py tools/fetch_photos.py --per-dish 5 --clip --rebuild-index`。目前還沒有排除任何照片；`eval_report.md` 的分數包含這些標錯的照片，排除後需要重跑評估。
2. **Wikimedia 照片要不要進 git**：補抓的 636 張存在 `web/images/dishes/<食譜 id>/`（約 36 MB），沒有放進 `.gitignore`。都是自由授權、可以散布，但會讓 repo 變大。不想 commit 的話，在 `.gitignore` 加 `web/images/dishes/*/`，組員再自己執行 `py tools/fetch_photos.py --per-dish 5 --clip`（Commons 搜尋結果可能略有不同）。
3. **照片仍不足 5 張的菜**：46 道只有 1～4 張，13 道沒有照片（紅燒牛筋、烤杏鮑菇、絲瓜蛤蜊、花生湯、夜市牛排、薑絲炒大腸、豬腳麵線、蘿蔔排骨湯、椒鹽蝦、酒釀蛋、三杯中卷、鹹豆花、白木耳湯）。Commons 搜尋一直回覆「太忙」，下載也被限速（伺服器要求等 600 秒），所以補抓先停在這裡；之後再執行 `py tools/fetch_photos.py --per-dish 5 --clip --search-tries 3` 會只補還不夠的菜。也可以自己拍放進 `web/images/own/<食譜 id>/`。清單見 `docs/coverage_report.md`。
4. **docs/photo_review.html 要不要 commit**：它引用 `data/external/` 的照片（不在 git 裡），別人打開會看到破圖；建議只在自己電腦用。
5. **首頁輪播**：仍只用 Wikimedia 或自己拍的照片，沒有放資料集照片。
6. **預覽模式的主照片**：沒有 CLIP 時，只有資料集照片的菜用匯入順序的第一張當主照片（例如潤餅第一張拍到的是小孩），完整版會改用最接近平均照片向量的那張。審核時排除這類照片最穩定。

## 模型（B）

結果見 `eval_report.md`（已知料理 175 張、未知食物 90 張，同一份測試集）：

| | openai-clip | chinese-clip（轉簡體） | chinese-clip（維持繁體） |
| --- | ---: | ---: | ---: |
| 圖片 Top-1／Top-5 | 0.331／0.571 | 0.469／0.743 | 同左 |
| 文字→食譜 P@1（只用向量） | 0.103 | 0.615 | 0.718 |
| 文字→食譜 P@1（完整系統） | 0.769 | 0.795 | 0.821 |
| 文字→照片 P@1 | 0.273 | 0.455 | 0.636 |
| 誤拒 10% 時的未知食物拒答率 | 0.211 | 0.067 | 同左 |

7. **預設模型**：`config.json` 仍是 `openai-clip`，沒有自動更改。Chinese-CLIP 認菜和文字搜尋都明顯較好，但用「最高相似度」分辨資料庫沒有的食物比較差。建議改成 `chinese-clip`，由你決定。
8. **「無法確定」門檻**：目前兩個模型都是 0.8（暫定）。門檻掃描「差距最大」的值是 openai 0.826、chinese 0.857，但這兩個值會讓三到五成的已知料理被拒答。若改用 chinese-clip，建議先設 0.78（已知料理答對率 0.434、誤拒 15%，但未知食物只拒答 8%）；想多拒答一些未知食物可用 0.805（答對率 0.406、誤拒 22%、未知拒答 26%）。兩個模型單靠一個門檻都很難好好拒答未知食物。
9. **Chinese-CLIP 的繁轉簡**：依指示文字先用 OpenCC 轉簡體，但評估顯示維持繁體反而較好（只用向量的 P@1 高 0.103，完整系統高 0.026）。要不要改成不轉簡體（`encoders.make_encoder("chinese-clip", simplified=False)`，可以在 `config.json` 加一個選項）由你決定。
10. **查詢時間**：完整評估時 openai-clip 每張照片約 230 ms、chinese-clip 約 139 ms；快速版（當時另一個程式也在執行）是 117 ms 和 197 ms。時間受同時執行的程式影響，正式比較建議在沒有其他工作時重跑。

## 聊天問答（C）

11. **單檔預覽分成兩個檔案**：單一 HTML 同時放首頁和聊天頁會讓程式和資料重複一份，所以 `py build_preview.py` 另外產生 `BIR_Final_Chat.html`，兩個檔案要放在同一個資料夾才能互相連結。單檔預覽照片縮成 480 px，兩個檔案各約 9.5 MB。
12. **預覽模式不能辨識照片**：預覽模式沒有 CLIP，聊天頁附上照片時回覆「需要啟動完整版才能辨識照片」（依指示）。預覽模式的文字搜尋是字詞比對，回覆會註明不是語意比對。
13. **規則判斷的限制**：意圖用規則判斷，太長或混合多個問題的句子可能判斷錯（例如同時問兩道菜）；`data/chat_cases.json` 的 32 句都判斷正確。照片辨識的說明「（台灣特色小吃）」來自食譜的份量類別（小吃、菜餚、湯麵…），蚵仔煎在資料裡屬於菜餚，所以顯示「台灣菜餚」。

## 已確認

- unknown 類別：14 列加 sushi、指定的 7 類，另補 pho、pad_thai、bibimbap、miso_soup、clam_chowder、french_fries、donuts、samosa，共 30 類，每類 3 張。
- 單檔預覽 BIR_Final_Preview.html 預設不放資料集照片。
- 排除清單：審核頁匯出 `data/photo_exclude.txt`，一個指令重新匯入並重建索引。
