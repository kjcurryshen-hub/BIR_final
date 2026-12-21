# 台灣小吃圖鑑

Biomedical Information Retrieval 期末專案初版。使用和前面 Lab 相同的本機操作方式，從 `app.py` 啟動，再用瀏覽器開啟搜尋頁。這是獨立專案，內含 211 道台灣料理與小吃，每道都換算自公開食譜資料集，並附來源連結（清單見 `docs/DATA_SOURCES.md`）。

## 啟動 CLIP 搜尋

建議使用 Python 3.11 或 3.12。以下為 Conda 的 CPU 安裝方式。

```bash
conda create -n bir-final python=3.12 -y
conda activate bir-final
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python app.py
```

出現啟動畫面後，用瀏覽器開啟 `http://127.0.0.1:8765`。首次啟動會從 Hugging Face 下載模型，快取約需 1.7 GB。啟動時會依資料自動產生向量索引，之後可重複使用。如果先前 Lab 仍占用 8765，改用 `python app.py --port 8766`。

已安裝支援 CUDA 的 PyTorch 時，可以省略 CPU 版 PyTorch 的安裝指令，程式會自動選擇可用的 GPU。

## 檢查介面

直接在瀏覽器開啟另外附上的 `BIR_Final_Preview.html`，或用 `python app.py --preview` 啟動本機預覽。此模式用文字比對與圖片顏色、構圖特徵排序。重新匯出獨立 HTML 可執行 `python build_preview.py`。

| 操作 | 可以試的輸入 |
| --- | --- |
| 文字找食譜 | 選「食譜內容」，輸入「雞肉、白飯、醬油」 |
| 文字找照片 | 選「料理照片」，輸入「外皮酥脆、裡面有蚵仔和雞蛋」 |
| 圖片找食譜 | 上傳 JPG、PNG 或 WebP，也可用內建範例照片測試流程 |
| 圖文找食譜 | 選「圖文搜尋」，輸入「蚵仔、雞蛋」，再加上蚵仔煎照片 |
| 看食譜與營養 | 點開結果，看熱量來源圓餅圖、每日參考值與外觀相似的料理 |
| 條件篩選 | 輸入「兩個人吃、含有海鮮，不超過 30 分鐘」，搜尋框下方會即時顯示偵測到的條件 |
| 冰箱食材推薦 | 輸入「冰箱有雞蛋、小白菜和地瓜粉」，結果依已有食材比例排序並列出還缺的食材 |

完整的測試清單與預期結果見 `TESTING.md`。

## 補齊料理照片

目前 211 道裡有 49 道附照片，其餘顯示佔位圖，也不參與圖片搜尋與「外觀相似」。`data/photo_manifest.json` 列了其餘料理在 Wikimedia Commons 上的 CC 授權候選照片（已排除禁止商用、禁止改作的授權），在自己的電腦執行：

```bash
python tools/fetch_photos.py --clip          # 下載照片，--clip 用 CLIP 從 3 張候選挑最像的一張
```

完成後打開產生的 `photo_review.html` 逐張檢查，照片不對就執行 `python tools/fetch_photos.py --reject <食譜 id>` 換下一張候選。下載的照片作者與授權會寫回 `catalog.json`，詳情頁會顯示。重新啟動 `app.py` 時會自動重建向量索引。

## 單元測試與檢索評估

```bash
python -m unittest discover -s tests -t .      # 不需下載模型，約 1 秒
python evaluate.py --report eval_report.md     # 需要 CLIP 模型，輸出 P@1、R@3、MRR、nDCG@3 與消融實驗
```

單元測試以假的編碼器取代 CLIP，檢查排序、條件篩選、解釋欄位與 HTTP API；有安裝 Node.js 時也會確認 `web/conditions.js` 與 `conditions.py` 對同一組查詢得到相同結果。評估查詢在 `data/eval_queries.json`，把自己拍的照片放進 `eval_photos/<食譜 id>/` 就會自動加入圖片查詢。

## 檢索與資料

- 文字以多語模型編碼，圖片以相容的 ViT-B/32 影像編碼器編碼。兩種向量皆做 L2 正規化，以內積計算 cosine similarity。[多語模型](https://huggingface.co/sentence-transformers/clip-ViT-B-32-multilingual-v1) · [影像模型](https://huggingface.co/sentence-transformers/clip-ViT-B-32)
- 搜尋前先從查詢解析結構化條件（`conditions.py`，預覽模式用同規則的 `web/conditions.js`）：製作時間、每份熱量（「熱量不要太高」視為每份 ≤ 550 kcal）、高蛋白、人數、要包含或排除的類別（海鮮、豬肉、牛肉、雞肉、飲料、素食），以及「冰箱有…」的食材清單。條件字詞會先從查詢移除再送進 CLIP，避免「30 分鐘」之類的字干擾語意向量。不符條件的料理直接篩掉；冰箱模式以「非調味料食材的命中比例 × 0.45 + 用到幾樣冰箱食材 × 0.25 + 檢索分數 × 0.3」重新排序。
- 每筆結果都附上解釋：語意相似度、照片相似度、命中的菜名與食材、圖文搜尋時兩個清單各自的名次、條件是否符合，以及冰箱模式還缺的食材。
- 食譜詳情的「外觀相似的料理」以 CLIP 圖片向量兩兩計算 cosine similarity，啟動時算好放進頁面。
- 「食譜內容」比對文字向量，命中菜名加 0.22 分（多道菜同時命中時，只給最長、最具體的菜名，例如「滷肉飯」不會讓別名「滷肉」的滷五花肉也加分），命中每項食材加 0.09 分，食材加分最多計三項。「料理照片」把文字查詢直接與照片向量比對。「圖片搜尋」比對上傳照片與索引照片。「圖文搜尋」將文字找食譜、圖片找照片的排名用等權重 reciprocal rank fusion 合併，常數為 10。
- `data/catalog.json` 保存食譜、食材重量、份數、圖片、來源食譜（`source`）、份量規則（`portion_rule`）、調整說明（`adjustments`）與圖片授權。食材用量換算自公開食譜資料集：愛料理（Hugging Face 上的 `AWeirdDev/zh-tw-recipes-sm`、`kevin20694569/icook-llama3`，附 icook.tw 原網址）與下廚房食譜語料庫（`xzm1999/XiaChuFang_Recipe_Corpus`，沒有個別網址，以資料集＋食譜名＋匿名作者編號引用）。料理步驟為自行撰寫，未轉載原文。
- 份量採店家／夜市一份：飲料 700 mL、飯麵主食 450 g、湯麵 600 g、小吃 220 g、菜餚 250 g 等；油炸料理計入食材重量 12% 的吸油；只寫配料的飯麵補上一碗主食。食藥署有市售成品樣本的 44 道菜（蚵仔煎、珍珠奶茶、肉粽…），熱量改用「成品樣本 × 一份重量」（`nutrition_reference`），食材加總值也顯示在詳情頁。
- `data/nutrients.json` 保存各食材的食藥署樣品名稱、整合編號與每 100 g 熱量／三大營養素。每項數值乘以食材重量後除以 100，全食譜加總後再除以人份。原表少數空欄以 0 估算，逐筆記在 `assumed_zero`；沒有完全相同樣品的食材以相近樣品代替，記在 `note`。[食品營養成分資料集](https://data.gov.tw/dataset/8543)
- 要加入新食譜，將照片放到 `web/images/dishes/`，向 `catalog.json` 加入一筆食譜，並確認食材皆有對應的營養資料。重新啟動時會依更新後的資料重建向量索引。
