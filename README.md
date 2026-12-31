# 台灣小吃圖鑑

Biomedical Information Retrieval 期末專案初版。使用和前面 Lab 相同的本機操作方式，從 `app.py` 啟動，再用瀏覽器開啟搜尋頁。這是獨立專案，內含 200 道台灣料理與小吃，每道都換算自公開食譜資料集，並附來源連結（清單見 `docs/DATA_SOURCES.md`）。

## 下載、安裝與啟動

第一次照順序做 1 到 5；之後每次使用只要第 4 步，更新專案看「更新到最新版」。以下指令用 Windows 的 `py` 啟動 Python；macOS／Linux 沒有 `py`，把指令開頭的 `py` 換成 `python3`。

### 1. 先準備

- Python 3.10 以上（64 位元）和 Git。用 `py --version`、`git --version` 確認。
- 記憶體 8 GB 以上，硬碟留 10 GB（模型、套件和資料集照片）。不需要顯示卡。
- 示範用的電腦請在前一天用穩定的網路做完第 1 到 5 步。

### 2. 下載專案

```bash
git clone https://github.com/kjcurryshen-hub/BIR_final.git
cd BIR_final
```

之後的指令都要在這個資料夾裡執行（看得到 `app.py` 的那一層）。出現 `can't open file 'app.py'` 就是資料夾不對，先用 `cd` 進到專案資料夾。

### 3. 安裝套件

```bash
py -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
py -m pip install -r requirements.txt
```

已經安裝支援 CUDA 的 PyTorch 時跳過第一行，程式會自動使用顯示卡。

### 4. 啟動網站

```bash
py app.py
```

看到「台灣小吃圖鑑已啟動」後，用瀏覽器開 `http://127.0.0.1:8765`，右上角要顯示「CLIP 已啟動」。頁面最上方可以切換「小吃圖鑑」「算這一餐」「找店家」；在執行的視窗按 `Ctrl+C` 結束。

第一次啟動會從 Hugging Face 下載約 2.4 GB 的模型（兩個大小的 Chinese-CLIP 和一個中文文字模型），啟動後在背景再下載切開便當照片用的模型（156 MB）。之後不用再下載。網路較慢時可以先用 `py app.py --model chinese-clip`，只要約 0.8 GB。

| 情況 | 指令 |
| --- | --- |
| 8765 已經被占用 | `py app.py --port 8766` |
| 用手機拍照直接搜尋 | `py app.py --lan`，手機開畫面上印出的網址（見下面說明） |
| 電腦太慢 | `py app.py --model chinese-clip` |
| 只看介面、不下載模型 | `py app.py --preview`，或直接打開 `BIR_Final_Preview.html` |

手機要和電腦連同一個 Wi-Fi，選「圖片搜尋」就能拍照上傳。Windows 防火牆第一次會詢問，要按「允許」。學校的無線網路可能不讓裝置互相連線，這時改用手機開熱點給電腦連。不加 `--lan` 時只有這台電腦能開。

### 5. 加入資料集照片（建議做，辨識會比較準）

資料集照片只能自己下載，不能放進 git。沒有這一步網站也能用，只是少約 1,000 張比對照片。

1. 到 [tw-dataset-2024](https://huggingface.co/datasets/treeleaves30760/tw-dataset-2024) 登入 Hugging Face，按「Agree and access repository」。
2. 到 [Hugging Face 的 token 頁面](https://huggingface.co/settings/tokens) 建立一個 Read token。
3. 執行下面的指令，`login()` 會請你貼上 token：

```bash
py -m pip install -r requirements-datasets.txt
py -c "from huggingface_hub import login; login()"
py tools/download_datasets.py          # 下載約 1.6 GB，中斷後重新執行會接著下載
py tools/import_dataset.py apply       # 挑出照片，放進 data/external/ 和 eval_photos/
```

再啟動 `py app.py` 就會用到這些照片。第一次會重算向量，沒有顯示卡時每張約 1 秒，之後直接使用。

### 更新到最新版

```bash
git pull
py -m pip install -r requirements.txt
py tools/download_datasets.py          # 有做過第 5 步才需要這兩行：補上新增的照片，修正測試照片
py tools/import_dataset.py extra
py app.py
```

`git pull` 說 `data/catalog.json` 或 `docs/import_report.md` 會被覆蓋時，是以前匯入照片時改到的。自己沒有編輯過這兩個檔案的話，先執行 `git restore data/catalog.json docs/import_report.md` 再拉一次。

### 確認安裝正確

```bash
py -m unittest discover -s tests -t .
```

最後一行是 `OK` 就代表程式正常（約一分鐘，不需要模型）。

## 模型設定

使用的模型由 `config.json` 的 `model` 決定，也可以用 `--model` 暫時指定：

```bash
py app.py --model chinese-clip-mix    # 預設：下面兩個大小的 Chinese-CLIP 合併使用（0.3 × 小、0.7 × 大）
py app.py --model chinese-clip        # 小：OFA-Sys/chinese-clip-vit-base-patch16（約 720 MB，辨識較快）
py app.py --model chinese-clip-large  # 大：OFA-Sys/chinese-clip-vit-large-patch14（約 1.6 GB）
py app.py --model openai-clip         # 比較用：OpenAI CLIP ViT-B/32 影像編碼器＋多語文字編碼器（原本的模型）
```

`config.json`：

| 設定 | 目前值 | 說明 |
| --- | --- | --- |
| `model` | `chinese-clip-mix` | 預設模型 |
| `text_model` | `bge-small-zh` | 文字搜尋時和 CLIP 一起用的中文文字模型（BAAI/bge-small-zh-v1.5，約 90 MB），只比對查詢和食譜文字；設成 `""` 就只用 CLIP |
| `chinese_clip_simplified` | `false` | Chinese-CLIP 的文字維持繁體；`true` 會先用 OpenCC 轉成簡體再編碼（模型以簡體資料訓練，但評估時繁體的文字檢索較好）。畫面都顯示繁體 |
| `photo_center_weight` | 三種 Chinese-CLIP 0.5、`openai-clip` 0 | 圖片搜尋除了整張照片，也看中間的一半（寬高各取一半），兩邊的分數依這個權重平均。菜在畫面裡很小的時候比較找得到；設 0 只看整張，辨識時間約少一半 |
| `photo_name_weight` | 三種 Chinese-CLIP 3.0、`openai-clip` 0 | 圖片搜尋除了比對照片，也比對「一張<菜名>的照片」：分數＝最像的照片相似度＋權重 ×（這道菜的菜名相似度－所有菜裡最高的菜名相似度）。0 就是只比照片。沒有照片的菜也能靠菜名被找到 |
| `uncertain_threshold` | `chinese-clip-mix` 0.7、`chinese-clip` 和 `chinese-clip-large` 0.72、`openai-clip` 0.8 | 「無法確定」門檻：照片和每道菜最像的照片相似度都低於門檻時，只列出候選，不直接回答 |

所有模型都只用預訓練權重推論，沒有 fine-tune。向量索引存在 `.clip-index/<模型>-<指紋>.npz`，換模型或資料變動時自動重建。

### 資料庫沒有的食物（未收錄類別）

`data/unknown_labels.json` 列出 288 種資料庫沒有的食物（各國常見食物，以及沒收錄的台灣小吃，中文名稱可以自己改），例如熱狗堡、日式拉麵、墨西哥捲餅、筒仔米糕。照片辨識時，會把照片和「一張某某的照片」比對：資料庫的每道菜一句，加上這 290 種各一句（或 `prompts` 裡自己寫的句子）。所有相似度換成比例後，如果未收錄的食物合計超過 `min_share`（預設 0.7），而且最像的一句也是未收錄的食物，就回答「這看起來像熱狗堡，不是資料庫裡的台灣小吃」，並列出照片最接近的 3 道台灣菜當參考，不會硬配成台灣菜。聊天頁和首頁的圖片搜尋都會這樣回答；這些類別只用來拒答，不會出現在食譜搜尋結果裡。用合計比例判斷，所以名單上沒有的外國食物也有機會被認出來。`min_share` 調高會少誤拒台灣菜，也會少認出外國食物；和索引裡同一張的照片不會被拒答。

## 檢查介面

直接在瀏覽器開啟另外附上的 `BIR_Final_Preview.html`（「算這一餐」是 `BIR_Final_Chat.html`，「找店家」是 `BIR_Final_Places.html`，三個檔要放同一個資料夾），或用 `py app.py --preview` 啟動本機預覽。此模式用文字比對與圖片顏色、構圖特徵排序，聊天問答的文字問題也在瀏覽器端回答，照片辨識需要啟動完整版。重新匯出三個獨立 HTML 可執行 `py build_preview.py`。

| 操作 | 可以試的輸入 |
| --- | --- |
| 文字找食譜 | 選「食譜內容」，輸入「雞肉、白飯、醬油」 |
| 文字找照片 | 選「料理照片」，輸入「外皮酥脆、裡面有蚵仔和雞蛋」 |
| 圖片找食譜 | 上傳 JPG、PNG 或 WebP，也可用內建範例照片測試流程 |
| 圖文找食譜 | 選「圖文搜尋」，輸入「蚵仔、雞蛋」，再加上蚵仔煎照片 |
| 看食譜與營養 | 點開結果，看熱量來源圓餅圖、每日參考值與外觀相似的料理 |
| 條件篩選 | 輸入「兩個人吃、含有海鮮，不超過 30 分鐘」，搜尋框下方會即時顯示偵測到的條件 |
| 冰箱食材推薦 | 輸入「冰箱有雞蛋、番茄和蔥」，結果依已有食材比例排序並列出還缺的食材 |
| 便當算熱量 | 頂部導覽列「算這一餐」：附上便當照片後送出，會切出每樣菜、估出各自和總共的熱量 |
| 聊天問答 | 頂部導覽列「算這一餐」：輸入「冰箱有雞肉和高麗菜，熱量不要太高」，再追問「只要 30 分鐘內」「為什麼是這道？」「第二個呢」「附近哪裡吃」 |

完整的測試清單與預期結果見 `TESTING.md`。

## 補齊料理照片（Wikimedia Commons）

沒有資料集照片的菜，從 Wikimedia Commons 補照片（Commons 只收自由授權的檔案，作者與授權會寫進 `catalog.json`，詳情頁會顯示）：

```bash
py tools/fetch_photos.py --per-dish 5 --clip    # 每道菜補到至少 5 張；--clip 多抓一倍候選，用 CLIP 和菜名的相似度挑最像的
py tools/fetch_photos.py --only stinky-tofu     # 只處理指定的菜
```

候選照片來自 `data/photo_manifest.json`、該菜在 Commons 的分類，以及用中英文菜名搜尋 Commons 的結果。Commons 常回覆「太忙」：每個請求最多問 `--search-tries` 次（預設 2），還是太忙、或下載時被限速（HTTP 429／503），就停下來並保留已下載的照片，不會一直重試；之後再執行一次會從還不夠的菜繼續，已經夠的菜會跳過。要照伺服器要求的秒數等待後重試，加 `--wait-when-limited`。`--max-minutes 30` 可限制最多執行幾分鐘。還缺照片的菜列在 `docs/coverage_report.md`（`py tools/coverage_report.py --output docs/coverage_report.md`）。照片存成 `web/images/dishes/<食譜 id>/<雜湊>.webp`（最長邊 720 px）。完成後會產生審核頁 `docs/photo_review.html`。

### 加入其他來源的照片

```bash
py tools/add_photos.py 資料夾 --dry-run    # 先看會加入哪些、略過哪些
py tools/add_photos.py 資料夾              # 加入 web/images/dishes/ 和 data/catalog.json
py tools/save_vectors.py                   # 加完照片後更新 data/photo_vectors.npz，組員第一次啟動才不用重算
```

資料夾裡放照片和 `photos.csv`（欄位 `recipe_id, file, source_type, source_file, url, credit, license, license_url`，自己拍的只要前兩欄和 `source_type=own`）。每張照片都要先看過、確定是那道菜。和網站或測試照片重複、小於 240 px、禁止修改（ND）、在排除或停用清單裡的照片會自動略過並列出原因。目前用這個方式加入的來源：Wikimedia Commons、Openverse 找到的 Flickr 照片、Open Images（Flickr 的 CC BY 照片）、政府開放資料（交通部觀光署、農業部）。

### 照片審核與排除清單

```bash
py tools/photo_review.py --serve    # 產生 docs/photo_review.html 並在 http://127.0.0.1:8770/ 開啟
```

審核頁列出每道菜的資料集照片（索引和測試都有，也包含未知食物的測試照片）和 Wikimedia 照片，每張顯示它和自己菜名的 CLIP 相似度（預設用 Chinese-CLIP，因為菜名是中文）。每道菜由低到高排列，相似度低於全部照片第 15 百分位、或比同一道菜的中位數低 0.05 以上的照片標紅。勾選標錯的照片後按「匯出排除清單」：用 `--serve` 開的頁面會直接寫入 `data/photo_exclude.txt`；直接開檔案時會下載 `photo_exclude.txt`，請放到 `data/`。之後執行：

```bash
py tools/import_dataset.py apply --rebuild-index                         # 資料集照片：重新匯入並重建索引
py tools/fetch_photos.py --per-dish 5 --clip --rebuild-index             # Wikimedia 照片：刪除排除的並補抓
```

被排除的照片會從索引和測試集移除，並用同一道菜的其他照片補足張數；其他照片維持原本的分配（索引照片不會跑到測試集，反之亦然）。`data/photo_exclude.txt` 每行一張照片：`dataset/<資料集>/<類別>/<檔名>` 或 `wikimedia/<食譜 id>/<Commons 檔名>`，`#` 之後是註解。

### 停用不確定的照片

```bash
py tools/photo_quality.py                      # 算每張照片的三個分數，寫 data/photo_quarantine.txt 和 docs/photo_quality.md（要有模型套件）
py tools/photo_quality.py --report             # 只重寫報告，停用清單不變
py tools/photo_review.py --serve --no-build    # 開啟現有的審核頁，不用模型
```

`data/photo_quarantine.txt` 每行一張停用的照片和原因，網站、索引和預覽版都不使用這些照片，但檔案沒有刪除。照片的排名不在前 5、和菜名或同一道菜其他照片的相似度在最低 10%，或看圖不正確（`data/photo_visual_check.csv`），就會停用。在審核頁勾「只看停用的照片」，把正確的照片取消勾選「停用」，按「儲存停用清單」，再重新啟動 `py app.py`；加回的照片會記成 `# 加回：`，之後重跑檢查也不會再停用。

## 資料集照片（下載、對應與匯入）

公開食物照片資料集用來補充料理照片和測試照片。照片不放進 git（`data/external/` 在 `.gitignore`），每位組員自己下載（步驟見「加入資料集照片」）。所有指令：

```bash
py tools/download_datasets.py                         # 四個資料集都下載，並寫 docs/dataset_inventory.md
py tools/download_datasets.py --only food101          # 只下載其中一個（tw-dataset-2024、food101、uec-food256、isia-food500）
py tools/import_dataset.py map                        # 產生 data/dataset_mapping.csv 與 data/recipe_ids.csv
py tools/import_dataset.py apply                      # 依 data/dataset_mapping.csv 匯入照片
py tools/import_dataset.py extra                      # 已經匯入過的電腦：補 data/photo_extra.txt 新列的照片，修正測試照片
py tools/coverage_report.py                           # 各來源照片數與「完整料理」數量
```

`data/dataset_mapping.csv` 已經確認好，組員不用執行 `map`。隨機種子固定（預設 `--seed 2026`），同樣的下載內容會挑出同樣的照片；`data/catalog.json` 已記錄這些照片，沒有匯入的電腦只是不顯示，不會出錯。

| 資料集 | 取用範圍 | 說明 |
| --- | --- | --- |
| [treeleaves30760/tw-dataset-2024](https://huggingface.co/datasets/treeleaves30760/tw-dataset-2024) | `foods/` 類別（39 類 × 50 張，約 250 MB） | 需要先登入 Hugging Face，在資料集頁面按「Agree and access repository」接受條件；沒有權限時程式會印出這些步驟。照片來自 Flickr，僅限學術、非商業使用。 |
| [ethz/food101](https://huggingface.co/datasets/ethz/food101) | validation split（101 類 × 250 張，約 1.3 GB） | 以串流方式讀取，不會在 Hugging Face 快取多存一份。 |
| [UEC-Food256](https://huggingface.co/datasets/hieupth/uec256_384)（電氣通信大學） | 只讀 `data/photo_extra.txt` 列出的照片（約 20 MB） | 限非商業研究使用。 |
| [ISIA Food-500](https://huggingface.co/datasets/advancedcv/isiafoodcap_all)（中科院計算所） | 只讀 `data/photo_extra.txt` 列出的照片（要讀幾百 MB） | 官方網頁沒有寫明授權條款，只在本機做非商業的學術用途，不轉散布。 |

`data/eval_labels.txt` 列出標籤錯誤的測試照片（逐張看過）：看得出是資料庫裡另一道菜的改放到那道菜，其他的不用來測試。

`data/photo_extra.txt` 列出另外加進索引的照片（tw-dataset-2024、UEC-Food256、ISIA Food-500），每一張都看過兩次，確定是那道菜才列入；`apply` 和 `extra` 都會加入這些照片，也不會用到測試照片。

照片存成 `data/external/raw/<資料集>/<類別>/`，已經下載過的檔案會跳過，中斷後重新執行即可。`docs/dataset_inventory.md` 列出每個類別的張數（`--inventory` 只重寫這份清單）。

`map` 依菜名、英文名、別名與描述詞猜每個類別對應哪道食譜，寫進 `data/dataset_mapping.csv`（欄位 `dataset, dataset_class, image_count, recipe_id, recipe_title, role, note`，Excel 可直接開）：

- `role=dish`：我們的食譜（`recipe_id` 填食譜 id，`recipe_title` 會自動帶出中文菜名方便檢查）
- `role=unknown`：資料庫沒有的食物（例如 pizza），用來測試「無法確定」
- `role=skip`：不是單一道菜或不適合（例如景點、夜市全景）

只有名稱完全相同時才會自動填入；不確定的列 `recipe_id` 和 `role` 留空，`note` 寫可能的候選與理由，請對照 `data/recipe_ids.csv` 填寫。不會自動新增食譜。再次執行 `map` 會保留已填好的列，只補新的類別；`map --reset` 全部重新猜。

`apply` 只在 CSV 每一列都填好時執行，步驟如下：

1. 用 imagehash 的感知雜湊（pHash，相差 ≤ 6 位元視為同一張）去重，也和 `web/images/` 現有的 Wikimedia 照片比對；同一張照片出現在不同菜的類別時兩邊都不用。
2. `role=dish`：每道菜挑 `--index-per-dish` 張（預設 10）進索引、另挑 `--eval-per-dish` 張（預設 5）進 `eval_photos/<recipe_id>/`，兩邊不重複；同一道菜有多個來源時輪流挑。總數不夠時：≥ 6 張就索引 5 張、其餘進測試；< 6 張就全部進索引，並列在報告。
3. `role=unknown`：每類挑 `--unknown-per-class` 張（預設 3）進 `eval_photos/_unknown/`。
4. 照片轉成 WebP、最長邊 720 px；索引照片存到 `data/external/<資料集>/<recipe_id>/`，並寫進 `data/catalog.json` 該食譜的 `photos`（`source_type=dataset`、`dataset`、`license`）。
5. 輸出 `docs/import_report.md`：每道菜各來源的索引與測試張數、未知食物的類別、沒有任何照片的菜。

重新執行 `apply` 會先刪掉上一次匯入的檔案（清單在 `data/external/imported.json`），不會動到 `data/external/raw/` 和 `eval_photos/` 裡 `own_` 開頭的照片。

照片的 `source_type` 有六種：`wikimedia`、`openverse`、`openimages`、`opendata`（政府開放資料）、`own`（自己拍的，放在 `web/images/own/<recipe_id>/`）、`dataset`。前五種放在專案裡，`dataset` 只在下載過資料集的電腦顯示。詳情頁主照片優先用前五種，沒有才用資料集照片，並標示「照片來源：<資料集>（學術使用）」。所有照片都會參與圖片搜尋（每道菜取最像的一張）和「外觀相似」（每道菜照片向量的平均）。`py build_preview.py` 產生的單檔預覽預設不嵌入資料集照片，要嵌入請加 `--with-dataset-photos`。

## 算這一餐

在「算這一餐」上傳照片或打菜名，右邊的單子會加總整餐的熱量、蛋白質、脂肪和碳水，並和成人一天 2000 kcal 的參考值比較。

| 想做的事 | 可以這樣說或這樣按 |
| --- | --- |
| 打字記錄 | 「我吃了滷肉飯和兩碗貢丸湯」「再加一杯大份珍珠奶茶」 |
| 用照片記錄 | 附上照片，打「加到這一餐」 |
| 便當、自助餐 | 附上照片直接送出，看起來有好幾樣菜時會自動切開；也可以按「便當：每樣菜分開算」。每一樣都可以改菜名、份量或刪除，漏掉的從清單補上，再按「全部加到這一餐」 |
| 桌上有好幾碗不同的料理 | 附上照片後按「自己框出每道菜」，一道畫一個框，每個框分開辨識 |
| 用相機拍 | 按「開相機」，把碗或盤子放進圓框，筷子或湯匙放在旁邊一起拍 |
| 記錄一整天 | 加好這一餐後選早餐、午餐或晚餐，按「記到今天」；「今天」分頁有還可以吃多少和最近 7 天 |
| 沒有照片的便當 | 「便當裡有白飯、排骨、滷蛋和高麗菜」「我吃了雞腿便當」 |
| 認錯了 | 「不是貢丸湯，是魚丸湯」 |
| 改份量、刪除 | 在單子上改小份／中份／大份、份數，或說「拿掉珍珠奶茶」「清空這一餐」 |

每道菜的數字就是詳情頁的「每人份預估營養」乘上份量（小 0.7、中 1、大 1.3）和份數，沒有另外的算法（「Gemini 估計」的食物例外，見下一節）。照片只能認出是哪道菜，不能量出實際重量，所以份量要自己調。說「五顆水餃」時會先當成一份，並在回覆裡說明。

### 用 Gemini 看照片（`vision.py`，選用）

設定 `GEMINI_API_KEY` 後，「算這一餐」的照片會先傳給 Google 的 Gemini：認出照片裡每一樣食物、份量是小中大、有幾份，不限於清單裡的菜。只用現成的模型，沒有訓練。

1. 到 https://aistudio.google.com/apikey 用 Google 帳號登入，建立 API 金鑰（有免費額度，不用綁信用卡）。
2. 在同一個命令提示字元視窗輸入：

```bat
set GEMINI_API_KEY=你的金鑰
py app.py
```

啟動時顯示「算這一餐的照片：傳給 Gemini」就是成功了。金鑰不要寫進程式或上傳到 GitHub。預設模型是 `gemini-3.5-flash-lite`，要換別的可以設定 `GEMINI_MODEL`。

- **熱量怎麼來**：Gemini 只負責認菜和份量大小。圖鑑的 200 道菜和 53 樣便當菜，營養用原本的資料計算；不在裡面的食物（例如披薩）才用 Gemini 估的數字，頁面上標示「Gemini 估計」。
- **連不上、額度用完或沒有金鑰**：自動改用下面的 SAM 2.1 和 CLIP，回覆開頭會說明原因。
- **份量怎麼判斷**：照片裡有筷子、湯匙、叉子、硬幣或卡片時，Gemini 先用它估碗盤大小，再判斷小份、中份、大份。菜占照片不到 15% 時會提醒靠近一點。
- **「只認一道菜」**：不經過 Gemini，用 CLIP 和圖鑑的照片比對。
- **隱私**：照片會離開這台電腦。免費額度的內容可能被 Google 用來改進產品，請不要上傳拍到臉或個人資料的照片；頁面上也有提醒。
- **限制**：份量是看照片估的，沒有秤重；準確率還沒有用標好答案的照片測過。

### 便當怎麼切開來算（`plates.py`）

1. **先看是不是便當**：照片和 45 張便當照片、「便當」這類文字的相似度，減掉和 200 道菜的照片、菜名的相似度，差距夠大才切開。判斷錯時按「只認一道菜」或「這是便當，分開算每樣菜」。
2. **切開**：SAM 2.1（Meta 的 Segment Anything，最小的版本 `facebook/sam2.1-hiera-tiny`）在照片上點 144 個點，每個點畫出它所在的那一塊，去掉重複、太小和太大的區塊。
3. **認出每一塊**：Chinese-CLIP 比對每一塊和 53 樣便當菜的名稱（`data/side_dishes.json`），再加上和 45 張便當照片裡已經標好的 983 個區塊（`data/plate_regions.npz`）的相似度。背景（桌面、餐盒、筷子）也有自己的名稱，認成背景的區塊不算。兩個模型都只用預訓練權重。
4. **放大重描邊緣**：把有菜的範圍放大，每一塊再讓 SAM 描一次，去掉碎點、把邊緣弄平滑。拍得比較遠時差別最明顯。
5. **補上漏掉的菜**：青菜、酸菜這種沒有清楚邊界的菜，只點一個點切不出來。所以另外用許多小視窗看過一遍：認得出是菜、但還沒有被任何一塊蓋到的位置，把相鄰的幾個點一起交給 SAM 切一次，再認一次，夠確定才列出來。
6. **估份量和熱量**：每樣菜先用便當裡常見的一份（公克數寫在 `data/side_dishes.json`），占照片裡食物面積的比例明顯比平常小或大時，改成小份或大份；蛋算顆數。熱量＝公克數 × 食藥署每 100 g 的數字，或用圖鑑裡同一道食譜的營養按重量換算，再加總。便當照片看不到飯時先算一份白飯，並在回覆裡說明。

沒有顯示卡時，一張約 25 到 45 秒，看電腦速度。準確率在 `eval_report.md` 的「便當和餐盤」（`py evaluate.py --plate`）。限制：

- 只認得清單裡的 53 樣便當菜；桌上擺了好幾碗不同的小吃時，請用「自己框出每道菜」。
- 照片量不出厚度，也看不到壓在下面的菜，所以份量是估計值，頁面上每一樣都可以改。
- 切得很碎的菜（三色蔬菜、筍絲、酸菜）最容易認錯或漏掉。
- 這 53 樣菜只用在算熱量，不是食譜，不會出現在搜尋結果。

要增加便當照片：把照片放進一個資料夾，在 `data/plate_photos.json` 加上作者、授權和每一塊的名稱，再執行 `py tools/plate_regions.py <資料夾>`。

改過 `plates.py` 裡的數值、`data/side_dishes.json` 或便當照片後，要重算評估用的結果：`py tools/plate_regions.py <資料夾> --results`（45 張約 30 分鐘，中斷後再執行會接著做），再執行 `py evaluate.py --plate`。

## 找店家

選一道菜，地圖上會用圓點標出嘉義、台南、高雄賣這道菜的店，預設只列精選 20 家（按「看全部」可以看全部），可以再縮小到其中一個，或用目前位置加上 1、3、5、10 公里的範圍。地圖用滾輪或兩指縮放、拖曳移動，點圓點會跳出店家資訊。

沒有金鑰時的排列順序：必比登推介 2026 和 500碗 2026 得獎的店（`data/shop_awards.json`，人工對照）→ 觀光署收錄的店 → 其他店家（Overture 的存在信心，加上有沒有地址、市話、網站）。這不是評分；全區時三個縣市輪流各取最前面的店。

- 沒有設定金鑰：店家來自 `data/shops.json`，是交通部觀光署「餐飲 - 觀光資訊資料庫」開放資料裡，店名或介紹提到這道菜的店（`py tools/fetch_shops.py` 重新下載）；再加上 `data/shops_overture.json`，是 Overture Maps 開放地點資料（主要來自 Meta 的公開店家頁，CDLA-Permissive-2.0）裡，店名就寫了這道菜、存在信心 0.7 以上的店（`py tools/fetch_overture.py`，要先裝 `requirements-datasets.txt`）。兩份都沒有評分，也找不到「有賣但店名和介紹都沒寫」的店。
- 停業的店：Overture 標成停業的、店名寫著「已歇業」「已搬遷」「暫停營業」的，以及 `data/shops_closed.json` 裡的店（依公告、新聞和 Foursquare 開放資料的停業日期人工核對，附來源）都不列出。發現新的停業店家，照格式加一行即可。開放資料更新比較慢，仍可能漏掉剛停業的店；設定 Google 金鑰後，結果會自動去掉 Google 標示「永久歇業」的店。
- 菜色頁的「哪裡吃得到」用同一份資料：各縣市家數、4 家店和小地圖，點了會打開找店家頁。
- 設定 `GOOGLE_MAPS_API_KEY`：改用 Google Places Text Search (New)，可以篩 Google 評分（3.5、4.0、4.5 以上）和現在營業中。要在 Google Cloud 建立專案、啟用 Places API (New) 並綁定付款方式；評分欄位每月有免費額度，超過會計費，以 Google 公布的價格為準，選地區時每個縣市各查一次（三個縣市一起查算 3 次）。建議同時設定每日配額上限。金鑰不要寫進程式或上傳到 GitHub：

```bat
set GOOGLE_MAPS_API_KEY=你的金鑰
py app.py
```

Google 的結果只顯示，不儲存。地圖是自己畫的嘉南高鄉鎮圖（`data/south_map.json`），不需要連線。界線來自內政部鄉鎮市區界線開放資料，經 npm 套件 taiwan-atlas（MIT 授權）轉檔，由 `tools/make_map.py` 產生。

## 聊天問答

兩個頁面最上方的導覽列是同一份：`web/nav.html`（內容）和 `web/nav.js`（夜市模式按鈕），`catalog.py` 產生頁面時放進去。

`web/chat.html`（`chat.js`、`chat.css`）是對話式的查詢頁：左側是對話清單（存在瀏覽器的 localStorage），右側是對話區，底部可以輸入文字、附加照片（按鈕、拖曳或 Ctrl+V 貼上），Enter 送出、Shift+Enter 換行。每則回覆下方有 2～4 個建議追問。

後端是 `POST /api/chat`，輸入 `message`、`photo`（選填，data URL）、`context`（上一輪回覆的 `context`），輸出 `intent`、`interpreted`（解讀出的條件）、`reply`、`cards`、`suggestions`、`context`。意圖用規則判斷（`chat.py`，只有看照片可以選用 Gemini），回覆都是固定句型，數字都來自資料庫或檢索分數：

| 意圖 | 例子 | 回覆 |
| --- | --- | --- |
| 便當照片 | 附上便當照片；沒有滷蛋；不是排骨，是雞腿排；還有青菜 | 切出每樣菜，列出份量、熱量和合計，確認後加到這一餐 |
| 照片辨識 | 附上一張照片 | Top-5 候選；最高相似度低於「無法確定」門檻時只列候選；像資料庫沒有的食物時回答「這看起來像…」並列 3 道最接近的台灣菜 |
| 冰箱推薦 | 冰箱有雞肉和高麗菜，熱量不要太高 | 條件標籤＋最多 3 道菜（已有／還缺的食材） |
| 條件搜尋 | 兩人、海鮮、30 分鐘內；雞肉、白飯、醬油 | 同上；沒有結果時說明哪個條件最嚴格 |
| 問某道菜 | 滷肉飯熱量多少？蚵仔煎怎麼做 | 營養、做法或食材 |
| 追問 | 改成大份／小份、兩人份、只要 30 分鐘內、不要炸的、熱量再低一點、不限時間、為什麼是這道、附近哪裡吃、第二個呢 | 沿用上一輪的條件、結果與選中的菜 |
| 便當的配菜 | 我吃了排骨便當；白飯熱量多少 | 53 樣便當菜的份量和營養（`data/side_dishes.json`） |
| 其他 | 想吃酸酸辣辣的湯 | 語意比對的結果 |

份量：小份 ×0.7、中份 ×1.0、大份 ×1.3，只改一份的重量。「附近哪裡吃」連到 `https://www.google.com/maps/search/?api=1&query=<城市> <菜名>`，城市預設台南（訊息裡有其他縣市就用那個）。「看食譜」會在新分頁開首頁的詳情視窗（`./#recipe=<食譜 id>`）。預覽模式由 `web/chat-engine.js` 在瀏覽器端用同樣的規則回答（文字搜尋用 `web/conditions.js` 與 `web/preview-search.js`），照片則提示需要啟動完整版。`data/chat_cases.json` 有 48 句測試句（18 句是追問），`py evaluate.py --chat` 輸出意圖判斷正確率。

## 單元測試與檢索評估

```bash
py -m unittest discover -s tests -t .                       # 不需下載模型
py evaluate.py --report eval_report.md                      # 預設模型（config.json）的完整評估
py evaluate.py --model chinese-clip                         # 指定模型
py evaluate.py --compare-models --sweep --phone --chat --plate --report eval_report.md   # 模型比較、門檻掃描、手機照片狀況、聊天意圖、便當（沒有顯示卡時約 1 小時）
py evaluate.py --phone                                      # 預設模型，另外把測試照片改成偏暗、模糊、拍太遠等狀況
py evaluate.py --text                                       # 只算文字搜尋：223 句人工判定的測試句，約 1 分鐘
py evaluate.py --plate                                      # 只算便當照片切出每樣菜的正確率，約 1 分鐘
py evaluate.py --compare-models --limit-per-dish 2          # 快速版：每道菜只用 2 張測試照片
py evaluate.py --chat                                       # 只算聊天意圖正確率，不載入模型
py tools/calorie_audit.py                                   # 熱量檢查報告 docs/calorie_audit.md（只分析，不改資料）
```

單元測試以假的編碼器取代 CLIP 與 Chinese-CLIP（也不需要 OpenCC），檢查排序、條件篩選、解釋欄位、HTTP API、資料集匯入、照片審核與聊天規則；有安裝 Node.js 時也會確認 `web/conditions.js`、`web/chat-engine.js` 與 Python 版對同一組輸入得到相同結果。

評估的主要圖片指標只用 `eval_photos/` 裡不在索引中的照片（`import_dataset.py apply` 放進去的資料集測試照片，和你自己拍的照片）：Top-1/3/5、P@1、MRR、nDCG@3、平均查詢時間，以及 `eval_photos/_unknown/` 的未知食物拒答率。`eval_photos/<食譜 id>/` 裡檔名以 `own_` 開頭的照片另外統計一組分數。舊的資料增強查詢（照片本身在索引裡）改名為 sanity check 保留。測試照片裡有一部分標籤是錯的（拍到招牌、店面或別的菜），所以另外列一組「標籤經人工確認正確的測試照片」，看這一組比較準。`--compare-models` 用同一份測試集比較 openai-clip 與三種 Chinese-CLIP（另比較繁體與簡體文字）；某個模型下載或載入失敗會跳過並寫在報告裡。`--sweep` 列出不同「無法確定」門檻的答對率與拒答率（只用門檻、以及再加上未收錄類別候選），建議門檻取已知料理誤拒率約 10% 的位置，只用已知料理照片決定。每個模型另有「未收錄類別候選加入前後」一節：比較已知料理答對率、誤拒率、未知食物拒答率，並另外用 Food-101 另外 20 類（披薩、漢堡等，不在候選名單裡，從 `data/external/raw/food101/` 取每類前 3 張）測試沒列入候選的食物。`eval_photos/_unknown/` 的照片只用來計算拒答率，不拿來決定門檻或候選。報告最後存了一份數字摘要（HTML 註解）：照片排除清單改變後重跑，會自動加上「排除標錯照片前後的比較」。報告不會自動修改 `config.json`，建議寫在報告最後由你決定。文字評估查詢在 `data/eval_queries.json`；`data/search_queries.json` 另有 227 句人工判定的測試句，分成「調整用」（決定加分的數值）和「只拿來測試」兩部分，每一句都列出所有符合的菜。

`py tools/calorie_audit.py` 檢查每份熱量是否偏低：每份熱量最低的 20 道菜和每樣食材的克數、對應樣品，以及漏掉的油、熱量當成 0 的食材、生重與熟重、份數、樣品是否對應錯誤，並和 10 道常見小吃的公開數字比較（參考值在 `data/calorie_references.json`）。這個工具只讀資料，不會改熱量。

## 檢索與資料

- 預設（chinese-clip-mix）的圖文都用 [Chinese-CLIP ViT-B/16](https://huggingface.co/OFA-Sys/chinese-clip-vit-base-patch16) 和 [ViT-L/14](https://huggingface.co/OFA-Sys/chinese-clip-vit-large-patch14)：兩個模型的向量各乘上 √0.3 和 √0.7 再接起來，內積就等於 0.3 × 小模型相似度 ＋ 0.7 × 大模型相似度；openai-clip 文字以多語模型編碼，圖片以相容的 ViT-B/32 影像編碼器編碼（`encoders.py`）。向量皆做 L2 正規化，以內積計算 cosine similarity。每道菜的每張照片都有向量：圖片搜尋取每道菜最像的一張，「外觀相似」用每道菜照片向量的平均。[多語模型](https://huggingface.co/sentence-transformers/clip-ViT-B-32-multilingual-v1) · [影像模型](https://huggingface.co/sentence-transformers/clip-ViT-B-32)
- 搜尋前先從查詢解析結構化條件（`conditions.py`，預覽模式用同規則的 `web/conditions.js`）：製作時間、每份熱量（「熱量不要太高」視為每份 ≤ 550 kcal）、高蛋白、人數、要包含或排除的類別（海鮮、豬肉、牛肉、雞肉、麵、飯、湯、飲料、素食…）、要避開的食材（花生、蛋、奶、蝦、香菜等 30 種，「不要…」「不吃…」「對…過敏」），以及「冰箱有…」的食材清單。條件字詞會先從查詢移除再送進 CLIP，避免「30 分鐘」之類的字干擾語意向量。不符條件的料理直接篩掉；冰箱模式以「非調味料食材的命中比例 × 0.45 + 用到幾樣冰箱食材 × 0.25 + 檢索分數 × 0.3」重新排序。
- 每筆結果都附上解釋：語意相似度、照片相似度、命中的菜名與食材、圖文搜尋時兩個清單各自的名次、條件是否符合，以及冰箱模式還缺的食材。
- 只列出夠相符的菜：每道菜的分數先扣掉一般菜的分數（中位數），再除以第一名和一般菜的差距，就是卡片上的「相符程度」。文字點名的食物、肉類、湯麵種類或口味，少了的菜會打折（例如「有蛋、有蚵仔」只有蛋的菜剩 0.7，兩樣都沒有的剩 0.4）。低於門檻（文字 55%、圖片 65%、圖文 60%）的菜不列出，至少列 3 道、最多 12 道；連第一名都和一般菜差不多時（例如資料庫沒有的「披薩」），只列 3 道當參考。只有條件、沒有說要吃什麼的查詢（「素食」「不要辣」「30 分鐘內」），所有符合條件的菜都一樣相符，列出 12 道；「不要辣」「不要牛肉」被拒絕的字不會拿去比對（模型看不懂「不要」，會反過來找到辣的菜）。規則在 `retrieval.py` 的 `fit_results` 和 `conditions.py` 的 `only_conditions`、`embedded_text`。
- 食譜詳情的「外觀相似的料理」以每道菜照片向量的平均兩兩計算 cosine similarity，啟動時算好放進頁面。
- 「食譜內容」的分數＝CLIP 文字相似度（先扣掉每道菜對任何句子的平均相似度，避免少數幾道菜什麼都像）＋ 0.5 × 中文文字模型的相似度＋加分。加分有：命中菜名 0.22（多道菜同時命中時，只給最長、最具體的菜名，例如「滷肉飯」不會讓別名「滷肉」的滷五花肉也加分）、每樣食材 0.03（最多三樣）、每個搜尋詞 0.08（最多兩個，例如「宵夜」「台南」）、類別標籤 0.1（例如「雞肉」「點心」）、口味與做法 0.08（例如「辣的」「早餐」「天氣冷」；「高蛋白」依蛋白質多少加分，「不要辣」時食譜有放辣椒的菜扣分；只說「湯」時，紅豆湯這類甜湯不加「湯」的分數），英文查詢再依英文菜名的字詞相符比例最多加 0.2。「料理照片」的分數＝文字和照片的相似度＋ 0.5 × 「食譜內容」的分數。「圖片搜尋」比對上傳照片與索引照片，再加上照片和菜名的相似度（`photo_name_weight`）；整張照片和中間的一半各算一次再平均（`photo_center_weight`），桌面拍進去太多時比較準；菜名容易誤會的菜可以在 `catalog.json` 填 `photo_prompt`（例如獅子頭用「紅燒獅子頭肉丸」比對）。放錯或不是成品的 Wikimedia 照片列在 `data/photo_exclude.txt`。只輸入一種食物（例如「芋頭」「有蝦的」）時，菜名裡有這個詞加 0.08、主要食材有加 0.08、其他食材有加 0.04。「圖文搜尋」的分數＝圖片搜尋的分數＋ 0.5 × 「食譜內容」的分數（兩邊各自先扣掉最低分）；文字點名的肉類、海鮮（「有雞肉」）或種類（「想喝湯」「想吃麵」），沒有的菜分數打 0.4 折，避免只是長得像照片的菜排到前面。`evaluate.py` 另外和只加名次的 reciprocal rank fusion（RRF）比較，分數相加比較準。
- `data/catalog.json` 保存食譜、食材重量、份數、圖片、來源食譜（`source`）、份量規則（`portion_rule`）、調整說明（`adjustments`）與圖片授權。食材用量換算自公開食譜資料集：愛料理（Hugging Face 上的 `AWeirdDev/zh-tw-recipes-sm`、`kevin20694569/icook-llama3`，附 icook.tw 原網址）與下廚房食譜語料庫（`xzm1999/XiaChuFang_Recipe_Corpus`，沒有個別網址，以資料集＋食譜名＋匿名作者編號引用）。料理步驟為自行撰寫，未轉載原文。
- 份量採店家／夜市一份：飲料 700 mL、飯麵主食 450 g、湯麵 600 g、小吃 220 g、菜餚 250 g 等；油炸料理計入食材重量 12% 的吸油；只寫配料的飯麵補上一碗主食。食藥署有市售成品樣本的 38 道菜（蚵仔煎、珍珠奶茶、肉粽…），熱量改用「成品樣本 × 一份重量」（`nutrition_reference`），食材加總值也顯示在詳情頁。步驟有用油但原食譜沒寫油量的菜，另計沙拉油每份 10 g（湯類 5 g、抹油的模具 2 g）。
- 「一份的重量」有三種算法：（1）115 道用食材重量（不含湯水）除以店家份量，**一份的重量以生食材計**，煮好後會比較輕，詳情頁有註明；（2）38 道顯示食藥署成品樣本的熱量，是**可以直接吃的成品重量**，其中 13 道的食材加總用第（1）種算法；（3）其餘的菜依主食或肉的用量、個數、碗數或熟重分份，寫在詳情頁的「份量調整」。
- `data/nutrients.json` 保存各食材的食藥署樣品名稱、整合編號與每 100 g 熱量／三大營養素。每項數值乘以食材重量後除以 100，全食譜加總後再除以人份。原表少數空欄以 0 估算，逐筆記在 `assumed_zero`；沒有完全相同樣品的食材以相近樣品代替，記在 `note`。[食品營養成分資料集](https://data.gov.tw/dataset/8543)
- 要加入新食譜，向 `catalog.json` 加入一筆食譜並確認食材皆有對應的營養資料，再用 `py tools/fetch_photos.py --only <食譜 id> --per-dish 5 --clip` 補照片（自己拍的照片放進 `web/images/own/<食譜 id>/`）。重新啟動時會依更新後的資料重建向量索引。
