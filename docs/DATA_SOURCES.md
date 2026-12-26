# 資料來源與熱量依據

共 211 道料理。每道菜的食材與用量都換算自一筆公開食譜，再依店家份量重算；營養以衛福部食藥署「食品營養成分資料庫」計算。

## 食譜資料集

| 資料集 | 道數 | 授權 | 說明 |
| --- | ---: | --- | --- |
| [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm) | 19 | MIT | 愛料理（icook）食譜，附原始網址 |
| [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3) | 17 | Apache-2.0 | 愛料理食譜，附食譜編號，換成 icook.tw 網址 |
| [xzm1999/XiaChuFang_Recipe_Corpus](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 175 | MIT | 下廚房 152 萬筆食譜（簡體），沒有個別網址，以「資料集＋食譜名＋匿名作者編號」引用 |

愛料理兩個資料集合計只有約 4,600 筆，很多台灣小吃找不到用量完整的版本，所以大部分料理改用下廚房語料庫中同名的台式做法。愛料理網站的 robots.txt 不允許 AI 爬蟲，本專案沒有爬取網站，只用上面這些公開資料集。

料理步驟為本專案依來源食譜的食材自行撰寫，未轉載原文；標示「版權所有、不得轉載」的食譜一律排除。

## 料理照片

目前索引用 1,796 張（211 道菜都有照片），每一張都看過才使用；作者、網址和授權逐張記在 `data/catalog.json`，詳情頁會顯示。

| 來源 | 張數 | 授權 | 說明 |
| --- | ---: | --- | --- |
| [Wikimedia Commons](https://commons.wikimedia.org/) | 483 | CC BY、CC BY-SA、CC0、公有領域 | 放在專案裡 |
| [Open Images](https://storage.googleapis.com/openimages/web/index.html) | 139 | CC BY 2.0 | Flickr 照片；從照片標題找出寫著菜名的，再逐張確認 |
| 政府開放資料：[餐飲－觀光資訊資料庫](https://data.gov.tw/dataset/7779)（交通部觀光署）、[農村地方美食小吃特色料理](https://data.gov.tw/dataset/6037)、[推薦農村優良伴手禮](https://data.gov.tw/dataset/13387)（農業部） | 136 | 政府資料開放授權條款－第1版 | 放在專案裡 |
| [水產食譜](https://www.tfrin.gov.tw/theme_list.php?theme=recipe)（農業部水產試驗所） | 12 | [政府資料開放授權條款－第1版](https://www.tfrin.gov.tw/ws.php?id=523) | 放在專案裡 |
| [農業知識入口網](https://kmweb.moa.gov.tw)（農業部） | 3 | [CC BY 4.0](https://kmweb.moa.gov.tw/ws.php?id=260) | 放在專案裡 |
| [國家文化記憶庫](https://tcmb.culture.tw)（文化部） | 21 | 逐張標示：CC BY-NC 3.0 TW 18 張、CC BY 3.0 TW 3 張 | 放在專案裡；CC BY-NC 的照片只能做非商業使用（課程專案可以，商業網站不行） |
| [Openverse](https://openverse.org/) 找到的 Flickr 照片 | 16 | CC BY、CC BY-SA、CC BY-NC、CC BY-NC-SA | 放在專案裡；有 NC 的 11 張只能做非商業使用 |
| [UEC-Food256](https://huggingface.co/datasets/hieupth/uec256_384)（電氣通信大學，Kawano 與 Yanai 2014） | 409 | 限非商業研究 | 每位組員自己下載，不放進 git |
| [treeleaves30760/tw-dataset-2024](https://huggingface.co/datasets/treeleaves30760/tw-dataset-2024) | 324 | 學術、非商業 | 同上，要先在資料集頁面接受條件 |
| [ISIA Food-500](https://huggingface.co/datasets/advancedcv/isiafoodcap_all)（中科院計算所，Min 等 2020） | 215 | 官方網頁沒有寫明條款 | 同上；只在本機做非商業學術用途，不轉散布 |
| [ethz/food101](https://huggingface.co/datasets/ethz/food101) | 38 | 限研究使用 | 同上 |

照片的標題或類別要寫著這道菜，而且畫面看得出來是這道菜才使用；兩者有一個不確定就不用。測試照片（`eval_photos/`）不在索引裡，加照片時也用感知雜湊擋掉和測試照片相同的。

## 模型

都只用預訓練權重推論，沒有 fine-tune。

| 模型 | 用途 |
| --- | --- |
| [OFA-Sys/chinese-clip-vit-base-patch16](https://huggingface.co/OFA-Sys/chinese-clip-vit-base-patch16)、[OFA-Sys/chinese-clip-vit-large-patch14](https://huggingface.co/OFA-Sys/chinese-clip-vit-large-patch14) | 預設的圖文向量（兩個合併） |
| [facebook/sam2.1-hiera-tiny](https://huggingface.co/facebook/sam2.1-hiera-tiny)（Segment Anything 2.1，Meta，Apache-2.0） | 「算這一餐」把便當照片切成一塊一塊 |
| [BAAI/bge-small-zh-v1.5](https://huggingface.co/BAAI/bge-small-zh-v1.5) | 文字搜尋時補強中文語意 |
| [sentence-transformers/clip-ViT-B-32](https://huggingface.co/sentence-transformers/clip-ViT-B-32)、[clip-ViT-B-32-multilingual-v1](https://huggingface.co/sentence-transformers/clip-ViT-B-32-multilingual-v1) | 比較用的原版 CLIP |

## 便當菜（只用在「算這一餐」）

- **營養**：`data/side_dishes.json` 的 53 樣便當菜，6 樣用圖鑑裡同一道食譜的營養按重量換算，其他 47 樣用食藥署樣本加上炒菜的油和調味（每樣的食材和克數寫在檔案裡，另外查了 13 個樣本）。一份的重量是便當裡常見的份量，屬於估計值。
- **比對用的照片**：45 張 Wikimedia Commons 的便當照片（31 位作者；CC BY-SA 2.0 14 張、CC BY 2.0 12 張、CC BY-SA 4.0 10 張、CC BY-SA 3.0 5 張、CC BY 3.0 2 張、CC0 1 張、Public domain 1 張）。照片沒有放進專案，只存切出來的 983 個區塊的向量和輪廓（`data/plate_regions.npz`）；標題、作者、授權、網址和每一塊的名稱在 `data/plate_photos.json`。

## 份量與熱量規則

- **店家份量**：依類別取一份的重量（不含湯水）：飲料 700 mL、冰品 450 g、甜湯 400 g、湯麵 600 g、湯 400 g、飯麵主食 450 g、糕餅 90 g、小吃 220 g、菜餚 250 g。原食譜的總重除以這個重量得到份數。
- **油炸吸油**：油炸料理不計整鍋炸油，改計食材重量 12% 的吸油量。
- **飯麵主食**：原食譜若只寫配料，補上店家一碗的白飯或麵條，並在「調整」欄註明。
- **成品樣本**：食藥署有市售成品樣本的料理（例如蚵仔煎、珍珠奶茶、肉粽），熱量改用「成品樣本每 100 g × 店家一份重量」，比食材加總更接近外食實況；食材加總值仍顯示在詳情頁供比較。
- 「適量」「少許」等沒有數字的用量，依食材給固定估計值（例如鹽 2 g、蔥花 10 g），並在食材旁標 ≈。

## 原本 6 道菜：修正前後每份熱量

| 料理 | V2（家庭份量） | V3（店家份量） | 依據 |
| --- | ---: | ---: | --- |
| 蚵仔煎 | 295 | 538 | 食藥署成品「蚵仔煎」× 280 g（食材加總 402 kcal）。舊版每份澱粉只有 28 g、油 7 g，接近家裡煎的小份；現在用夜市一盤 280 g 的成品樣本 |
| 珍珠奶茶 | 227 | 658 | 食藥署成品「珍珠奶茶(去冰,全糖)」× 700 g（食材加總 489 kcal）。舊版一杯約 350 mL、黑糖 12 g；現在是手搖店 700 mL 全糖 |
| 滷肉飯 | 632 | 604 | 食藥署成品「白飯＋肉燥」× 260 g（食材加總 584 kcal）。舊版每份白飯 140 g＋五花肉 90 g；現在用成品樣本白飯 200 g＋肉燥 60 g，總熱量相近 |
| 紅燒牛肉麵 | 664 | 594 | 食材加總，一份約 486 g。舊版每碗牛腱 160 g、麵 80 g；來源食譜每碗牛肉約 125 g、麵約 95 g |
| 嘉義火雞肉飯 | 510 | 493 | 食材加總，一份約 326 g。白飯同為 150 g，雞肉與醬汁改依來源食譜（多了半顆滷蛋） |
| 台式刈包 | 510 | 647 | 食材加總，一份約 220 g。舊版每份花生粉 10 g；來源食譜每份花生 38 g、糖 13 g，刈包皮以麵粉 56 g 計（約 1.5 個） |

上表是 V3 當時的數字；2026-12-24 的熱量修正後，珍珠奶茶是 744 kcal、紅燒牛肉麵是 682 kcal，其他見下表與 `CHANGES.md`。

## 每道料理

| # | 料理 | 每份 kcal | 熱量依據 | 來源食譜 | 調整 |
| ---: | --- | ---: | --- | --- | --- |
| 1 | 三明治 | 412 | 食藥署成品「火腿蛋三明治」× 150 g（食材加總 363 kcal） | [下廚房食譜語料庫：「早餐三明治」（author_158218）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉香菇醬；加入小黃瓜 20 g；調整生菜 85.2→20 g。克數依台灣常見做法估計；原食譜份量 ×0.71，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 2 | 三杯中卷 | 426 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「三杯小卷」（author_10914）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 三杯的「1杯」以 60 mL 小杯計；約 430 g 分成 2 份 |
| 3 | 三杯雞 | 491 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「三杯雞」（author_194）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.93，換算成店家份量（一份約 250 g，不含湯水）的 6 份 |
| 4 | 乾麵 | 558 | 食材加總，一份約 349 g | [愛料理 icook：酢醬乾麵🍜](https://icook.tw/recipes/327948)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉豬絞肉、豆乾、洋蔥、乾麵條、甜麵醬、小黃瓜、蠔油、沙拉油、黑豆瓣醬、紅蔥頭、白胡椒粉、花椒粉；加入肉燥 30 g、油蔥酥 5 g、豬油 5 g、豆芽 30 g、小白菜 30 g、青蔥 5 g；調整麵條 66.7→100 g、醬油 5→8 g。克數依台灣常見做法估計；調整後一份約 349 g；依店家一份約 100 g 乾麵計 |
| 5 | 仙草 | 140 | 食藥署成品「仙草蜜」× 400 g（食材加總 97 kcal） | [下廚房食譜語料庫：「仙草」（author_42488）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依一碗約 400 g 分成 4 份 |
| 6 | 佛跳牆 | 372 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「佛跳牆（家宴）」（author_206247）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 200 g，不含湯水）的 11 份 |
| 7 | 冬瓜茶 | 231 | 食藥署成品「冬瓜茶」× 700 g（食材加總 195 kcal） | [下廚房食譜語料庫：「冬瓜茶」（author_3005）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.91，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 8 | 剉冰 | 365 | 食材加總，一份約 292 g | [下廚房食譜語料庫：「草莓煉乳剉冰」（author_8088）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉草莓、砂糖；加入蜜紅豆 40 g、粉圓 20 g、芋圓 40 g、黑糖 25 g；調整煉乳 45→10 g。克數依台灣常見做法估計；調整後一份約 292 g；黑糖水以每份黑糖 25 g 計；原食譜份量 ×1.31，換算成店家份量（原本一份約 450 g，不含湯水）的 1 份 |
| 9 | 台式刈包 | 647 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「荷葉餅夾酸菜花生粉五花肉（刈包配方的餡）」（author_39606）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.95，換算成店家份量（一份約 220 g，不含湯水）的 3 份 |
| 10 | 咖哩飯 | 945 | 食材加總，一份約 635 g | [下廚房食譜語料庫：「快手兒童臘腸咖哩飯」（author_24478）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉臘腸；加入豬肉片 60 g。克數依台灣常見做法估計；調整後一份約 635 g；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 1 份，並補上主食（每份約 200 g 白飯） |
| 11 | 嘉義火雞肉飯 | 498 | 食材加總，一份約 304 g | [下廚房食譜語料庫：「嘉義雞肉飯」（author_1968）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉滷蛋；加入油蔥酥 3 g、雞油 3 g。克數依台灣常見做法估計；調整後一份約 304 g；原食譜寫「適量」的 熟白飯 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 112 g 肉料換算為 2 份，並補上主食（每份約 150 g 白飯） |
| 12 | 四神湯 | 231 | 食材加總，一份約 166 g | [下廚房食譜語料庫：「四神湯」（author_25516）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉麵粉（洗豬腸用，會洗掉）。克數依台灣常見做法估計；調整後一份約 166 g（生食材，不含湯水）；原食譜份量 ×1.03，換算成店家份量（原本一份約 200 g，不含湯水）的 3 份 |
| 13 | 回鍋肉 | 622 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「回鍋肉」（author_4216）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 青椒 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 14 | 地瓜球 | 260 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「地瓜球」（author_187841）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 62 g（約為食材重量 12%）；原食譜份量 ×0.93，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 15 | 地瓜粥 | 231 | 食材加總，一份約 175 g | [下廚房食譜語料庫：「地瓜粥」（author_15030）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 4 份 |
| 16 | 地瓜葉 | 113 | 食材加總，一份約 206 g | [愛料理 icook：古早味鴨油拌地瓜葉/清粥小菜](https://icook.tw/recipes/329978)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉鴨油、醬油、薑末；加入醬油膏 12 g、豬油 3 g；調整油蔥酥 13.7→3 g、蒜末 13.7→6 g。克數依台灣常見做法估計；調整後一份約 206 g；原食譜份量 ×0.91，換算成店家份量（原本一份約 250 g，不含湯水）的 1 份 |
| 17 | 塔香炒蛤蜊 | 190 | 食材加總，一份約 262 g | [下廚房食譜語料庫：「炒蛤蜊」（author_216819）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉青椒、豆瓣醬、海鮮醬油、白酒、蒜蓉辣醬、蠔油；加入九層塔 10 g、薑絲 3 g、辣椒 3 g、醬油膏 8 g、米酒 8 g；調整蒜頭 0.7→5 g。克數依台灣常見做法估計；調整後一份約 262 g；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 70 g） |
| 18 | 塔香茄子 | 175 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「塔香茄子（健康少油）」（author_7168）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.09，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 19 | 壽司 | 564 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「壽司(紫菜包飯)」（author_332635）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.95，換算成店家份量（一份約 400 g，不含湯水）的 2 份 |
| 20 | 夜市牛排 | 558 | 食材加總，一份約 296 g | [下廚房食譜語料庫：「【三島廚房】蒜香鐵板牛排」（author_150434）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉馬鈴薯泥；加入乾麵條 40 g、雞蛋 50 g、黑胡椒 3 g、醬油 8 g；調整牛排 251.2→170 g、玉米粒 47.1→20 g、奶油 23.6→5 g。克數依台灣常見做法估計；調整後一份約 296 g；原食譜份量 ×1.57，換算成店家份量（原本一份約 400 g，不含湯水）的 1 份 |
| 21 | 大腸包小腸 | 778 | 食材加總，一份約 398 g | [下廚房食譜語料庫：「【大腸包小腸】大腸包小腸，饞得兩眼淚汪汪！」（author_126）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉蝦皮。克數依台灣常見做法估計；調整後一份約 398 g；原食譜份量 ×0.96，換算成店家份量（原本一份約 400 g，不含湯水）的 9 份 |
| 22 | 大腸麵線 | 438 | 食材加總，一份約 301 g | [下廚房食譜語料庫：「大腸面線」（author_195322）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉高麗菜；加入竹筍 10 g。克數依台灣常見做法估計；調整後一份約 301 g（生食材，不含湯水）；原食譜沒有寫麵線用量，依店家一碗補紅麵線 72 g（乾重）；500 g 大腸分成 5 碗 |
| 23 | 太陽餅 | 276 | 食藥署成品「太陽餅」× 60 g（食材加總 269 kcal） | [下廚房食譜語料庫：「太陽餅」（author_30462）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豆皮 各以 50 g 計；依店家一份約 60 g（熟重）換算為 12 份 |
| 24 | 奶茶 | 351 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「廣東口味的港式奶茶」（author_90853）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.31，換算成店家份量（一份約 700 g，不含湯水）的 2 份；原食譜糖量偏少，改以店家全糖計：每杯冰糖 48 g（加上鮮奶的乳糖，和食藥署「烏龍奶茶(去冰,全糖)」樣本每 100 g 含糖 8.6 g 相近） |
| 25 | 客家小炒 | 308 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「客家小炒」（author_1957）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 26 | 客家粄條 | 447 | 食材加總，一份約 336 g | [愛料理 icook：素食版的粄條😋 蔬炒粄條🤤](https://icook.tw/recipes/453014)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉小白菜、大白菜、杏鮑菇、紅蘿蔔、小番茄、厚片豆包；加入豬肉絲 40 g、韭菜 20 g、豆芽 50 g、油蔥酥 5 g、醬油 10 g；調整米粄條 150→200 g、鹽 3.8→1 g。克數依台灣常見做法估計；調整後一份約 336 g（生食材，不含湯水）；依店家一碗（份）的飯或麵量換算為 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 27 | 宮保雞丁 | 588 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「宮保雞丁【大師的菜】」（author_9330）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 28 | 小籠包 | 581 | 食藥署成品「小籠包」× 240 g（食材加總 729 kcal） | [下廚房食譜語料庫：「小籠包」（author_217744）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.94，換算成店家份量（一份約 220 g，不含湯水）的 6 份 |
| 29 | 左宗棠雞 | 619 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「左宗棠雞」（author_14445）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 92 g（約為食材重量 12%）；原食譜份量 ×0.87，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 30 | 年糕 | 242 | 食藥署成品「冷藏甜年糕」× 100 g（食材加總 273 kcal） | [下廚房食譜語料庫：「紅糖年糕」（author_147763）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.04，換算成店家份量（一份約 90 g，不含湯水）的 11 份；步驟寫「抹油」但原食譜沒有寫油量，另計沙拉油每份 2 g（共 22 g） |
| 31 | 愛玉 | 138 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「愛玉」（author_9316）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 檸檬汁 各以 50 g 計；原食譜份量 ×1.02，換算成店家份量（一份約 400 g，不含湯水）的 7 份；原食譜糖量偏少，改以每碗 35 g 計（400 g 約 9% 甜，和食藥署「仙草蜜」樣本每 100 g 含糖 8.8 g 相近） |
| 32 | 擂茶 | 179 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「Vitamix版-擂茶」（author_15182）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 擂茶泥分成 8 杯，每杯沖成約 250 mL |
| 33 | 擔仔麵 | 372 | 食藥署成品「擔仔麵」× 300 g（食材加總 315 kcal） | [下廚房食譜語料庫：「【食戟之靈】隨性擔仔麵」（author_198902）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 90 g 肉料換算為 1 份，並補上主食（每份約 54 g 乾麵）；依店家一份約 300 g（熟重）換算為 3 份 |
| 34 | 擔擔麵 | 831 | 食材加總，一份約 412 g | [下廚房食譜語料庫：「擔擔麵（重慶小面幹拌）」（author_84401）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：加入豬絞肉 40 g、小白菜 30 g、辣椒油 5 g；調整芝麻醬 30→20 g、醬油 30→15 g。克數依台灣常見做法估計；調整後一份約 412 g；依店家一碗（份）的飯或麵量換算為 1 份 |
| 35 | 月餅 | 503 | 食藥署成品「月餅(棗泥)」× 120 g（食材加總 403 kcal） | [下廚房食譜語料庫：「廣式月餅（蜜豆綠豆沙）」（author_37807）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依一個約 120 g 分成 8 份 |
| 36 | 木瓜牛奶 | 294 | 食藥署成品「木瓜牛奶」× 700 g（食材加總 239 kcal） | [下廚房食譜語料庫：「木瓜牛奶」（author_154229）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉吉利丁粉；加入冰塊 200 g；調整木瓜 474→200 g、砂糖 23.7→10 g。克數依台灣常見做法估計；原食譜份量 ×0.79，換算成店家份量（一份約 700 g，不含湯水）的 1 份 |
| 37 | 杏仁豆腐 | 312 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「杏仁豆腐」（author_3202）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.88，換算成店家份量（一份約 180 g，不含湯水）的 2 份 |
| 38 | 東坡肉 | 650 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「東坡肉」（author_244482）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 39 | 棉花糖 | 116 | 食材加總，一份約 30 g | [下廚房食譜語料庫：「棉花糖機棉花糖」（author_44805）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 來源食譜每次放 15 g 砂糖；夜市一支比較大，以放兩次糖、共 30 g 估算 |
| 40 | 棺材板 | 528 | 食藥署成品「棺材板」× 200 g（食材加總 583 kcal） | [下廚房食譜語料庫：「棺材板」（author_8920）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 87 g（約為食材重量 12%）；原食譜份量 ×1.08，換算成店家份量（一份約 220 g，不含湯水）的 4 份 |
| 41 | 椒鹽蝦 | 442 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「椒鹽蝦」（author_290）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 40 g（約為食材重量 12%）；原食譜份量 ×0.67，換算成店家份量（一份約 250 g，不含湯水）的 1 份 |
| 42 | 檸檬愛玉 | 371 | 食藥署成品「檸檬愛玉凍」× 700 g（食材加總 152 kcal） | [下廚房食譜語料庫：「檸檬愛玉」（author_436）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 700 g，不含湯水）的 4 份 |
| 43 | 水果茶 | 258 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「水果茶」（author_185972）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：加入紅茶茶湯 350 g；調整柳橙 112→60 g、鳳梨 125→40 g、砂糖 35→53 g。克數依台灣常見做法估計；以店家一杯約 700 mL、全糖計：砂糖每杯 53 g，加上水果和營養師公布的 700 mL 全糖水果茶 260 kcal 相同 |
| 44 | 水煎包 | 365 | 食藥署成品「水煎包」× 220 g（食材加總 471 kcal） | [下廚房食譜語料庫：「煎包」（author_12729）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：加入高麗菜 35 g；調整青蔥 24.2→8 g。克數依台灣常見做法估計；原食譜份量 ×1.13，依店家一份 2 顆（約 220 g，含麵團的水）分成 7 份 |
| 45 | 水餃 | 588 | 食藥署成品「冷凍豬肉熟水餃」× 250 g（食材加總 389 kcal） | [愛料理 icook：高麗菜水餃](https://icook.tw/recipes/401629)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×1.02，換算成店家份量（一份約 220 g，不含湯水）的 9 份 |
| 46 | 沙茶牛肉 | 550 | 食材加總，一份約 250 g | [愛料理 icook：沙茶牛肉](https://icook.tw/recipes/342290)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×0.83，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 47 | 油條 | 331 | 食藥署成品「油條」× 60 g（食材加總 207 kcal） | [下廚房食譜語料庫：「油條」（author_14228）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 24.0 g（約為食材重量 12%）；原食譜份量 ×1.07；依店家一份約 60 g（熟重）換算為 8 份 |
| 48 | 油豆腐細粉 | 336 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「鮮雞湯の油豆腐細粉」（author_20691）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 黑木耳 各以 50 g 計 |
| 49 | 油飯 | 900 | 食材加總，一份約 450 g | [愛料理 icook：年味食足花菇油飯](https://icook.tw/recipes/453963)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依店家一碗（份）的飯或麵量換算為 3 份 |
| 50 | 海南雞飯 | 842 | 食材加總，一份約 432 g | [下廚房食譜語料庫：「海南雞飯」（author_13364）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 10 份，並補上主食（每份約 200 g 白飯） |
| 51 | 海鮮粥 | 253 | 食材加總，一份約 195 g | [下廚房食譜語料庫：「海鮮粥（蝦、三文魚、花甲肉）」（author_61142）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉鮭魚、金針菇、玉米粒、青豆粒、紅蘿蔔粒；加入小卷 30 g、芹菜 5 g；調整蝦 7.1→30 g、蛤蜊肉 7.1→25 g。克數依台灣常見做法估計；調整後一份約 195 g（生食材，不含湯水）；原食譜的主食不足一份或沒有寫，依店家一份約 75 g 肉料換算為 7 份，並補上主食（每份約 100 g 白飯） |
| 52 | 涼拌小黃瓜 | 133 | 食材加總，一份約 250 g | [愛料理 icook：涼拌小黃瓜](https://icook.tw/recipes/330352)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×0.88，換算成店家份量（一份約 250 g，不含湯水）的 1 份 |
| 53 | 涼拌海帶 | 201 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「涼拌海帶」（author_77078）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.16，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「淋熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 54 | 涼拌豆腐 | 116 | 食材加總，一份約 163 g | [下廚房食譜語料庫：「涼拌豆腐」（author_4057）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉皮蛋、榨菜、醬油、蠔油、肉鬆、番茄醬；加入醬油膏 15 g、柴魚片 2 g；調整麻油 7→2 g。克數依台灣常見做法估計；調整後一份約 163 g；原食譜份量 ×0.93，換算成店家份量（原本一份約 250 g，不含湯水）的 2 份 |
| 55 | 涼麵 | 705 | 食材加總，一份約 495 g | [下廚房食譜語料庫：「麻醬涼麵」（author_818）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 1 份 |
| 56 | 清蒸魚 | 302 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「清蒸鱸魚」（author_1220）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉火腿、花椒、八角。克數依台灣常見做法估計；調整後一份約 250 g；原食譜份量 ×1.19，換算成店家份量（原本一份約 250 g，不含湯水）的 3 份；步驟寫「燒熱的油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 57 | 湯圓 | 390 | 食材加總，一份約 360 g | [下廚房食譜語料庫：「薑汁撞湯圓」（author_43809）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜沒寫湯圓重量，以市售包餡湯圓每顆 20 g 計；一份 5 顆 |
| 58 | 滷五花肉 | 722 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「滷五花肉」（author_24012）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.09，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 59 | 滷味 | 337 | 食材加總，一份約 270 g | [下廚房食譜語料庫：「府城滷味」（author_1257）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 滷汁（醬油、冰糖、米酒、薑）大多不吃，只計入約一成；約 1.6 kg 滷料分成 6 份 |
| 60 | 滷肉飯 | 604 | 食藥署成品「白飯＋肉燥」× 260 g（食材加總 611 kcal） | [下廚房食譜語料庫：「滷肉飯」（author_1256）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 112 g 肉料換算為 4 份，並補上主食（每份約 150 g 白飯）；依店家一份約 260 g（熟重）換算為 5 份 |
| 61 | 滷豆腐 | 288 | 食材加總，一份約 218 g | [下廚房食譜語料庫：「紅燒豆腐」（author_486）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉豬肉碎、豆豉醬、花椒油；加入八角 0.5 g；調整醬油 3.5→15 g。克數依台灣常見做法估計；調整後一份約 218 g；原食譜份量 ×0.88，換算成店家份量（原本一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 62 | 滷雞腿 | 476 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「滷雞腿」（author_163203）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.06，換算成店家份量（一份約 250 g，不含湯水）的 7 份 |
| 63 | 潤餅 | 302 | 食材加總，一份約 220 g | [愛料理 icook：台式潤餅捲 (自製潤餅皮)](https://icook.tw/recipes/330447)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜寫「適量」的 糖粉 各以 50 g 計；原食譜份量 ×1.05；依店家一份約 220 g（熟重）換算為 6 份 |
| 64 | 火鍋 | 467 | 食材加總，一份約 314 g | [愛料理 icook：白菜千層火鍋](https://icook.tw/recipes/330739)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉味醂、清酒、和風鰹魚露；加入大骨湯 300 g、沙茶醬 10 g、醬油 5 g；調整大白菜 7.1→120 g。克數依台灣常見做法估計；調整後一份約 314 g（生食材，不含湯水） |
| 65 | 炒空心菜 | 168 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炒空心菜」（author_12101）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.73，換算成店家份量（一份約 250 g，不含湯水）的 1 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 66 | 炒米粉 | 500 | 食材加總，一份約 351 g | [愛料理 icook：炒米粉(真的米做的米粉非常好吃）](https://icook.tw/recipes/453217)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉雞肉絲、洋蔥、大白菜梗、木耳、圓形米粉片；加入豬肉絲 40 g、高麗菜 60 g、乾香菇 3 g、蝦米 3 g、油蔥酥 3 g、醬油 10 g；調整紅蘿蔔 37.5→15 g。克數依台灣常見做法估計；調整後一份約 351 g；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 2 份，並補上主食（每份約 90 g 乾麵）；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 67 | 炒豆芽菜 | 147 | 食材加總，一份約 237 g | [下廚房食譜語料庫：「炒豆芽」（author_34470）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉青紅辣椒、青蔥、醬油；加入韭菜 20 g；調整豆芽 60.5→200 g、蒜頭 12.1→5 g。克數依台灣常見做法估計；調整後一份約 237 g；原食譜份量 ×1.21，換算成店家份量（原本一份約 250 g，不含湯水）的 1 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 68 | 炒高麗菜 | 60 | 食材加總，一份約 196 g | [下廚房食譜語料庫：「素炒高麗菜」（author_181215）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉香菇、太白粉、雞湯（改用水，才符合素食標籤）；調整紅蘿蔔 26.7→10 g、蒜頭 1.8→5 g。克數依台灣常見做法估計；調整後一份約 196 g；原食譜份量 ×1.07，換算成店家份量（原本一份約 250 g，不含湯水）的 3 份 |
| 69 | 炒麵 | 876 | 食材加總，一份約 312 g | [愛料理 icook：家常炒麵 - 台式料理](https://icook.tw/recipes/455106)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依店家一碗（份）的飯或麵量換算為 3 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 70 | 炸地瓜 | 497 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「炸地瓜」（author_348555）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 70 g（約為食材重量 12%）；原食譜寫「適量」的 中筋麵粉 各以 50 g 計 |
| 71 | 炸排骨 | 814 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炸排骨」（author_3731）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 121 g（約為食材重量 12%）；原食譜份量 ×1.11，換算成店家份量（一份約 250 g，不含湯水）的 5 份 |
| 72 | 炸春捲 | 367 | 食材加總，一份約 220 g | [愛料理 icook：炸春捲](https://icook.tw/recipes/330309)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜未寫炸油用量，另計吸油 91 g（約為食材重量 12%）；原食譜份量 ×1.04；依店家一份約 220 g（熟重）換算為 6 份 |
| 73 | 炸蝦 | 636 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炸蝦」（author_282300）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 42 g（約為食材重量 12%）；原食譜寫「適量」的 中筋麵粉、麵包粉 各以 50 g 計；原食譜份量 ×1.27，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 74 | 炸豆腐 | 376 | 食材加總，一份約 205 g | [下廚房食譜語料庫：「炸豆腐」（author_173660）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉雞蛋、蠔油、辣椒麵、太白粉、香菜；加入醬油膏 12 g；調整豆腐 112.5→150 g。克數依台灣常見做法估計；調整後一份約 205 g；原食譜未寫炸油用量，另計吸油 32 g（約為食材重量 12%）；原食譜份量 ×0.75，換算成店家份量（原本一份約 220 g，不含湯水）的 1 份 |
| 75 | 炸醬麵 | 819 | 食材加總，一份約 494 g | [愛料理 icook：炸醬麵](https://icook.tw/recipes/328665)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 4 份，並補上主食（每份約 90 g 乾麵）；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 40 g） |
| 76 | 炸香菇 | 366 | 食材加總，一份約 191 g | [下廚房食譜語料庫：「炸香菇」（author_200927）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉太白粉、麵粉；加入地瓜粉 25 g、九層塔 5 g；調整雞蛋 104.5→15 g、香菇 47.5→120 g。克數依台灣常見做法估計；調整後一份約 191 g；原食譜未寫炸油用量，另計吸油 25 g（約為食材重量 12%）；原食譜份量 ×0.95，換算成店家份量（原本一份約 220 g，不含湯水）的 1 份 |
| 77 | 炸魚皮 | 448 | 食材加總，一份約 146 g | [愛料理 icook：椒鹽虱目魚皮](https://icook.tw/recipes/380426)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉雞蛋、海苔；調整虱目魚皮 68.4→100 g、白胡椒粉 8.6→2 g。克數依台灣常見做法估計；調整後一份約 146 g；原食譜炸油約 120 g，只計食物吸附的油（約為食材重量 12%）14 g；原食譜份量 ×1.71，換算成店家份量（原本一份約 220 g，不含湯水）的 1 份 |
| 78 | 炸鮮奶 | 248 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「炸鮮奶（簡單，健康）」（author_25681）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 55 g（約為食材重量 12%）；原食譜寫「適量」的 麵包粉 各以 50 g 計；原食譜份量 ×1.05，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 79 | 烏龍茶 | 0 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「茶飲備料4：炭焙烏龍茶水」（author_6809）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依一杯 700 mL 分成 3 份；無糖茶，熱量約為 0 |
| 80 | 烤杏鮑菇 | 96 | 食材加總，一份約 170 g | [下廚房食譜語料庫：「烤杏鮑菇୧⍤⃝🍄（無油低卡烤箱版）」（author_20093）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉醬油、蠔油、香菜；加入醬油膏 12 g；調整杏鮑菇 116.8→150 g、白芝麻 21.9→2 g、蒜頭 14.6→5 g、辣椒粉 11.7→1 g。克數依台灣常見做法估計；調整後一份約 170 g；原食譜份量 ×1.46，換算成店家份量（原本一份約 220 g，不含湯水）的 1 份 |
| 81 | 烤玉米 | 266 | 食材加總，一份約 218 g | [下廚房食譜語料庫：「烤玉米」（author_188）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉海鮮醬、奶油、蜂蜜、沙拉油；加入醬油膏 12 g、沙茶醬 5 g；調整辣椒粉 4→1 g。克數依台灣常見做法估計；調整後一份約 218 g |
| 82 | 烤肉串 | 515 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「烤肉」（author_74868）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 220 g，不含湯水）的 4 份 |
| 83 | 烤魷魚 | 220 | 食材加總，一份約 224 g | [下廚房食譜語料庫：「烤魷魚」（author_158647）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉韓式辣椒醬、辣椒麵、孜然粉、花椒粉；加入醬油膏 8 g。克數依台灣常見做法估計；調整後一份約 224 g |
| 84 | 烤鴨 | 571 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「北京烤鴨」（author_1527）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 塞在鴨肚裡的蘋果和麵包不吃，未計入；依店家一份約 250 g 分成 7 份；時間不含風乾 |
| 85 | 燒仙草 | 414 | 食材加總，一份約 348 g | [下廚房食譜語料庫：「超好吃的燒仙草」（author_22287）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉葡萄乾、煉乳；加入黑糖 15 g、粉圓 15 g；調整熟花生 22.5→15 g。克數依台灣常見做法估計；調整後一份約 348 g；原食譜說約 2 碗；可加可不加的冰淇淋雪球未計入；原食譜沒有寫糖水，另計砂糖每碗 30 g |
| 86 | 燒餅油條 | 673 | 食材加總，一份約 150 g | [下廚房食譜語料庫：「小美版蔥香燒餅」（author_220398）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：加入油條 40 g；調整燒餅減為一個的份量（其他食材減半）。克數依台灣常見做法估計；調整後一份約 150 g；原食譜寫「適量」的 雞蛋 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（原本一份約 220 g，不含湯水）的 2 份 |
| 87 | 牛肉捲餅 | 643 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「嫩炒牛肉捲餅」（author_11167）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.1，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 88 | 牛肉湯 | 150 | 食材加總，一份約 131 g | [下廚房食譜語料庫：「牛肉湯」（author_70080）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉蒜頭、芹菜、黑胡椒、白胡椒；調整牛肉 59→100 g、米酒 53.1→10 g、醬油 17.7→5 g、蔥花 11.8→3 g、鹽 9.4→2 g。克數依台灣常見做法估計；調整後一份約 131 g（生食材，不含湯水）；原食譜份量 ×1.18，換算成店家份量（原本一份約 200 g，不含湯水）的 1 份 |
| 89 | 牛肉燴飯 | 706 | 食材加總，一份約 479 g | [下廚房食譜語料庫：「牛肉燴飯」（author_8325）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉番茄；加入紅蘿蔔 15 g；調整青椒 60→40 g、醬油 3.3→10 g。克數依台灣常見做法估計；調整後一份約 479 g；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 200 g 白飯）；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 90 | 牛軋糖 | 143 | 食藥署成品「牛軋糖」× 30 g（食材加總 141 kcal） | [下廚房食譜語料庫：「花生牛軋糖」（author_140626）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03；依店家一份約 30 g（熟重）換算為 27 份 |
| 91 | 獅子頭 | 371 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「紅燒獅子頭」（author_162113）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 250 g，不含湯水）的 4 份 |
| 92 | 玉米濃湯 | 258 | 食材加總，一份約 200 g | [愛料理 icook：玉米濃湯🌽](https://icook.tw/recipes/454569)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜寫「適量」的 奶油 各以 50 g 計 |
| 93 | 珍珠奶茶 | 744 | 食藥署成品「珍珠奶茶(去冰,全糖)」× 700 g＋「粉圓(未烹調)」× 25 g（食材加總 489 kcal） | [下廚房食譜語料庫：「珍珠奶茶」（author_54270）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.85，換算成店家份量（一份約 700 g，不含湯水）的 2 份；食藥署「珍珠奶茶」成品樣本只分析茶湯、不含珍珠，另加煮好的珍珠 60 g（以未烹調粉圓 25 g 計） |
| 94 | 甘蔗汁 | 532 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「甘蔗汁」（author_1938）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 來源沒有寫重量，以榨出一杯 700 mL 的純甘蔗汁計 |
| 95 | 甜不辣 | 471 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「甜不辣（魚蝦肉餅）」（author_10955）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 150 g（約為食材重量 12%）；原食譜份量 ×0.94，換算成店家份量（一份約 220 g，不含湯水）的 6 份 |
| 96 | 生煎包 | 642 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「生煎包」（author_239101）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 220 g，不含湯水）的 5 份 |
| 97 | 番茄炒蛋 | 186 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「番茄炒蛋」（author_1622）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉鮮奶油；調整沙拉油 3.7→8 g。克數依台灣常見做法估計；調整後一份約 250 g |
| 98 | 白斬雞 | 589 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「白切雞」（author_31362）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.94，換算成店家份量（一份約 250 g，不含湯水）的 6 份 |
| 99 | 白木耳湯 | 357 | 食材加總，一份約 169 g | [下廚房食譜語料庫：「馬蹄蓮子銀耳湯」（author_4915）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉馬蹄；加入紅棗 10 g。克數依台灣常見做法估計；調整後一份約 169 g；原食譜份量 ×0.85，換算成店家份量（原本一份約 180 g，不含湯水）的 2 份 |
| 100 | 皮蛋瘦肉粥 | 339 | 食材加總，一份約 201 g | [下廚房食譜語料庫：「皮蛋瘦肉粥（砂鍋版）」（author_105681）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豬里肌肉 各以 50 g 計；依店家一碗（份）的飯或麵量換算為 2 份 |
| 101 | 皮蛋豆腐 | 159 | 食材加總，一份約 209 g | [下廚房食譜語料庫：「皮蛋豆腐」（author_2141）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉砂糖、香醋、醬油、榨菜、鹽；加入醬油膏 15 g、柴魚片 2 g。克數依台灣常見做法估計；調整後一份約 209 g；原食譜份量 ×1.04，換算成店家份量（原本一份約 250 g，不含湯水）的 2 份 |
| 102 | 碗粿 | 596 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「碗粿」（author_25362）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.92，換算成店家份量（一份約 220 g，不含湯水）的 5 份 |
| 103 | 米粉湯 | 489 | 食材加總，一份約 286 g | [愛料理 icook：鯧魚芋頭米粉湯](https://icook.tw/recipes/377013)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉白鯧魚、芋頭、紅蔥頭、乾香菇、米酒；加入大骨湯 350 g、油豆腐 40 g；調整芹菜末 40→10 g、蔥油酥 3.3→5 g。克數依台灣常見做法估計；調整後一份約 286 g（生食材，不含湯水）；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 90 g 乾麵）；步驟寫「爆香」但原食譜沒有寫油量，湯品另計沙拉油每份 5 g（共 15 g） |
| 104 | 米苔目 | 464 | 食材加總，一份約 310 g | [愛料理 icook：家常米苔目湯](https://icook.tw/recipes/452752)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉青菜、鴻禧菇、豬肉絲、雞蛋、烏醋、沙拉油；加入肉燥 40 g、韭菜 20 g、豆芽 40 g、大骨湯 330 g。克數依台灣常見做法估計；調整後一份約 310 g（生食材，不含湯水）；原食譜只寫「1包」，米苔目以 600 g 計，換算為 3 份 |
| 105 | 粽子 | 470 | 食藥署成品「肉粽」× 200 g（食材加總 499 kcal） | [下廚房食譜語料庫：「肉粽」（author_36385）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉沙茶醬；加入油蔥酥 2 g。克數依台灣常見做法估計；依店家一份約 200 g（熟重）換算為 14 份 |
| 106 | 糖葫蘆 | 157 | 食材加總，一份約 150 g | [下廚房食譜語料庫：「糖葫蘆」（author_75979）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉山楂；加入小番茄 120 g。克數依台灣常見做法估計；調整後一份約 150 g |
| 107 | 糖醋排骨 | 784 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「糖醋排骨」（author_386222）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 91 g（約為食材重量 12%）；原食譜份量 ×0.89，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 108 | 紅油抄手 | 471 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「紅油抄手」（author_20387）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 餛飩皮 各以 50 g 計；原食譜份量 ×0.96，換算成店家份量（一份約 220 g，不含湯水）的 2 份 |
| 109 | 紅燒牛筋 | 387 | 食材加總，一份約 282 g | [下廚房食譜語料庫：「紅燒牛筋」（author_105135）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉紅椒、朝天椒；加入白蘿蔔 80 g、醬油 12 g、豆瓣醬 5 g、米酒 5 g、冰糖 3 g。克數依台灣常見做法估計；調整後一份約 282 g；原食譜份量 ×1.23，換算成店家份量（原本一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 110 | 紅燒牛肉麵 | 682 | 食材加總，一份約 486 g | [下廚房食譜語料庫：「紅燒牛肉麵」（author_404458）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 2 份，並補上主食（每份約 90 g 乾麵）；步驟寫「鍋中放油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 111 | 紅燒魚 | 316 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「紅燒魚」（author_252168）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.12，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 112 | 紅豆湯 | 301 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「紅豆湯」（author_196030）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜糖量偏少，改以每碗 35 g 計（400 g 約 9% 甜，和食藥署「仙草蜜」樣本每 100 g 含糖 8.8 g 相近） |
| 113 | 紅龜粿 | 259 | 食材加總，一份約 90 g | [愛料理 icook：紅龜粿](https://icook.tw/recipes/453683)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×0.94，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 114 | 紫菜蛋花湯 | 102 | 食材加總，一份約 64 g | [下廚房食譜語料庫：「紫菜蛋花湯（正確的做法）」（author_3606）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉紅蘿蔔、大蔥；加入蔥花 5 g；調整雞蛋 95.7→50 g、紫菜 17.4→5 g、香油 13.1→2 g、鹽 3.5→2 g。克數依台灣常見做法估計；調整後一份約 64 g（生食材，不含湯水）；原食譜份量 ×0.87，換算成店家份量（原本一份約 200 g，不含湯水）的 1 份 |
| 115 | 絲瓜蛤蜊 | 159 | 食材加總，一份約 261 g | [下廚房食譜語料庫：「絲瓜蛤蜊」（author_60830）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉小米椒；調整薑 0.9→5 g。克數依台灣常見做法估計；調整後一份約 261 g；原食譜份量 ×0.94，換算成店家份量（原本一份約 250 g，不含湯水）的 5 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 50 g） |
| 116 | 綠豆湯 | 243 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「綠豆湯」（author_52051）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉老陳皮。克數依台灣常見做法估計；調整後一份約 400 g；原食譜糖量偏少，改以每碗 35 g 計（400 g 約 9% 甜，和食藥署「仙草蜜」樣本每 100 g 含糖 8.8 g 相近） |
| 117 | 綠豆糕 | 202 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「綠豆糕」（author_196492）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 118 | 羊肉爐 | 284 | 食材加總，一份約 250 g | [愛料理 icook：私膳羊肉爐](https://icook.tw/recipes/100348)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉甘蔗、荸薺、瑤柱醬、蠔油；加入當歸 1 g、枸杞 3 g、紅棗 5 g、米酒 20 g、高麗菜 60 g。克數依台灣常見做法估計；調整後一份約 250 g（生食材，不含湯水）；原食譜寫「適量」的 豆皮 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（原本一份約 200 g，不含湯水）的 13 份 |
| 119 | 肉包 | 346 | 食藥署成品「冷凍豬肉包子」× 130 g（食材加總 322 kcal） | [愛料理 icook：菠蘿酥肉包](https://icook.tw/recipes/452903)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉玉米；調整高筋麵粉 30.3→45 g、豬絞肉 15.2→40 g、青蔥 6.1→10 g。克數依台灣常見做法估計；原食譜份量 ×0.91；依店家一份約 130 g（熟重）換算為 6 份 |
| 120 | 肉圓 | 272 | 食藥署成品「肉圓」× 200 g（食材加總 321 kcal） | [下廚房食譜語料庫：「彰化肉圓」（author_8920）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.9；依店家一份約 200 g（熟重）換算為 4 份；步驟寫「抹油」但原食譜沒有寫油量，另計沙拉油每份 2 g（共 8 g） |
| 121 | 肉羹湯 | 298 | 食材加總，一份約 400 g | [愛料理 icook：香菇肉羹湯](https://icook.tw/recipes/455070)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜 5 人份；里肌 1 盒以 300 g 計 |
| 122 | 胡椒餅 | 690 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「【食戟之靈】胡椒餅」（author_198902）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.67，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 123 | 臭臭鍋 | 310 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「聞著臭吃著香的臺灣臭臭鍋」（author_206016）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 金針菇 各以 50 g 計；原食譜份量 ×0.95，換算成店家份量（一份約 200 g，不含湯水）的 9 份 |
| 124 | 臭豆腐 | 409 | 食材加總，一份約 283 g | [下廚房食譜語料庫：「炸臭豆腐」（author_234898）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉剁椒、蠔油、香油、孜然粉、香菜；加入高麗菜 60 g、砂糖 5 g、白醋 8 g、醬油膏 10 g；調整蒜頭 4.2→5 g。克數依台灣常見做法估計；調整後一份約 283 g；原食譜未寫炸油用量，另計吸油 84 g（約為食材重量 12%）；原食譜份量 ×1.13，換算成店家份量（原本一份約 220 g，不含湯水）的 4 份 |
| 125 | 芋圓 | 428 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「芋圓」（author_371896）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.02，換算成店家份量（一份約 180 g，不含湯水）的 6 份；步驟寫放入糖水但原食譜沒有寫糖量，另計砂糖每碗 25 g（約 100 kcal，營養師公布的一碗糖水數字） |
| 126 | 芋頭糕 | 574 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「芋頭糕（富糕）」（author_73423）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.98，換算成店家份量（一份約 220 g，不含湯水）的 7 份 |
| 127 | 芒果冰 | 467 | 食材加總，一份約 450 g | [下廚房食譜語料庫：「芒果雪花冰」（author_9007）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.73，換算成店家份量（一份約 450 g，不含湯水）的 1 份；原食譜只寫「適量芒果」，也沒有寫冰磚的糖；改以店家一碗估：芒果 200 g、冰磚加砂糖 25 g、另淋煉乳 30 g（冰底約 260 kcal，營養師公布的牛奶雪花冰底為 250 kcal） |
| 128 | 花枝丸 | 291 | 食材加總，一份約 101 g | [愛料理 icook：花枝丸青花菜 / 家常菜](https://icook.tw/recipes/453453)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉青花菜、蒜瓣、黑胡椒粒、五香粉；調整花枝丸 83.3→120 g、白胡椒粉 0.6→1 g。克數依台灣常見做法估計；調整後一份約 101 g；花枝丸以每顆 25 g 計；原食譜未寫炸油用量，另計吸油 30 g（約為花枝丸重量 12%）；依店家一份約 250 g 分成 3 份 |
| 129 | 花生湯 | 560 | 食材加總，一份約 150 g | [下廚房食譜語料庫：「花生湯」（author_165860）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉西米。克數依台灣常見做法估計；調整後一份約 150 g；原食譜份量 ×0.9，換算成店家份量（原本一份約 180 g，不含湯水）的 3 份 |
| 130 | 花生麻糬 | 288 | 食材加總，一份約 109 g | [愛料理 icook：手工牛奶麻糬｜抹茶｜原味｜](https://icook.tw/recipes/455223)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉芝麻粉、抹茶粉；調整砂糖 5→8 g、花生粉 6.7→15 g。克數依台灣常見做法估計；調整後一份約 109 g；依一份約 100 g 分成 3 份 |
| 131 | 苦瓜排骨湯 | 324 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「苦瓜排骨湯」（author_214611）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 200 g，不含湯水）的 5 份 |
| 132 | 苦瓜炒蛋 | 209 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「苦瓜炒蛋」（author_362380）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.93，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 133 | 茶葉蛋 | 81 | 食藥署成品「茶葉蛋(市售)」× 55 g（食材加總 85 kcal） | [愛料理 icook：茶葉蛋](https://icook.tw/recipes/343842)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉朝天椒。克數依台灣常見做法估計；原食譜份量 ×1.09；依店家一份約 55 g（熟重）換算為 14 份 |
| 134 | 草仔粿 | 246 | 食材加總，一份約 105 g | [下廚房食譜語料庫：「台灣小點:草仔粿」（author_216985）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 「適量」的醬油、油蔥酥、食用油各以 10 g 計；依一個約 105 g 分成 8 份 |
| 135 | 菜脯蛋 | 262 | 食材加總，一份約 160 g | [下廚房食譜語料庫：「菜脯蛋」（author_61604）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：調整雞蛋 222.8→110 g、香蔥 20.2→10 g、菜脯 6.8→30 g。克數依台灣常見做法估計；調整後一份約 160 g；原食譜份量 ×1.35，換算成店家份量（原本一份約 250 g，不含湯水）的 1 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 136 | 菜頭粿 | 205 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「菜頭粿」（author_114365）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.02，換算成店家份量（一份約 220 g，不含湯水）的 15 份 |
| 137 | 蒙古烤肉 | 160 | 食材加總，一份約 250 g | [愛料理 icook：蒙古烤肉-下飯料理](https://icook.tw/recipes/454683)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×0.79，換算成店家份量（一份約 250 g，不含湯水）的 1 份 |
| 138 | 蒜炒花椰菜 | 145 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「蒜炒花椰菜」（author_27512）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 139 | 蒜蒸蛤蜊 | 91 | 食材加總，一份約 248 g | [下廚房食譜語料庫：「酒蒸蛤蜊」（author_260）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉白葡萄酒、奶油、乾辣椒；加入米酒 20 g；調整蒜頭 4.2→8 g。克數依台灣常見做法估計；調整後一份約 248 g；原食譜份量 ×0.84，換算成店家份量（原本一份約 250 g，不含湯水）的 2 份 |
| 140 | 蒸蛋 | 96 | 食藥署成品「蒸蛋平均值」× 150 g（食材加總 118 kcal） | [下廚房食譜語料庫：「蒸蛋」（author_9612）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.85；依店家一份約 150 g（熟重）換算為 3 份 |
| 141 | 蔥油餅 | 458 | 食藥署成品「蔥油餅」× 150 g（食材加總 431 kcal） | [下廚房食譜語料庫：「蔥油餅 12M+」（author_14003）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：調整沙拉油 1.8→8 g、蔥花 1.8→15 g。克數依台灣常見做法估計；原食譜份量 ×1.11；依店家一份約 150 g（熟重）換算為 6 份 |
| 142 | 蔥花捲 | 541 | 食材加總，一份約 229 g | [下廚房食譜語料庫：「蔥花捲」（author_79125）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：調整蔥花 2.7→12 g。克數依台灣常見做法估計；調整後一份約 229 g；原食譜份量 ×0.8；依店家一份約 220 g（熟重）換算為 3 份 |
| 143 | 薑母鴨 | 357 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「薑母鴨」（author_15418）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.09，換算成店家份量（一份約 200 g，不含湯水）的 4 份 |
| 144 | 薑絲炒大腸 | 503 | 食材加總，一份約 290 g | [下廚房食譜語料庫：「薑絲大腸（清淡版）」（author_364907）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉蠔油、老薑、乾辣椒、八角、花椒；加入嫩薑 50 g；調整醬油 17.1→5 g、白醋 17.1→25 g。克數依台灣常見做法估計；調整後一份約 290 g；原食譜份量 ×1.14，換算成店家份量（原本一份約 250 g，不含湯水）的 3 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 145 | 藥燉排骨 | 537 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「黑色藥膳排骨」（author_148440）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.86，換算成店家份量（一份約 200 g，不含湯水）的 2 份 |
| 146 | 蘿蔔排骨湯 | 254 | 食材加總，一份約 207 g | [下廚房食譜語料庫：「蘿蔔排骨湯」（author_937）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉玉米；調整蘿蔔 44.9→120 g。克數依台灣常見做法估計；調整後一份約 207 g（生食材，不含湯水） |
| 147 | 蘿蔔糕 | 372 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「蘿蔔糕」（author_289359）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豬後腿肉 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（一份約 220 g，不含湯水）的 6 份 |
| 148 | 虱目魚湯 | 500 | 食材加總，一份約 165 g | [愛料理 icook：貢丸虱目魚肚湯](https://icook.tw/recipes/454827)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉貢丸；調整蔥花 14.5→5 g、嫩薑絲 0.5→5 g。克數依台灣常見做法估計；調整後一份約 165 g（生食材，不含湯水）；原食譜份量 ×1.09，換算成店家份量（原本一份約 200 g，不含湯水）的 3 份 |
| 149 | 虱目魚粥 | 331 | 食材加總，一份約 190 g | [下廚房食譜語料庫：「芹菜蝨目魚粥」（author_143）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 熟白飯 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 75 g 肉料換算為 3 份，並補上主食（每份約 100 g 白飯） |
| 150 | 蚵仔煎 | 538 | 食藥署成品「蚵仔煎」× 280 g（食材加總 490 kcal） | [下廚房食譜語料庫：「牡蠣煎」（author_70099）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.9，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「平底鍋放油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 151 | 蚵仔麵線 | 315 | 食材加總，一份約 317 g | [下廚房食譜語料庫：「蚵仔麵線」（author_1024）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 300 g 紅麵線依店家一碗約 72 g（乾重）分成 4 碗；雞架只用來熬湯，不計熱量 |
| 152 | 蛋塔 | 226 | 食藥署成品「蛋塔」× 60 g（食材加總 347 kcal） | [下廚房食譜語料庫：「蛋撻（全蛋液）」（author_6498）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：加入低筋麵粉 20 g、奶油 12 g。克數依台灣常見做法估計；原食譜份量 ×1.03，換算成店家份量（一份約 90 g，不含湯水）的 4 份 |
| 153 | 蛋炒飯 | 736 | 食材加總，一份約 395 g | [下廚房食譜語料庫：「蛋炒飯」（author_20463）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉小黃瓜、紅蘿蔔；調整青蔥 7.5→12 g。克數依台灣常見做法估計；調整後一份約 395 g；依店家一碗（份）的飯或麵量換算為 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 154 | 蛋花湯 | 110 | 食材加總，一份約 60 g | [下廚房食譜語料庫：「黃瓜西紅柿蛋花湯」（author_32254）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉番茄、小黃瓜、豬油；加入大骨湯 250 g、香油 2 g；調整雞蛋 28.3→50 g、蔥節 5.2→5 g、鹽 3.6→2 g。克數依台灣常見做法估計；調整後一份約 60 g（生食材，不含湯水）；原食譜份量 ×1.03，換算成店家份量（原本一份約 200 g，不含湯水）的 2 份 |
| 155 | 蛋餅 | 354 | 食材加總，一份約 200 g | [愛料理 icook：手工軟蛋餅](https://icook.tw/recipes/454140)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜未寫煎油，另計 5 g；一份約 200 g |
| 156 | 蛋黃酥 | 277 | 食藥署成品「蛋黃酥」× 60 g（食材加總 267 kcal） | [下廚房食譜語料庫：「《Tinrry+》蛋黃酥」（author_2919）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.97；依店家一份約 60 g（熟重）換算為 25 份 |
| 157 | 蛤蜊湯 | 64 | 食材加總，一份約 176 g | [下廚房食譜語料庫：「蛤蜊湯」（author_48516）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉醬油、沙拉油、蒜頭、乾辣椒；調整米酒 18→5 g、生薑 2.7→5 g。克數依台灣常見做法估計；調整後一份約 176 g（生食材，不含湯水）；原食譜份量 ×0.9，換算成店家份量（原本一份約 200 g，不含湯水）的 3 份 |
| 158 | 蝦仁炒飯 | 595 | 食材加總，一份約 352 g | [愛料理 icook：蝦仁蛋炒飯](https://icook.tw/recipes/453389)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉番茄醬、蝦醬；加入鹽 1 g；調整蝦仁 40→50 g。克數依台灣常見做法估計；調整後一份約 352 g；依店家一碗（份）的飯或麵量換算為 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 159 | 蝦捲 | 348 | 食材加總，一份約 205 g | [愛料理 icook：酥炸花枝蝦捲](https://icook.tw/recipes/452635)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉花枝蝦漿、米紙；加入魚漿 40 g、豆腐皮 15 g、青蔥 10 g、地瓜粉 10 g；調整蝦仁 19.8→60 g。克數依台灣常見做法估計；調整後一份約 205 g；原食譜未寫炸油用量，另計吸油 95 g（約為食材重量 12%） |
| 160 | 蠔油生菜 | 185 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「蠔油生菜」（author_7577）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.72，換算成店家份量（一份約 250 g，不含湯水）的 1 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 161 | 豆皮壽司 | 485 | 食藥署成品「壽司(豆皮壽司)」× 250 g（食材加總 383 kcal） | [下廚房食譜語料庫：「稻荷壽司」（author_1330）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.86；依店家一份約 250 g（熟重）換算為 2 份 |
| 162 | 豆花 | 352 | 食藥署成品「豆花(花生)」× 400 g＋花生 20 g（食材加總 486 kcal） | [下廚房食譜語料庫：「花生豆花」（author_8920）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 黃豆磨漿後會濾掉豆渣，所以食材加總會比實際高；依一碗約 400 g 分成 8 份；食材表補上煮糖水的砂糖，每碗 25 g；食藥署「豆花(花生)」成品樣本已含糖水，但花生很少，另加花生 20 g |
| 163 | 豬肉乾 | 429 | 食材加總，一份約 226 g | [下廚房食譜語料庫：「豬肉乾」（author_381247）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉白酒、麻椒粉、辣椒粉；加入米酒 5 g；調整醬油 3.4→8 g、砂糖 1.7→15 g。克數依台灣常見做法估計；調整後一份約 226 g；原食譜份量 ×1.02，換算成店家份量（原本一份約 220 g，不含湯水）的 3 份 |
| 164 | 豬肝湯 | 255 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「豬肝湯」（author_83879）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.72，換算成店家份量（一份約 200 g，不含湯水）的 1 份 |
| 165 | 豬腳 | 592 | 食藥署成品「滷豬腳」× 250 g（食材加總 569 kcal） | [下廚房食譜語料庫：「滷豬腳」（author_209）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.07，換算成店家份量（一份約 250 g，不含湯水）的 5 份 |
| 166 | 豬腳麵線 | 720 | 食材加總，一份約 397 g | [下廚房食譜語料庫：「滷豬腳麵線」（author_81833）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉蘋果汽水、紫洋蔥、乾辣椒；加入冰糖 4 g、青蔥 5 g；調整醬油 6.1→10 g。克數依台灣常見做法估計；調整後一份約 397 g；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 20 份，並補上主食（每份約 90 g 乾麵） |
| 167 | 貢丸湯 | 248 | 食材加總，一份約 96 g | [愛料理 icook：#114 大黃瓜貢丸湯](https://icook.tw/recipes/363784)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉小黃瓜、鰹魚粉；加入大骨湯 300 g、油蔥酥 1 g；調整貢丸 73→80 g、芹菜 29.2→10 g、鹽 5.5→2 g。克數依台灣常見做法估計；調整後一份約 96 g（生食材，不含湯水）；原食譜份量 ×0.73，換算成店家份量（原本一份約 200 g，不含湯水）的 1 份 |
| 168 | 車輪餅 | 187 | 食藥署成品「車輪餅(紅豆)」× 100 g（食材加總 247 kcal） | [下廚房食譜語料庫：「紅豆餅」（author_8171）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 169 | 酒釀蛋 | 322 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「酒釀蛋」（author_84358）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.62，換算成店家份量（一份約 180 g，不含湯水）的 1 份 |
| 170 | 酥炸蚵仔 | 457 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「蚵仔酥」（author_16797）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 45 g（約為食材重量 12%）；原食譜寫「適量」的 地瓜粉 各以 50 g 計；原食譜份量 ×1.18，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 171 | 酸梅湯 | 204 | 食材加總，一份約 695 g | [下廚房食譜語料庫：「酸梅湯」（author_296643）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉薄荷葉。克數依台灣常見做法估計；調整後一份約 695 g；原食譜份量 ×1.06，換算成店家份量（原本一份約 700 g，不含湯水）的 2 份 |
| 172 | 酸辣湯 | 155 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「酸辣湯」（author_34592）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豬里肌肉、青花菜、嫩豆腐 各以 50 g 計；原食譜份量 ×0.7，換算成店家份量（一份約 200 g，不含湯水）的 1 份 |
| 173 | 醉雞 | 421 | 食材加總，一份約 250 g | [愛料理 icook：紹興醉雞](https://icook.tw/recipes/401713)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 去骨雞腿每片以 200 g 計，2 片分成 2 份；紹興酒是浸泡用，只計入約 2 成 |
| 174 | 金瓜米粉 | 399 | 食材加總，一份約 346 g | [下廚房食譜語料庫：「金瓜米粉 (金玉滿堂)」（author_8088）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 3 份 |
| 175 | 鍋貼 | 595 | 食藥署成品「豬肉鍋貼」× 250 g（食材加總 475 kcal） | [下廚房食譜語料庫：「鍋貼」（author_53577）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉小芹菜、香菇、紅蘿蔔；加入高麗菜 60 g；調整香蔥 3→8 g（原本誤用食用油的樣品，煎鍋貼的油 3 g 另外列出）。克數依台灣常見做法估計；原食譜份量 ×0.91；依店家一份約 250 g（熟重）換算為 3 份 |
| 176 | 鐵蛋 | 288 | 食藥署成品「雞鐵蛋」× 100 g（食材加總 320 kcal） | [下廚房食譜語料庫：「臺灣鐵蛋」（author_15）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.89，換算成店家份量（一份約 220 g，不含湯水）的 3 份 |
| 177 | 鑲豆腐 | 277 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「釀豆腐」（author_339717）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.1，換算成店家份量（一份約 250 g，不含湯水）的 4 份 |
| 178 | 關東煮 | 198 | 食材加總，一份約 219 g | [下廚房食譜語料庫：「おでん/關東煮（好侍關東煮湯料版）」（author_112197）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉牛肉丸、海參；加入貢丸 15 g、旗魚丸 15 g。克數依台灣常見做法估計；調整後一份約 219 g（生食材，不含湯水）；原食譜份量 ×1.03，換算成店家份量（原本一份約 200 g，不含湯水）的 13 份 |
| 179 | 陽春麵 | 428 | 食材加總，一份約 347 g | [下廚房食譜語料庫：「清湯麵」（author_30404）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉雞蛋；加入油蔥酥 3 g、豬油 5 g；調整青蔥 30→5 g。克數依台灣常見做法估計；調整後一份約 347 g（生食材，不含湯水）；依店家一碗（份）的飯或麵量換算為 1 份 |
| 180 | 雞排 | 522 | 食材加總，一份約 232 g | [下廚房食譜語料庫：「炸雞排」（author_7404）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉天婦羅粉、麵包糠、蠔油；加入地瓜粉 35 g；調整雞胸肉 94.6→120 g。克數依台灣常見做法估計；調整後一份約 232 g；原食譜未寫炸油用量，另計吸油 55 g（約為食材重量 12%）；原食譜份量 ×0.86，換算成店家份量（原本一份約 220 g，不含湯水）的 2 份 |
| 181 | 雞腳 | 401 | 食材加總，一份約 215 g | [下廚房食譜語料庫：「滷雞腳」（author_7827）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉豆腐乳汁；調整醬油 11.4→15 g。克數依台灣常見做法估計；調整後一份約 215 g |
| 182 | 雞腿飯 | 909 | 食材加總，一份約 412 g | [下廚房食譜語料庫：「雞腿飯」（author_93869）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉蜂蜜。克數依台灣常見做法估計；調整後一份約 412 g；原食譜未寫炸油用量，另計吸油 70 g（約為食材重量 12%）；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 200 g 白飯） |
| 183 | 雞蛋糕 | 254 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「雞蛋糕」（author_282641）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.08，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 184 | 雪花冰 | 268 | 食材加總，一份約 240 g | [下廚房食譜語料庫：「芒果牛奶綿綿冰（另有無刨冰機做刨冰小竅門～）」（author_18444）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉芒果肉、檸檬汁；調整鮮奶 158.4→200 g、細砂糖 63.8→20 g、煉乳 5.5→20 g。克數依台灣常見做法估計；調整後一份約 240 g；原食譜份量 ×0.88，換算成店家份量（原本一份約 450 g，不含湯水）的 2 份 |
| 185 | 韭菜盒 | 326 | 食藥署成品「韭菜盒子」× 150 g（食材加總 270 kcal） | [下廚房食譜語料庫：「韭菜盒子（蝦仁雞蛋粉絲）」（author_124740）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉蝦仁；調整韭菜 31.5→42 g。克數依台灣常見做法估計；原食譜寫「適量」的 黑木耳 各以 50 g 計；原食譜份量 ×1.05；依店家一份約 150 g（熟重）換算為 10 份 |
| 186 | 飯糰 | 770 | 食藥署成品「糯米飯糰」× 230 g（食材加總 594 kcal） | [下廚房食譜語料庫：「餈飯糰」（author_117491）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉沙拉油、鹹蛋黃；加入菜脯 10 g。克數依台灣常見做法估計；依店家一碗（份）的飯或麵量換算為 1 份 |
| 187 | 餛飩湯 | 413 | 食材加總，一份約 199 g | [愛料理 icook：川味餛飩小吃，紅油炒手在家輕鬆做](https://icook.tw/recipes/453046)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉紅油辣椒。克數依台灣常見做法估計；調整後一份約 199 g（生食材，不含湯水）；原食譜份量 ×0.96，換算成店家份量（原本一份約 200 g，不含湯水）的 7 份 |
| 188 | 餛飩麵 | 489 | 食材加總，一份約 445 g | [下廚房食譜語料庫：「鮮蝦餛飩麵」（author_154288）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉蝦仁、韭黃、雞蛋、瑤柱、太白粉；加入小白菜 50 g、青蔥 5 g、油蔥酥 3 g；調整餛飩皮 83.3→35 g、豬肉糜 33.3→60 g。克數依台灣常見做法估計；調整後一份約 445 g（生食材，不含湯水）；依店家一碗（份）的飯或麵量換算為 3 份 |
| 189 | 饅頭 | 248 | 食藥署成品「白饅頭」× 100 g（食材加總 240 kcal） | [下廚房食譜語料庫：「牛奶饅頭」（author_189135）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.96；依店家一份約 100 g（熟重）換算為 7 份 |
| 190 | 高麗菜捲 | 240 | 食材加總，一份約 217 g | [愛料理 icook：高麗菜捲](https://icook.tw/recipes/355494)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 配料依台灣原味調整（每份）：拿掉鰹魚粉；加入豬絞肉 50 g；調整高麗菜 169.5→120 g、青蔥 33.9→10 g、全蛋 15.5→8 g。克數依台灣常見做法估計；調整後一份約 217 g；原食譜份量 ×1.13，換算成店家份量（原本一份約 250 g，不含湯水）的 4 份 |
| 191 | 鬆餅 | 386 | 食藥署成品「鬆餅」× 150 g（食材加總 335 kcal） | [愛料理 icook：簡單做「麵包超人鬆餅」這麼可愛可以嗎！？](https://icook.tw/recipes/453044)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 配料依台灣原味調整（每份）：拿掉草莓、巧克力；加入奶油 5 g。克數依台灣常見做法估計；依店家一份約 150 g（熟重）換算為 3 份；步驟寫「刷油」但原食譜沒有寫油量，另計沙拉油每份 2 g（共 6 g） |
| 192 | 魚丸湯 | 240 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「魚丸湯」（author_93372）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.04，換算成店家份量（一份約 200 g，不含湯水）的 3 份 |
| 193 | 魚湯米粉 | 599 | 食材加總，一份約 477 g | [下廚房食譜語料庫：「魚粉✨魚湯米粉」（author_47068）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉豆芽、木耳、乾辣椒、花椒；加入芹菜 10 g；調整薑 3→5 g。克數依台灣常見做法估計；調整後一份約 477 g（生食材，不含湯水）；原食譜寫「適量」的 米粉 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 90 g 乾麵）；步驟寫「爆香」但原食譜沒有寫油量，湯品另計沙拉油每份 5 g（共 15 g） |
| 194 | 魷魚羹 | 166 | 食材加總，一份約 178 g | [下廚房食譜語料庫：「魷魚羹」（author_1257）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉味精；調整竹筍 99→60 g、旗魚魚漿 66→30 g、魷魚 1.7→60 g。克數依台灣常見做法估計；調整後一份約 178 g（生食材，不含湯水） |
| 195 | 鮮蝦餛飩 | 322 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「鮮蝦餛飩」（author_15647）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 200 g，不含湯水）的 4 份 |
| 196 | 鱔魚意麵 | 663 | 食材加總，一份約 479 g | [下廚房食譜語料庫：「臺南鱔魚意麵」（author_1024）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 197 | 鳳梨蝦球 | 462 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「鳳梨蝦球」（author_8920）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 156 g（約為食材重量 12%）；原食譜寫「適量」的 中筋麵粉 各以 50 g 計；原食譜份量 ×1.03，換算成店家份量（一份約 250 g，不含湯水）的 6 份 |
| 198 | 鳳梨酥 | 218 | 食藥署成品「鳳梨酥」× 45 g（食材加總 162 kcal） | [下廚房食譜語料庫：「鳳梨酥」（author_22941）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 199 | 鴨舌 | 376 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「鴨舌」（author_341454）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.83，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 200 | 鴨血 | 122 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「麻辣鴨血」（author_4106）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.28，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 201 | 鴨賞 | 304 | 食藥署成品「鴨賞」× 100 g（食材加總 446 kcal） | [愛料理 icook：蒜苗炒鴨賞](https://icook.tw/recipes/455046)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×0.89；依店家一份約 100 g（熟重）換算為 2 份；步驟寫「熱鍋放少許油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 202 | 鵝肉 | 570 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「鹽水鵝」（author_13838）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一份約 250–300 g 分成 2 份 |
| 203 | 鹹水雞 | 505 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「鹽水雞」（author_9466）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.95，換算成店家份量（一份約 220 g，不含湯水）的 7 份 |
| 204 | 鹹豆漿 | 413 | 食材加總，一份約 570 g | [下廚房食譜語料庫：「鹹豆漿·搭配油條不油膩」（author_9270）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 食藥署「鹹豆漿」成品樣本每 100 g 只有 37 kcal，和無糖豆漿差不多，推測沒有加油條，所以改用食材加總 |
| 205 | 鹹豆花 | 375 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「豆腐腦」（author_52542）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.89，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 206 | 鹽酥雞 | 542 | 食材加總，一份約 217 g | [下廚房食譜語料庫：「鹽酥雞」（author_1220）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉麵包糠；調整地瓜粉 15.8→28 g。克數依台灣常見做法估計；調整後一份約 217 g；原食譜未寫炸油用量，另計吸油 75 g（約為食材重量 12%）；原食譜份量 ×0.95，換算成店家份量（原本一份約 220 g，不含湯水）的 3 份 |
| 207 | 麻婆豆腐 | 350 | 食材加總，一份約 250 g | [愛料理 icook：麻婆豆腐](https://icook.tw/recipes/336502)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×1.02，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 208 | 麻油雞 | 433 | 食材加總，一份約 248 g | [下廚房食譜語料庫：「麻油雞」（author_2156）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉青蔥、砂糖；調整米酒 13.8→60 g、薑 3.7→20 g。克數依台灣常見做法估計；調整後一份約 248 g（生食材，不含湯水）；原食譜份量 ×0.92，換算成店家份量（原本一份約 200 g，不含湯水）的 3 份 |
| 209 | 麻糬 | 233 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「台式麻糬」（author_24685）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的花生粉、黑芝麻各以 50 g 計；依一份約 90 g（含水）分成 15 份；時間不含泡米 |
| 210 | 麻辣鍋 | 484 | 食材加總，一份約 379 g | [下廚房食譜語料庫：「麻辣鍋」（author_249653）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 配料依台灣原味調整（每份）：拿掉豬里肌、小杏鮑菇、蒜苗、蛋白、太白粉；加入五花肉片 60 g、鴨血 80 g、豆腐 80 g、高麗菜 80 g、金針菇 30 g、沙拉油 10 g。克數依台灣常見做法估計；調整後一份約 379 g（生食材，不含湯水）；原食譜份量 ×0.98，換算成店家份量（原本一份約 200 g，不含湯水）的 4 份 |
| 211 | 麻醬麵 | 448 | 食材加總，一份約 280 g | [下廚房食譜語料庫：「芝麻醬麵」（author_1726）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 10 份 |
