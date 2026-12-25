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
| 1 | 三明治 | 412 | 食藥署成品「火腿蛋三明治」× 150 g（食材加總 377 kcal） | [下廚房食譜語料庫：「早餐三明治」（author_158218）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.71，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 2 | 三杯中卷 | 426 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「三杯小卷」（author_10914）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 三杯的「1杯」以 60 mL 小杯計；約 430 g 分成 2 份 |
| 3 | 三杯雞 | 491 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「三杯雞」（author_194）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.93，換算成店家份量（一份約 250 g，不含湯水）的 6 份 |
| 4 | 乾麵 | 821 | 食材加總，一份約 480 g | [愛料理 icook：酢醬乾麵🍜](https://icook.tw/recipes/327948)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜寫「適量」的 小黃瓜 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 90 g 乾麵）；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 5 | 仙草 | 140 | 食藥署成品「仙草蜜」× 400 g（食材加總 97 kcal） | [下廚房食譜語料庫：「仙草」（author_42488）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依一碗約 400 g 分成 4 份 |
| 6 | 佛跳牆 | 372 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「佛跳牆（家宴）」（author_206247）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 200 g，不含湯水）的 11 份 |
| 7 | 冬瓜茶 | 231 | 食藥署成品「冬瓜茶」× 700 g（食材加總 195 kcal） | [下廚房食譜語料庫：「冬瓜茶」（author_3005）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.91，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 8 | 剉冰 | 357 | 食材加總，一份約 450 g | [下廚房食譜語料庫：「草莓煉乳剉冰」（author_8088）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.31，換算成店家份量（一份約 450 g，不含湯水）的 1 份 |
| 9 | 台式刈包 | 647 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「荷葉餅夾酸菜花生粉五花肉（刈包配方的餡）」（author_39606）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.95，換算成店家份量（一份約 220 g，不含湯水）的 3 份 |
| 10 | 咖哩飯 | 1048 | 食材加總，一份約 625 g | [下廚房食譜語料庫：「快手兒童臘腸咖哩飯」（author_24478）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 1 份，並補上主食（每份約 200 g 白飯） |
| 11 | 嘉義火雞肉飯 | 493 | 食材加總，一份約 326 g | [下廚房食譜語料庫：「嘉義雞肉飯」（author_1968）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 熟白飯 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 112 g 肉料換算為 2 份，並補上主食（每份約 150 g 白飯） |
| 12 | 四神湯 | 355 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「四神湯」（author_25516）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 200 g，不含湯水）的 3 份 |
| 13 | 回鍋肉 | 622 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「回鍋肉」（author_4216）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 青椒 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 14 | 地瓜球 | 260 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「地瓜球」（author_187841）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 62 g（約為食材重量 12%）；原食譜份量 ×0.93，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 15 | 地瓜粥 | 231 | 食材加總，一份約 175 g | [下廚房食譜語料庫：「地瓜粥」（author_15030）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 4 份 |
| 16 | 地瓜葉 | 280 | 食材加總，一份約 250 g | [愛料理 icook：古早味鴨油拌地瓜葉/清粥小菜](https://icook.tw/recipes/329978)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×0.91，換算成店家份量（一份約 250 g，不含湯水）的 1 份 |
| 17 | 塔香炒蛤蜊 | 198 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炒蛤蜊」（author_216819）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 70 g） |
| 18 | 塔香茄子 | 175 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「塔香茄子（健康少油）」（author_7168）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.09，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 19 | 壽司 | 564 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「壽司(紫菜包飯)」（author_332635）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.95，換算成店家份量（一份約 400 g，不含湯水）的 2 份 |
| 20 | 夜市牛排 | 683 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「【三島廚房】蒜香鐵板牛排」（author_150434）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.57，換算成店家份量（一份約 400 g，不含湯水）的 1 份 |
| 21 | 大腸包小腸 | 782 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「【大腸包小腸】大腸包小腸，饞得兩眼淚汪汪！」（author_126）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.96，換算成店家份量（一份約 400 g，不含湯水）的 9 份 |
| 22 | 大腸麵線 | 438 | 食材加總，一份約 301 g | [下廚房食譜語料庫：「大腸面線」（author_195322）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜沒有寫麵線用量，依店家一碗補紅麵線 72 g（乾重）；原食譜寫「適量」的 高麗菜 以 50 g 計；500 g 大腸分成 5 碗 |
| 23 | 太陽餅 | 276 | 食藥署成品「太陽餅」× 60 g（食材加總 269 kcal） | [下廚房食譜語料庫：「太陽餅」（author_30462）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豆皮 各以 50 g 計；依店家一份約 60 g（熟重）換算為 12 份 |
| 24 | 奶茶 | 351 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「廣東口味的港式奶茶」（author_90853）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.31，換算成店家份量（一份約 700 g，不含湯水）的 2 份 |
| 25 | 客家小炒 | 308 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「客家小炒」（author_1957）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 26 | 客家粄條 | 436 | 食材加總，一份約 642 g | [愛料理 icook：素食版的粄條😋 蔬炒粄條🤤](https://icook.tw/recipes/453014)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依店家一碗（份）的飯或麵量換算為 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 27 | 宮保雞丁 | 588 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「宮保雞丁【大師的菜】」（author_9330）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 28 | 小籠包 | 581 | 食藥署成品「小籠包」× 240 g（食材加總 729 kcal） | [下廚房食譜語料庫：「小籠包」（author_217744）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.94，換算成店家份量（一份約 220 g，不含湯水）的 6 份 |
| 29 | 左宗棠雞 | 619 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「左宗棠雞」（author_14445）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 92 g（約為食材重量 12%）；原食譜份量 ×0.87，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 30 | 年糕 | 242 | 食藥署成品「冷藏甜年糕」× 100 g（食材加總 273 kcal） | [下廚房食譜語料庫：「紅糖年糕」（author_147763）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.04，換算成店家份量（一份約 90 g，不含湯水）的 11 份；步驟寫「抹油」但原食譜沒有寫油量，另計沙拉油每份 2 g（共 22 g） |
| 31 | 愛玉 | 138 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「愛玉」（author_9316）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 檸檬汁 各以 50 g 計；原食譜份量 ×1.02，換算成店家份量（一份約 400 g，不含湯水）的 7 份 |
| 32 | 擂茶 | 179 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「Vitamix版-擂茶」（author_15182）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 擂茶泥分成 8 杯，每杯沖成約 250 mL |
| 33 | 擔仔麵 | 372 | 食藥署成品「擔仔麵」× 300 g（食材加總 315 kcal） | [下廚房食譜語料庫：「【食戟之靈】隨性擔仔麵」（author_198902）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 90 g 肉料換算為 1 份，並補上主食（每份約 54 g 乾麵）；依店家一份約 300 g（熟重）換算為 3 份 |
| 34 | 擔擔麵 | 777 | 食材加總，一份約 362 g | [下廚房食譜語料庫：「擔擔麵（重慶小面幹拌）」（author_84401）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 1 份 |
| 35 | 月餅 | 503 | 食藥署成品「月餅(棗泥)」× 120 g（食材加總 403 kcal） | [下廚房食譜語料庫：「廣式月餅（蜜豆綠豆沙）」（author_37807）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依一個約 120 g 分成 8 份 |
| 36 | 木瓜牛奶 | 294 | 食藥署成品「木瓜牛奶」× 700 g（食材加總 396 kcal） | [下廚房食譜語料庫：「木瓜牛奶」（author_154229）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.79，換算成店家份量（一份約 700 g，不含湯水）的 1 份 |
| 37 | 杏仁豆腐 | 312 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「杏仁豆腐」（author_3202）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.88，換算成店家份量（一份約 180 g，不含湯水）的 2 份 |
| 38 | 東坡肉 | 650 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「東坡肉」（author_244482）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 39 | 棉花糖 | 116 | 食材加總，一份約 30 g | [下廚房食譜語料庫：「棉花糖機棉花糖」（author_44805）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 來源食譜每次放 15 g 砂糖；夜市一支比較大，以放兩次糖、共 30 g 估算 |
| 40 | 棺材板 | 528 | 食藥署成品「棺材板」× 200 g（食材加總 583 kcal） | [下廚房食譜語料庫：「棺材板」（author_8920）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 87 g（約為食材重量 12%）；原食譜份量 ×1.08，換算成店家份量（一份約 220 g，不含湯水）的 4 份 |
| 41 | 椒鹽蝦 | 442 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「椒鹽蝦」（author_290）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 40 g（約為食材重量 12%）；原食譜份量 ×0.67，換算成店家份量（一份約 250 g，不含湯水）的 1 份 |
| 42 | 檸檬愛玉 | 371 | 食藥署成品「檸檬愛玉凍」× 700 g（食材加總 152 kcal） | [下廚房食譜語料庫：「檸檬愛玉」（author_436）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 700 g，不含湯水）的 4 份 |
| 43 | 水果茶 | 260 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「水果茶」（author_185972）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.04，換算成店家份量（一份約 250 g，不含湯水）的 10 份 |
| 44 | 水煎包 | 365 | 食藥署成品「水煎包」× 220 g（食材加總 468 kcal） | [下廚房食譜語料庫：「煎包」（author_12729）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.13，依店家一份 2 顆（約 220 g，含麵團的水）分成 7 份 |
| 45 | 水餃 | 588 | 食藥署成品「冷凍豬肉熟水餃」× 250 g（食材加總 389 kcal） | [愛料理 icook：高麗菜水餃](https://icook.tw/recipes/401629)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×1.02，換算成店家份量（一份約 220 g，不含湯水）的 9 份 |
| 46 | 沙茶牛肉 | 550 | 食材加總，一份約 250 g | [愛料理 icook：沙茶牛肉](https://icook.tw/recipes/342290)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×0.83，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 47 | 油條 | 331 | 食藥署成品「油條」× 60 g（食材加總 207 kcal） | [下廚房食譜語料庫：「油條」（author_14228）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 24.0 g（約為食材重量 12%）；原食譜份量 ×1.07；依店家一份約 60 g（熟重）換算為 8 份 |
| 48 | 油豆腐細粉 | 336 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「鮮雞湯の油豆腐細粉」（author_20691）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 黑木耳 各以 50 g 計 |
| 49 | 油飯 | 900 | 食材加總，一份約 450 g | [愛料理 icook：年味食足花菇油飯](https://icook.tw/recipes/453963)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依店家一碗（份）的飯或麵量換算為 3 份 |
| 50 | 海南雞飯 | 842 | 食材加總，一份約 432 g | [下廚房食譜語料庫：「海南雞飯」（author_13364）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 10 份，並補上主食（每份約 200 g 白飯） |
| 51 | 海鮮粥 | 396 | 食材加總，一份約 248 g | [下廚房食譜語料庫：「海鮮粥（蝦、三文魚、花甲肉）」（author_61142）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 白蝦、文蛤 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 75 g 肉料換算為 7 份，並補上主食（每份約 100 g 白飯） |
| 52 | 涼拌小黃瓜 | 133 | 食材加總，一份約 250 g | [愛料理 icook：涼拌小黃瓜](https://icook.tw/recipes/330352)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×0.88，換算成店家份量（一份約 250 g，不含湯水）的 1 份 |
| 53 | 涼拌海帶 | 201 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「涼拌海帶」（author_77078）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.16，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「淋熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 54 | 涼拌豆腐 | 267 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「涼拌豆腐」（author_4057）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 榨菜 各以 50 g 計；原食譜份量 ×0.93，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 55 | 涼麵 | 705 | 食材加總，一份約 495 g | [下廚房食譜語料庫：「麻醬涼麵」（author_818）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 1 份 |
| 56 | 清蒸魚 | 317 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「清蒸鱸魚」（author_1220）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.19，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「燒熱的油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 57 | 湯圓 | 390 | 食材加總，一份約 360 g | [下廚房食譜語料庫：「薑汁撞湯圓」（author_43809）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜沒寫湯圓重量，以市售包餡湯圓每顆 20 g 計；一份 5 顆 |
| 58 | 滷五花肉 | 722 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「滷五花肉」（author_24012）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.09，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 59 | 滷味 | 337 | 食材加總，一份約 270 g | [下廚房食譜語料庫：「府城滷味」（author_1257）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 滷汁（醬油、冰糖、米酒、薑）大多不吃，只計入約一成；約 1.6 kg 滷料分成 6 份 |
| 60 | 滷肉飯 | 604 | 食藥署成品「白飯＋肉燥」× 260 g（食材加總 611 kcal） | [下廚房食譜語料庫：「滷肉飯」（author_1256）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 112 g 肉料換算為 4 份，並補上主食（每份約 150 g 白飯）；依店家一份約 260 g（熟重）換算為 5 份 |
| 61 | 滷豆腐 | 359 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「紅燒豆腐」（author_486）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.88，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 62 | 滷雞腿 | 476 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「滷雞腿」（author_163203）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.06，換算成店家份量（一份約 250 g，不含湯水）的 7 份 |
| 63 | 潤餅 | 302 | 食材加總，一份約 220 g | [愛料理 icook：台式潤餅捲 (自製潤餅皮)](https://icook.tw/recipes/330447)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜寫「適量」的 糖粉 各以 50 g 計；原食譜份量 ×1.05；依店家一份約 220 g（熟重）換算為 6 份 |
| 64 | 火鍋 | 363 | 食材加總，一份約 200 g | [愛料理 icook：白菜千層火鍋](https://icook.tw/recipes/330739)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜寫「適量」的 大白菜 各以 50 g 計 |
| 65 | 炒空心菜 | 168 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炒空心菜」（author_12101）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.73，換算成店家份量（一份約 250 g，不含湯水）的 1 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 66 | 炒米粉 | 597 | 食材加總，一份約 483 g | [愛料理 icook：炒米粉(真的米做的米粉非常好吃）](https://icook.tw/recipes/453217)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜寫「適量」的 大白菜、黑木耳 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 2 份，並補上主食（每份約 90 g 乾麵）；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 67 | 炒豆芽菜 | 176 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炒豆芽」（author_34470）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豆芽菜 各以 50 g 計；原食譜份量 ×1.21，換算成店家份量（一份約 250 g，不含湯水）的 1 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 68 | 炒高麗菜 | 93 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「素炒高麗菜」（author_181215）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.07，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 69 | 炒麵 | 876 | 食材加總，一份約 312 g | [愛料理 icook：家常炒麵 - 台式料理](https://icook.tw/recipes/455106)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依店家一碗（份）的飯或麵量換算為 3 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 70 | 炸地瓜 | 497 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「炸地瓜」（author_348555）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 70 g（約為食材重量 12%）；原食譜寫「適量」的 中筋麵粉 各以 50 g 計 |
| 71 | 炸排骨 | 814 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炸排骨」（author_3731）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 121 g（約為食材重量 12%）；原食譜份量 ×1.11，換算成店家份量（一份約 250 g，不含湯水）的 5 份 |
| 72 | 炸春捲 | 367 | 食材加總，一份約 220 g | [愛料理 icook：炸春捲](https://icook.tw/recipes/330309)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜未寫炸油用量，另計吸油 91 g（約為食材重量 12%）；原食譜份量 ×1.04；依店家一份約 220 g（熟重）換算為 6 份 |
| 73 | 炸蝦 | 636 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「炸蝦」（author_282300）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 42 g（約為食材重量 12%）；原食譜寫「適量」的 中筋麵粉、麵包粉 各以 50 g 計；原食譜份量 ×1.27，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 74 | 炸豆腐 | 424 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「炸豆腐」（author_173660）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 32 g（約為食材重量 12%）；原食譜份量 ×0.75，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 75 | 炸醬麵 | 819 | 食材加總，一份約 494 g | [愛料理 icook：炸醬麵](https://icook.tw/recipes/328665)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 4 份，並補上主食（每份約 90 g 乾麵）；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 40 g） |
| 76 | 炸香菇 | 516 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「炸香菇」（author_200927）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 25 g（約為食材重量 12%）；原食譜寫「適量」的 新鮮香菇 各以 50 g 計；原食譜份量 ×0.95，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 77 | 炸魚皮 | 552 | 食材加總，一份約 220 g | [愛料理 icook：椒鹽虱目魚皮](https://icook.tw/recipes/380426)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜炸油約 120 g，只計食物吸附的油（約為食材重量 12%）14 g；原食譜份量 ×1.71，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 78 | 炸鮮奶 | 248 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「炸鮮奶（簡單，健康）」（author_25681）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 55 g（約為食材重量 12%）；原食譜寫「適量」的 麵包粉 各以 50 g 計；原食譜份量 ×1.05，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 79 | 烏龍茶 | 0 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「茶飲備料4：炭焙烏龍茶水」（author_6809）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依一杯 700 mL 分成 3 份；無糖茶，熱量約為 0 |
| 80 | 烤杏鮑菇 | 296 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「烤杏鮑菇୧⍤⃝🍄（無油低卡烤箱版）」（author_20093）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.46，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 81 | 烤玉米 | 307 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「烤玉米」（author_188）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 82 | 烤肉串 | 515 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「烤肉」（author_74868）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 220 g，不含湯水）的 4 份 |
| 83 | 烤魷魚 | 217 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「烤魷魚」（author_158647）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 84 | 烤鴨 | 571 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「北京烤鴨」（author_1527）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 塞在鴨肚裡的蘋果和麵包不吃，未計入；依店家一份約 250 g 分成 7 份；時間不含風乾 |
| 85 | 燒仙草 | 426 | 食材加總，一份約 350 g | [下廚房食譜語料庫：「超好吃的燒仙草」（author_22287）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜說約 2 碗；可加可不加的冰淇淋雪球未計入 |
| 86 | 燒餅油條 | 905 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「小美版蔥香燒餅」（author_220398）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 雞蛋 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（一份約 220 g，不含湯水）的 2 份 |
| 87 | 牛肉捲餅 | 643 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「嫩炒牛肉捲餅」（author_11167）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.1，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 88 | 牛肉湯 | 147 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「牛肉湯」（author_70080）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 牛里肌肉 各以 50 g 計；原食譜份量 ×1.18，換算成店家份量（一份約 200 g，不含湯水）的 1 份 |
| 89 | 牛肉燴飯 | 717 | 食材加總，一份約 557 g | [下廚房食譜語料庫：「牛肉燴飯」（author_8325）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 200 g 白飯）；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 90 | 牛軋糖 | 143 | 食藥署成品「牛軋糖」× 30 g（食材加總 141 kcal） | [下廚房食譜語料庫：「花生牛軋糖」（author_140626）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03；依店家一份約 30 g（熟重）換算為 27 份 |
| 91 | 獅子頭 | 371 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「紅燒獅子頭」（author_162113）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 250 g，不含湯水）的 4 份 |
| 92 | 玉米濃湯 | 258 | 食材加總，一份約 200 g | [愛料理 icook：玉米濃湯🌽](https://icook.tw/recipes/454569)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜寫「適量」的 奶油 各以 50 g 計 |
| 93 | 珍珠奶茶 | 744 | 食藥署成品「珍珠奶茶(去冰,全糖)」× 700 g＋「粉圓(未烹調)」× 25 g（食材加總 489 kcal） | [下廚房食譜語料庫：「珍珠奶茶」（author_54270）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.85，換算成店家份量（一份約 700 g，不含湯水）的 2 份；食藥署「珍珠奶茶」成品樣本只分析茶湯、不含珍珠，另加煮好的珍珠 60 g（以未烹調粉圓 25 g 計） |
| 94 | 甘蔗汁 | 532 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「甘蔗汁」（author_1938）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 來源沒有寫重量，以榨出一杯 700 mL 的純甘蔗汁計 |
| 95 | 甜不辣 | 471 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「甜不辣（魚蝦肉餅）」（author_10955）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 150 g（約為食材重量 12%）；原食譜份量 ×0.94，換算成店家份量（一份約 220 g，不含湯水）的 6 份 |
| 96 | 生煎包 | 642 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「生煎包」（author_239101）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 220 g，不含湯水）的 5 份 |
| 97 | 番茄炒蛋 | 160 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「番茄炒蛋」（author_1622）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 98 | 白斬雞 | 589 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「白切雞」（author_31362）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.94，換算成店家份量（一份約 250 g，不含湯水）的 6 份 |
| 99 | 白木耳湯 | 348 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「馬蹄蓮子銀耳湯」（author_4915）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 荸薺 各以 50 g 計；原食譜份量 ×0.85，換算成店家份量（一份約 180 g，不含湯水）的 2 份 |
| 100 | 皮蛋瘦肉粥 | 339 | 食材加總，一份約 201 g | [下廚房食譜語料庫：「皮蛋瘦肉粥（砂鍋版）」（author_105681）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豬里肌肉 各以 50 g 計；依店家一碗（份）的飯或麵量換算為 2 份 |
| 101 | 皮蛋豆腐 | 295 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「皮蛋豆腐」（author_2141）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.04，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 102 | 碗粿 | 596 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「碗粿」（author_25362）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.92，換算成店家份量（一份約 220 g，不含湯水）的 5 份 |
| 103 | 米粉湯 | 757 | 食材加總，一份約 561 g | [愛料理 icook：鯧魚芋頭米粉湯](https://icook.tw/recipes/377013)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 90 g 乾麵）；步驟寫「爆香」但原食譜沒有寫油量，湯品另計沙拉油每份 5 g（共 15 g） |
| 104 | 米苔目 | 487 | 食材加總，一份約 380 g | [愛料理 icook：家常米苔目湯](https://icook.tw/recipes/452752)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜只寫「1包」「適量」，米苔目以 600 g、肉絲以 150 g、青菜以 150 g 計，換算為 3 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 105 | 粽子 | 470 | 食藥署成品「肉粽」× 200 g（食材加總 494 kcal） | [下廚房食譜語料庫：「肉粽」（author_36385）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一份約 200 g（熟重）換算為 14 份 |
| 106 | 糖葫蘆 | 323 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「糖葫蘆」（author_75979）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 107 | 糖醋排骨 | 784 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「糖醋排骨」（author_386222）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 91 g（約為食材重量 12%）；原食譜份量 ×0.89，換算成店家份量（一份約 250 g，不含湯水）的 3 份 |
| 108 | 紅油抄手 | 471 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「紅油抄手」（author_20387）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 餛飩皮 各以 50 g 計；原食譜份量 ×0.96，換算成店家份量（一份約 220 g，不含湯水）的 2 份 |
| 109 | 紅燒牛筋 | 372 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「紅燒牛筋」（author_105135）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.23，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 110 | 紅燒牛肉麵 | 682 | 食材加總，一份約 486 g | [下廚房食譜語料庫：「紅燒牛肉麵」（author_404458）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 2 份，並補上主食（每份約 90 g 乾麵）；步驟寫「鍋中放油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 111 | 紅燒魚 | 316 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「紅燒魚」（author_252168）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.12，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 112 | 紅豆湯 | 301 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「紅豆湯」（author_196030）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 113 | 紅龜粿 | 259 | 食材加總，一份約 90 g | [愛料理 icook：紅龜粿](https://icook.tw/recipes/453683)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×0.94，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 114 | 紫菜蛋花湯 | 322 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「紫菜蛋花湯（正確的做法）」（author_3606）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.87，換算成店家份量（一份約 200 g，不含湯水）的 1 份 |
| 115 | 絲瓜蛤蜊 | 159 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「絲瓜蛤蜊」（author_60830）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.94，換算成店家份量（一份約 250 g，不含湯水）的 5 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 50 g） |
| 116 | 綠豆湯 | 244 | 食材加總，一份約 400 g | [下廚房食譜語料庫：「綠豆湯」（author_52051）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 117 | 綠豆糕 | 202 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「綠豆糕」（author_196492）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 118 | 羊肉爐 | 288 | 食材加總，一份約 200 g | [愛料理 icook：私膳羊肉爐](https://icook.tw/recipes/100348)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜寫「適量」的 豆皮 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（一份約 200 g，不含湯水）的 13 份 |
| 119 | 肉包 | 346 | 食藥署成品「冷凍豬肉包子」× 130 g（食材加總 256 kcal） | [愛料理 icook：菠蘿酥肉包](https://icook.tw/recipes/452903)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×0.91；依店家一份約 130 g（熟重）換算為 6 份 |
| 120 | 肉圓 | 272 | 食藥署成品「肉圓」× 200 g（食材加總 321 kcal） | [下廚房食譜語料庫：「彰化肉圓」（author_8920）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.9；依店家一份約 200 g（熟重）換算為 4 份；步驟寫「抹油」但原食譜沒有寫油量，另計沙拉油每份 2 g（共 8 g） |
| 121 | 肉羹湯 | 298 | 食材加總，一份約 400 g | [愛料理 icook：香菇肉羹湯](https://icook.tw/recipes/455070)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜 5 人份；里肌 1 盒以 300 g 計 |
| 122 | 胡椒餅 | 690 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「【食戟之靈】胡椒餅」（author_198902）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.67，換算成店家份量（一份約 220 g，不含湯水）的 1 份 |
| 123 | 臭臭鍋 | 310 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「聞著臭吃著香的臺灣臭臭鍋」（author_206016）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 金針菇 各以 50 g 計；原食譜份量 ×0.95，換算成店家份量（一份約 200 g，不含湯水）的 9 份 |
| 124 | 臭豆腐 | 424 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「炸臭豆腐」（author_234898）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 84 g（約為食材重量 12%）；原食譜份量 ×1.13，換算成店家份量（一份約 220 g，不含湯水）的 4 份 |
| 125 | 芋圓 | 428 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「芋圓」（author_371896）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.02，換算成店家份量（一份約 180 g，不含湯水）的 6 份 |
| 126 | 芋頭糕 | 574 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「芋頭糕（富糕）」（author_73423）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.98，換算成店家份量（一份約 220 g，不含湯水）的 7 份 |
| 127 | 芒果冰 | 467 | 食材加總，一份約 450 g | [下廚房食譜語料庫：「芒果雪花冰」（author_9007）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 芒果 各以 50 g 計；原食譜份量 ×1.73，換算成店家份量（一份約 450 g，不含湯水）的 1 份 |
| 128 | 花枝丸 | 297 | 食材加總，一份約 220 g | [愛料理 icook：花枝丸青花菜 / 家常菜](https://icook.tw/recipes/453453)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 花枝丸以每顆 25 g 計；原食譜未寫炸油用量，另計吸油 30 g（約為花枝丸重量 12%）；依店家一份約 250 g 分成 3 份 |
| 129 | 花生湯 | 668 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「花生湯」（author_165860）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.9，換算成店家份量（一份約 180 g，不含湯水）的 3 份 |
| 130 | 花生麻糬 | 279 | 食材加總，一份約 100 g | [愛料理 icook：手工牛奶麻糬｜抹茶｜原味｜](https://icook.tw/recipes/455223)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依一份約 100 g 分成 3 份 |
| 131 | 苦瓜排骨湯 | 324 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「苦瓜排骨湯」（author_214611）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.05，換算成店家份量（一份約 200 g，不含湯水）的 5 份 |
| 132 | 苦瓜炒蛋 | 209 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「苦瓜炒蛋」（author_362380）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.93，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 133 | 茶葉蛋 | 81 | 食藥署成品「茶葉蛋(市售)」× 55 g（食材加總 87 kcal） | [愛料理 icook：茶葉蛋](https://icook.tw/recipes/343842)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×1.09；依店家一份約 55 g（熟重）換算為 14 份 |
| 134 | 草仔粿 | 246 | 食材加總，一份約 105 g | [下廚房食譜語料庫：「台灣小點:草仔粿」（author_216985）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 「適量」的醬油、油蔥酥、食用油各以 10 g 計；依一個約 105 g 分成 8 份 |
| 135 | 菜脯蛋 | 408 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「菜脯蛋」（author_61604）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.35，換算成店家份量（一份約 250 g，不含湯水）的 1 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 136 | 菜頭粿 | 205 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「菜頭粿」（author_114365）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.02，換算成店家份量（一份約 220 g，不含湯水）的 15 份 |
| 137 | 蒙古烤肉 | 160 | 食材加總，一份約 250 g | [愛料理 icook：蒙古烤肉-下飯料理](https://icook.tw/recipes/454683)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×0.79，換算成店家份量（一份約 250 g，不含湯水）的 1 份 |
| 138 | 蒜炒花椰菜 | 145 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「蒜炒花椰菜」（author_27512）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 139 | 蒜蒸蛤蜊 | 118 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「酒蒸蛤蜊」（author_260）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.84，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 140 | 蒸蛋 | 96 | 食藥署成品「蒸蛋平均值」× 150 g（食材加總 118 kcal） | [下廚房食譜語料庫：「蒸蛋」（author_9612）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.85；依店家一份約 150 g（熟重）換算為 3 份 |
| 141 | 蔥油餅 | 458 | 食藥署成品「蔥油餅」× 150 g（食材加總 372 kcal） | [下廚房食譜語料庫：「蔥油餅 12M+」（author_14003）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.11；依店家一份約 150 g（熟重）換算為 6 份 |
| 142 | 蔥花捲 | 538 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「蔥花捲」（author_79125）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.8；依店家一份約 220 g（熟重）換算為 3 份 |
| 143 | 薑母鴨 | 357 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「薑母鴨」（author_15418）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.09，換算成店家份量（一份約 200 g，不含湯水）的 4 份 |
| 144 | 薑絲炒大腸 | 526 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「薑絲大腸（清淡版）」（author_364907）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.14，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 145 | 藥燉排骨 | 537 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「黑色藥膳排骨」（author_148440）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.86，換算成店家份量（一份約 200 g，不含湯水）的 2 份 |
| 146 | 蘿蔔排骨湯 | 314 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「蘿蔔排骨湯」（author_937）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 147 | 蘿蔔糕 | 372 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「蘿蔔糕」（author_289359）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豬後腿肉 各以 50 g 計；原食譜份量 ×0.97，換算成店家份量（一份約 220 g，不含湯水）的 6 份 |
| 148 | 虱目魚湯 | 573 | 食材加總，一份約 200 g | [愛料理 icook：貢丸虱目魚肚湯](https://icook.tw/recipes/454827)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×1.09，換算成店家份量（一份約 200 g，不含湯水）的 3 份 |
| 149 | 虱目魚粥 | 331 | 食材加總，一份約 190 g | [下廚房食譜語料庫：「芹菜蝨目魚粥」（author_143）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 熟白飯 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 75 g 肉料換算為 3 份，並補上主食（每份約 100 g 白飯） |
| 150 | 蚵仔煎 | 538 | 食藥署成品「蚵仔煎」× 280 g（食材加總 490 kcal） | [下廚房食譜語料庫：「牡蠣煎」（author_70099）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.9，換算成店家份量（一份約 250 g，不含湯水）的 3 份；步驟寫「平底鍋放油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 30 g） |
| 151 | 蚵仔麵線 | 315 | 食材加總，一份約 317 g | [下廚房食譜語料庫：「蚵仔麵線」（author_1024）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 300 g 紅麵線依店家一碗約 72 g（乾重）分成 4 碗；雞架只用來熬湯，不計熱量 |
| 152 | 蛋塔 | 226 | 食藥署成品「蛋塔」× 60 g（食材加總 186 kcal） | [下廚房食譜語料庫：「蛋撻（全蛋液）」（author_6498）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 90 g，不含湯水）的 4 份 |
| 153 | 蛋炒飯 | 758 | 食材加總，一份約 478 g | [下廚房食譜語料庫：「蛋炒飯」（author_20463）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 154 | 蛋花湯 | 139 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「黃瓜西紅柿蛋花湯」（author_32254）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 200 g，不含湯水）的 2 份 |
| 155 | 蛋餅 | 354 | 食材加總，一份約 200 g | [愛料理 icook：手工軟蛋餅](https://icook.tw/recipes/454140)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜未寫煎油，另計 5 g；一份約 200 g |
| 156 | 蛋黃酥 | 277 | 食藥署成品「蛋黃酥」× 60 g（食材加總 267 kcal） | [下廚房食譜語料庫：「《Tinrry+》蛋黃酥」（author_2919）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.97；依店家一份約 60 g（熟重）換算為 25 份 |
| 157 | 蛤蜊湯 | 119 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「蛤蜊湯」（author_48516）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.9，換算成店家份量（一份約 200 g，不含湯水）的 3 份；步驟寫「爆香」但原食譜沒有寫油量，湯品另計沙拉油每份 5 g（共 15 g） |
| 158 | 蝦仁炒飯 | 603 | 食材加總，一份約 340 g | [愛料理 icook：蝦仁蛋炒飯](https://icook.tw/recipes/453389)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依店家一碗（份）的飯或麵量換算為 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 159 | 蝦捲 | 397 | 食材加總，一份約 220 g | [愛料理 icook：酥炸花枝蝦捲](https://icook.tw/recipes/452635)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜未寫炸油用量，另計吸油 95 g（約為食材重量 12%） |
| 160 | 蠔油生菜 | 185 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「蠔油生菜」（author_7577）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.72，換算成店家份量（一份約 250 g，不含湯水）的 1 份；步驟寫「爆香」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 10 g） |
| 161 | 豆皮壽司 | 485 | 食藥署成品「壽司(豆皮壽司)」× 250 g（食材加總 383 kcal） | [下廚房食譜語料庫：「稻荷壽司」（author_1330）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.86；依店家一份約 250 g（熟重）換算為 2 份 |
| 162 | 豆花 | 352 | 食藥署成品「豆花(花生)」× 400 g＋花生 20 g（食材加總 486 kcal） | [下廚房食譜語料庫：「花生豆花」（author_8920）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 黃豆磨漿後會濾掉豆渣，所以食材加總會比實際高；依一碗約 400 g 分成 8 份 |
| 163 | 豬肉乾 | 402 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「豬肉乾」（author_381247）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.02，換算成店家份量（一份約 220 g，不含湯水）的 3 份 |
| 164 | 豬肝湯 | 255 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「豬肝湯」（author_83879）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.72，換算成店家份量（一份約 200 g，不含湯水）的 1 份 |
| 165 | 豬腳 | 592 | 食藥署成品「滷豬腳」× 250 g（食材加總 569 kcal） | [下廚房食譜語料庫：「滷豬腳」（author_209）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.07，換算成店家份量（一份約 250 g，不含湯水）的 5 份 |
| 166 | 豬腳麵線 | 716 | 食材加總，一份約 422 g | [下廚房食譜語料庫：「滷豬腳麵線」（author_81833）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 20 份，並補上主食（每份約 90 g 乾麵） |
| 167 | 貢丸湯 | 225 | 食材加總，一份約 200 g | [愛料理 icook：#114 大黃瓜貢丸湯](https://icook.tw/recipes/363784)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×0.73，換算成店家份量（一份約 200 g，不含湯水）的 1 份 |
| 168 | 車輪餅 | 187 | 食藥署成品「車輪餅(紅豆)」× 100 g（食材加總 247 kcal） | [下廚房食譜語料庫：「紅豆餅」（author_8171）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 169 | 酒釀蛋 | 322 | 食材加總，一份約 180 g | [下廚房食譜語料庫：「酒釀蛋」（author_84358）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.62，換算成店家份量（一份約 180 g，不含湯水）的 1 份 |
| 170 | 酥炸蚵仔 | 457 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「蚵仔酥」（author_16797）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 45 g（約為食材重量 12%）；原食譜寫「適量」的 地瓜粉 各以 50 g 計；原食譜份量 ×1.18，換算成店家份量（一份約 250 g，不含湯水）的 2 份 |
| 171 | 酸梅湯 | 204 | 食材加總，一份約 700 g | [下廚房食譜語料庫：「酸梅湯」（author_296643）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.06，換算成店家份量（一份約 700 g，不含湯水）的 2 份 |
| 172 | 酸辣湯 | 155 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「酸辣湯」（author_34592）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 豬里肌肉、青花菜、嫩豆腐 各以 50 g 計；原食譜份量 ×0.7，換算成店家份量（一份約 200 g，不含湯水）的 1 份 |
| 173 | 醉雞 | 421 | 食材加總，一份約 250 g | [愛料理 icook：紹興醉雞](https://icook.tw/recipes/401713)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 去骨雞腿每片以 200 g 計，2 片分成 2 份；紹興酒是浸泡用，只計入約 2 成 |
| 174 | 金瓜米粉 | 399 | 食材加總，一份約 346 g | [下廚房食譜語料庫：「金瓜米粉 (金玉滿堂)」（author_8088）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 3 份 |
| 175 | 鍋貼 | 595 | 食藥署成品「豬肉鍋貼」× 250 g（食材加總 482 kcal） | [下廚房食譜語料庫：「鍋貼」（author_53577）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.91；依店家一份約 250 g（熟重）換算為 3 份 |
| 176 | 鐵蛋 | 288 | 食藥署成品「雞鐵蛋」× 100 g（食材加總 320 kcal） | [下廚房食譜語料庫：「臺灣鐵蛋」（author_15）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.89，換算成店家份量（一份約 220 g，不含湯水）的 3 份 |
| 177 | 鑲豆腐 | 277 | 食材加總，一份約 250 g | [下廚房食譜語料庫：「釀豆腐」（author_339717）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.1，換算成店家份量（一份約 250 g，不含湯水）的 4 份 |
| 178 | 關東煮 | 165 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「おでん/關東煮（好侍關東煮湯料版）」（author_112197）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.03，換算成店家份量（一份約 200 g，不含湯水）的 13 份 |
| 179 | 陽春麵 | 452 | 食材加總，一份約 419 g | [下廚房食譜語料庫：「清湯麵」（author_30404）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 1 份 |
| 180 | 雞排 | 535 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「炸雞排」（author_7404）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 55 g（約為食材重量 12%）；原食譜寫「適量」的 低筋麵粉、麵包粉 各以 50 g 計；原食譜份量 ×0.86，換算成店家份量（一份約 220 g，不含湯水）的 2 份 |
| 181 | 雞腳 | 416 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「滷雞腳」（author_7827）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
| 182 | 雞腿飯 | 924 | 食材加總，一份約 417 g | [下廚房食譜語料庫：「雞腿飯」（author_93869）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 70 g（約為食材重量 12%）；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 200 g 白飯） |
| 183 | 雞蛋糕 | 254 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「雞蛋糕」（author_282641）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.08，換算成店家份量（一份約 90 g，不含湯水）的 6 份 |
| 184 | 雪花冰 | 466 | 食材加總，一份約 450 g | [下廚房食譜語料庫：「芒果牛奶綿綿冰（另有無刨冰機做刨冰小竅門～）」（author_18444）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.88，換算成店家份量（一份約 450 g，不含湯水）的 2 份 |
| 185 | 韭菜盒 | 326 | 食藥署成品「韭菜盒子」× 150 g（食材加總 272 kcal） | [下廚房食譜語料庫：「韭菜盒子（蝦仁雞蛋粉絲）」（author_124740）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 黑木耳 各以 50 g 計；原食譜份量 ×1.05；依店家一份約 150 g（熟重）換算為 10 份 |
| 186 | 飯糰 | 770 | 食藥署成品「糯米飯糰」× 230 g（食材加總 1030 kcal） | [下廚房食譜語料庫：「餈飯糰」（author_117491）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 41 g（約為食材重量 12%）；依店家一碗（份）的飯或麵量換算為 1 份 |
| 187 | 餛飩湯 | 419 | 食材加總，一份約 200 g | [愛料理 icook：川味餛飩小吃，紅油炒手在家輕鬆做](https://icook.tw/recipes/453046)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 原食譜份量 ×0.96，換算成店家份量（一份約 200 g，不含湯水）的 7 份 |
| 188 | 餛飩麵 | 675 | 食材加總，一份約 559 g | [下廚房食譜語料庫：「鮮蝦餛飩麵」（author_154288）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 3 份 |
| 189 | 饅頭 | 248 | 食藥署成品「白饅頭」× 100 g（食材加總 240 kcal） | [下廚房食譜語料庫：「牛奶饅頭」（author_189135）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.96；依店家一份約 100 g（熟重）換算為 7 份 |
| 190 | 高麗菜捲 | 169 | 食材加總，一份約 250 g | [愛料理 icook：高麗菜捲](https://icook.tw/recipes/355494)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×1.13，換算成店家份量（一份約 250 g，不含湯水）的 4 份 |
| 191 | 鬆餅 | 386 | 食藥署成品「鬆餅」× 150 g（食材加總 310 kcal） | [愛料理 icook：簡單做「麵包超人鬆餅」這麼可愛可以嗎！？](https://icook.tw/recipes/453044)（經 [AWeirdDev/zh-tw-recipes-sm](https://huggingface.co/datasets/AWeirdDev/zh-tw-recipes-sm)） | 依店家一份約 150 g（熟重）換算為 3 份；步驟寫「刷油」但原食譜沒有寫油量，另計沙拉油每份 2 g（共 6 g） |
| 192 | 魚丸湯 | 240 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「魚丸湯」（author_93372）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×1.04，換算成店家份量（一份約 200 g，不含湯水）的 3 份 |
| 193 | 魚湯米粉 | 621 | 食材加總，一份約 552 g | [下廚房食譜語料庫：「魚粉✨魚湯米粉」（author_47068）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的 米粉 各以 50 g 計；原食譜的主食不足一份或沒有寫，依店家一份約 150 g 肉料換算為 3 份，並補上主食（每份約 90 g 乾麵）；步驟寫「爆香」但原食譜沒有寫油量，湯品另計沙拉油每份 5 g（共 15 g） |
| 194 | 魷魚羹 | 173 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「魷魚羹」（author_1257）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | — |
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
| 206 | 鹽酥雞 | 557 | 食材加總，一份約 220 g | [下廚房食譜語料庫：「鹽酥雞」（author_1220）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜未寫炸油用量，另計吸油 75 g（約為食材重量 12%）；原食譜份量 ×0.95，換算成店家份量（一份約 220 g，不含湯水）的 3 份 |
| 207 | 麻婆豆腐 | 350 | 食材加總，一份約 250 g | [愛料理 icook：麻婆豆腐](https://icook.tw/recipes/336502)（經 [kevin20694569/icook-llama3](https://huggingface.co/datasets/kevin20694569/icook-llama3)） | 原食譜份量 ×1.02，換算成店家份量（一份約 250 g，不含湯水）的 2 份；步驟寫「熱油」但原食譜沒有寫油量，另計沙拉油每份 10 g（共 20 g） |
| 208 | 麻油雞 | 445 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「麻油雞」（author_2156）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.92，換算成店家份量（一份約 200 g，不含湯水）的 3 份 |
| 209 | 麻糬 | 233 | 食材加總，一份約 90 g | [下廚房食譜語料庫：「台式麻糬」（author_24685）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜寫「適量」的花生粉、黑芝麻各以 50 g 計；依一份約 90 g（含水）分成 15 份；時間不含泡米 |
| 210 | 麻辣鍋 | 223 | 食材加總，一份約 200 g | [下廚房食譜語料庫：「麻辣鍋」（author_249653）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 原食譜份量 ×0.98，換算成店家份量（一份約 200 g，不含湯水）的 4 份 |
| 211 | 麻醬麵 | 448 | 食材加總，一份約 280 g | [下廚房食譜語料庫：「芝麻醬麵」（author_1726）](https://huggingface.co/datasets/xzm1999/XiaChuFang_Recipe_Corpus) | 依店家一碗（份）的飯或麵量換算為 10 份 |
