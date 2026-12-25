# 2026-12-25：圖片搜尋修正（放錯的照片、相似料理、外國食物）

- 索引照片：逐張看過 GitHub 上的 685 張 Wikimedia 照片，166 張放錯或不是成品（例如雪花冰放成雪花晶體、豬腳放成紅楠樹、獅子頭放成蛾、牛肉捲餅放成雞肉酪梨墨西哥捲餅和壽司捲），從 `data/catalog.json` 移除並列在 `data/photo_exclude.txt`（每行附原因）。另外 9 張移到正確的菜（奶茶裡的珍珠奶茶、水煎包裡的生煎包、剉冰裡的雪花冰等）。圖檔本身沒有刪。資料集照片（`data/external/`）不在 GitHub，這次沒有檢查。
- `retrieval.py`：圖片搜尋、圖文搜尋與聊天頁的照片辨識，除了照片對照片，再加上照片對「一張<菜名>的照片」（`config.json` 的 `photo_name_weight`，chinese-clip 3.0、openai-clip 0）。沒有照片的菜現在也能被找到。「無法確定」門檻仍然只看最像的照片相似度，數值沒改。`catalog.json` 可用 `photo_prompt` 換掉容易誤會的菜名（獅子頭、棺材板、鍋貼、仙草）。
- `data/unknown_labels.json`：加入 19 類常被認成台灣菜的外國食物（墨西哥捲餅、塔可、墨西哥起司薄餅原本多半被認成牛肉捲餅），用 `similar_to` 標出像哪道菜。`evaluate.py` 的 HOLDOUT_CLASSES 因此把 tacos、spaghetti_bolognese 換成 ravioli、scallops，和舊報告的「未列入候選」數字不能直接比較。
- `eval_report.md` 還是修改前的結果，需要在有 `data/external/` 和 `eval_photos/` 的電腦重跑。

- 測試（只用 GitHub 上有的 Wikimedia 照片，沒有資料集照片）：

| 測試 | 修改前 | 修改後 |
| --- | ---: | ---: |
| UEC FOOD 256 的 45 種菜 540 張，第 1 名正確 | 0.204 | 0.496 |
| 同上，正確答案在前 3 名 | 0.350 | 0.722 |
| 墨西哥捲餅 40 張（Food-101），判斷為資料庫沒有 | 0.125 | 0.700 |
| 墨西哥塔可 40 張，判斷為資料庫沒有 | 0.050 | 0.950 |
| 墨西哥起司薄餅 40 張，判斷為資料庫沒有 | 0.175 | 0.875 |
| 台灣菜照片被誤判成外國食物（UEC 540 張） | 0.076 | 0.070 |

  `photo_name_weight` 用索引照片（每次排除自己）決定；四道菜的 `photo_prompt` 是看過這份測試結果後才加的，所以修改後的數字略偏樂觀（加之前是 0.467／0.702）。UEC 照片裁切過，有些很模糊。
# 2026-12-23：預設改用 Chinese-CLIP（繁體文字）、資料庫沒有的食物改成直接說明

- `config.json`：`model` 改成 `chinese-clip`；新增 `chinese_clip_simplified: false`（Chinese-CLIP 的文字維持繁體，評估時繁體的文字檢索比轉簡體好）；chinese-clip 的「無法確定」門檻改成 0.77。`encoders.make_encoder` 沒有指定時讀這個設定，`encoders.DEFAULT_CONFIG` 和 `config.json` 一致。
- 新增 `data/unknown_labels.json`：`data/dataset_mapping.csv` 裡 `role=unknown` 的 30 類食物（中文名稱可自己改，例如熱狗堡、日式拉麵、西式牛排、日式握壽司）。照片辨識時，照片和「一張某某的照片」比對（資料庫每道菜一句，加上這 30 類），最像的一句是這些類別就回答「這看起來像＿＿，不是資料庫裡的台灣小吃」，並列出照片最接近的 3 道台灣菜當參考。聊天頁（`chat.py`，「為什麼這樣判斷？」會說明比對分數）和首頁的圖片搜尋（`web/app.js`，沿用原本的條件標籤列顯示，版面和樣式沒改）都套用；這些類別不會出現在食譜搜尋結果。候選句子的向量和食譜向量一起快取在 `.clip-index/`。
- `evaluate.py`：每個模型新增「未收錄類別候選加入前後」一節；另用 Food-101 另外 20 類（披薩、漢堡等，不在候選名單，取自 `data/external/raw/food101/`）測試沒列入候選的食物；門檻掃描的建議改成「已知料理誤拒率約 10%」，只用已知料理照片決定（`eval_photos/_unknown/` 只拿來算拒答率）；模型比較表加上「加候選、誤拒合計 10% 時的未知拒答率」；報告最後存數字摘要，照片排除清單改變後重跑會自動加上「排除標錯照片前後的比較」。報告改成先寫檔再印出，主控台無法顯示的符號印成問號。
- 結果（Chinese-CLIP 繁體，已知料理 175 張、未知食物 90 張）：門檻 0.77 時，加入前已知料理答對率 0.446、誤拒率 0.103、未知食物拒答率 0.067；加入後 0.423、0.166、0.600。誤拒都壓在約 10% 時，未知食物拒答率從 0.067 提高到 0.578（門檻 0.716），候選名單以外的食物從 0.067 提高到 0.250。OpenAI CLIP 加入候選後誤認太多已知料理（175 張中 50 張），不建議搭配使用。
- `data/photo_exclude.txt` 目前不存在，這次沒有排除照片。`docs/photo_review.html` 加進 `.gitignore`。

# 2026-12-23：補照片被限速或太忙時停下來

- `tools/fetch_photos.py`：Commons API 問了 `--search-tries` 次還是太忙、或下載被限速（HTTP 429／503）時，整個執行停下來並保留已下載的照片，不再等待重試；加 `--wait-when-limited` 才照 Retry-After 等待。這次執行 `--per-dish 5 --clip --search-tries 3 --max-minutes 30`，第一道還缺照片的菜就遇到「太忙」，新增 0 張。
- `tools/coverage_report.py`：列出還缺照片的菜（有照片但不到 5 張 46 道、還沒有照片 13 道）；修正「不到 5 張」清單誤列照片已夠、但其他條件不齊的菜。

# 2026-12-23：熱量檢查報告（只分析，沒有改熱量）

- 新增 `tools/calorie_audit.py` 與 `data/calorie_references.json`，產生 `docs/calorie_audit.md`：每份熱量最低的 20 道菜（每樣食材每份克數、食藥署樣品、每 100 g 熱量），檢查熱量當成 0 的食材、生重與熟重、漏掉的油和醬汁、份數、對應錯誤的樣品，和 10 道常見小吃的公開數字比較，並列出每種修正會影響哪些菜、熱量大概變多少。工具只讀資料，熱量計算與資料都沒有改。

# 2026-12-22：聊天問答頁

- 新增聊天問答頁 `web/chat.html`、`web/chat.js`、`web/chat.css`（沿用 `styles.css` 的顏色變數和字體）：左側深綠底的品牌、「新對話」、最近對話（存 localStorage，讀寫都包 try/catch，空間不夠時刪最舊的對話），右側最寬 820px 的對話區（使用者訊息靠右深綠氣泡，系統回覆靠左加圓形品牌圖示），底部輸入框可附加照片（按鈕、拖曳、Ctrl+V 貼上），Enter 送出、Shift+Enter 換行，上方 2～4 個依上一則回覆變化的建議追問。第一次進來顯示歡迎訊息和 4 個範例。首頁頂部加「聊天問答」連結（只新增一條 `.nav-link` 樣式，原有樣式沒改）；首頁支援 `#recipe=<id>` 直接開啟詳情視窗，讓聊天頁的「看食譜」使用。
- 新增 `chat.py`（規則判斷意圖，不用語言模型）與 `POST /api/chat`：輸入 `message`、`photo`、`context`，輸出 `intent`、`interpreted`、`reply`、`cards`、`suggestions`、`context`。意圖：照片辨識（Top-5，最高相似度低於門檻時「無法確定」並列候選）、冰箱推薦、條件搜尋、問某道菜（營養、做法、食材、介紹）、追問（大份／小份、幾人份、只要 30 分鐘內、不要炸的、熱量再低一點、不限時間／拿掉「…」、為什麼是這道、附近哪裡吃、第二個呢），其他用語意比對。回覆都是固定句型，數字都來自資料庫或檢索分數；沒有結果時找出拿掉後結果最多的條件並建議放寬；「為什麼是這道？」拆解排名分數（語意相似、菜名與食材加分、條件、冰箱食材覆蓋、照片相似度與門檻）。份量小份 ×0.7、中份 ×1.0、大份 ×1.3，只改一份重量；「附近哪裡吃」連到 Google 地圖搜尋，城市預設台南。
- `retrieval.py` 新增 `recognize()`（照片 Top-5、是否無法確定、最像的那張照片），`search()` 可以直接傳入條件（追問時合併上一輪的條件）。
- 預覽模式：`web/chat-engine.js` 用同樣的規則在瀏覽器端回答（文字搜尋用 `web/conditions.js`、`web/preview-search.js`），照片顯示「需要啟動完整版才能辨識照片」。`py build_preview.py` 另外產生 `BIR_Final_Chat.html`，和 `BIR_Final_Preview.html` 互相連結；單檔預覽的料理照片縮成最長邊 480 px 嵌入（兩個檔案各約 9.5 MB），檔案不會因為照片變多而過大。
- 修正條件解析：「冰箱有雞肉和高麗菜，熱量不要太高」原本把「熱量不」也當成冰箱食材、「我家裡有豆腐和蔥，30分鐘內」把「30分鐘內」當成食材。現在先把其他條件的字遮掉再讀食材（`conditions.py` 與 `web/conditions.js` 同步修改）。
- 新增 `data/chat_cases.json`（32 句，含 13 句追問，寫好預期意圖、條件、菜名、份量等）、`py evaluate.py --chat`（意圖正確率），以及 `tests/test_chat.py`（意圖判斷、追問條件合併、無結果回覆、照片回覆、份量與地圖連結、API 回傳格式、頁面互相連結；有 Node.js 時比對 JS 與 Python 的判斷結果）。

# 2026-12-22：Chinese-CLIP 比較組與評估

- 新增 `encoders.py`：`openai-clip`（原本的 OpenAI CLIP ViT-B/32 影像編碼器＋多語文字編碼器，預設，行為不變）與 `chinese-clip`（`OFA-Sys/chinese-clip-vit-base-patch16`，transformers 的 ChineseCLIPModel／ChineseCLIPProcessor，圖文同一模型；文字先用 OpenCC 繁轉簡，畫面仍顯示繁體）。兩者都提供 `encode_images`、`encode_texts`，輸出 L2 正規化向量，只用預訓練權重推論。transformers 4.57 的 `get_text_features` 讀不到這個模型的 pooler（會變成 None），改成和模型 forward 一樣取 [CLS] 再投影。
- 新增 `config.json`（`model`、各模型的「無法確定」門檻 `uncertain_threshold`），`py app.py --model`、`py evaluate.py --model` 可以暫時指定。向量索引快取檔名加上模型名稱（`.clip-index/<模型>-<指紋>.npz`），換模型自動重建，同一模型的舊快取會刪掉；同一個影像模型（Chinese-CLIP 繁體／簡體文字）共用照片向量。`requirements.txt` 加 `opencc-python-reimplemented`。
- `evaluate.py` 改寫：主要圖片指標只用 `eval_photos/` 的獨立照片（另列各資料集與 `own_` 開頭的照片）；指標為 Top-1/3/5、P@1、MRR、nDCG@3、未知食物拒答率、已知料理誤拒率與平均查詢時間；舊的資料增強結果改名 sanity check 保留。新增 `--compare-models`（同一份測試集比較 openai-clip 與 chinese-clip，chinese-clip 另比較繁體與簡體文字；模型下載或載入失敗就跳過並記在報告）、`--sweep`（掃描「無法確定」門檻的答對率與拒答率）、`--limit-per-dish`（快速版）、`--chat`。每個實驗都寫查詢數量；不會自動改預設模型，建議寫在報告最後。
- 新增 `tests/test_encoders.py`（假的 Chinese-CLIP 與 OpenCC：繁轉簡、正規化、兩個模型共用介面、快取檔名與重建、無法確定、評估指標、門檻掃描、模型失敗時跳過、不改 config.json）。
- 重新產生 `eval_report.md`（`py evaluate.py --compare-models --sweep --chat`；已知料理 175 張、未知食物 90 張、文字與圖文查詢 52 句、聊天測試句 32 句）。圖片 Top-1：openai-clip 0.331、chinese-clip 0.469；文字→食譜 P@1（只用向量）：0.103、0.615（繁體文字 0.718）；完整系統：0.769、0.795（繁體 0.821）；誤拒 10% 時的未知食物拒答率：0.211、0.067。預設模型沒有更改。

# 2026-12-22：照片審核頁與 Wikimedia 補照片

- 新增 `tools/photo_review.py`：產生 `docs/photo_review.html`，列出每道菜的資料集照片（索引、測試、未知食物）和 Wikimedia 照片，每張顯示和自己菜名的 CLIP 相似度（預設 Chinese-CLIP），每道菜由低到高排列，可疑的標紅。勾選後「匯出排除清單」：`--serve` 開的頁面直接寫入 `data/photo_exclude.txt`，直接開檔案時下載。
- `tools/import_dataset.py apply` 讀 `data/photo_exclude.txt`：被排除的照片從索引和測試集移除，用同一道菜沒用到的照片補足張數，其他照片的分配不變（每張照片的順序改由種子和檔名決定，排除一張不會打亂其他照片）。新增 `--rebuild-index`（匯入後重建搜尋索引）。`data/external/imported.json` 記錄每個輸出檔對應的原始照片。
- `tools/fetch_photos.py` 改寫：`--per-dish N` 替沒有資料集照片的菜補到至少 N 張 Wikimedia 照片；候選來自 `data/photo_manifest.json`、該菜的 Commons 分類，以及用中英文菜名搜尋 Commons（搜尋太忙時略過）；`--clip` 多抓一倍候選，用 CLIP 和菜名的相似度挑最好的；一個 Commons 檔案只給一道菜用；作者與授權寫進 `catalog.json` 的 `photos`（`source_type: "wikimedia"`）；被排除的照片會刪除並補抓；完成後產生審核頁。`--reject` 改成把主照片加進排除清單。
- `tools/coverage_report.py` 另外統計「至少 3 張照片」的完整料理數，和 5 張的標準比較，`--output` 存成 `docs/coverage_report.md`。
- 本次補抓 636 張 Wikimedia 照片（約 36 MB，174 道菜有 Wikimedia 照片）：完整料理（照片 ≥ 5）從 35 道增加到 152 道，放寬成 ≥ 3 張時 165 道；仍有 46 道只有 1～4 張、13 道沒有照片（Commons 搜尋一直回覆太忙，或 Commons 上沒有合適的照片）。`--search-tries`、`--max-minutes` 可以調整重試次數和執行時間；Wikimedia 限制同時下載，所以一次只下載一張，並依伺服器要求的時間等待。
- 產生 `docs/photo_review.html`：1,300 張照片，標紅 221 張。
- `data/catalog.json` 改用暫存檔再取代的方式寫入，中斷時不會留下寫一半的檔案。
- 新增 `tests/test_photo_review.py`（審核頁排序、標紅、已排除的照片、匯出寫檔、Commons 回傳解析、分類比對、排除後補抓）；`tests/test_datasets.py` 加排除清單的測試。

# 2026-12-22：資料集照片匯入

- 新增 `tools/download_datasets.py`：下載 `treeleaves30760/tw-dataset-2024` 的 `foods/` 類別（39 類 × 50 張）與 `ethz/food101` 的 validation split（101 類 × 250 張），存到 `data/external/raw/<資料集>/<類別>/`，並把每個類別的張數寫進 `docs/dataset_inventory.md`。tw-dataset-2024 需要登入 Hugging Face 並接受條件，沒有權限時印出操作步驟並繼續下載另一個資料集；Food-101 以串流讀取，不在 Hugging Face 快取多存一份。已下載的檔案會跳過。
- 新增 `tools/import_dataset.py map`：用菜名、英文名、別名、描述詞猜每個類別對應的食譜，產生 `data/dataset_mapping.csv`（`dataset, dataset_class, image_count, recipe_id, recipe_title, role, note`）與 `data/recipe_ids.csv`。只有名稱完全相同（含 Food-101 類別的中文名）才自動填 `recipe_id` 與 `role=dish`；不確定的列留空，`note` 列出候選與理由。不會新增食譜；重新執行會保留已填好的列。
- `data/dataset_mapping.csv` 依確認結果填好：鹹酥雞 → 鹽酥雞；煎餃、gyoza → 鍋貼（和 tw 鍋貼照片比對後外觀接近）；sushi 改 unknown（多為日式握壽司）；spring_rolls 維持炸春捲（抽 30 張，越式生春捲 6 張）；unknown 只留 30 類，其餘 Food-101 類別改 skip。結果：dish 41 類（35 道菜）、unknown 30 類、skip 69 類。
- 新增 `tools/import_dataset.py apply`：imagehash 感知雜湊去重（也和 `web/images/` 現有照片比對，同一張照片出現在不同菜的類別時兩邊都不用）；每道菜挑 `--index-per-dish`（預設 10）張進索引、`--eval-per-dish`（預設 5）張進 `eval_photos/<recipe_id>/`，張數不夠時依規則調整；unknown 每類挑 `--unknown-per-class`（預設 5）張進 `eval_photos/_unknown/`；固定隨機種子（`--seed`，預設 2026）；照片轉 WebP、最長邊 720 px，索引照片存到 `data/external/<資料集>/<recipe_id>/`；輸出 `docs/import_report.md`。本次用 `--unknown-per-class 3`：索引 350 張（35 道菜）、測試 175 張、未知食物 90 張，去除重複 63 張。
- `data/catalog.json`：Wikimedia 照片的 `photo_source` 加上 `source_type: "wikimedia"`、`dataset: null`；35 道菜新增 `photos`（`source_type: "dataset"`、`dataset`、`dataset_class`、`license`、`url`）。
- `catalog.py`：每道菜整理出 `photos`（只列存在的檔案，`wikimedia`／`own` 在前、`dataset` 在後），主照片優先用 Wikimedia 或自己拍的（`web/images/own/<recipe_id>/`），沒有才用資料集照片。`app.py` 從 `data/external/` 提供資料集照片（支援中文檔名）；完整版會把只有資料集照片的菜改用「最接近該菜平均照片向量」的那張當主照片。
- `retrieval.py`：每張照片都建索引。圖片搜尋與「文字→照片」取每道菜最像的一張；「外觀相似」用每道菜照片向量的平均。快取檔改存每張照片的向量。
- 詳情頁：主照片是資料集照片時，在菜名下方標示「照片來源：<資料集>（學術使用）」，來源說明也改寫資料集名稱與授權。首頁輪播仍只用 Wikimedia 或自己拍的照片。預覽模式的圖片搜尋也比對每道菜的所有照片。
- `build_preview.py`：單檔預覽預設不嵌入資料集照片，加 `--with-dataset-photos` 才嵌入。
- 新增 `tools/coverage_report.py`：分來源統計照片數，以及「完整料理」（照片 ≥ 5、食材克數齊全、營養對應齊全）的數量。匯入後完整料理 35 道。
- 新增 `.gitignore`（`data/external/`、`eval_photos/`、`__pycache__/`、`.clip-index/`）與 `requirements-datasets.txt`（`huggingface_hub`、`datasets`、`imagehash`）。
- README 的指令改用 `py`，新增「資料集照片（下載、對應與匯入）」。
- 新增 `tests/test_datasets.py`（類別猜測、CSV、去重、索引／測試分配、重新匯入、catalog 紀錄）與 `tests/test_photos.py`（主照片選擇、單檔預覽、多照片索引、中文檔名照片、完整度統計），都不需網路與模型。

# V3.1 更新內容（資料修正）

- **棉花糖**：原本把軟糖（marshmallow）的食材和照片，配上棉花糖機的步驟。改用下廚房「棉花糖機棉花糖」食譜，食材只有砂糖，一支以 30 g 計，約 116 kcal；照片換成棉花糖機的照片，也不再用食藥署的「棉花糖」樣本（含蛋白質，是軟糖）。
- **換掉選錯的來源**：18 道（燒仙草、草仔粿、棉花糖、蛋餅、豆花、鵝肉、仙草、麻糬、擂茶、滷味、米苔目、烏龍茶、花生麻糬、肉羹湯、烤鴨、鹹豆漿、甘蔗汁、湯圓）。例如豆花原本用到千層蛋糕的食譜，烏龍茶原本用到黃桃飲料。
- **步驟**：208 道的步驟依來源食譜的食材重寫，不再出現食材表沒有的主要材料；描述也一併更新。
- **份數**：28 道的份數改成與店家一份的重量一致，例如茶葉蛋一份是 1 顆，不是 3–4 顆。
- **用量換算錯誤**：大腸麵線（3 茶匙柴魚粉被算成 1500 g）、蚵仔麵線、佛跳牆、月餅、水煎包、花枝丸、醉雞、三杯中卷。
- **營養樣本**：虱目魚、鮭魚、鯧魚、鮑魚、海參、蒟蒻絲、冬瓜等改用對應的食藥署樣本。
- `catalog.py` 會讀 `data/photo_state.json`，所以用 `fetch_photos.py` 下載過的照片，在換新的 `catalog.json` 後仍會顯示。
- 新增 `tests/test_data.py`，單元測試共 20 項；HTTP 測試的查詢改成「紅燒牛肉麵」，因為測試用的假編碼器只看字元，會把短的「牛肉捲餅」排到前面（真實 CLIP 查「牛肉麵」第一名仍是紅燒牛肉麵）。

每份熱量變動較大的料理：

| 料理 | 修正前 kcal | 修正後 kcal |
| --- | ---: | ---: |
| 杏仁豆腐 | 255 | 312 |
| 佛跳牆 | 460 | 372 |
| 燒仙草 | 275 | 310 |
| 草仔粿 | 561 | 241 |
| 玉米濃湯 | 228 | 258 |
| 棉花糖 | 99 | 116 |
| 醉雞 | 371 | 421 |
| 炸春捲 | 550 | 367 |
| 鵝肉 | 370 | 570 |
| 擂茶 | 578 | 179 |
| 滷味 | 424 | 337 |
| 花枝丸 | 571 | 297 |
| 米苔目 | 591 | 384 |
| 大腸麵線 | 399 | 438 |
| 虱目魚粥 | 263 | 331 |
| 虱目魚湯 | 218 | 573 |
| 烏龍茶 | 252 | 0 |
| 蚵仔麵線 | 564 | 315 |
| 花生麻糬 | 240 | 273 |
| 肉羹湯 | 221 | 291 |
| 烤鴨 | 436 | 571 |
| 鹹豆漿 | 148 | 413 |
| 蔥花捲 | 806 | 538 |
| 海鮮粥 | 309 | 396 |
| 潤餅 | 363 | 302 |
| 地瓜葉 | 129 | 220 |
| 湯圓 | 165 | 390 |
| 三杯中卷 | 639 | 426 |

# V3 更新內容

## 資料：6 道 → 211 道，每道都有公開來源

- 每道菜的食材與用量換算自一筆公開食譜：愛料理（HF 資料集 `AWeirdDev/zh-tw-recipes-sm`、`kevin20694569/icook-llama3`，附 icook.tw 原網址）34 道，下廚房食譜語料庫（`xzm1999/XiaChuFang_Recipe_Corpus`，以資料集＋食譜名＋匿名作者編號引用）179 道。完整清單在 `docs/DATA_SOURCES.md`。
- 食譜詳情新增「來源食譜」連結、份量換算與調整說明（`source`、`portion_rule`、`adjustments`），每項食材滑鼠移上去可看原食譜寫法與營養對應樣品，估計值標 ≈。
- 料理步驟為自行撰寫，未轉載原文；標示「版權所有、不得轉載」的食譜一律排除。

## 熱量：改用店家份量

- 一份重量依類別取店家常見份量（飲料 700 mL、飯麵主食 450 g、小吃 220 g…），油炸料理計入 12% 吸油，原食譜只寫配料的飯麵補上一碗主食。
- 食藥署有市售成品樣本的 44 道菜（蚵仔煎、珍珠奶茶、肉粽…）改用「成品樣本 × 店家一份重量」，食材加總值仍顯示在詳情頁。
- 例：蚵仔煎 295 → 538 kcal、珍珠奶茶 227 → 658 kcal。原 6 道的修正前後對照見 `docs/DATA_SOURCES.md`。

## 照片

- 49 道有照片（原本 6 道＋人工逐張確認過的 43 張 Wikimedia Commons 照片）。其餘顯示佔位圖，不參與圖片搜尋與外觀相似。
- `tools/fetch_photos.py`：在自己電腦上從 `data/photo_manifest.json` 下載其餘料理的 CC 授權照片，`--clip` 用 CLIP 從候選中挑最像的一張，下載後產生 `photo_review.html` 讓你逐張確認，用 `--reject <id>` 換下一張。

## 檢索與條件

- 菜名加分只給「最具體的菜名」：查「滷肉飯」時，滷肉飯優先於別名含「滷肉」的滷五花肉。
- 條件類別新增點心、甜點、鴨肉、羊肉、炸物；「吃素／不吃肉」改用食譜的「素食」標籤判斷。
- 冰箱模式的排序加入「用到幾樣冰箱食材」，胡椒、醋、米酒、番茄醬等調味料不算缺少的食材。
- `data/eval_queries.json` 擴充到 54 題（含英文、描述型與文字找照片），單元測試 17 項。

# V2 更新內容

## 功能（對應作業加分項目）

- **自然語言條件篩選**（加分 1）：`conditions.py` 從查詢解析製作時間、熱量、高蛋白、人數、要／不要的類別、素食，篩掉不符合的料理。條件字詞送進 CLIP 前會先移除。
- **冰箱食材推薦**（加分 3）：「冰箱有…」會依已有食材比例排序，並列出還缺的食材。
- **可解釋檢索**（加分 4）：API 由只回傳 `ids` 改為回傳每筆結果的分數與訊號（語意相似度、照片相似度、命中菜名與食材、RRF 兩邊名次、條件是否符合）。
- **外觀相似料理**（加分 2）：食譜詳情列出 CLIP 圖片向量最接近的 3 道菜。
- 食譜新增 `tags` 欄位（海鮮、豬肉、飯、飲料…），讓條件篩選有結構化資料可用。

## 評估與測試

- `evaluate.py`：P@1、R@3、MRR、nDCG@3，以及文字加分、條件篩選、RRF 權重的消融實驗；支援資料增強與自己的照片（`eval_photos/`）。
- `tests/`：16 項單元測試，以假編碼器取代 CLIP，不需下載模型；並確認 Python 與 JS 兩份條件規則結果一致。
- `TESTING.md`：手動測試清單與該準備的測試照片。

## 介面

- 首頁輪播所有料理照片、標題流光、數字跳動。
- 搜尋模式滑動指示條、即時顯示「偵測到條件」、搜尋中骨架卡片與照片掃描線動畫、支援 Ctrl+V 貼上照片。
- 結果卡片：名次徽章（第一名發光）、相對分數條、彩色理由標籤、滑鼠 3D 傾斜與光澤。
- 食譜詳情：熱量來源圓餅圖、每日參考值長條、依查詢人數自動換算份量。
- 「夜市模式」深色主題（霓虹燈串、燈籠搖晃），會記住選擇。
- 尊重系統「減少動態效果」設定。
