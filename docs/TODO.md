# 待決定事項

需要決定或有衝突的地方先照下面的做法處理，沒有改動其他行為。

## A. 資料集照片

1. **unknown 的列數**：指示寫「其餘 15 列」，但列出的列號是 14 個（2、5、18、22、40、59、66、90、108、110、113、118、129、134）。已照列號全部填 unknown。加上 sushi 和指定的 7 類共 22 類，另外選了 8 類外觀接近台灣小吃的補到 30 類：pho（越南河粉，像米粉湯／牛肉麵）、pad_thai（像炒粿條）、bibimbap（飯類）、miso_soup（湯）、clam_chowder（像羹湯）、french_fries（炸物）、donuts（甜點）、samosa（炸餃）。要換類別，改 `data/dataset_mapping.csv` 的 role 後重新執行 `py tools/import_dataset.py apply --unknown-per-class 3`。
2. **tw-dataset-2024 的雜訊**：照片是 Flickr 搜尋結果，類別裡有不是那道菜的照片（例如「煎餃」裡有一杯奶茶、「鍋貼」的測試照片有一張店內環境、「四神湯」第一張主要拍到刈包）。目前沒有逐張人工篩選，索引 350 張、測試 175 張都直接採用。如果要篩選，建議加一份排除清單（資料集、檔名），由 `apply` 跳過；需要的話告訴我。
3. **雞排和鹹酥雞的重複照片**：兩個類別共用 14 張相同照片，標籤不可靠，兩邊都不用（`docs/import_report.md` 有列出）。
4. **單檔預覽 BIR_Final_Preview.html**：資料集授權是學術使用、`data/external/` 也不進 git，但預覽檔會 commit，所以 `py build_preview.py` 預設不嵌入資料集照片，只有 Wikimedia 照片的菜會顯示照片。要嵌入請用 `py build_preview.py --with-dataset-photos`（檔案會變大，也等於把資料集照片放進 git）。
5. **首頁輪播**：仍只用 Wikimedia 或自己拍的照片，沒有放資料集照片。
6. **預覽模式的主照片**：沒有 CLIP 時，只有資料集照片的菜用匯入順序的第一張當主照片，可能不夠代表；完整版（`py app.py`）會改用最接近平均照片向量的那張。若要固定主照片，最穩定的做法是自己拍一張放進 `web/images/own/<recipe_id>/`。
