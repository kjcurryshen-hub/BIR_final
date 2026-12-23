# 檢索評估報告

產生日期：2026-12-23。指令：`py evaluate.py --compare-models --sweep --chat --report eval_report.md`。預設模型（config.json）：chinese-clip。所有模型都只用預訓練權重，沒有 fine-tune。

測試資料：eval_photos/ 已知料理 175 張（35 道菜，其中 own_ 0 張）、未知食物 90 張；文字與圖文查詢 52 句（eval_queries.json）。

## 模型：Chinese-CLIP ViT-B/16（文字維持繁體）

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.469 | 0.651 | 0.743 | 0.469 | 0.579 | 0.573 | 0.103 | 150 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.411 | 0.596 | 0.705 | 0.411 | 0.529 | 0.517 | 0.123 | 150 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.759 | 0.931 | 0.931 | 0.759 | 0.830 | 0.854 | 0.000 | 153 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.77 而回答「無法確定」的比例。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.77 | 0.067 | 149 ms |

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
- food101-churros-23920.webp → fried-spring-roll（0.800）
- food101-clam_chowder-16116.webp → four-herb-soup（0.786）
- food101-clam_chowder-16196.webp → hot-sour-soup（0.782）
- food101-clam_chowder-16242.webp → egg-drop-soup（0.794）
- food101-club_sandwich-13254.webp → shrimp-wonton（0.786）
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
- food101-hot_dog-05929.webp → rice-cake-turnip（0.798）
- food101-hot_dog-05942.webp → gua-bao（0.791）
- food101-ice_cream-08860.webp → mango-shaved-ice（0.800）
- food101-ice_cream-08880.webp → waffle-taiwan（0.793）
- food101-miso_soup-03575.webp → egg-drop-soup（0.840）
- food101-miso_soup-03623.webp → dongpo-pork（0.837）
- food101-miso_soup-03637.webp → hot-sour-soup（0.838）
- food101-omelette-19795.webp → waffle-taiwan（0.812）
- food101-omelette-19827.webp → curry-rice（0.839）
- food101-omelette-19843.webp → tomato-egg（0.830）
- food101-oysters-12850.webp → garlic-clams（0.829）
- food101-oysters-12894.webp → garlic-clams（0.830）

### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.718 | 0.872 | 0.897 | 0.718 | 0.803 | 0.815 | — | 42 ms |
| 文字→食譜｜＋菜名／食材加分 | 39 | 0.821 | 0.923 | 0.949 | 0.821 | 0.876 | 0.882 | — | 41 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.821 | 0.949 | 0.949 | 0.821 | 0.880 | 0.895 | — | 41 ms |
| 文字→照片｜完整系統 | 11 | 0.636 | 0.727 | 0.909 | 0.636 | 0.712 | 0.682 | — | 43 ms |
| 圖文→食譜｜只看文字 | 2 | 0.500 | 0.500 | 0.500 | 0.500 | 0.542 | 0.500 | — | 186 ms |
| 圖文→食譜｜只看圖片 | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 182 ms |
| 圖文→食譜｜RRF 各半（完整系統） | 2 | 0.500 | 1.000 | 1.000 | 0.500 | 0.750 | 0.815 | — | 183 ms |
| sanity check｜資料增強（原照片在索引裡） | 990 | 0.999 | 1.000 | 1.000 | 0.999 | 0.999 | 1.000 | 0.000 | 165 ms |

sanity check 用索引裡照片的變形版本當查詢，只確認變形後仍找得到，不代表對新照片的準確率。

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
- …另有 178 筆

## 未收錄類別候選（zero-shot 拒答）加入前後：Chinese-CLIP ViT-B/16（文字維持繁體）

候選文字：資料庫 211 道菜和 30 種資料庫沒有的食物，各一句「一張某某的照片」。照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。
測試照片：已知料理 175 張；未知食物 90 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，所以這一欄偏樂觀）；未列入候選的未知食物 60 張（Food-101 另外 20 類，例如披薩、漢堡，候選名單裡沒有）。

| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 加入前（只用門檻，config.json） | 0.770 | 0.446 | 0.103 | 0.497 | 0.067 | 0.067 |
| 加入後（門檻＋候選，config.json） | 0.770 | 0.423 | 0.166 | 0.507 | 0.600 | 0.317 |
| 加入前（只用門檻，誤拒約 10%） | 0.769 | 0.446 | 0.103 | 0.497 | 0.067 | 0.067 |
| 加入後（門檻＋候選，誤拒合計約 10%） | 0.716 | 0.434 | 0.103 | 0.484 | 0.578 | 0.250 |

- 未知食物（30 類）被候選認出 51／90 張，其中類別也說對 50 張。
- 未列入候選的未知食物被認成某個候選類別 15／60 張（說成另一種外國食物，但一樣不會硬配成台灣菜）。
- 已知料理被候選誤認成資料庫沒有的食物 12／175 張。
  最常誤認成：鼎邊銼 2 張、糯米腸 2 張、炸魷魚圈 2 張、冰淇淋 1 張、刀削麵 1 張、西式煎豬排 1 張、越南河粉 1 張、印度咖哩角 1 張、美式鬆餅 1 張。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 margin。

已知料理被誤認的照片（最多列 40 張）：

- bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → 看起來像 冰淇淋（照片比對第一名 milk-tea，相似度 0.799）
- fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → 看起來像 刀削麵（照片比對第一名 salty-crispy-chicken，相似度 0.795）
- fried-chicken-cutlet/tw-dataset-2024-雞排-34.webp → 看起來像 西式煎豬排（照片比對第一名 braised-chicken，相似度 0.855）
- fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp → 看起來像 鼎邊銼（照片比對第一名 tempura-tianbula，相似度 0.799）
- fried-spring-roll/food101-spring_rolls-15773.webp → 看起來像 越南河粉（照片比對第一名 wonton-soup，相似度 0.810）
- fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → 看起來像 糯米腸（照片比對第一名 fried-spring-roll，相似度 0.812）
- rice-noodle-soup/tw-dataset-2024-米粉湯-47.webp → 看起來像 糯米腸（照片比對第一名 rice-noodle-soup，相似度 0.869）
- salty-crispy-chicken/tw-dataset-2024-鹽酥雞-0.webp → 看起來像 炸魷魚圈（照片比對第一名 general-tso-chicken，相似度 0.854）
- salty-crispy-chicken/tw-dataset-2024-鹽酥雞-22.webp → 看起來像 炸魷魚圈（照片比對第一名 fried-pork-chop，相似度 0.861）
- spicy-hot-pot/tw-dataset-2024-麻辣鍋-19.webp → 看起來像 鼎邊銼（照片比對第一名 tempura-tianbula，相似度 0.724）
- squid-thick-soup/tw-dataset-2024-花枝羹-31.webp → 看起來像 印度咖哩角（照片比對第一名 squid-thick-soup，相似度 0.853）
- waffle-taiwan/food101-waffles-15458.webp → 看起來像 美式鬆餅（照片比對第一名 waffle-taiwan，相似度 0.897）

## 「無法確定」門檻掃描：Chinese-CLIP ViT-B/16（文字維持繁體）

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | 加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.716 ◆ | 0.457 | 0.034 | 0.473 | 0.011 | 0.434 | 0.103 | 0.578 |
| 0.728 | 0.451 | 0.069 | 0.485 | 0.022 | 0.429 | 0.131 | 0.589 |
| 0.741 | 0.451 | 0.069 | 0.485 | 0.022 | 0.429 | 0.131 | 0.589 |
| 0.754 | 0.446 | 0.080 | 0.484 | 0.033 | 0.423 | 0.143 | 0.589 |
| 0.767 | 0.446 | 0.097 | 0.494 | 0.067 | 0.423 | 0.160 | 0.600 |
| 0.769 ◀ | 0.446 | 0.103 | 0.497 | 0.067 | 0.423 | 0.166 | 0.600 |
| 0.780 | 0.434 | 0.149 | 0.510 | 0.078 | 0.411 | 0.211 | 0.600 |
| 0.792 | 0.411 | 0.194 | 0.511 | 0.156 | 0.389 | 0.257 | 0.633 |
| 0.805 | 0.406 | 0.223 | 0.522 | 0.256 | 0.383 | 0.269 | 0.678 |
| 0.818 | 0.383 | 0.274 | 0.528 | 0.344 | 0.366 | 0.309 | 0.711 |
| 0.831 | 0.349 | 0.360 | 0.545 | 0.522 | 0.331 | 0.394 | 0.778 |
| 0.844 | 0.331 | 0.423 | 0.574 | 0.711 | 0.314 | 0.457 | 0.867 |
| 0.857 | 0.303 | 0.531 | 0.646 | 0.867 | 0.291 | 0.549 | 0.922 |
| 0.870 | 0.240 | 0.657 | 0.700 | 0.889 | 0.234 | 0.663 | 0.933 |
| 0.883 | 0.200 | 0.754 | 0.814 | 0.944 | 0.194 | 0.760 | 0.956 |
| 0.896 | 0.120 | 0.851 | 0.808 | 0.989 | 0.114 | 0.857 | 1.000 |
| 0.909 | 0.069 | 0.920 | 0.857 | 1.000 | 0.069 | 0.920 | 1.000 |

◀ 只用門檻、已知料理誤拒率約 10% 的門檻：0.769（目前 config.json：0.77）。
◆ 門檻加上未收錄類別候選、已知料理誤拒率合計約 10% 的門檻：0.716。
兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。

## 模型：Chinese-CLIP ViT-B/16（文字轉簡體）


### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.615 | 0.769 | 0.795 | 0.615 | 0.712 | 0.712 | — | 45 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.795 | 0.872 | 0.949 | 0.795 | 0.852 | 0.840 | — | 45 ms |
| 文字→照片｜完整系統 | 11 | 0.455 | 0.636 | 0.909 | 0.455 | 0.598 | 0.557 | — | 46 ms |

第一名沒有命中的查詢（最多列 40 筆）：

- 文字→食譜｜只用 CLIP 向量：台灣傳統小吃，使用雞肉、米及醬油製作的料理 → ['sticky-rice', 'rice-pudding-wagui', 'milk-tea']
- 文字→食譜｜只用 CLIP 向量：雞肉、白飯、醬油 → ['chicken-leg-rice', 'general-tso-chicken', 'chicken-rice-hainan']
- 文字→食譜｜只用 CLIP 向量：oyster omelette → ['fried-milk', 'pork-jerky', 'coffin-bread']
- 文字→食譜｜只用 CLIP 向量：有嚼勁的粉圓加鮮奶紅茶 → ['milk-tea', 'bubble-tea', 'tang-yuan']
- 文字→食譜｜只用 CLIP 向量：甜的手搖飲料 → ['milk-tea', 'sugarcane-juice', 'fruit-tea']
- 文字→食譜｜只用 CLIP 向量：我想找一道適合兩個人吃、含有海鮮，而且製作時間不超過 30 分鐘的台灣料理 → ['milk-tea', 'goose-meat', 'sticky-rice']
- 文字→食譜｜只用 CLIP 向量：臭豆腐 → ['fried-tofu', 'stinky-tofu', 'braised-tofu']
- 文字→食譜｜只用 CLIP 向量：珍奶 → ['milk-tea', 'bubble-tea', 'burning-grass-jelly']
- 文字→食譜｜只用 CLIP 向量：擔仔麵 → ['dan-dan-noodles', 'danzai-noodles', 'zhajiang-noodles']
- 文字→食譜｜只用 CLIP 向量：肉圓 → ['lion-head', 'goose-meat', 'pepper-bun']
- 文字→食譜｜只用 CLIP 向量：stinky tofu → ['fried-tofu', 'almond-tofu', 'fried-milk']
- 文字→食譜｜只用 CLIP 向量：soup dumplings → ['shuijiao', 'xiaolongbao', 'potstickers']
- 文字→食譜｜只用 CLIP 向量：three cup chicken → ['chicken-leg-rice', 'three-cup-chicken', 'general-tso-chicken']
- 文字→食譜｜只用 CLIP 向量：外酥內軟、配台式泡菜的發酵豆腐 → ['fried-tofu', 'fried-milk', 'radish-cake-steamed']
- 文字→食譜｜只用 CLIP 向量：用米酒、麻油、醬油各一杯燒的雞肉 → ['sesame-oil-chicken', 'salted-chicken', 'general-tso-chicken']
- 文字→食譜｜＋條件篩選（完整系統）：台灣傳統小吃，使用雞肉、米及醬油製作的料理 → ['chicken-leg-rice', 'rice-pudding-wagui', 'fried-chicken-cutlet']
- 文字→食譜｜＋條件篩選（完整系統）：雞肉、白飯、醬油 → ['chicken-leg-rice', 'chicken-rice-hainan', 'braised-pork-rice']
- 文字→食譜｜＋條件篩選（完整系統）：有嚼勁的粉圓加鮮奶紅茶 → ['milk-tea', 'bubble-tea', 'fried-milk']
- 文字→食譜｜＋條件篩選（完整系統）：甜的手搖飲料 → ['milk-tea', 'sugarcane-juice', 'fruit-tea']
- 文字→食譜｜＋條件篩選（完整系統）：我想找一道適合兩個人吃、含有海鮮，而且製作時間不超過 30 分鐘的台灣料理 → ['seafood-congee', 'tempura-tianbula', 'hakka-stir-fry']
- 文字→食譜｜＋條件篩選（完整系統）：外酥內軟、配台式泡菜的發酵豆腐 → ['fried-tofu', 'braised-tofu', 'fried-milk']
- 文字→食譜｜＋條件篩選（完整系統）：用米酒、麻油、醬油各一杯燒的雞肉 → ['sesame-oil-chicken', 'chicken-leg-rice', 'three-cup-chicken']
- 文字→食譜｜＋條件篩選（完整系統）：冬至吃的糯米圓子甜湯 → ['peanut-soup', 'tang-yuan', 'braised-pork-rice']
- 文字→照片｜完整系統：外皮酥脆、裡面有蚵仔和雞蛋的台灣小吃 → ['fried-chicken-cutlet', 'meatball-soup-fish', 'salty-crispy-chicken']
- 文字→照片｜完整系統：a glass of milk tea with black tapioca pearls → ['papaya-milk', 'milk-tea', 'fruit-tea']
- 文字→照片｜完整系統：紅色的碗裡有寬麵條和牛肉塊 → ['beef-soup-tainan', 'beef-noodles', 'beef-roll']
- 文字→照片｜完整系統：竹籠裡一顆顆白色的小籠包 → ['baozi', 'shuijiao', 'shengjian-bao']
- 文字→照片｜完整系統：金黃色的方塊糕點，切開是黃色內餡 → ['mung-bean-cake', 'nougat', 'pineapple-cake']
- 文字→照片｜完整系統：炸得金黃的豆腐配泡菜 → ['mapo-tofu', 'fried-tofu', 'fried-milk']

## 模型：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.331 | 0.480 | 0.571 | 0.331 | 0.442 | 0.420 | 0.189 | 72 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.267 | 0.411 | 0.500 | 0.267 | 0.378 | 0.352 | 0.212 | 74 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.655 | 0.828 | 0.931 | 0.655 | 0.767 | 0.764 | 0.069 | 62 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.8 而回答「無法確定」的比例。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.8 | 0.389 | 63 ms |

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
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.103 | 0.205 | 0.231 | 0.103 | 0.172 | 0.161 | — | 29 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.769 | 0.821 | 0.872 | 0.769 | 0.810 | 0.802 | — | 28 ms |
| 文字→照片｜完整系統 | 11 | 0.273 | 0.455 | 0.727 | 0.273 | 0.437 | 0.387 | — | 32 ms |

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
- …另有 246 筆

## 未收錄類別候選（zero-shot 拒答）加入前後：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

候選文字：資料庫 211 道菜和 30 種資料庫沒有的食物，各一句「一張某某的照片」。照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。
測試照片：已知料理 175 張；未知食物 90 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，所以這一欄偏樂觀）；未列入候選的未知食物 60 張（Food-101 另外 20 類，例如披薩、漢堡，候選名單裡沒有）。

| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 加入前（只用門檻，config.json） | 0.800 | 0.309 | 0.189 | 0.380 | 0.389 | 0.683 |
| 加入後（門檻＋候選，config.json） | 0.800 | 0.234 | 0.417 | 0.402 | 0.622 | 0.817 |
| 加入前（只用門檻，誤拒約 10%） | 0.778 | 0.320 | 0.103 | 0.357 | 0.211 | 0.550 |
| 加入後（門檻＋候選，誤拒合計約 10%） | — | 未收錄類別候選單獨就超過 10% 誤拒 | | | | |

- 未知食物（30 類）被候選認出 41／90 張，其中類別也說對 20 張。
- 未列入候選的未知食物被認成某個候選類別 17／60 張（說成另一種外國食物，但一樣不會硬配成台灣菜）。
- 已知料理被候選誤認成資料庫沒有的食物 50／175 張。
  最常誤認成：味噌湯 12 張、日式拉麵 7 張、日式握壽司 6 張、蛤蜊巧達濃湯 4 張、韓式拌飯 4 張、美式總匯三明治 3 張、烤起司三明治 3 張、咖哩魚蛋 2 張、冰淇淋 2 張、日式海藻沙拉 2 張。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 margin。

已知料理被誤認的照片（最多列 40 張）：

- braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → 看起來像 咖哩魚蛋（照片比對第一名 braised-pork-rice，相似度 0.847）
- bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → 看起來像 冰淇淋（照片比對第一名 bubble-tea，相似度 0.815）
- dan-bing/tw-dataset-2024-蛋餅-16.webp → 看起來像 美式總匯三明治（照片比對第一名 dan-bing，相似度 0.863）
- dan-bing/tw-dataset-2024-蛋餅-46.webp → 看起來像 蛤蜊巧達濃湯（照片比對第一名 oyster-omelette，相似度 0.829）
- danzai-noodles/tw-dataset-2024-擔仔麵-11.webp → 看起來像 日式拉麵（照片比對第一名 fried-noodles，相似度 0.883）
- danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → 看起來像 日式拉麵（照片比對第一名 dan-dan-noodles，相似度 0.902）
- danzai-noodles/tw-dataset-2024-擔仔麵-40.webp → 看起來像 味噌湯（照片比對第一名 noodle-soup-meat，相似度 0.868）
- four-herb-soup/tw-dataset-2024-四神湯-20.webp → 看起來像 蛤蜊巧達濃湯（照片比對第一名 oyster-vermicelli，相似度 0.872）
- four-herb-soup/tw-dataset-2024-四神湯-40.webp → 看起來像 味噌湯（照片比對第一名 wonton-soup，相似度 0.876）
- fried-chicken-cutlet/tw-dataset-2024-雞排-1.webp → 看起來像 日式拉麵（照片比對第一名 papaya-milk，相似度 0.719）
- fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → 看起來像 韓式拌飯（照片比對第一名 iron-egg，相似度 0.788）
- fried-rice/food101-fried_rice-04361.webp → 看起來像 日式海藻沙拉（照片比對第一名 fried-rice，相似度 0.862）
- fried-rice/food101-fried_rice-04444.webp → 看起來像 糯米腸（照片比對第一名 fried-rice，相似度 0.794）
- fried-rice/food101-fried_rice-04445.webp → 看起來像 日式拉麵（照片比對第一名 shrimp-fried-rice，相似度 0.839）
- hot-sour-soup/food101-hot_and_sour_soup-21518.webp → 看起來像 味噌湯（照片比對第一名 egg-drop-soup，相似度 0.880）
- hot-sour-soup/food101-hot_and_sour_soup-21568.webp → 看起來像 味噌湯（照片比對第一名 beef-noodles，相似度 0.905）
- hot-sour-soup/food101-hot_and_sour_soup-21607.webp → 看起來像 味噌湯（照片比對第一名 hot-sour-soup，相似度 0.842）
- hot-sour-soup/food101-hot_and_sour_soup-21629.webp → 看起來像 味噌湯（照片比對第一名 hot-sour-soup，相似度 0.862）
- hot-sour-soup/food101-hot_and_sour_soup-21723.webp → 看起來像 味噌湯（照片比對第一名 noodle-soup-meat，相似度 0.895）
- oyster-omelette/tw-dataset-2024-蚵仔煎-38.webp → 看起來像 韓式拌飯（照片比對第一名 shengjian-bao，相似度 0.816）
- oyster-omelette/tw-dataset-2024-蚵仔煎-40.webp → 看起來像 咖哩魚蛋（照片比對第一名 pepper-bun，相似度 0.828）
- oyster-vermicelli/tw-dataset-2024-蚵仔麵線-19.webp → 看起來像 日式握壽司（照片比對第一名 oyster-vermicelli，相似度 0.850）
- oyster-vermicelli/tw-dataset-2024-蚵仔麵線-28.webp → 看起來像 味噌湯（照片比對第一名 mian-xian-pig-intestine，相似度 0.855）
- oyster-vermicelli/tw-dataset-2024-蚵仔麵線-43.webp → 看起來像 味噌湯（照片比對第一名 clam-soup，相似度 0.871）
- oyster-vermicelli/tw-dataset-2024-蚵仔麵線-8.webp → 看起來像 味噌湯（照片比對第一名 oyster-vermicelli，相似度 0.847）
- papaya-milk/tw-dataset-2024-木瓜牛奶-28.webp → 看起來像 烤起司三明治（照片比對第一名 papaya-milk，相似度 0.808）
- potstickers/tw-dataset-2024-煎餃-16.webp → 看起來像 日式握壽司（照片比對第一名 salty-crispy-chicken，相似度 0.867）
- rice-pudding-wagui/tw-dataset-2024-碗粿-20.webp → 看起來像 味噌湯（照片比對第一名 mapo-tofu，相似度 0.848）
- rou-yuan/tw-dataset-2024-肉圓-32.webp → 看起來像 越南河粉（照片比對第一名 wheel-cake，相似度 0.693）
- rou-yuan/tw-dataset-2024-肉圓-7.webp → 看起來像 蛤蜊巧達濃湯（照片比對第一名 rice-pudding-wagui，相似度 0.878）
- salted-chicken/tw-dataset-2024-鹽水雞-17.webp → 看起來像 日式拉麵（照片比對第一名 danzai-noodles，相似度 0.812）
- salted-chicken/tw-dataset-2024-鹽水雞-18.webp → 看起來像 印度咖哩雞（照片比對第一名 goose-meat，相似度 0.788）
- salty-crispy-chicken/tw-dataset-2024-鹹酥雞-18.webp → 看起來像 烤起司三明治（照片比對第一名 lu-wei，相似度 0.788）
- salty-crispy-chicken/tw-dataset-2024-鹽酥雞-22.webp → 看起來像 日式海藻沙拉（照片比對第一名 taro-cake，相似度 0.837）
- sausage-sticky-rice/tw-dataset-2024-大腸包小腸-2.webp → 看起來像 日式握壽司（照片比對第一名 oyster-omelette，相似度 0.867）
- scallion-pancake/tw-dataset-2024-蔥油餅-15.webp → 看起來像 甜甜圈（照片比對第一名 fried-chicken-cutlet，相似度 0.818）
- scallion-pancake/tw-dataset-2024-蔥油餅-48.webp → 看起來像 美式總匯三明治（照片比對第一名 scallion-pancake，相似度 0.826）
- shaobing-youtiao/tw-dataset-2024-燒餅油條-15.webp → 看起來像 烤起司三明治（照片比對第一名 papaya-milk，相似度 0.773）
- shengjian-bao/tw-dataset-2024-生煎包-35.webp → 看起來像 韓式拌飯（照片比對第一名 mantou，相似度 0.839）
- shengjian-bao/tw-dataset-2024-生煎包-9.webp → 看起來像 韓式拌飯（照片比對第一名 sausage-sticky-rice，相似度 0.838）

## 「無法確定」門檻掃描：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | 加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.745 | 0.331 | 0.051 | 0.349 | 0.056 | 0.251 | 0.320 | 0.467 |
| 0.757 | 0.326 | 0.080 | 0.354 | 0.100 | 0.246 | 0.343 | 0.489 |
| 0.768 | 0.326 | 0.086 | 0.356 | 0.156 | 0.246 | 0.349 | 0.533 |
| 0.778 ◀ | 0.320 | 0.103 | 0.357 | 0.211 | 0.240 | 0.360 | 0.533 |
| 0.780 | 0.320 | 0.109 | 0.359 | 0.233 | 0.240 | 0.366 | 0.533 |
| 0.791 | 0.320 | 0.143 | 0.373 | 0.322 | 0.240 | 0.383 | 0.578 |
| 0.803 | 0.303 | 0.200 | 0.379 | 0.389 | 0.229 | 0.429 | 0.622 |
| 0.814 | 0.280 | 0.234 | 0.366 | 0.489 | 0.217 | 0.446 | 0.700 |
| 0.826 | 0.251 | 0.337 | 0.379 | 0.611 | 0.194 | 0.520 | 0.744 |
| 0.837 | 0.223 | 0.457 | 0.411 | 0.678 | 0.171 | 0.617 | 0.778 |
| 0.849 | 0.160 | 0.611 | 0.412 | 0.789 | 0.126 | 0.726 | 0.844 |
| 0.860 | 0.137 | 0.686 | 0.436 | 0.844 | 0.109 | 0.789 | 0.878 |
| 0.872 | 0.097 | 0.783 | 0.447 | 0.900 | 0.086 | 0.834 | 0.922 |
| 0.883 | 0.091 | 0.829 | 0.533 | 0.911 | 0.080 | 0.863 | 0.933 |
| 0.895 | 0.063 | 0.897 | 0.611 | 0.933 | 0.057 | 0.914 | 0.956 |
| 0.906 | 0.046 | 0.931 | 0.667 | 0.978 | 0.040 | 0.937 | 0.989 |

◀ 只用門檻、已知料理誤拒率約 10% 的門檻：0.778（目前 config.json：0.8）。
◆ 未收錄類別候選單獨就誤拒超過 10% 的已知料理，門檻無法再把合計壓在 10%。
兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。

## 模型比較（同一份測試集）

| 模型 | 圖片查詢數 | Top-1 | Top-3 | Top-5 | MRR | 未知查詢數 | 未知拒答率（config 門檻） | 誤拒 10% 時的未知拒答率 | 文字→食譜 P@1（只用向量） | 文字→食譜 P@1（完整系統） | 文字→照片 P@1 | 圖片查詢時間 | 文字查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Chinese-CLIP ViT-B/16（文字維持繁體） | 175 | 0.469 | 0.651 | 0.743 | 0.579 | 90 | 0.067（0.77） | 0.067（0.769） | 0.718（39） | 0.821（39） | 0.636（11） | 150 ms | 41 ms |
| Chinese-CLIP ViT-B/16（文字轉簡體） | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 0.615（39） | 0.795（39） | 0.455（11） | 同上 | 45 ms |
| OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 | 175 | 0.331 | 0.480 | 0.571 | 0.442 | 90 | 0.389（0.8） | 0.211（0.778） | 0.103（39） | 0.769（39） | 0.273（11） | 72 ms | 28 ms |

「同上」：Chinese-CLIP 繁體與簡體用同一個影像編碼器，圖片結果相同，只重跑文字查詢。
「誤拒 10% 時的未知拒答率」：把門檻設在剛好讓 10% 已知料理照片被拒答的位置，比較兩個模型分辨未知食物的能力（不受各模型分數尺度影響）。

## 建議（不會自動修改 config.json，由你決定）

- 圖片 Top-1：Chinese-CLIP 比 OpenAI CLIP 高 0.137。
- 文字→食譜 P@1（完整系統，Chinese-CLIP ViT-B/16（文字維持繁體））：Chinese-CLIP 高 0.051。
- 誤拒 10% 時的未知拒答率：Chinese-CLIP 低 0.144。
- Chinese-CLIP 文字維持繁體 vs 轉簡體：只用向量的 P@1 高 0.103，完整系統 高 0.026（目前 config.json 的 chinese_clip_simplified 是 false，用繁體）。
- 建議：Chinese-CLIP 在多數指標較好，維持 config.json 目前的 "chinese-clip"。
- Chinese-CLIP ViT-B/16（文字維持繁體） 的建議門檻（已知料理誤拒率約 10%，只用已知料理照片決定）：只用門檻 0.769；加上未收錄類別候選 0.716（已知料理答對率 0.434、未知食物拒答率 0.578）。目前 config.json：0.77，不會自動修改。
- OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 的建議門檻（已知料理誤拒率約 10%，只用已知料理照片決定）：只用門檻 0.778。目前 config.json：0.8，不會自動修改。

## 排除標錯照片前後的比較

data/photo_exclude.txt 不存在或是空的，這次沒有排除任何照片。

還沒有排除前的數字可以比較：這份報告最後存了這次的數字，用照片審核頁匯出排除清單、執行 py tools/import_dataset.py apply --unknown-per-class 3 --rebuild-index 後重跑同一個指令，這一節就會列出前後比較。

## 聊天意圖判斷（規則，不用模型）

測試句 32 句（含 13 句追問），意圖正確 32 句，正確率 1.000；條件正確 27／27 句。

<!-- eval-summary {"current": {"exclusions": {"count": 0, "sha": "e3b0c44298fc"}, "models": {"Chinese-CLIP ViT-B/16（文字維持繁體）": {"date": "2026-12-23", "known": 175, "unknown": 90, "index_photos": 1035, "photos": {"aiyu-jelly": 5, "almond-tofu": 5, "baozi": 5, "barbecue-skewers": 5, "bean-curd-roll": 5, "beef-noodles": 11, "beef-rice-bowl": 5, "beef-roll": 5, "beef-soup-tainan": 5, "beef-stir-fry-satay": 5, "bitter-melon-egg": 5, "bitter-melon-soup": 1, "braised-beef-tendon": 0, "braised-chicken": 5, "braised-fish": 5, "braised-pork-belly": 5, "braised-pork-rice": 11, "braised-tofu": 3, "bubble-tea": 11, "buddha-jumps": 5, "burning-grass-jelly": 5, "cabbage-roll": 5, "caozai-guo": 5, "century-egg-congee": 5, "century-egg-tofu": 5, "chiayi-turkey-rice": 5, "chicken-feet": 5, "chicken-leg-rice": 5, "chicken-rice-hainan": 5, "clam-soup": 5, "coffin-bread": 5, "cold-noodles": 5, "cold-tofu": 1, "congee-sweet-potato": 4, "corn-soup": 5, "cotton-candy": 1, "curry-rice": 5, "dan-bing": 10, "dan-dan-noodles": 5, "danzai-noodles": 10, "dongpo-pork": 5, "douhua": 5, "dried-radish-omelette": 2, "drunken-chicken": 5, "duck-blood": 5, "duck-tongue": 5, "eel-noodles": 5, "egg-cake": 5, "egg-drop-soup": 5, "egg-tart": 5, "egg-yolk-pastry": 5, "eggplant-basil": 5, "fish-ball-soup": 5, "fish-soup-rice-noodles": 5, "four-herb-soup": 10, "fried-bun": 5, "fried-chicken-cutlet": 10, "fried-fish-skin": 5, "fried-milk": 5, "fried-mushroom": 5, "fried-noodles": 4, "fried-oyster": 5, "fried-pork-chop": 5, "fried-rice": 10, "fried-rice-noodles": 5, "fried-shrimp-roll": 5, "fried-spring-roll": 10, "fried-squid-basil": 5, "fried-sweet-potato": 5, "fried-tofu": 5, "fruit-tea": 5, "garlic-broccoli": 5, "garlic-clams": 5, "general-tso-chicken": 5, "ginger-duck": 5, "gong-wan-soup": 5, "goose-meat": 5, "grass-jelly": 5, "green-bean-soup": 1, "grilled-corn": 1, "grilled-king-oyster": 0, "grilled-squid": 5, "gua-bao": 11, "hakka-mochi": 5, "hakka-rice-noodles": 5, "hakka-stir-fry": 5, "hot-and-spicy-wonton": 5, "hot-pot-taiwan": 5, "hot-sour-soup": 10, "iron-egg": 5, "kung-pao-chicken": 5, "leek-box": 1, "lei-cha": 5, "lemon-aiyu": 5, "lion-head": 5, "loofah-clams": 0, "lu-wei": 5, "mango-shaved-ice": 5, "mantou": 5, "mapo-tofu": 5, "meatball-soup-fish": 3, "mi-tai-mu": 5, "mian-xian-pig-intestine": 5, "milk-tea": 5, "milkfish-belly-congee": 5, "milkfish-soup": 2, "mixed-noodles-oil": 4, "mongolian-bbq": 5, "moon-cake": 5, "mung-bean-cake": 5, "mutton-hot-pot": 1, "nian-gao": 5, "noodle-soup-meat": 5, "nougat": 5, "oil-tofu-vermicelli": 5, "oolong-tea": 5, "oyster-omelette": 11, "oyster-sauce-lettuce": 5, "oyster-vermicelli": 10, "papaya-milk": 10, "peanut-mochi": 5, "peanut-soup": 0, "pepper-bun": 1, "pepper-steak": 0, "pickled-cucumber": 1, "pineapple-cake": 1, "pineapple-shrimp-balls": 2, "plum-juice": 1, "pork-intestine-stir": 0, "pork-jerky": 5, "pork-knuckle-noodles": 0, "pork-liver-soup": 5, "pork-ribs-herbal-soup": 4, "pork-thick-soup": 5, "potstickers": 10, "pumpkin-rice-noodles": 5, "radish-cake-steamed": 1, "radish-pork-soup": 0, "red-bean-soup": 5, "red-tortoise-cake": 1, "rice-ball-fantuan": 5, "rice-cake-turnip": 10, "rice-noodle-soup": 10, "rice-pudding-wagui": 10, "roast-duck": 10, "rou-yuan": 10, "salt-pepper-shrimp": 0, "salted-chicken": 10, "salty-crispy-chicken": 10, "salty-soy-milk": 1, "sandwich-taiwan": 1, "sausage-sticky-rice": 10, "scallion-bun": 4, "scallion-pancake": 10, "seafood-congee": 4, "seaweed-egg-soup": 5, "seaweed-salad": 3, "sesame-noodles": 5, "sesame-oil-chicken": 4, "shaobing-youtiao": 11, "shaved-ice": 5, "shengjian-bao": 11, "shrimp-fried-rice": 5, "shrimp-roll": 1, "shrimp-wonton": 4, "shuijiao": 11, "smoked-duck": 4, "snow-ice": 5, "spicy-hot-pot": 11, "spring-roll": 10, "squid-thick-soup": 10, "steamed-egg": 1, "steamed-fish": 5, "stewed-pig-trotters": 5, "sticky-rice": 2, "stinky-tofu": 11, "stinky-tofu-hotpot": 2, "stir-fried-bean-sprouts": 2, "stir-fried-cabbage": 5, "stir-fried-water-spinach": 5, "stuffed-tofu": 1, "sugarcane-juice": 1, "sun-cake": 5, "sushi-taiwan": 1, "sweet-potato-balls": 5, "sweet-potato-leaves": 4, "sweet-rice-wine-egg": 0, "sweet-sour-pork": 5, "taiwanese-oden": 1, "tang-yuan": 1, "tanghulu": 11, "taro-balls": 5, "taro-cake": 5, "tea-egg": 5, "tempura-tianbula": 10, "three-cup-chicken": 2, "three-cup-squid": 0, "tofu-pudding-salty": 0, "tomato-egg": 5, "tremella-soup": 0, "twice-cooked-pork": 5, "waffle-taiwan": 10, "wheel-cake": 10, "white-cut-chicken": 1, "winter-melon-tea": 5, "wonton-noodles": 5, "wonton-soup": 5, "xiaolongbao": 1, "youtiao": 5, "zhajiang-noodles": 1, "zongzi": 1}, "Top-1": 0.4685714285714286, "Top-5": 0.7428571428571429, "MRR": 0.5792677798392084, "threshold": 0.77, "誤拒率": 0.10285714285714286, "未知拒答率": 0.06666666666666667, "誤拒率（加候選）": 0.1657142857142857, "未知拒答率（加候選）": 0.6, "t10": 0.7694770812988281, "t10_labels": 0.7156765987536658}, "OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器": {"date": "2026-12-23", "known": 175, "unknown": 90, "index_photos": 1035, "photos": {"aiyu-jelly": 5, "almond-tofu": 5, "baozi": 5, "barbecue-skewers": 5, "bean-curd-roll": 5, "beef-noodles": 11, "beef-rice-bowl": 5, "beef-roll": 5, "beef-soup-tainan": 5, "beef-stir-fry-satay": 5, "bitter-melon-egg": 5, "bitter-melon-soup": 1, "braised-beef-tendon": 0, "braised-chicken": 5, "braised-fish": 5, "braised-pork-belly": 5, "braised-pork-rice": 11, "braised-tofu": 3, "bubble-tea": 11, "buddha-jumps": 5, "burning-grass-jelly": 5, "cabbage-roll": 5, "caozai-guo": 5, "century-egg-congee": 5, "century-egg-tofu": 5, "chiayi-turkey-rice": 5, "chicken-feet": 5, "chicken-leg-rice": 5, "chicken-rice-hainan": 5, "clam-soup": 5, "coffin-bread": 5, "cold-noodles": 5, "cold-tofu": 1, "congee-sweet-potato": 4, "corn-soup": 5, "cotton-candy": 1, "curry-rice": 5, "dan-bing": 10, "dan-dan-noodles": 5, "danzai-noodles": 10, "dongpo-pork": 5, "douhua": 5, "dried-radish-omelette": 2, "drunken-chicken": 5, "duck-blood": 5, "duck-tongue": 5, "eel-noodles": 5, "egg-cake": 5, "egg-drop-soup": 5, "egg-tart": 5, "egg-yolk-pastry": 5, "eggplant-basil": 5, "fish-ball-soup": 5, "fish-soup-rice-noodles": 5, "four-herb-soup": 10, "fried-bun": 5, "fried-chicken-cutlet": 10, "fried-fish-skin": 5, "fried-milk": 5, "fried-mushroom": 5, "fried-noodles": 4, "fried-oyster": 5, "fried-pork-chop": 5, "fried-rice": 10, "fried-rice-noodles": 5, "fried-shrimp-roll": 5, "fried-spring-roll": 10, "fried-squid-basil": 5, "fried-sweet-potato": 5, "fried-tofu": 5, "fruit-tea": 5, "garlic-broccoli": 5, "garlic-clams": 5, "general-tso-chicken": 5, "ginger-duck": 5, "gong-wan-soup": 5, "goose-meat": 5, "grass-jelly": 5, "green-bean-soup": 1, "grilled-corn": 1, "grilled-king-oyster": 0, "grilled-squid": 5, "gua-bao": 11, "hakka-mochi": 5, "hakka-rice-noodles": 5, "hakka-stir-fry": 5, "hot-and-spicy-wonton": 5, "hot-pot-taiwan": 5, "hot-sour-soup": 10, "iron-egg": 5, "kung-pao-chicken": 5, "leek-box": 1, "lei-cha": 5, "lemon-aiyu": 5, "lion-head": 5, "loofah-clams": 0, "lu-wei": 5, "mango-shaved-ice": 5, "mantou": 5, "mapo-tofu": 5, "meatball-soup-fish": 3, "mi-tai-mu": 5, "mian-xian-pig-intestine": 5, "milk-tea": 5, "milkfish-belly-congee": 5, "milkfish-soup": 2, "mixed-noodles-oil": 4, "mongolian-bbq": 5, "moon-cake": 5, "mung-bean-cake": 5, "mutton-hot-pot": 1, "nian-gao": 5, "noodle-soup-meat": 5, "nougat": 5, "oil-tofu-vermicelli": 5, "oolong-tea": 5, "oyster-omelette": 11, "oyster-sauce-lettuce": 5, "oyster-vermicelli": 10, "papaya-milk": 10, "peanut-mochi": 5, "peanut-soup": 0, "pepper-bun": 1, "pepper-steak": 0, "pickled-cucumber": 1, "pineapple-cake": 1, "pineapple-shrimp-balls": 2, "plum-juice": 1, "pork-intestine-stir": 0, "pork-jerky": 5, "pork-knuckle-noodles": 0, "pork-liver-soup": 5, "pork-ribs-herbal-soup": 4, "pork-thick-soup": 5, "potstickers": 10, "pumpkin-rice-noodles": 5, "radish-cake-steamed": 1, "radish-pork-soup": 0, "red-bean-soup": 5, "red-tortoise-cake": 1, "rice-ball-fantuan": 5, "rice-cake-turnip": 10, "rice-noodle-soup": 10, "rice-pudding-wagui": 10, "roast-duck": 10, "rou-yuan": 10, "salt-pepper-shrimp": 0, "salted-chicken": 10, "salty-crispy-chicken": 10, "salty-soy-milk": 1, "sandwich-taiwan": 1, "sausage-sticky-rice": 10, "scallion-bun": 4, "scallion-pancake": 10, "seafood-congee": 4, "seaweed-egg-soup": 5, "seaweed-salad": 3, "sesame-noodles": 5, "sesame-oil-chicken": 4, "shaobing-youtiao": 11, "shaved-ice": 5, "shengjian-bao": 11, "shrimp-fried-rice": 5, "shrimp-roll": 1, "shrimp-wonton": 4, "shuijiao": 11, "smoked-duck": 4, "snow-ice": 5, "spicy-hot-pot": 11, "spring-roll": 10, "squid-thick-soup": 10, "steamed-egg": 1, "steamed-fish": 5, "stewed-pig-trotters": 5, "sticky-rice": 2, "stinky-tofu": 11, "stinky-tofu-hotpot": 2, "stir-fried-bean-sprouts": 2, "stir-fried-cabbage": 5, "stir-fried-water-spinach": 5, "stuffed-tofu": 1, "sugarcane-juice": 1, "sun-cake": 5, "sushi-taiwan": 1, "sweet-potato-balls": 5, "sweet-potato-leaves": 4, "sweet-rice-wine-egg": 0, "sweet-sour-pork": 5, "taiwanese-oden": 1, "tang-yuan": 1, "tanghulu": 11, "taro-balls": 5, "taro-cake": 5, "tea-egg": 5, "tempura-tianbula": 10, "three-cup-chicken": 2, "three-cup-squid": 0, "tofu-pudding-salty": 0, "tomato-egg": 5, "tremella-soup": 0, "twice-cooked-pork": 5, "waffle-taiwan": 10, "wheel-cake": 10, "white-cut-chicken": 1, "winter-melon-tea": 5, "wonton-noodles": 5, "wonton-soup": 5, "xiaolongbao": 1, "youtiao": 5, "zhajiang-noodles": 1, "zongzi": 1}, "Top-1": 0.3314285714285714, "Top-5": 0.5714285714285714, "MRR": 0.4424831993403425, "threshold": 0.8, "誤拒率": 0.18857142857142858, "未知拒答率": 0.3888888888888889, "誤拒率（加候選）": 0.41714285714285715, "未知拒答率（加候選）": 0.6222222222222222, "t10": 0.7781514883041382, "t10_labels": null}}}, "baseline": null} -->
