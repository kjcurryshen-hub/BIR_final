# 檢索評估報告

產生日期：2026-12-22。指令：`py evaluate.py --compare-models --sweep --chat --report eval_report.md`。預設模型（config.json）：openai-clip。所有模型都只用預訓練權重，沒有 fine-tune。

測試資料：eval_photos/ 已知料理 175 張（35 道菜，其中 own_ 0 張）、未知食物 90 張；文字與圖文查詢 52 句（eval_queries.json）。

## 模型：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.331 | 0.480 | 0.571 | 0.331 | 0.442 | 0.420 | 0.189 | 230 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.267 | 0.411 | 0.500 | 0.267 | 0.378 | 0.352 | 0.212 | 236 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.655 | 0.828 | 0.931 | 0.655 | 0.767 | 0.764 | 0.069 | 201 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.8 而回答「無法確定」的比例。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.8 | 0.389 | 259 ms |

沒有拒答的未知食物（被當成哪道菜、相似度）：

- food101-bibimbap-22751.webp → kung-pao-chicken（0.845）
- food101-bibimbap-22911.webp → stir-fried-bean-sprouts（0.838）
- food101-bibimbap-22912.webp → noodle-soup-meat（0.820）
- food101-chicken_curry-19699.webp → mapo-tofu（0.871）
- food101-chicken_wings-01351.webp → sweet-sour-pork（0.843）
- food101-chicken_wings-01432.webp → fried-sweet-potato（0.820）
- food101-churros-23818.webp → potstickers（0.824）
- food101-churros-23920.webp → youtiao（0.813）
- food101-clam_chowder-16196.webp → salty-soy-milk（0.831）
- food101-clam_chowder-16242.webp → corn-soup（0.804）
- food101-french_fries-13582.webp → dan-bing（0.829）
- food101-french_fries-13726.webp → salty-crispy-chicken（0.816）
- food101-fried_calamari-04014.webp → fried-shrimp-roll（0.807）
- food101-fried_calamari-04121.webp → general-tso-chicken（0.816）
- food101-fried_calamari-04218.webp → fried-shrimp-roll（0.821）
- food101-miso_soup-03623.webp → rou-yuan（0.864）
- food101-miso_soup-03637.webp → hot-sour-soup（0.845）
- food101-omelette-19827.webp → curry-rice（0.841）
- food101-omelette-19843.webp → tomato-egg（0.825）
- food101-oysters-12850.webp → garlic-clams（0.886）
- food101-oysters-12894.webp → garlic-clams（0.895）
- food101-oysters-12915.webp → garlic-clams（0.882）
- food101-pad_thai-08022.webp → hakka-stir-fry（0.900）
- food101-pad_thai-08080.webp → fried-squid-basil（0.870）
- food101-pad_thai-08223.webp → fried-squid-basil（0.809）
- food101-pancakes-07377.webp → waffle-taiwan（0.842）
- food101-pancakes-07403.webp → waffle-taiwan（0.844）
- food101-pho-16771.webp → pork-thick-soup（0.902）
- food101-pho-16799.webp → noodle-soup-meat（0.907）
- food101-pho-16802.webp → pork-liver-soup（0.921）
- food101-pork_chop-01633.webp → hakka-stir-fry（0.859）
- food101-pork_chop-01641.webp → braised-chicken（0.827）
- food101-pork_chop-01742.webp → roast-duck（0.804）
- food101-ramen-00521.webp → noodle-soup-meat（0.858）
- food101-ramen-00625.webp → pumpkin-rice-noodles（0.857）
- food101-ramen-00743.webp → ginger-duck（0.813）
- food101-samosa-13093.webp → potstickers（0.866）
- food101-samosa-13240.webp → egg-tart（0.806）
- food101-seaweed_salad-10363.webp → seaweed-salad（0.828）
- food101-seaweed_salad-10418.webp → stir-fried-water-spinach（0.841）

### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.103 | 0.205 | 0.231 | 0.103 | 0.172 | 0.161 | — | 72 ms |
| 文字→食譜｜＋菜名／食材加分 | 39 | 0.744 | 0.821 | 0.872 | 0.744 | 0.791 | 0.789 | — | 88 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.769 | 0.821 | 0.872 | 0.769 | 0.810 | 0.802 | — | 61 ms |
| 文字→照片｜完整系統 | 11 | 0.273 | 0.455 | 0.727 | 0.273 | 0.437 | 0.387 | — | 111 ms |
| 圖文→食譜｜只看文字 | 2 | 0.000 | 0.500 | 1.000 | 0.000 | 0.350 | 0.315 | — | 446 ms |
| 圖文→食譜｜只看圖片 | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 246 ms |
| 圖文→食譜｜RRF 各半（完整系統） | 2 | 0.500 | 1.000 | 1.000 | 0.500 | 0.750 | 0.815 | — | 413 ms |
| sanity check｜資料增強（原照片在索引裡） | 990 | 0.999 | 1.000 | 1.000 | 0.999 | 0.999 | 1.000 | 0.001 | 97 ms |

sanity check 用索引裡照片的變形版本當查詢，只確認變形後仍找得到，不代表對新照片的準確率。

第一名沒有命中的查詢（最多列 40 筆）：

- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-24.webp → ['salted-chicken', 'sausage-sticky-rice', 'braised-pork-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-33.webp → ['dan-dan-noodles', 'wonton-noodles', 'rice-pudding-wagui']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-4.webp → ['noodle-soup-meat', 'mian-xian-pig-intestine', 'oyster-vermicelli']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-18.webp → ['tempura-tianbula', 'chicken-rice-hainan', 'braised-pork-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-47.webp → ['spring-roll', 'braised-tofu', 'twice-cooked-pork']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-19.webp → ['four-herb-soup', 'iron-egg', 'scallion-pancake']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-28.webp → ['spicy-hot-pot', 'sausage-sticky-rice', 'salted-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-44.webp → ['winter-melon-tea', 'milk-tea', 'douhua']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-12.webp → ['oyster-omelette', 'scallion-pancake', 'fried-spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-40.webp → ['spring-roll', 'wheel-cake', 'tanghulu']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-43.webp → ['scallion-pancake', 'rice-noodle-soup', 'egg-tart']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-46.webp → ['oyster-omelette', 'ginger-duck', 'fried-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-11.webp → ['fried-noodles', 'noodle-soup-meat', 'beef-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'beef-noodles', 'sesame-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-3.webp → ['salted-chicken', 'rice-noodle-soup', 'salty-crispy-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-40.webp → ['noodle-soup-meat', 'wonton-noodles', 'beef-stir-fry-satay']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['rou-yuan', 'pumpkin-rice-noodles', 'shuijiao']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-20.webp → ['oyster-vermicelli', 'four-herb-soup', 'century-egg-congee']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-28.webp → ['braised-pork-rice', 'shrimp-fried-rice', 'eel-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-34.webp → ['oyster-vermicelli', 'sesame-oil-chicken', 'tempura-tianbula']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-40.webp → ['wonton-soup', 'four-herb-soup', 'egg-drop-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-1.webp → ['papaya-milk', 'salty-crispy-chicken', 'wheel-cake']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → ['iron-egg', 'pork-ribs-herbal-soup', 'stinky-tofu-hotpot']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-34.webp → ['braised-chicken', 'fried-chicken-cutlet', 'chicken-rice-hainan']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp → ['tempura-tianbula', 'oyster-vermicelli', 'dan-bing']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04445.webp → ['shrimp-fried-rice', 'sticky-rice', 'rice-pudding-wagui']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/food101-spring_rolls-15773.webp → ['shuijiao', 'fried-spring-roll', 'wonton-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-26.webp → ['rice-noodle-soup', 'salty-crispy-chicken', 'rice-ball-fantuan']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'wonton-soup', 'xiaolongbao']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-47.webp → ['tempura-tianbula', 'tanghulu', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-割包-41.webp → ['mantou', 'rice-noodle-soup', 'baozi']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21518.webp → ['egg-drop-soup', 'hot-sour-soup', 'beef-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21568.webp → ['beef-noodles', 'egg-drop-soup', 'noodle-soup-meat']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21723.webp → ['noodle-soup-meat', 'pumpkin-rice-noodles', 'wonton-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-18.webp → ['shengjian-bao', 'oyster-omelette', 'fried-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-38.webp → ['shengjian-bao', 'oyster-vermicelli', 'congee-sweet-potato']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-40.webp → ['pepper-bun', 'oyster-omelette', 'fried-sweet-potato']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-28.webp → ['mian-xian-pig-intestine', 'danzai-noodles', 'mixed-noodles-oil']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-31.webp → ['mian-xian-pig-intestine', 'beef-stir-fry-satay', 'oyster-vermicelli']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-43.webp → ['clam-soup', 'rice-noodle-soup', 'hot-sour-soup']
- …另有 260 筆

## 「無法確定」門檻掃描：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: |
| 0.745 | 0.331 | 0.051 | 0.349 | 0.056 |
| 0.757 | 0.326 | 0.080 | 0.354 | 0.100 |
| 0.768 | 0.326 | 0.086 | 0.356 | 0.156 |
| 0.780 | 0.320 | 0.109 | 0.359 | 0.233 |
| 0.791 | 0.320 | 0.143 | 0.373 | 0.322 |
| 0.803 | 0.303 | 0.200 | 0.379 | 0.389 |
| 0.814 | 0.280 | 0.234 | 0.366 | 0.489 |
| 0.826 ◀ | 0.251 | 0.337 | 0.379 | 0.611 |
| 0.837 | 0.223 | 0.457 | 0.411 | 0.678 |
| 0.849 | 0.160 | 0.611 | 0.412 | 0.789 |
| 0.860 | 0.137 | 0.686 | 0.436 | 0.844 |
| 0.872 | 0.097 | 0.783 | 0.447 | 0.900 |
| 0.883 | 0.091 | 0.829 | 0.533 | 0.911 |
| 0.895 | 0.063 | 0.897 | 0.611 | 0.933 |
| 0.906 | 0.046 | 0.931 | 0.667 | 0.978 |

◀ 拒答未知食物與誤拒已知料理差距最大的門檻：0.826（目前 config.json：0.8）。

## 模型：Chinese-CLIP ViT-B/16（文字轉簡體）

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.469 | 0.651 | 0.743 | 0.469 | 0.579 | 0.573 | 0.223 | 139 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.411 | 0.596 | 0.705 | 0.411 | 0.529 | 0.517 | 0.267 | 139 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.759 | 0.931 | 0.931 | 0.759 | 0.830 | 0.854 | 0.000 | 141 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.8 而回答「無法確定」的比例。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.8 | 0.222 | 141 ms |

沒有拒答的未知食物（被當成哪道菜、相似度）：

- food101-bibimbap-22751.webp → fried-rice（0.838）
- food101-bibimbap-22911.webp → hakka-stir-fry（0.846）
- food101-bibimbap-22912.webp → braised-pork-rice（0.828）
- food101-chicken_curry-19604.webp → corn-soup（0.800）
- food101-chicken_curry-19699.webp → hot-sour-soup（0.843）
- food101-chicken_curry-19702.webp → hot-pot-taiwan（0.814）
- food101-chicken_wings-01351.webp → general-tso-chicken（0.885）
- food101-chicken_wings-01413.webp → fried-chicken-cutlet（0.824）
- food101-chicken_wings-01432.webp → braised-chicken（0.814）
- food101-churros-23786.webp → fried-milk（0.801）
- food101-churros-23818.webp → youtiao（0.832）
- food101-club_sandwich-13463.webp → fried-milk（0.814）
- food101-club_sandwich-13478.webp → salty-crispy-chicken（0.822）
- food101-french_fries-13582.webp → fried-milk（0.852）
- food101-french_fries-13726.webp → fried-milk（0.855）
- food101-french_fries-13735.webp → scallion-bun（0.816）
- food101-fried_calamari-04014.webp → grilled-squid（0.837）
- food101-fried_calamari-04121.webp → fried-shrimp-roll（0.841）
- food101-fried_calamari-04218.webp → fried-pork-chop（0.843）
- food101-grilled_cheese_sandwich-09763.webp → waffle-taiwan（0.852）
- food101-grilled_cheese_sandwich-09911.webp → waffle-taiwan（0.825）
- food101-grilled_cheese_sandwich-09963.webp → fried-milk（0.814）
- food101-hot_dog-05871.webp → sausage-sticky-rice（0.821）
- food101-miso_soup-03575.webp → egg-drop-soup（0.840）
- food101-miso_soup-03623.webp → dongpo-pork（0.837）
- food101-miso_soup-03637.webp → hot-sour-soup（0.838）
- food101-omelette-19795.webp → waffle-taiwan（0.812）
- food101-omelette-19827.webp → curry-rice（0.839）
- food101-omelette-19843.webp → tomato-egg（0.830）
- food101-oysters-12850.webp → garlic-clams（0.829）
- food101-oysters-12894.webp → garlic-clams（0.830）
- food101-oysters-12915.webp → grilled-squid（0.829）
- food101-pad_thai-08022.webp → hakka-stir-fry（0.844）
- food101-pad_thai-08080.webp → garlic-broccoli（0.873）
- food101-pad_thai-08223.webp → stinky-tofu（0.819）
- food101-pancakes-07377.webp → waffle-taiwan（0.824）
- food101-pancakes-07403.webp → waffle-taiwan（0.856）
- food101-pho-16771.webp → hot-sour-soup（0.874）
- food101-pho-16799.webp → noodle-soup-meat（0.895）
- food101-pho-16802.webp → pork-liver-soup（0.906）

### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.615 | 0.769 | 0.795 | 0.615 | 0.712 | 0.712 | — | 37 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.795 | 0.872 | 0.949 | 0.795 | 0.852 | 0.840 | — | 37 ms |
| 文字→照片｜完整系統 | 11 | 0.455 | 0.636 | 0.909 | 0.455 | 0.598 | 0.557 | — | 39 ms |

第一名沒有命中的查詢（最多列 40 筆）：

- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-24.webp → ['spicy-hot-pot', 'rice-noodle-soup', 'salted-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-33.webp → ['mixed-noodles-oil', 'sesame-noodles', 'dan-dan-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-43.webp → ['mi-tai-mu', 'salted-chicken', 'beef-soup-tainan']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-47.webp → ['braised-tofu', 'spring-roll', 'ginger-duck']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → ['milk-tea', 'bubble-tea', 'egg-tart']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-19.webp → ['iron-egg', 'fried-bun', 'oyster-vermicelli']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-28.webp → ['spicy-hot-pot', 'fried-chicken-cutlet', 'sun-cake']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-44.webp → ['winter-melon-tea', 'milk-tea', 'bubble-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-12.webp → ['scallion-pancake', 'fried-spring-roll', 'dan-bing']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-40.webp → ['tempura-tianbula', 'wheel-cake', 'salty-crispy-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-43.webp → ['stinky-tofu', 'rice-noodle-soup', 'fried-spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-46.webp → ['rice-noodle-soup', 'oyster-vermicelli', 'rou-yuan']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-11.webp → ['beef-noodles', 'shrimp-wonton', 'noodle-soup-meat']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'mixed-noodles-oil', 'noodle-soup-meat']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-3.webp → ['salted-chicken', 'salty-crispy-chicken', 'rice-noodle-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-40.webp → ['shrimp-wonton', 'fish-soup-rice-noodles', 'noodle-soup-meat']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['rice-pudding-wagui', 'tempura-tianbula', 'milkfish-belly-congee']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-28.webp → ['braised-pork-rice', 'rice-noodle-soup', 'lu-wei']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-34.webp → ['spring-roll', 'oyster-vermicelli', 'rice-pudding-wagui']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-40.webp → ['squid-thick-soup', 'pork-thick-soup', 'egg-drop-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-1.webp → ['salty-crispy-chicken', 'fried-chicken-cutlet', 'sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → ['salty-crispy-chicken', 'dan-bing', 'scallion-pancake']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-34.webp → ['braised-chicken', 'fried-chicken-cutlet', 'roast-duck']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp → ['tempura-tianbula', 'dan-bing', 'tanghulu']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04444.webp → ['sesame-oil-chicken', 'chicken-leg-rice', 'fried-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/food101-spring_rolls-15773.webp → ['wonton-soup', 'wonton-noodles', 'hakka-stir-fry']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-26.webp → ['fried-pork-chop', 'salty-crispy-chicken', 'cabbage-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-2.webp → ['braised-pork-rice', 'bean-curd-roll', 'smoked-duck']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'baozi', 'fried-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-47.webp → ['tempura-tianbula', 'gua-bao', 'potstickers']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-割包-41.webp → ['hakka-mochi', 'baozi', 'scallion-pancake']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21607.webp → ['lemon-aiyu', 'eel-noodles', 'hot-sour-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21723.webp → ['pumpkin-rice-noodles', 'hot-sour-soup', 'egg-drop-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-17.webp → ['squid-thick-soup', 'oyster-omelette', 'fried-chicken-cutlet']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-18.webp → ['shengjian-bao', 'fried-bun', 'eel-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-38.webp → ['shengjian-bao', 'rice-pudding-wagui', 'oyster-omelette']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-19.webp → ['pork-ribs-herbal-soup', 'salty-crispy-chicken', 'spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-31.webp → ['mian-xian-pig-intestine', 'oyster-vermicelli', 'pork-thick-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-43.webp → ['rou-yuan', 'oyster-vermicelli', 'pork-thick-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-8.webp → ['rice-noodle-soup', 'mian-xian-pig-intestine', 'beef-noodles']
- …另有 175 筆

## 「無法確定」門檻掃描：Chinese-CLIP ViT-B/16（文字轉簡體）

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: |
| 0.728 | 0.451 | 0.069 | 0.485 | 0.022 |
| 0.741 | 0.451 | 0.069 | 0.485 | 0.022 |
| 0.754 | 0.446 | 0.080 | 0.484 | 0.033 |
| 0.767 | 0.446 | 0.097 | 0.494 | 0.067 |
| 0.780 | 0.434 | 0.149 | 0.510 | 0.078 |
| 0.792 | 0.411 | 0.194 | 0.511 | 0.156 |
| 0.805 | 0.406 | 0.223 | 0.522 | 0.256 |
| 0.818 | 0.383 | 0.274 | 0.528 | 0.344 |
| 0.831 | 0.349 | 0.360 | 0.545 | 0.522 |
| 0.844 | 0.331 | 0.423 | 0.574 | 0.711 |
| 0.857 ◀ | 0.303 | 0.531 | 0.646 | 0.867 |
| 0.870 | 0.240 | 0.657 | 0.700 | 0.889 |
| 0.883 | 0.200 | 0.754 | 0.814 | 0.944 |
| 0.896 | 0.120 | 0.851 | 0.808 | 0.989 |
| 0.909 | 0.069 | 0.920 | 0.857 | 1.000 |

◀ 拒答未知食物與誤拒已知料理差距最大的門檻：0.857（目前 config.json：0.8）。

## 模型：Chinese-CLIP ViT-B/16（文字維持繁體）


### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.718 | 0.872 | 0.897 | 0.718 | 0.803 | 0.815 | — | 37 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.821 | 0.949 | 0.949 | 0.821 | 0.880 | 0.895 | — | 36 ms |
| 文字→照片｜完整系統 | 11 | 0.636 | 0.727 | 0.909 | 0.636 | 0.712 | 0.682 | — | 38 ms |

第一名沒有命中的查詢（最多列 40 筆）：

- 文字→食譜｜只用 CLIP 向量：台灣傳統小吃，使用雞肉、米及醬油製作的料理 → ['sticky-rice', 'rice-pudding-wagui', 'general-tso-chicken']
- 文字→食譜｜只用 CLIP 向量：雞肉、白飯、醬油 → ['chicken-leg-rice', 'chicken-rice-hainan', 'general-tso-chicken']
- 文字→食譜｜只用 CLIP 向量：oyster omelette → ['dan-bing', 'coffin-bread', 'youtiao']
- 文字→食譜｜只用 CLIP 向量：有嚼勁的粉圓加鮮奶紅茶 → ['milk-tea', 'bubble-tea', 'tang-yuan']
- 文字→食譜｜只用 CLIP 向量：甜的手搖飲料 → ['milk-tea', 'fruit-tea', 'sugarcane-juice']
- 文字→食譜｜只用 CLIP 向量：海鮮加雞蛋，淋甜辣醬 → ['tea-egg', 'oyster-omelette', 'general-tso-chicken']
- 文字→食譜｜只用 CLIP 向量：我想找一道適合兩個人吃、含有海鮮，而且製作時間不超過 30 分鐘的台灣料理 → ['barbecue-skewers', 'milk-tea', 'mongolian-bbq']
- 文字→食譜｜只用 CLIP 向量：臭豆腐 → ['fried-tofu', 'stinky-tofu', 'braised-tofu']
- 文字→食譜｜只用 CLIP 向量：珍奶 → ['milk-tea', 'bubble-tea', 'red-bean-soup']
- 文字→食譜｜只用 CLIP 向量：stinky tofu → ['fried-tofu', 'stinky-tofu', 'almond-tofu']
- 文字→食譜｜只用 CLIP 向量：外酥內軟、配台式泡菜的發酵豆腐 → ['fried-tofu', 'stinky-tofu', 'coffin-bread']
- 文字→食譜｜＋條件篩選（完整系統）：台灣傳統小吃，使用雞肉、米及醬油製作的料理 → ['chicken-leg-rice', 'rice-pudding-wagui', 'chiayi-turkey-rice']
- 文字→食譜｜＋條件篩選（完整系統）：雞肉、白飯、醬油 → ['chicken-leg-rice', 'chiayi-turkey-rice', 'chicken-rice-hainan']
- 文字→食譜｜＋條件篩選（完整系統）：有嚼勁的粉圓加鮮奶紅茶 → ['milk-tea', 'bubble-tea', 'papaya-milk']
- 文字→食譜｜＋條件篩選（完整系統）：甜的手搖飲料 → ['milk-tea', 'fruit-tea', 'sugarcane-juice']
- 文字→食譜｜＋條件篩選（完整系統）：我想找一道適合兩個人吃、含有海鮮，而且製作時間不超過 30 分鐘的台灣料理 → ['mongolian-bbq', 'hakka-stir-fry', 'seafood-congee']
- 文字→食譜｜＋條件篩選（完整系統）：外酥內軟、配台式泡菜的發酵豆腐 → ['fried-tofu', 'braised-tofu', 'stinky-tofu']
- 文字→食譜｜＋條件篩選（完整系統）：冬至吃的糯米圓子甜湯 → ['peanut-soup', 'tang-yuan', 'braised-pork-rice']
- 文字→照片｜完整系統：外皮酥脆、裡面有蚵仔和雞蛋的台灣小吃 → ['salty-crispy-chicken', 'coffin-bread', 'fried-chicken-cutlet']
- 文字→照片｜完整系統：a glass of milk tea with black tapioca pearls → ['papaya-milk', 'milk-tea', 'fruit-tea']
- 文字→照片｜完整系統：竹籠裡一顆顆白色的小籠包 → ['baozi', 'fried-bun', 'xiaolongbao']
- 文字→照片｜完整系統：金黃色的方塊糕點，切開是黃色內餡 → ['mung-bean-cake', 'peanut-mochi', 'egg-cake']

## 模型比較（同一份測試集）

| 模型 | 圖片查詢數 | Top-1 | Top-3 | Top-5 | MRR | 未知查詢數 | 未知拒答率（config 門檻） | 誤拒 10% 時的未知拒答率 | 文字→食譜 P@1（只用向量） | 文字→食譜 P@1（完整系統） | 文字→照片 P@1 | 圖片查詢時間 | 文字查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 | 175 | 0.331 | 0.480 | 0.571 | 0.442 | 90 | 0.389（0.8） | 0.211（0.778） | 0.103（39） | 0.769（39） | 0.273（11） | 230 ms | 61 ms |
| Chinese-CLIP ViT-B/16（文字轉簡體） | 175 | 0.469 | 0.651 | 0.743 | 0.579 | 90 | 0.222（0.8） | 0.067（0.769） | 0.615（39） | 0.795（39） | 0.455（11） | 139 ms | 37 ms |
| Chinese-CLIP ViT-B/16（文字維持繁體） | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 0.718（39） | 0.821（39） | 0.636（11） | 同上 | 36 ms |

「同上」：Chinese-CLIP 繁體與簡體用同一個影像編碼器，圖片結果相同，只重跑文字查詢。
「誤拒 10% 時的未知拒答率」：把門檻設在剛好讓 10% 已知料理照片被拒答的位置，比較兩個模型分辨未知食物的能力（不受各模型分數尺度影響）。

## 建議（不會自動修改 config.json，由你決定）

- 圖片 Top-1：Chinese-CLIP 比 OpenAI CLIP 高 0.137。
- 文字→食譜 P@1（完整系統）：Chinese-CLIP 高 0.026。
- 誤拒 10% 時的未知拒答率：Chinese-CLIP 低 0.144。
- Chinese-CLIP 文字維持繁體 vs 轉簡體：只用向量的 P@1 高 0.103，完整系統 高 0.026（目前依指示用簡體）。
- 建議：Chinese-CLIP 在多數指標較好，可以考慮把 config.json 的 model 改成 "chinese-clip"，並把 uncertain_threshold 的 chinese-clip 改成門檻掃描標 ◀ 的值。
- OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 的建議門檻：0.826（已知料理答對率 0.251、未知食物拒答率 0.611）。
- Chinese-CLIP ViT-B/16（文字轉簡體） 的建議門檻：0.857（已知料理答對率 0.303、未知食物拒答率 0.867）。

## 聊天意圖判斷（規則，不用模型）

測試句 32 句（含 13 句追問），意圖正確 32 句，正確率 1.000；條件正確 27／27 句。
