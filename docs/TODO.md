# 待決定事項

需要決定或有衝突的地方先照下面的做法處理，沒有改動其他行為。已經確認的項目在最後的「已確認」。

## 照片

1. **逐張審核照片**：`py tools/photo_review.py --serve` 開啟 `docs/photo_review.html`（1,300 張，標紅 221 張，標紅的優先看；例如客家粄條有兩張是頒獎活動、麻辣鍋有飲料和人像、蔥花捲有一張是龍蝦堡）。勾選標錯的照片後按「匯出排除清單」寫入 `data/photo_exclude.txt`，再執行 `py tools/import_dataset.py apply --unknown-per-class 3 --rebuild-index` 和 `py tools/fetch_photos.py --per-dish 5 --clip --rebuild-index`，然後重跑 `py evaluate.py --compare-models --sweep --chat --report eval_report.md`，報告會自動加上排除前後的比較。目前 `data/photo_exclude.txt` 不存在，還沒有排除任何照片。
2. **docs/photo_review.html 已經在 git 裡**：這次加進 `.gitignore`，但它在 58ef0fc 已經被 commit，`.gitignore` 對已追蹤的檔案沒有作用。要停止追蹤請自己執行 `git rm --cached docs/photo_review.html`（檔案會留在電腦上）。
3. **照片仍不足 5 張的菜**：46 道只有 1～4 張，13 道沒有照片，清單在 `docs/coverage_report.md`。這次執行 `py tools/fetch_photos.py --per-dish 5 --clip --search-tries 3 --max-minutes 30`，第一道還缺照片的菜（苦瓜排骨湯）Commons 搜尋就問 3 次都「太忙」，依指示直接停下來，新增 0 張。之後可以換個時段再執行同一個指令，或自己拍放進 `web/images/own/<食譜 id>/`。
4. **首頁輪播**：仍只用 Wikimedia 或自己拍的照片，沒有放資料集照片。
5. **預覽模式的主照片**：沒有 CLIP 時，只有資料集照片的菜用匯入順序的第一張當主照片（例如潤餅第一張拍到的是小孩），完整版會改用最接近平均照片向量的那張。審核時排除這類照片最穩定。

## 模型與拒答

6. **「無法確定」門檻（重新建議，config.json 沒有改）**：現在照片辨識同時用門檻和未收錄類別候選（`data/unknown_labels.json`）。chinese-clip 維持 0.77 時，已知料理誤拒率 16.6%（門檻 10.3%＋候選誤認 6.3%）、未知食物拒答率 60%。若要讓誤拒合計約 10%，門檻改成 **0.72**（掃描值 0.716）：已知料理答對率 0.434、未知食物拒答率 0.578、候選名單以外的食物拒答率 0.250。不使用候選時，誤拒 10% 的門檻是 0.769，也就是目前的 0.77。
7. **未收錄類別的名稱與 margin**：已知料理被誤認成未收錄類別 12／175 張（鼎邊銼 2、糯米腸 2、炸魷魚圈 2、刀削麵、西式煎豬排、越南河粉、印度咖哩角、美式鬆餅、冰淇淋各 1），清單在 `eval_report.md`。可以改 `data/unknown_labels.json` 的名稱、加 `prompts`，或把 `margin` 調高（例如 0.01～0.02）減少誤認；改完要重跑評估。注意：這 30 類和 `eval_photos/_unknown/` 的類別相同，所以 0.578 的拒答率偏樂觀；名單以外的食物（Food-101 另外 20 類）只有 0.250。
8. **OpenAI CLIP 不適合搭配候選**：openai-clip 加入候選後有 50／175 張已知料理被誤認（味噌湯 12、日式拉麵 7…）。目前預設是 chinese-clip，所以不影響；如果改回 openai-clip，建議把 `data/unknown_labels.json` 的 `margin` 調高或清空 `labels`。
9. **查詢時間**：chinese-clip 每張照片約 150 ms、openai-clip 約 70 ms（同時有其他程式執行，僅供參考）。

## 熱量（`docs/calorie_audit.md`，只分析、沒有改）

10. **要採用哪些修正**：報告第 5 節列出 A～F 六種修正和影響的菜、熱量變化，由你和組員決定：A 補上步驟有用的油（24 道，每份約 +88 kcal，最確定）、B 份數改用熟重換算（50 道，中位數 +44 kcal，熟成率是假設值；或只改說明，把店家一份定義成生重）、C 換成正確的樣品（油蔥酥、乾魷魚等）、D 熱量當成 0 的酒類等（影響小）、E 成品樣本缺的珍珠和醬料、F 份量偏大的大腸包小腸和滷肉飯。
11. **公開參考值的引用**：10 道小吃的參考值除了小籠包（食藥署成品樣本）以外，都是營養師估算的媒體報導（2024 年），份量定義不一；豆花是同一篇文章的分項熱量相加。放進期末報告時請註明來源與日期。
12. **另一份「熱量確認」**：訊息裡附的另一版第 5 點要求輸出 `docs/calorie_check.md`（組員已修正熱量、只比較 10 道小吃）。這次照你自己寫的第 5 點做了 `docs/calorie_audit.md`，裡面第 4 節就是同樣 10 道小吃（滷肉飯、牛肉麵、蚵仔煎、雞排、珍珠奶茶、臭豆腐、小籠包、鹽酥雞、大腸包小腸、豆花）的比較表，可以直接放進期末報告；需要單獨的 `calorie_check.md` 再告訴我。
13. **熱量資料目前的版本**：git 紀錄裡最後改熱量的是 ec69341（calorie update）；之後食材克數、份數、成品樣本和 `data/nutrients.json` 都沒有變（58ef0fc 只改了照片）。報告依目前的資料計算。

## 聊天問答（C）

14. **單檔預覽分成兩個檔案**：單一 HTML 同時放首頁和聊天頁會讓程式和資料重複一份，所以 `py build_preview.py` 另外產生 `BIR_Final_Chat.html`，兩個檔案要放在同一個資料夾才能互相連結。單檔預覽照片縮成 480 px，兩個檔案各約 9.5 MB。
15. **預覽模式不能辨識照片**：預覽模式沒有 CLIP，聊天頁附上照片時回覆「需要啟動完整版才能辨識照片」（依指示）。預覽模式的文字搜尋是字詞比對，回覆會註明不是語意比對。
16. **規則判斷的限制**：意圖用規則判斷，太長或混合多個問題的句子可能判斷錯（例如同時問兩道菜）；`data/chat_cases.json` 的 32 句都判斷正確。照片辨識的說明「（台灣特色小吃）」來自食譜的份量類別（小吃、菜餚、湯麵…），蚵仔煎在資料裡屬於菜餚，所以顯示「台灣菜餚」。

## 已確認

- unknown 類別：14 列加 sushi、指定的 7 類，另補 pho、pad_thai、bibimbap、miso_soup、clam_chowder、french_fries、donuts、samosa，共 30 類，每類 3 張。
- 單檔預覽 BIR_Final_Preview.html 預設不放資料集照片。
- 排除清單：審核頁匯出 `data/photo_exclude.txt`，一個指令重新匯入並重建索引。
- 預設模型改成 chinese-clip，文字維持繁體（`chinese_clip_simplified: false`），chinese-clip 門檻 0.77（2026-12-23）。
- Wikimedia 照片（`web/images/dishes/`）不放進 `.gitignore`；`docs/photo_review.html` 放進 `.gitignore`。
- 補照片時 Wikimedia 太忙或被限速就停下來，不一直重試。

## 2026-12-25 圖片搜尋修正後待處理

- `tools/calorie_audit.py` 和 `tests/test_calorie_audit.py` 在 GitHub 上的內容全部是空位元組，無法執行，需要從原本的電腦重新上傳。
- 在有資料集照片的電腦重跑 `py evaluate.py --compare-models --sweep --chat --report eval_report.md`，並重新確認「無法確定」門檻。
- 資料集照片還要用 `py tools/photo_review.py --serve` 審核。匯出時會改寫 `data/photo_exclude.txt`，請先備份並保留現有的 Wikimedia 清單。
- 45 道菜沒有 Wikimedia 照片（其中一部分有資料集照片），只能靠菜名比對，建議優先自己拍照補上。
