# 檢索評估報告

產生日期：2026-12-26。指令：`py evaluate.py --compare-models --sweep --phone --chat --plate --report eval_report.md`。預設模型（config.json）：chinese-clip-mix。所有模型都只用預訓練權重，沒有 fine-tune。

測試資料：eval_photos/ 已知料理 175 張（35 道菜，其中 own_ 0 張）、未知食物 90 張；文字與圖文查詢 52 句（eval_queries.json）。

## 模型：Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.594 | 0.720 | 0.789 | 0.594 | 0.676 | 0.670 | 0.074 | 1988 ms |
| 圖片→食譜｜標籤經人工確認正確的測試照片 | 107 | 0.813 | 0.953 | 0.981 | 0.813 | 0.887 | 0.898 | 0.000 | 2005 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.568 | 0.699 | 0.747 | 0.568 | 0.650 | 0.647 | 0.089 | 1975 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.724 | 0.828 | 1.000 | 0.724 | 0.806 | 0.785 | 0.000 | 2052 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.7 而回答「無法確定」的比例。
照片搜尋只列出夠像的菜：標籤經人工確認的 107 張平均列出 5.1 道，正確的菜在清單裡的比例 0.991。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.7 | 0.011 | 1555 ms |

沒有拒答的未知食物（被當成哪道菜、相似度）：

- food101-bibimbap-22751.webp → fried-rice（0.835）
- food101-bibimbap-22911.webp → zhajiang-noodles（0.821）
- food101-bibimbap-22912.webp → fried-rice（0.804）
- food101-chicken_curry-19604.webp → curry-rice（0.810）
- food101-chicken_curry-19699.webp → general-tso-chicken（0.810）
- food101-chicken_curry-19702.webp → curry-rice（0.789）
- food101-chicken_wings-01351.webp → general-tso-chicken（0.867）
- food101-chicken_wings-01413.webp → three-cup-chicken（0.815）
- food101-chicken_wings-01432.webp → fried-pork-chop（0.833）
- food101-churros-23786.webp → youtiao（0.788）
- food101-churros-23818.webp → youtiao（0.820）
- food101-churros-23920.webp → youtiao（0.814）
- food101-clam_chowder-16116.webp → squid-thick-soup（0.811）
- food101-clam_chowder-16196.webp → corn-soup（0.841）
- food101-clam_chowder-16242.webp → corn-soup（0.841）
- food101-club_sandwich-13254.webp → sandwich-taiwan（0.835）
- food101-club_sandwich-13463.webp → sandwich-taiwan（0.845）
- food101-club_sandwich-13478.webp → sandwich-taiwan（0.853）
- food101-donuts-19283.webp → waffle-taiwan（0.753）
- food101-donuts-19460.webp → waffle-taiwan（0.755）
- food101-donuts-19477.webp → waffle-taiwan（0.759）
- food101-french_fries-13582.webp → youtiao（0.828）
- food101-french_fries-13726.webp → youtiao（0.841）
- food101-french_fries-13735.webp → fried-sweet-potato（0.799）
- food101-fried_calamari-04014.webp → fried-oyster（0.879）
- food101-fried_calamari-04121.webp → fried-oyster（0.888）
- food101-fried_calamari-04218.webp → salty-crispy-chicken（0.868）
- food101-grilled_cheese_sandwich-09763.webp → coffin-bread（0.833）
- food101-grilled_cheese_sandwich-09911.webp → coffin-bread（0.827）
- food101-grilled_cheese_sandwich-09963.webp → coffin-bread（0.811）
- food101-hot_dog-05871.webp → sausage-sticky-rice（0.858）
- food101-hot_dog-05929.webp → gua-bao（0.795）
- food101-hot_dog-05942.webp → sausage-sticky-rice（0.808）
- food101-ice_cream-08782.webp → snow-ice（0.771）
- food101-ice_cream-08860.webp → snow-ice（0.812）
- food101-ice_cream-08880.webp → snow-ice（0.764）
- food101-miso_soup-03575.webp → egg-drop-soup（0.853）
- food101-miso_soup-03623.webp → egg-drop-soup（0.843）
- food101-miso_soup-03637.webp → steamed-egg（0.832）
- food101-omelette-19795.webp → dan-bing（0.825）

### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.846 | 0.949 | 1.000 | 0.846 | 0.902 | 0.904 | — | 96 ms |
| 文字→食譜｜＋菜名／食材加分 | 39 | 0.974 | 0.974 | 1.000 | 0.974 | 0.981 | 0.974 | — | 122 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.974 | 1.000 | 1.000 | 0.974 | 0.987 | 0.991 | — | 111 ms |
| 文字→照片｜完整系統 | 11 | 0.909 | 1.000 | 1.000 | 0.909 | 0.955 | 0.966 | — | 109 ms |
| 圖文→食譜｜只看文字 | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 2337 ms |
| 圖文→食譜｜只看圖片 | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 2081 ms |
| 圖文→食譜｜圖文相加（完整系統） | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 2106 ms |
| 照片＋兩種食材｜只看文字 | 107 | 0.757 | 0.944 | 0.953 | 0.757 | 0.854 | 0.870 | — | — |
| 照片＋兩種食材｜只看圖片 | 107 | 0.944 | 0.991 | 1.000 | 0.944 | 0.970 | 0.973 | — | — |
| 照片＋兩種食材｜名次相加（RRF） | 107 | 0.963 | 0.991 | 1.000 | 0.963 | 0.976 | 0.978 | — | — |
| 照片＋兩種食材｜分數相加（完整系統） | 107 | 0.981 | 0.991 | 1.000 | 0.981 | 0.988 | 0.987 | — | — |
| 照片＋一種食材｜只看文字 | 107 | 0.430 | 0.682 | 0.794 | 0.430 | 0.571 | 0.573 | — | — |
| 照片＋一種食材｜只看圖片 | 107 | 0.925 | 0.991 | 1.000 | 0.925 | 0.960 | 0.967 | — | — |
| 照片＋一種食材｜名次相加（RRF） | 107 | 0.907 | 0.991 | 1.000 | 0.907 | 0.943 | 0.953 | — | — |
| 照片＋一種食材｜分數相加（完整系統） | 107 | 0.953 | 0.991 | 1.000 | 0.953 | 0.974 | 0.977 | — | — |
| 照片＋外觀｜只看文字 | 107 | 0.280 | 0.486 | 0.523 | 0.280 | 0.403 | 0.404 | — | — |
| 照片＋外觀｜只看圖片 | 107 | 0.822 | 0.963 | 0.981 | 0.822 | 0.896 | 0.908 | — | — |
| 照片＋外觀｜名次相加（RRF） | 107 | 0.710 | 0.897 | 0.981 | 0.710 | 0.813 | 0.818 | — | — |
| 照片＋外觀｜分數相加（完整系統） | 107 | 0.860 | 0.963 | 0.991 | 0.860 | 0.916 | 0.923 | — | — |
| sanity check｜資料增強（原照片在索引裡） | 211 | 0.991 | 0.995 | 0.995 | 0.991 | 0.993 | 0.994 | 0.000 | 1778 ms |

sanity check 用索引裡照片的變形版本當查詢（每道菜一張），只確認變形後仍找得到，不代表對新照片的準確率。

第一名沒有命中的查詢（最多列 40 筆）：

- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-33.webp → ['zhajiang-noodles', 'dan-dan-noodles', 'sesame-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → ['braised-pork-belly', 'braised-pork-rice', 'stewed-pig-trotters']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → ['nougat', 'peanut-mochi', 'hakka-mochi']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-19.webp → ['pepper-bun', 'gua-bao', 'tempura-tianbula']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-28.webp → ['winter-melon-tea', 'zongzi', 'milk-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-40.webp → ['cotton-candy', 'tanghulu', 'mango-shaved-ice']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-43.webp → ['scallion-pancake', 'dan-bing', 'potstickers']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'zhajiang-noodles', 'danzai-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-3.webp → ['lu-wei', 'salted-chicken', 'goose-meat']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-30.webp → ['shrimp-roll', 'red-tortoise-cake', 'zongzi']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['gong-wan-soup', 'pork-thick-soup', 'fish-ball-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-28.webp → ['braised-pork-rice', 'tempura-tianbula', 'chiayi-turkey-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-34.webp → ['gua-bao', 'baozi', 'salty-soy-milk']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-14.webp → ['hakka-stir-fry', 'shrimp-roll', 'eel-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → ['shrimp-roll', 'pepper-bun', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp → ['smoked-duck', 'mantou', 'taro-balls']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04361.webp → ['stir-fried-cabbage', 'cabbage-roll', 'shrimp-fried-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04444.webp → ['braised-pork-rice', 'fried-rice', 'sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/food101-spring_rolls-15773.webp → ['spring-roll', 'shrimp-roll', 'cabbage-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → ['shrimp-roll', 'fried-spring-roll', 'bean-curd-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-26.webp → ['shrimp-roll', 'fried-spring-roll', 'sausage-sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'baozi', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-47.webp → ['mantou', 'meatball-soup-fish', 'tanghulu']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-割包-41.webp → ['baozi', 'fried-bun', 'scallion-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-38.webp → ['fried-bun', 'oyster-omelette', 'spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-19.webp → ['gua-bao', 'shaved-ice', 'taiwanese-oden']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-43.webp → ['mian-xian-pig-intestine', 'oyster-vermicelli', 'squid-thick-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：papaya-milk/tw-dataset-2024-木瓜牛奶-28.webp → ['fried-bun', 'wheel-cake', 'pepper-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-17.webp → ['sausage-sticky-rice', 'shrimp-roll', 'braised-pork-belly']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-18.webp → ['braised-pork-belly', 'fried-pork-chop', 'stewed-pig-trotters']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-44.webp → ['rou-yuan', 'tang-yuan', 'taro-balls']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-47.webp → ['sausage-sticky-rice', 'rou-yuan', 'rice-ball-fantuan']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-39.webp → ['rou-yuan', 'rice-ball-fantuan', 'rice-pudding-wagui']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-40.webp → ['cotton-candy', 'tanghulu', 'mantou']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-46.webp → ['spring-roll', 'shrimp-roll', 'pepper-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：rou-yuan/tw-dataset-2024-肉圓-32.webp → ['zongzi', 'mantou', 'three-cup-squid']
- 圖片→食譜｜eval_photos 全部獨立照片：rou-yuan/tw-dataset-2024-肉圓-38.webp → ['baozi', 'rou-yuan', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：rou-yuan/tw-dataset-2024-肉圓-7.webp → ['curry-rice', 'hot-sour-soup', 'pork-thick-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：salted-chicken/tw-dataset-2024-鹽水雞-17.webp → ['shrimp-roll', 'taiwanese-oden', 'shuijiao']
- 圖片→食譜｜eval_photos 全部獨立照片：salted-chicken/tw-dataset-2024-鹽水雞-18.webp → ['drunken-chicken', 'white-cut-chicken', 'sesame-oil-chicken']
- …另有 133 筆

## 手機照片的常見狀況（Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體））

107 張標籤正確的測試照片，用程式改成手機照片常見的狀況再搜尋一次。「拍太遠」是在照片四周補上桌面顏色，不是真的重拍，所以只能看趨勢。

| 狀況 | 只看整張：Top-1 | Top-3 | Top-5 | 整張＋中間：Top-1 | Top-3 | Top-5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 原圖 | 0.813 | 0.981 | 0.991 | 0.813 | 0.953 | 0.981 |
| 偏暗（亮度 45%） | 0.757 | 0.953 | 0.972 | 0.785 | 0.963 | 0.972 |
| 黃光 | 0.794 | 0.953 | 0.991 | 0.785 | 0.953 | 0.981 |
| 模糊 | 0.692 | 0.888 | 0.963 | 0.598 | 0.822 | 0.897 |
| 縮到 480 px、低畫質 JPEG | 0.748 | 0.925 | 0.981 | 0.748 | 0.935 | 0.981 |
| 歪 20 度 | 0.766 | 0.963 | 0.981 | 0.794 | 0.972 | 0.991 |
| 拍太遠（菜占畫面 40%） | 0.664 | 0.822 | 0.935 | 0.757 | 0.963 | 0.991 |

## 文字搜尋：人工判定的測試句（Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體））

data/search_queries.json 共 227 句，每一句都列出所有符合的菜。「調整用」102 句用來決定 retrieval.py 的加分，「只拿來測試」125 句沒有拿來決定加分的數值，看後者才準。句子和答案都是為這個專案寫的，沒有請外部使用者判定，和真實使用者的問法可能不同。

P@1：第一名就符合；P@5：前五名裡找到的正確菜色比例（分母是正確菜色數，最多 5）；MRR：第一個正確答案名次的倒數。

| 設定 | 句子 | 句數 | P@1 | P@5 | MRR |
| --- | --- | ---: | ---: | ---: | ---: |
| 只用 CLIP 向量 | 調整用・描述一道菜 | 54 | 0.815 | 0.898 | 0.857 |
| 只用 CLIP 向量 | 只拿來測試・描述一道菜 | 86 | 0.802 | 0.948 | 0.865 |
| 只用 CLIP 向量 | 調整用・多個條件、多個答案 | 48 | 0.875 | 0.778 | 0.920 |
| 只用 CLIP 向量 | 只拿來測試・多個條件、多個答案 | 39 | 0.821 | 0.771 | 0.891 |
| ＋文字模型 | 調整用・描述一道菜 | 54 | 0.796 | 0.926 | 0.850 |
| ＋文字模型 | 只拿來測試・描述一道菜 | 86 | 0.826 | 0.942 | 0.881 |
| ＋文字模型 | 調整用・多個條件、多個答案 | 48 | 0.958 | 0.867 | 0.971 |
| ＋文字模型 | 只拿來測試・多個條件、多個答案 | 39 | 0.897 | 0.848 | 0.932 |
| ＋菜名、食材、做法與口感 | 調整用・描述一道菜 | 54 | 0.852 | 0.991 | 0.912 |
| ＋菜名、食材、做法與口感 | 只拿來測試・描述一道菜 | 86 | 0.919 | 0.977 | 0.949 |
| ＋菜名、食材、做法與口感 | 調整用・多個條件、多個答案 | 48 | 0.979 | 0.908 | 0.990 |
| ＋菜名、食材、做法與口感 | 只拿來測試・多個條件、多個答案 | 39 | 0.974 | 0.884 | 0.981 |
| ＋條件篩選（完整系統） | 調整用・描述一道菜 | 54 | 0.852 | 0.991 | 0.914 |
| ＋條件篩選（完整系統） | 只拿來測試・描述一道菜 | 86 | 0.930 | 0.977 | 0.952 |
| ＋條件篩選（完整系統） | 調整用・多個條件、多個答案 | 48 | 0.979 | 0.950 | 0.990 |
| ＋條件篩選（完整系統） | 只拿來測試・多個條件、多個答案 | 39 | 1.000 | 0.950 | 1.000 |

### 搜尋結果清單（完整系統）

頁面只列出夠相符的菜（retrieval.py 的 FIT_SHOWN，至少 3 道、最多 12 道），和每次都列滿 12 道比較。清單準確率：列出的菜裡真的符合的比例；找到比例：符合的菜（最多算 12 道）有列出來的比例。

| 句子 | 平均列出 | 清單準確率 | 找到比例 | 列滿 12 道的準確率 | 列滿 12 道的找到比例 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 調整用・描述一道菜 | 4.1 道 | 0.312 | 0.991 | 0.090 | 1.000 |
| 只拿來測試・描述一道菜 | 4.1 道 | 0.332 | 0.977 | 0.097 | 1.000 |
| 調整用・多個條件、多個答案 | 9.3 道 | 0.884 | 0.872 | 0.743 | 0.927 |
| 只拿來測試・多個條件、多個答案 | 7.5 道 | 0.875 | 0.759 | 0.688 | 0.916 |

「只拿來測試」裡第一名不符合的句子：

- steamed bun with braised pork belly and peanut powder → ['braised-pork-belly', 'scallion-bun', 'baozi']
- crispy fried chicken bites with basil → ['fried-oyster', 'fried-chicken-cutlet', 'salty-crispy-chicken']
- thin noodles with oysters in thick soup → ['noodle-soup-meat', 'rice-noodle-soup', 'fish-soup-rice-noodles']
- fresh spring roll with peanut powder and vegetables, not fried → ['fried-spring-roll', 'fried-mushroom', 'cabbage-roll']
- grilled sausage wrapped in sticky rice → ['sticky-rice', 'sausage-sticky-rice', 'grilled-squid']
- 白色軟軟的豆製甜點加糖水 → ['almond-tofu', 'douhua', 'grass-jelly']

## 未收錄類別候選（zero-shot 拒答）加入前後：Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）

候選文字：資料庫 211 道菜和 290 種資料庫沒有的食物，各一句「一張某某的照片」。照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。
測試照片：已知料理 175 張；未知食物 90 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，所以這一欄偏樂觀）；未列入候選的未知食物 60 張（Food-101 另外 20 類，例如披薩、漢堡，候選名單裡沒有）。

| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 加入前（只用門檻，config.json） | 0.700 | 0.583 | 0.074 | 0.630 | 0.011 | 0.000 |
| 加入後（門檻＋候選，config.json） | 0.700 | 0.566 | 0.120 | 0.643 | 0.600 | 0.633 |
| 加入前（只用門檻，誤拒約 10%） | 0.732 | 0.566 | 0.103 | 0.631 | 0.011 | 0.000 |
| 加入後（門檻＋候選，誤拒合計約 10%） | 0.684 | 0.571 | 0.103 | 0.637 | 0.600 | 0.633 |

- 未知食物（30 類）被候選認出 53／90 張，其中類別也說對 36 張。
- 未列入候選的未知食物被認成某個候選類別 38／60 張（說成另一種外國食物，但一樣不會硬配成台灣菜）。
- 已知料理被候選誤認成資料庫沒有的食物 10／175 張。
  最常誤認成：廣式叉燒 2 張、重慶小麵 1 張、越南生春捲 1 張、牛肉燒餅 1 張、夫妻肺片 1 張、韓式泡菜 1 張、雞蛋仔 1 張、美式鬆餅 1 張、銅鑼燒 1 張。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 min_share。

已知料理被誤認的照片（最多列 40 張）：

- beef-noodles/tw-dataset-2024-牛肉麵-24.webp → 看起來像 重慶小麵（照片比對第一名 beef-noodles，相似度 0.687）
- fried-spring-roll/food101-spring_rolls-15773.webp → 看起來像 越南生春捲（照片比對第一名 spring-roll，相似度 0.836）
- rice-noodle-soup/tw-dataset-2024-米粉湯-17.webp → 看起來像 廣式叉燒（照片比對第一名 sausage-sticky-rice，相似度 0.822）
- rice-noodle-soup/tw-dataset-2024-米粉湯-18.webp → 看起來像 廣式叉燒（照片比對第一名 braised-pork-belly，相似度 0.833）
- shaobing-youtiao/tw-dataset-2024-燒餅油條-45.webp → 看起來像 牛肉燒餅（照片比對第一名 pepper-bun，相似度 0.850）
- spicy-hot-pot/tw-dataset-2024-麻辣鍋-19.webp → 看起來像 夫妻肺片（照片比對第一名 xiaolongbao，相似度 0.670）
- spicy-hot-pot/tw-dataset-2024-麻辣鍋-40.webp → 看起來像 韓式泡菜（照片比對第一名 cold-tofu，相似度 0.840）
- waffle-taiwan/food101-waffles-15430.webp → 看起來像 雞蛋仔（照片比對第一名 waffle-taiwan，相似度 0.878）
- waffle-taiwan/food101-waffles-15458.webp → 看起來像 美式鬆餅（照片比對第一名 waffle-taiwan，相似度 0.885）
- wheel-cake/tw-dataset-2024-紅豆餅-1.webp → 看起來像 銅鑼燒（照片比對第一名 wheel-cake，相似度 0.827）

## 便當和餐盤：切出每樣菜（plates.py）

data/plate_photos.json 的 45 張便當照片（Wikimedia Commons，作者和授權列在檔案裡），每一塊是什麼菜、每張有哪些菜都是人工看照片標的。數值只用「調整用」的照片決定；算分數時不和同一位攝影者的照片比對。SAM 2.1 和 Chinese-CLIP 都只用預訓練權重。

| 照片 | 張數 | 菜的區塊認對 | 背景當成菜 | 列出的菜正確 | 照片裡的菜有找到 | 總熱量平均誤差 | 誤差 25% 以內的照片 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 調整用 | 23 | 0.654 | 0.029 | 0.744 | 0.655 | 0.184 | 0.783 |
| 只拿來測試 | 22 | 0.673 | 0.000 | 0.772 | 0.685 | 0.150 | 0.818 |

總熱量誤差只算認錯或漏掉菜造成的差（兩邊都用每樣菜的標準份量）。照片沒有秤重資料，份量大小的誤差無法評估，實際誤差會更大。標準份量下的總熱量平均調整用低估 2.7%、只拿來測試高估 1.9%。

自動判斷是不是便當：只拿來測試的 22 張便當漏掉 1 張（全部 45 張漏掉 2 張）；1796 張單道菜的照片有 11 張（0.6%）被當成便當（左宗棠雞 3、滷雞腿 2、雞腿飯 2、滷五花肉 1、烤杏鮑菇 1、滷味 1、夜市牛排 1），沒有用來調整的 107 張測試照片（標籤經人工確認）有 1 張。判斷錯時，聊天頁可以改按「便當：每樣菜分開算」，或回「這是一道菜」。

### 只拿來測試的照片

| 照片 | 認對 | 認錯或多出 | 漏掉 |
| --- | --- | --- | --- |
| 2015 THSR Bneto 02 | 白飯、玉米粒、炒高麗菜、炒冬粉 | 排骨 | 炒肉片、紅蘿蔔、四季豆 |
| Lunch box of Taiwan High Speed Rail | 小黃瓜、地瓜、南瓜、四季豆、白飯、番茄 | 排骨、炒高麗菜、焢肉、筍絲 | 滷白蘿蔔、毛豆、木耳、炒肉片 |
| A Chihshang Boxed Meal by the Chuan Mei Hang Restaurant at Chihshang, Taitung 20190816 01 | 滷蛋、香腸、炒肉片、肉燥、炒高麗菜、白飯 | 炒洋蔥 | 炸雞塊 |
| Taitung Chishang WU-TAU boxed meal | 排骨、炒高麗菜、白飯 | － | 滷蛋、火腿片、黃蘿蔔 |
| Fenchihu Station Ekiben02 | 排骨、黃蘿蔔、白飯 | 滷蛋、炒高麗菜、炒洋蔥 | 筍絲、酸菜（雪菜）、炒青菜、菇類 |
| Fenchihu Station Ekiben06 | 排骨、紅色醃蘿蔔絲、四季豆、黃蘿蔔、滷蛋、白飯 | 小黃瓜、筍絲、玉米粒 | 炒高麗菜 |
| Fenchihu Station Ekiben08 | 紅色醃蘿蔔絲、滷雞腿、滷蛋、炒高麗菜、四季豆、筍絲、白飯 | 炒洋蔥 | 排骨 |
| Fengqihu Lunchbox | 排骨、炸雞腿、炒青菜、紅色醃蘿蔔絲、滷蛋、白飯 | － | － |
| 奮起湖便當 (7234648990) | 滷蛋、滷雞腿、排骨、白飯 | － | － |
| Fulong Bento 2007-07-10 | 滷蛋、酸菜（雪菜）、焢肉、炒高麗菜、炒肉片、白飯 | 炒洋蔥、排骨 | 香腸、甜不辣（魚漿片） |
| Fulong Station Ekiben 02 | 滷蛋、酸菜（雪菜）、炒青菜、炒高麗菜、白飯 | 排骨 | 香腸、焢肉、甜不辣（魚漿片） |
| TRA Bento IMG 1075 (8475618327) | 滷蛋、排骨、白飯 | 筍絲、炒肉片 | 炒青菜、三色蔬菜 |
| TRA Bento pork ribs rice from Xizhi inside 20130316 | 排骨、滷蛋、炒青菜、白飯 | － | 滷豆干、甜不辣（魚漿片） |
| TRA Pork Ribs Rice Bento (Taichung) 02 | 滷蛋、排骨、黃蘿蔔、青花菜、白飯 | 炒洋蔥 | 炒高麗菜 |
| TRA Taipei Railways Restaurant pork ribs rice box 20120826 | 滷蛋、排骨、白飯 | － | 炒青菜、三色蔬菜 |
| 台鐵便當 (6926230169) | 排骨、滷蛋、炒青菜、白飯、火腿片 | － | 滷豆皮、甜不辣（魚漿片） |
| 福井食堂鐵路便當鐵路排骨飯 | 白飯、附湯、炒高麗菜、紅蘿蔔炒蛋、排骨 | 滷蛋 | 炒肉片、肉丸子 |
| Food (28528392220) | 排骨、炒青菜、滷雞腿、白飯、炒高麗菜 | 附湯 | 海帶 |
| Jiangshao Dapai cold-chain set meal by HTLF on G14 (20260928143122) | 白飯、排骨 | － | 三色蔬菜、三色蔬菜 |
| Pork chop rice by HTLF on G14 (20260108125101) | 白飯 | 排骨、炒高麗菜、滷雞腿 | 番茄炒蛋、菇類、煎鯖魚 |
| Pork chops served with rice | 白飯、排骨、四季豆 | － | － |
| Porkjf4181 11 | 排骨、白飯、小黃瓜 | 酸菜（雪菜）、炒高麗菜、黃蘿蔔、四季豆 | － |

## 「無法確定」門檻掃描：Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | 加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.684 ◆ | 0.594 | 0.051 | 0.627 | 0.011 | 0.571 | 0.103 | 0.600 |
| 0.700 | 0.583 | 0.074 | 0.630 | 0.011 | 0.566 | 0.120 | 0.600 |
| 0.715 | 0.583 | 0.080 | 0.634 | 0.011 | 0.566 | 0.126 | 0.600 |
| 0.731 | 0.566 | 0.103 | 0.631 | 0.011 | 0.549 | 0.149 | 0.600 |
| 0.732 ◀ | 0.566 | 0.103 | 0.631 | 0.011 | 0.549 | 0.149 | 0.600 |
| 0.746 | 0.560 | 0.126 | 0.641 | 0.011 | 0.543 | 0.171 | 0.600 |
| 0.761 | 0.554 | 0.149 | 0.651 | 0.067 | 0.537 | 0.194 | 0.622 |
| 0.776 | 0.543 | 0.166 | 0.651 | 0.089 | 0.526 | 0.211 | 0.633 |
| 0.791 | 0.531 | 0.189 | 0.655 | 0.122 | 0.514 | 0.234 | 0.633 |
| 0.806 | 0.497 | 0.246 | 0.659 | 0.178 | 0.480 | 0.291 | 0.656 |
| 0.821 | 0.486 | 0.280 | 0.675 | 0.344 | 0.469 | 0.326 | 0.722 |
| 0.836 | 0.457 | 0.343 | 0.696 | 0.500 | 0.446 | 0.366 | 0.778 |
| 0.851 | 0.446 | 0.400 | 0.743 | 0.700 | 0.434 | 0.411 | 0.833 |
| 0.866 | 0.383 | 0.491 | 0.753 | 0.844 | 0.371 | 0.503 | 0.889 |
| 0.881 | 0.291 | 0.623 | 0.773 | 0.944 | 0.286 | 0.629 | 0.944 |
| 0.896 | 0.194 | 0.771 | 0.850 | 0.978 | 0.194 | 0.771 | 0.978 |
| 0.912 | 0.046 | 0.931 | 0.667 | 1.000 | 0.046 | 0.931 | 1.000 |

◀ 只用門檻、已知料理誤拒率約 10% 的門檻：0.732（目前 config.json：0.7）。
◆ 門檻加上未收錄類別候選、已知料理誤拒率合計約 10% 的門檻：0.684。
兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。

## 模型：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.314 | 0.480 | 0.583 | 0.314 | 0.426 | 0.411 | 0.303 | 90 ms |
| 圖片→食譜｜標籤經人工確認正確的測試照片 | 107 | 0.477 | 0.692 | 0.794 | 0.477 | 0.611 | 0.604 | 0.084 | 78 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.281 | 0.438 | 0.527 | 0.281 | 0.389 | 0.374 | 0.356 | 94 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.483 | 0.690 | 0.862 | 0.483 | 0.614 | 0.595 | 0.034 | 75 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.8 而回答「無法確定」的比例。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.8 | 0.378 | 91 ms |

沒有拒答的未知食物（被當成哪道菜、相似度）：

- food101-bibimbap-22751.webp → kung-pao-chicken（0.845）
- food101-bibimbap-22911.webp → hakka-rice-noodles（0.842）
- food101-bibimbap-22912.webp → noodle-soup-meat（0.820）
- food101-chicken_curry-19699.webp → mapo-tofu（0.871）
- food101-chicken_wings-01351.webp → sweet-sour-pork（0.843）
- food101-chicken_wings-01432.webp → general-tso-chicken（0.816）
- food101-churros-23818.webp → potstickers（0.824）
- food101-churros-23920.webp → youtiao（0.813）
- food101-clam_chowder-16196.webp → egg-drop-soup（0.834）
- food101-clam_chowder-16242.webp → corn-soup（0.804）
- food101-club_sandwich-13254.webp → sandwich-taiwan（0.821）
- food101-french_fries-13582.webp → potstickers（0.826）
- food101-french_fries-13726.webp → fried-sweet-potato（0.871）
- food101-fried_calamari-04014.webp → fried-oyster（0.814）
- food101-fried_calamari-04121.webp → fried-shrimp-roll（0.839）
- food101-fried_calamari-04218.webp → salt-pepper-shrimp（0.836）
- food101-hot_dog-05871.webp → sausage-sticky-rice（0.802）
- food101-miso_soup-03623.webp → steamed-egg（0.904）
- food101-miso_soup-03637.webp → aiyu-jelly（0.848）
- food101-omelette-19827.webp → curry-rice（0.841）
- food101-omelette-19843.webp → tomato-egg（0.825）
- food101-oysters-12850.webp → garlic-clams（0.896）
- food101-oysters-12894.webp → garlic-clams（0.885）
- food101-oysters-12915.webp → garlic-clams（0.851）
- food101-pad_thai-08022.webp → fried-rice-noodles（0.883）
- food101-pad_thai-08080.webp → hakka-stir-fry（0.885）
- food101-pad_thai-08223.webp → fried-rice-noodles（0.838）
- food101-pancakes-07377.webp → waffle-taiwan（0.842）
- food101-pancakes-07403.webp → waffle-taiwan（0.844）
- food101-pho-16771.webp → pork-thick-soup（0.907）
- food101-pho-16799.webp → noodle-soup-meat（0.907）
- food101-pho-16802.webp → squid-thick-soup（0.892）
- food101-pork_chop-01633.webp → general-tso-chicken（0.861）
- food101-pork_chop-01742.webp → roast-duck（0.804）
- food101-ramen-00521.webp → oyster-vermicelli（0.861）
- food101-ramen-00625.webp → beef-noodles（0.860）
- food101-ramen-00743.webp → ginger-duck（0.813）
- food101-samosa-13093.webp → potstickers（0.866）
- food101-samosa-13240.webp → shaobing-youtiao（0.806）
- food101-seaweed_salad-10363.webp → stir-fried-water-spinach（0.817）

### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.692 | 0.872 | 0.897 | 0.692 | 0.777 | 0.795 | — | 45 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.949 | 0.974 | 1.000 | 0.949 | 0.968 | 0.965 | — | 55 ms |
| 文字→照片｜完整系統 | 11 | 0.909 | 1.000 | 1.000 | 0.909 | 0.955 | 0.966 | — | 53 ms |

第一名沒有命中的查詢（最多列 40 筆）：

- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-2.webp → ['tofu-pudding-salty', 'beef-noodles', 'hakka-rice-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-24.webp → ['peanut-soup', 'winter-melon-tea', 'mutton-hot-pot']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-33.webp → ['dan-dan-noodles', 'hakka-rice-noodles', 'oyster-omelette']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-4.webp → ['oyster-vermicelli', 'noodle-soup-meat', 'beef-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-43.webp → ['hakka-rice-noodles', 'mi-tai-mu', 'beef-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-18.webp → ['chicken-rice-hainan', 'braised-pork-rice', 'beef-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → ['stewed-pig-trotters', 'wonton-noodles', 'zongzi']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-32.webp → ['rice-pudding-wagui', 'braised-pork-rice', 'hakka-rice-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-47.webp → ['chicken-feet', 'twice-cooked-pork', 'taiwanese-oden']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → ['snow-ice', 'nougat', 'bubble-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-19.webp → ['peanut-soup', 'papaya-milk', 'mian-xian-pig-intestine']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-28.webp → ['nian-gao', 'winter-melon-tea', 'plum-juice']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-44.webp → ['papaya-milk', 'bubble-tea', 'sugarcane-juice']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-12.webp → ['scallion-pancake', 'shrimp-roll', 'fried-spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-40.webp → ['cotton-candy', 'wheel-cake', 'papaya-milk']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-43.webp → ['scallion-pancake', 'shaobing-youtiao', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-46.webp → ['oyster-omelette', 'mutton-hot-pot', 'ginger-duck']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'hakka-rice-noodles', 'zhajiang-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-3.webp → ['fried-bun', 'sausage-sticky-rice', 'fried-fish-skin']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-30.webp → ['plum-juice', 'pork-jerky', 'winter-melon-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-40.webp → ['oyster-vermicelli', 'noodle-soup-meat', 'beef-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['rou-yuan', 'seafood-congee', 'rice-noodle-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-28.webp → ['braised-pork-rice', 'hakka-rice-noodles', 'shrimp-fried-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-34.webp → ['oyster-vermicelli', 'mutton-hot-pot', 'hot-and-spicy-wonton']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-40.webp → ['wonton-soup', 'four-herb-soup', 'fish-ball-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-1.webp → ['stinky-tofu', 'pork-jerky', 'peanut-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-14.webp → ['braised-pork-rice', 'aiyu-jelly', 'stinky-tofu']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → ['bubble-tea', 'fried-bun', 'grilled-squid']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-34.webp → ['salted-chicken', 'stuffed-tofu', 'pork-jerky']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp → ['danzai-noodles', 'stinky-tofu-hotpot', 'bubble-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04281.webp → ['shrimp-fried-rice', 'tomato-egg', 'fried-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04444.webp → ['mapo-tofu', 'fried-rice', 'sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/food101-spring_rolls-15773.webp → ['cabbage-roll', 'shuijiao', 'seafood-congee']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → ['mutton-hot-pot', 'bitter-melon-soup', 'drunken-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'baozi', 'wonton-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-47.webp → ['pepper-steak', 'bubble-tea', 'wheel-cake']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-割包-41.webp → ['mantou', 'baozi', 'fried-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21518.webp → ['oyster-vermicelli', 'pork-thick-soup', 'egg-drop-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21568.webp → ['beef-noodles', 'oyster-vermicelli', 'egg-drop-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21607.webp → ['aiyu-jelly', 'sesame-oil-chicken', 'hot-sour-soup']
- …另有 271 筆

## 未收錄類別候選（zero-shot 拒答）加入前後：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

候選文字：資料庫 211 道菜和 290 種資料庫沒有的食物，各一句「一張某某的照片」。照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。
測試照片：已知料理 175 張；未知食物 90 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，所以這一欄偏樂觀）；未列入候選的未知食物 60 張（Food-101 另外 20 類，例如披薩、漢堡，候選名單裡沒有）。

| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 加入前（只用門檻，config.json） | 0.800 | 0.291 | 0.303 | 0.418 | 0.378 | 0.617 |
| 加入後（門檻＋候選，config.json） | 0.800 | 0.263 | 0.463 | 0.489 | 0.500 | 0.683 |
| 加入前（只用門檻，誤拒約 10%） | 0.695 | 0.309 | 0.103 | 0.344 | 0.033 | 0.000 |
| 加入後（門檻＋候選，誤拒合計約 10%） | — | 未收錄類別候選單獨就超過 10% 誤拒 | | | | |

- 未知食物（30 類）被候選認出 23／90 張，其中類別也說對 7 張。
- 未列入候選的未知食物被認成某個候選類別 14／60 張（說成另一種外國食物，但一樣不會硬配成台灣菜）。
- 已知料理被候選誤認成資料庫沒有的食物 41／175 張。
  最常誤認成：日式咖哩豬排飯 4 張、泰式青木瓜沙拉 4 張、法式炸甜甜圈 4 張、韓式海鮮煎餅 3 張、北京煎餅果子 3 張、越式法國麵包 3 張、廣式燒臘飯 2 張、韓式人蔘雞湯 2 張、重慶小麵 2 張、焗烤千層麵 1 張。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 min_share。

已知料理被誤認的照片（最多列 40 張）：

- braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → 看起來像 日式咖哩豬排飯（照片比對第一名 stewed-pig-trotters，相似度 0.832）
- dan-bing/tw-dataset-2024-蛋餅-43.webp → 看起來像 韓式海鮮煎餅（照片比對第一名 scallion-pancake，相似度 0.824）
- dan-bing/tw-dataset-2024-蛋餅-46.webp → 看起來像 廣式燒臘飯（照片比對第一名 oyster-omelette，相似度 0.829）
- four-herb-soup/tw-dataset-2024-四神湯-16.webp → 看起來像 韓式人蔘雞湯（照片比對第一名 rou-yuan，相似度 0.788）
- fried-rice/food101-fried_rice-04361.webp → 看起來像 泰式青木瓜沙拉（照片比對第一名 fried-rice，相似度 0.849）
- fried-spring-roll/food101-spring_rolls-15773.webp → 看起來像 泰式青木瓜沙拉（照片比對第一名 cabbage-roll，相似度 0.827）
- fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → 看起來像 韓式人蔘雞湯（照片比對第一名 mutton-hot-pot，相似度 0.814）
- gua-bao/tw-dataset-2024-割包-41.webp → 看起來像 焗烤千層麵（照片比對第一名 mantou，相似度 0.834）
- oyster-omelette/tw-dataset-2024-蚵仔煎-17.webp → 看起來像 日式涮涮鍋（照片比對第一名 oyster-omelette，相似度 0.853）
- oyster-omelette/tw-dataset-2024-蚵仔煎-40.webp → 看起來像 鯛魚燒（照片比對第一名 pepper-bun，相似度 0.828）
- papaya-milk/tw-dataset-2024-木瓜牛奶-15.webp → 看起來像 北京煎餅果子（照片比對第一名 grilled-squid，相似度 0.773）
- papaya-milk/tw-dataset-2024-木瓜牛奶-28.webp → 看起來像 越式法國麵包（照片比對第一名 wheel-cake，相似度 0.761）
- rice-noodle-soup/tw-dataset-2024-米粉湯-17.webp → 看起來像 薑燒豬肉（照片比對第一名 grilled-squid，相似度 0.817）
- rice-noodle-soup/tw-dataset-2024-米粉湯-18.webp → 看起來像 日式咖哩豬排飯（照片比對第一名 dan-dan-noodles，相似度 0.830）
- rice-pudding-wagui/tw-dataset-2024-碗粿-40.webp → 看起來像 北京煎餅果子（照片比對第一名 tanghulu，相似度 0.574）
- roast-duck/food101-peking_duck-18866.webp → 看起來像 日式咖哩豬排飯（照片比對第一名 grilled-squid，相似度 0.861）
- rou-yuan/tw-dataset-2024-肉圓-32.webp → 看起來像 越南生春捲（照片比對第一名 plum-juice，相似度 0.561）
- salted-chicken/tw-dataset-2024-鹽水雞-18.webp → 看起來像 新疆大盤雞（照片比對第一名 roast-duck，相似度 0.773）
- salted-chicken/tw-dataset-2024-鹽水雞-39.webp → 看起來像 泰式青木瓜沙拉（照片比對第一名 fried-bun，相似度 0.807）
- salty-crispy-chicken/tw-dataset-2024-鹹酥雞-18.webp → 看起來像 韓式炸醬麵（照片比對第一名 lu-wei，相似度 0.792）
- scallion-pancake/tw-dataset-2024-蔥油餅-15.webp → 看起來像 法式炸甜甜圈（照片比對第一名 shaobing-youtiao，相似度 0.836）
- scallion-pancake/tw-dataset-2024-蔥油餅-42.webp → 看起來像 韓式海鮮煎餅（照片比對第一名 scallion-pancake，相似度 0.815）
- scallion-pancake/tw-dataset-2024-蔥油餅-48.webp → 看起來像 韓式海鮮煎餅（照片比對第一名 shaobing-youtiao，相似度 0.859）
- shaobing-youtiao/tw-dataset-2024-燒餅油條-15.webp → 看起來像 越式法國麵包（照片比對第一名 sausage-sticky-rice，相似度 0.795）
- shaobing-youtiao/tw-dataset-2024-燒餅油條-45.webp → 看起來像 味噌鯖魚（照片比對第一名 fried-spring-roll，相似度 0.850）
- shaobing-youtiao/tw-dataset-2024-燒餅油條-9.webp → 看起來像 越式法國麵包（照片比對第一名 fried-bun，相似度 0.813）
- shengjian-bao/tw-dataset-2024-生煎包-48.webp → 看起來像 泰式月亮蝦餅（照片比對第一名 fried-bun，相似度 0.833）
- shengjian-bao/tw-dataset-2024-生煎包-7.webp → 看起來像 廣式燒臘飯（照片比對第一名 fried-bun，相似度 0.845）
- shengjian-bao/tw-dataset-2024-生煎包-9.webp → 看起來像 韓式泡麵（照片比對第一名 shengjian-bao，相似度 0.863）
- shuijiao/food101-dumplings-11762.webp → 看起來像 法式炸甜甜圈（照片比對第一名 meatball-soup-fish，相似度 0.857）
- spring-roll/tw-dataset-2024-潤餅-1.webp → 看起來像 重慶小麵（照片比對第一名 rice-ball-fantuan，相似度 0.827）
- spring-roll/tw-dataset-2024-潤餅-2.webp → 看起來像 韓式泡菜（照片比對第一名 kung-pao-chicken，相似度 0.792）
- spring-roll/tw-dataset-2024-潤餅-3.webp → 看起來像 重慶小麵（照片比對第一名 sausage-sticky-rice，相似度 0.697）
- spring-roll/tw-dataset-2024-潤餅-31.webp → 看起來像 泰式青木瓜沙拉（照片比對第一名 pineapple-shrimp-balls，相似度 0.828）
- squid-thick-soup/tw-dataset-2024-花枝羹-31.webp → 看起來像 印度坦都里烤雞（照片比對第一名 salty-crispy-chicken，相似度 0.804）
- tanghulu/tw-dataset-2024-糖葫蘆-9.webp → 看起來像 北京煎餅果子（照片比對第一名 wheel-cake，相似度 0.741）
- tempura-tianbula/tw-dataset-2024-甜不辣-5.webp → 看起來像 日式咖哩豬排飯（照片比對第一名 rou-yuan，相似度 0.854）
- waffle-taiwan/food101-waffles-15428.webp → 看起來像 草莓鮮奶油蛋糕（照片比對第一名 waffle-taiwan，相似度 0.869）
- wheel-cake/tw-dataset-2024-紅豆餅-1.webp → 看起來像 法式炸甜甜圈（照片比對第一名 pineapple-cake，相似度 0.821）
- wheel-cake/tw-dataset-2024-紅豆餅-39.webp → 看起來像 日式天婦羅（照片比對第一名 four-herb-soup，相似度 0.583）

## 「無法確定」門檻掃描：OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | 加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.667 | 0.309 | 0.063 | 0.329 | 0.022 | 0.280 | 0.280 | 0.278 |
| 0.684 | 0.309 | 0.080 | 0.335 | 0.033 | 0.280 | 0.297 | 0.278 |
| 0.695 ◀ | 0.309 | 0.103 | 0.344 | 0.033 | 0.280 | 0.320 | 0.278 |
| 0.701 | 0.309 | 0.109 | 0.346 | 0.033 | 0.280 | 0.320 | 0.278 |
| 0.718 | 0.309 | 0.114 | 0.348 | 0.044 | 0.280 | 0.326 | 0.289 |
| 0.735 | 0.303 | 0.149 | 0.356 | 0.056 | 0.274 | 0.360 | 0.289 |
| 0.752 | 0.303 | 0.183 | 0.371 | 0.111 | 0.274 | 0.383 | 0.322 |
| 0.769 | 0.303 | 0.217 | 0.387 | 0.144 | 0.274 | 0.411 | 0.344 |
| 0.786 | 0.297 | 0.246 | 0.394 | 0.267 | 0.269 | 0.429 | 0.411 |
| 0.803 | 0.291 | 0.303 | 0.418 | 0.389 | 0.263 | 0.463 | 0.511 |
| 0.820 | 0.263 | 0.389 | 0.430 | 0.511 | 0.240 | 0.514 | 0.589 |
| 0.837 | 0.251 | 0.480 | 0.484 | 0.633 | 0.229 | 0.537 | 0.689 |
| 0.854 | 0.200 | 0.600 | 0.500 | 0.800 | 0.189 | 0.634 | 0.811 |
| 0.871 | 0.160 | 0.726 | 0.583 | 0.878 | 0.160 | 0.726 | 0.878 |
| 0.887 | 0.103 | 0.823 | 0.581 | 0.922 | 0.103 | 0.823 | 0.922 |
| 0.904 | 0.051 | 0.931 | 0.750 | 0.978 | 0.051 | 0.931 | 0.978 |

◀ 只用門檻、已知料理誤拒率約 10% 的門檻：0.695（目前 config.json：0.8）。
◆ 未收錄類別候選單獨就誤拒超過 10% 的已知料理，門檻無法再把合計壓在 10%。
兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。

## 模型：Chinese-CLIP ViT-B/16（文字轉簡體）

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.440 | 0.600 | 0.657 | 0.440 | 0.536 | 0.532 | 0.091 | 384 ms |
| 圖片→食譜｜標籤經人工確認正確的測試照片 | 107 | 0.654 | 0.869 | 0.907 | 0.654 | 0.768 | 0.779 | 0.000 | 382 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.411 | 0.568 | 0.610 | 0.411 | 0.504 | 0.502 | 0.110 | 380 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.586 | 0.759 | 0.897 | 0.586 | 0.699 | 0.681 | 0.000 | 403 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.72 而回答「無法確定」的比例。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.72 | 0.011 | 341 ms |

沒有拒答的未知食物（被當成哪道菜、相似度）：

- food101-bibimbap-22751.webp → sticky-rice（0.854）
- food101-bibimbap-22911.webp → braised-pork-rice（0.831）
- food101-bibimbap-22912.webp → sweet-rice-wine-egg（0.828）
- food101-chicken_curry-19604.webp → corn-soup（0.807）
- food101-chicken_curry-19699.webp → general-tso-chicken（0.814）
- food101-chicken_curry-19702.webp → pepper-bun（0.776）
- food101-chicken_wings-01351.webp → chicken-feet（0.885）
- food101-chicken_wings-01413.webp → fried-pork-chop（0.808）
- food101-chicken_wings-01432.webp → fried-pork-chop（0.839）
- food101-churros-23786.webp → youtiao（0.786）
- food101-churros-23818.webp → youtiao（0.846）
- food101-churros-23920.webp → youtiao（0.800）
- food101-clam_chowder-16116.webp → squid-thick-soup（0.809）
- food101-clam_chowder-16196.webp → corn-soup（0.828）
- food101-clam_chowder-16242.webp → salty-soy-milk（0.816）
- food101-club_sandwich-13254.webp → sandwich-taiwan（0.803）
- food101-club_sandwich-13463.webp → sandwich-taiwan（0.833）
- food101-club_sandwich-13478.webp → coffin-bread（0.862）
- food101-donuts-19283.webp → youtiao（0.764）
- food101-donuts-19460.webp → egg-cake（0.752）
- food101-donuts-19477.webp → waffle-taiwan（0.743）
- food101-french_fries-13582.webp → fried-milk（0.862）
- food101-french_fries-13726.webp → youtiao（0.852）
- food101-french_fries-13735.webp → mango-shaved-ice（0.824）
- food101-fried_calamari-04014.webp → fried-oyster（0.871）
- food101-fried_calamari-04121.webp → salty-crispy-chicken（0.883）
- food101-fried_calamari-04218.webp → salty-crispy-chicken（0.854）
- food101-grilled_cheese_sandwich-09763.webp → coffin-bread（0.854）
- food101-grilled_cheese_sandwich-09911.webp → coffin-bread（0.825）
- food101-grilled_cheese_sandwich-09963.webp → rice-cake-turnip（0.836）
- food101-hot_dog-05871.webp → sausage-sticky-rice（0.821）
- food101-hot_dog-05929.webp → radish-cake-steamed（0.814）
- food101-hot_dog-05942.webp → sandwich-taiwan（0.827）
- food101-ice_cream-08782.webp → shaved-ice（0.807）
- food101-ice_cream-08860.webp → shaved-ice（0.810）
- food101-ice_cream-08880.webp → mango-shaved-ice（0.793）
- food101-miso_soup-03575.webp → sticky-rice（0.853）
- food101-miso_soup-03623.webp → almond-tofu（0.851）
- food101-miso_soup-03637.webp → winter-melon-tea（0.838）
- food101-omelette-19795.webp → coffin-bread（0.851）

### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.897 | 0.923 | 0.974 | 0.897 | 0.925 | 0.914 | — | 59 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.974 | 1.000 | 1.000 | 0.974 | 0.987 | 0.991 | — | 67 ms |
| 文字→照片｜完整系統 | 11 | 0.909 | 1.000 | 1.000 | 0.909 | 0.955 | 0.966 | — | 69 ms |

第一名沒有命中的查詢（最多列 40 筆）：

- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-24.webp → ['chiayi-turkey-rice', 'beef-stir-fry-satay', 'rice-pudding-wagui']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-33.webp → ['zhajiang-noodles', 'mi-tai-mu', 'baozi']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-43.webp → ['mi-tai-mu', 'noodle-soup-meat', 'beef-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → ['braised-pork-belly', 'braised-pork-rice', 'stewed-pig-trotters']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-32.webp → ['chiayi-turkey-rice', 'sticky-rice', 'braised-pork-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → ['nougat', 'peanut-mochi', 'shaved-ice']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-19.webp → ['chiayi-turkey-rice', 'oyster-omelette', 'spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-26.webp → ['milk-tea', 'bubble-tea', 'lemon-aiyu']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-28.webp → ['winter-melon-tea', 'grass-jelly', 'burning-grass-jelly']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-44.webp → ['papaya-milk', 'milk-tea', 'bubble-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-12.webp → ['scallion-pancake', 'leek-box', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-16.webp → ['dried-radish-omelette', 'oyster-omelette', 'scallion-pancake']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-40.webp → ['smoked-duck', 'spring-roll', 'papaya-milk']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-43.webp → ['scallion-pancake', 'potstickers', 'leek-box']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-46.webp → ['oyster-omelette', 'scallion-pancake', 'fried-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'zhajiang-noodles', 'danzai-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-3.webp → ['lu-wei', 'mian-xian-pig-intestine', 'salted-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-30.webp → ['shrimp-roll', 'spring-roll', 'mantou']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['squid-thick-soup', 'rice-pudding-wagui', 'tempura-tianbula']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-28.webp → ['shaved-ice', 'tempura-tianbula', 'salty-crispy-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-34.webp → ['gua-bao', 'tofu-pudding-salty', 'salty-soy-milk']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-40.webp → ['pork-thick-soup', 'squid-thick-soup', 'four-herb-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-1.webp → ['spring-roll', 'shrimp-roll', 'salty-crispy-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-14.webp → ['chiayi-turkey-rice', 'general-tso-chicken', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → ['chiayi-turkey-rice', 'shrimp-roll', 'oyster-omelette']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-34.webp → ['roast-duck', 'drunken-chicken', 'fried-chicken-cutlet']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp → ['smoked-duck', 'mantou', 'spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04361.webp → ['cabbage-roll', 'stir-fried-cabbage', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04444.webp → ['sticky-rice', 'oyster-omelette', 'braised-pork-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/food101-spring_rolls-15773.webp → ['shrimp-roll', 'cabbage-roll', 'spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → ['shrimp-roll', 'tempura-tianbula', 'rou-yuan']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-26.webp → ['shrimp-roll', 'fried-spring-roll', 'fried-pork-chop']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'baozi', 'nian-gao']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-47.webp → ['smoked-duck', 'spring-roll', 'meatball-soup-fish']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-割包-41.webp → ['baozi', 'mantou', 'fried-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21568.webp → ['squid-thick-soup', 'hot-sour-soup', 'grass-jelly']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21629.webp → ['buddha-jumps', 'squid-thick-soup', 'hot-sour-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-19.webp → ['shaved-ice', 'gua-bao', 'stinky-tofu-hotpot']
- 圖片→食譜｜eval_photos 全部獨立照片：papaya-milk/tw-dataset-2024-木瓜牛奶-0.webp → ['milk-tea', 'papaya-milk', 'bubble-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：papaya-milk/tw-dataset-2024-木瓜牛奶-15.webp → ['shaved-ice', 'lemon-aiyu', 'oyster-omelette']
- …另有 199 筆

## 未收錄類別候選（zero-shot 拒答）加入前後：Chinese-CLIP ViT-B/16（文字轉簡體）

候選文字：資料庫 211 道菜和 290 種資料庫沒有的食物，各一句「一張某某的照片」。照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。
測試照片：已知料理 175 張；未知食物 90 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，所以這一欄偏樂觀）；未列入候選的未知食物 60 張（Food-101 另外 20 類，例如披薩、漢堡，候選名單裡沒有）。

| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 加入前（只用門檻，config.json） | 0.720 | 0.429 | 0.091 | 0.472 | 0.011 | 0.000 |
| 加入後（門檻＋候選，config.json） | 0.720 | 0.400 | 0.171 | 0.483 | 0.511 | 0.617 |
| 加入前（只用門檻，誤拒約 10%） | 0.730 | 0.423 | 0.103 | 0.471 | 0.011 | 0.000 |
| 加入後（門檻＋候選，誤拒合計約 10%） | 0.650 | 0.411 | 0.103 | 0.459 | 0.511 | 0.617 |

- 未知食物（30 類）被候選認出 45／90 張，其中類別也說對 27 張。
- 未列入候選的未知食物被認成某個候選類別 37／60 張（說成另一種外國食物，但一樣不會硬配成台灣菜）。
- 已知料理被候選誤認成資料庫沒有的食物 14／175 張。
  最常誤認成：廣式叉燒 2 張、雞蛋仔 2 張、義大利肉醬麵 1 張、控肉飯 1 張、北京煎餅果子 1 張、西式煎豬排 1 張、腸粉 1 張、印度甩餅 1 張、筒仔米糕 1 張、叉燒飯 1 張。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 min_share。

已知料理被誤認的照片（最多列 40 張）：

- beef-noodles/tw-dataset-2024-牛肉麵-33.webp → 看起來像 義大利肉醬麵（照片比對第一名 zhajiang-noodles，相似度 0.815）
- braised-pork-rice/tw-dataset-2024-魯肉飯-47.webp → 看起來像 控肉飯（照片比對第一名 braised-pork-rice，相似度 0.793）
- dan-bing/tw-dataset-2024-蛋餅-46.webp → 看起來像 北京煎餅果子（照片比對第一名 oyster-omelette，相似度 0.851）
- fried-chicken-cutlet/tw-dataset-2024-雞排-34.webp → 看起來像 西式煎豬排（照片比對第一名 roast-duck，相似度 0.819）
- fried-spring-roll/food101-spring_rolls-15773.webp → 看起來像 腸粉（照片比對第一名 shrimp-roll，相似度 0.849）
- papaya-milk/tw-dataset-2024-木瓜牛奶-28.webp → 看起來像 印度甩餅（照片比對第一名 fried-bun，相似度 0.803）
- rice-noodle-soup/tw-dataset-2024-米粉湯-17.webp → 看起來像 廣式叉燒（照片比對第一名 sausage-sticky-rice，相似度 0.827）
- rice-noodle-soup/tw-dataset-2024-米粉湯-18.webp → 看起來像 廣式叉燒（照片比對第一名 braised-pork-belly，相似度 0.814）
- rice-pudding-wagui/tw-dataset-2024-碗粿-39.webp → 看起來像 筒仔米糕（照片比對第一名 rice-pudding-wagui，相似度 0.871）
- roast-duck/food101-peking_duck-18836.webp → 看起來像 叉燒飯（照片比對第一名 roast-duck，相似度 0.877）
- spicy-hot-pot/tw-dataset-2024-麻辣鍋-40.webp → 看起來像 大阪燒（照片比對第一名 braised-beef-tendon，相似度 0.846）
- tempura-tianbula/tw-dataset-2024-甜不辣-20.webp → 看起來像 番茄起司沙拉（照片比對第一名 spring-roll，相似度 0.736）
- waffle-taiwan/food101-waffles-15430.webp → 看起來像 雞蛋仔（照片比對第一名 waffle-taiwan，相似度 0.865）
- waffle-taiwan/food101-waffles-15453.webp → 看起來像 雞蛋仔（照片比對第一名 waffle-taiwan，相似度 0.873）

## 「無法確定」門檻掃描：Chinese-CLIP ViT-B/16（文字轉簡體）

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | 加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.650 ◆ | 0.440 | 0.023 | 0.450 | 0.011 | 0.411 | 0.103 | 0.511 |
| 0.706 | 0.440 | 0.074 | 0.475 | 0.011 | 0.411 | 0.154 | 0.511 |
| 0.721 | 0.429 | 0.091 | 0.472 | 0.011 | 0.400 | 0.171 | 0.511 |
| 0.730 ◀ | 0.423 | 0.103 | 0.471 | 0.011 | 0.394 | 0.183 | 0.511 |
| 0.736 | 0.423 | 0.103 | 0.471 | 0.011 | 0.394 | 0.183 | 0.511 |
| 0.751 | 0.417 | 0.126 | 0.477 | 0.033 | 0.389 | 0.200 | 0.522 |
| 0.765 | 0.417 | 0.143 | 0.487 | 0.067 | 0.389 | 0.217 | 0.533 |
| 0.780 | 0.417 | 0.160 | 0.497 | 0.089 | 0.389 | 0.234 | 0.533 |
| 0.795 | 0.406 | 0.206 | 0.511 | 0.133 | 0.383 | 0.274 | 0.556 |
| 0.810 | 0.394 | 0.251 | 0.527 | 0.244 | 0.371 | 0.314 | 0.611 |
| 0.825 | 0.366 | 0.331 | 0.547 | 0.367 | 0.343 | 0.377 | 0.667 |
| 0.840 | 0.354 | 0.360 | 0.554 | 0.522 | 0.331 | 0.400 | 0.700 |
| 0.855 | 0.331 | 0.457 | 0.611 | 0.756 | 0.309 | 0.480 | 0.856 |
| 0.870 | 0.257 | 0.589 | 0.625 | 0.844 | 0.240 | 0.606 | 0.878 |
| 0.884 | 0.211 | 0.686 | 0.673 | 0.944 | 0.211 | 0.686 | 0.944 |
| 0.899 | 0.149 | 0.800 | 0.743 | 0.989 | 0.149 | 0.800 | 0.989 |
| 0.914 | 0.051 | 0.920 | 0.643 | 1.000 | 0.051 | 0.920 | 1.000 |

◀ 只用門檻、已知料理誤拒率約 10% 的門檻：0.730（目前 config.json：0.72）。
◆ 門檻加上未收錄類別候選、已知料理誤拒率合計約 10% 的門檻：0.650。
兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。

## 模型：Chinese-CLIP ViT-B/16（文字維持繁體）


### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.872 | 0.923 | 0.949 | 0.872 | 0.909 | 0.904 | — | 59 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.974 | 1.000 | 1.000 | 0.974 | 0.987 | 0.991 | — | 68 ms |
| 文字→照片｜完整系統 | 11 | 0.909 | 1.000 | 1.000 | 0.909 | 0.955 | 0.966 | — | 69 ms |

第一名沒有命中的查詢（最多列 40 筆）：

- 文字→食譜｜只用 CLIP 向量：oyster omelette → ['egg-tart', 'dried-radish-omelette', 'coffin-bread']
- 文字→食譜｜只用 CLIP 向量：甜的手搖飲料 → ['milk-tea', 'fruit-tea', 'lemon-aiyu']
- 文字→食譜｜只用 CLIP 向量：我想找一道適合兩個人吃、含有海鮮，而且製作時間不超過 30 分鐘的台灣料理 → ['seafood-congee', 'fried-squid-basil', 'salt-pepper-shrimp']
- 文字→食譜｜只用 CLIP 向量：擔仔麵 → ['dan-dan-noodles', 'danzai-noodles', 'mixed-noodles-oil']
- 文字→食譜｜只用 CLIP 向量：stinky tofu → ['cold-tofu', 'stinky-tofu', 'braised-tofu']
- 文字→食譜｜＋條件篩選（完整系統）：甜的手搖飲料 → ['milk-tea', 'bubble-tea', 'fruit-tea']
- 文字→照片｜完整系統：褐色殼的滷蛋 → ['iron-egg', 'tea-egg', 'stewed-pig-trotters']

## 模型：Chinese-CLIP ViT-L/14（文字維持繁體）

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 175 | 0.577 | 0.754 | 0.823 | 0.577 | 0.673 | 0.678 | 0.080 | 1706 ms |
| 圖片→食譜｜標籤經人工確認正確的測試照片 | 107 | 0.785 | 0.963 | 0.991 | 0.785 | 0.870 | 0.889 | 0.000 | 1716 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 146 | 0.548 | 0.733 | 0.788 | 0.548 | 0.644 | 0.653 | 0.096 | 1704 ms |
| 圖片→食譜｜food101 測試照片 | 29 | 0.724 | 0.862 | 1.000 | 0.724 | 0.815 | 0.807 | 0.000 | 1715 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.72 而回答「無法確定」的比例。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.72 | 0.011 | 2555 ms |

沒有拒答的未知食物（被當成哪道菜、相似度）：

- food101-bibimbap-22751.webp → fried-rice（0.838）
- food101-bibimbap-22911.webp → zhajiang-noodles（0.834）
- food101-bibimbap-22912.webp → fried-rice（0.811）
- food101-chicken_curry-19604.webp → curry-rice（0.828）
- food101-chicken_curry-19699.webp → general-tso-chicken（0.819）
- food101-chicken_curry-19702.webp → curry-rice（0.799）
- food101-chicken_wings-01351.webp → general-tso-chicken（0.866）
- food101-chicken_wings-01413.webp → three-cup-chicken（0.827）
- food101-chicken_wings-01432.webp → three-cup-chicken（0.858）
- food101-churros-23786.webp → youtiao（0.791）
- food101-churros-23818.webp → youtiao（0.810）
- food101-churros-23920.webp → youtiao（0.840）
- food101-clam_chowder-16116.webp → squid-thick-soup（0.824）
- food101-clam_chowder-16196.webp → corn-soup（0.851）
- food101-clam_chowder-16242.webp → corn-soup（0.851）
- food101-club_sandwich-13254.webp → sandwich-taiwan（0.849）
- food101-club_sandwich-13463.webp → sandwich-taiwan（0.853）
- food101-club_sandwich-13478.webp → sandwich-taiwan（0.863）
- food101-donuts-19283.webp → waffle-taiwan（0.758）
- food101-donuts-19460.webp → waffle-taiwan（0.774）
- food101-donuts-19477.webp → waffle-taiwan（0.772）
- food101-french_fries-13582.webp → fried-sweet-potato（0.827）
- food101-french_fries-13726.webp → youtiao（0.836）
- food101-french_fries-13735.webp → fried-sweet-potato（0.795）
- food101-fried_calamari-04014.webp → fried-oyster（0.882）
- food101-fried_calamari-04121.webp → fried-oyster（0.890）
- food101-fried_calamari-04218.webp → salty-crispy-chicken（0.875）
- food101-grilled_cheese_sandwich-09763.webp → coffin-bread（0.824）
- food101-grilled_cheese_sandwich-09911.webp → coffin-bread（0.828）
- food101-grilled_cheese_sandwich-09963.webp → coffin-bread（0.823）
- food101-hot_dog-05871.webp → sausage-sticky-rice（0.874）
- food101-hot_dog-05929.webp → gua-bao（0.805）
- food101-hot_dog-05942.webp → sausage-sticky-rice（0.831）
- food101-ice_cream-08782.webp → snow-ice（0.776）
- food101-ice_cream-08860.webp → snow-ice（0.816）
- food101-ice_cream-08880.webp → mango-shaved-ice（0.760）
- food101-miso_soup-03575.webp → egg-drop-soup（0.865）
- food101-miso_soup-03623.webp → egg-drop-soup（0.845）
- food101-miso_soup-03637.webp → steamed-egg（0.840）
- food101-omelette-19795.webp → dan-bing（0.830）

### 文字、圖文與 sanity check

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.821 | 0.949 | 1.000 | 0.821 | 0.885 | 0.891 | — | 60 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.949 | 1.000 | 1.000 | 0.949 | 0.974 | 0.981 | — | 68 ms |
| 文字→照片｜完整系統 | 11 | 0.909 | 1.000 | 1.000 | 0.909 | 0.955 | 0.966 | — | 71 ms |

第一名沒有命中的查詢（最多列 40 筆）：

- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-24.webp → ['dan-dan-noodles', 'beef-noodles', 'danzai-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：beef-noodles/tw-dataset-2024-牛肉麵-33.webp → ['dan-dan-noodles', 'zhajiang-noodles', 'sesame-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → ['braised-pork-belly', 'braised-pork-rice', 'braised-beef-tendon']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → ['nougat', 'peanut-mochi', 'hakka-mochi']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-19.webp → ['tempura-tianbula', 'milk-tea', 'bubble-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：bubble-tea/tw-dataset-2024-珍珠奶茶-28.webp → ['zongzi', 'winter-melon-tea', 'oolong-tea']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-40.webp → ['cotton-candy', 'tanghulu', 'mango-shaved-ice']
- 圖片→食譜｜eval_photos 全部獨立照片：dan-bing/tw-dataset-2024-蛋餅-43.webp → ['scallion-pancake', 'fried-bun', 'dan-bing']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'zhajiang-noodles', 'danzai-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-3.webp → ['lu-wei', 'salted-chicken', 'goose-meat']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-30.webp → ['shrimp-roll', 'hakka-stir-fry', 'red-tortoise-cake']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['gong-wan-soup', 'pork-thick-soup', 'fish-ball-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-28.webp → ['braised-pork-rice', 'chiayi-turkey-rice', 'sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-34.webp → ['gua-bao', 'baozi', 'salty-soy-milk']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-1.webp → ['gua-bao', 'fried-chicken-cutlet', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-14.webp → ['hakka-stir-fry', 'shaobing-youtiao', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp → ['shrimp-roll', 'pepper-bun', 'wheel-cake']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp → ['smoked-duck', 'mantou', 'zongzi']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04361.webp → ['stir-fried-cabbage', 'fried-rice', 'shrimp-fried-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/food101-spring_rolls-15773.webp → ['spring-roll', 'cabbage-roll', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → ['shrimp-roll', 'fried-spring-roll', 'sausage-sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-26.webp → ['shrimp-roll', 'sausage-sticky-rice', 'fried-spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'baozi', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-47.webp → ['mantou', 'stewed-pig-trotters', 'meatball-soup-fish']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-割包-41.webp → ['fried-bun', 'baozi', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：hot-sour-soup/food101-hot_and_sour_soup-21723.webp → ['egg-drop-soup', 'hot-sour-soup', 'seaweed-egg-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-omelette/tw-dataset-2024-蚵仔煎-38.webp → ['fried-bun', 'rou-yuan', 'oyster-omelette']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-19.webp → ['gua-bao', 'shaved-ice', 'fried-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-43.webp → ['mian-xian-pig-intestine', 'oyster-vermicelli', 'rice-noodle-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：papaya-milk/tw-dataset-2024-木瓜牛奶-28.webp → ['fried-bun', 'wheel-cake', 'taiwanese-oden']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-cake-turnip/tw-dataset-2024-蘿蔔糕-20.webp → ['congee-sweet-potato', 'seafood-congee', 'rice-cake-turnip']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-17.webp → ['sausage-sticky-rice', 'braised-pork-belly', 'shrimp-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-18.webp → ['braised-pork-belly', 'hakka-stir-fry', 'fried-pork-chop']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-44.webp → ['rou-yuan', 'tang-yuan', 'taro-balls']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-noodle-soup/tw-dataset-2024-米粉湯-47.webp → ['sausage-sticky-rice', 'rou-yuan', 'rice-ball-fantuan']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-39.webp → ['rou-yuan', 'rice-ball-fantuan', 'sausage-sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-40.webp → ['cotton-candy', 'tanghulu', 'mantou']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-44.webp → ['douhua', 'rou-yuan', 'rice-pudding-wagui']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-46.webp → ['shrimp-roll', 'salty-soy-milk', 'shaobing-youtiao']
- 圖片→食譜｜eval_photos 全部獨立照片：rou-yuan/tw-dataset-2024-肉圓-32.webp → ['zongzi', 'mantou', 'xiaolongbao']
- …另有 141 筆

## 未收錄類別候選（zero-shot 拒答）加入前後：Chinese-CLIP ViT-L/14（文字維持繁體）

候選文字：資料庫 211 道菜和 290 種資料庫沒有的食物，各一句「一張某某的照片」。照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。
測試照片：已知料理 175 張；未知食物 90 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，所以這一欄偏樂觀）；未列入候選的未知食物 60 張（Food-101 另外 20 類，例如披薩、漢堡，候選名單裡沒有）。

| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 加入前（只用門檻，config.json） | 0.720 | 0.571 | 0.080 | 0.621 | 0.011 | 0.000 |
| 加入後（門檻＋候選，config.json） | 0.720 | 0.554 | 0.143 | 0.647 | 0.589 | 0.683 |
| 加入前（只用門檻，誤拒約 10%） | 0.749 | 0.554 | 0.103 | 0.618 | 0.011 | 0.000 |
| 加入後（門檻＋候選，誤拒合計約 10%） | 0.671 | 0.560 | 0.103 | 0.624 | 0.578 | 0.683 |

- 未知食物（30 類）被候選認出 52／90 張，其中類別也說對 39 張。
- 未列入候選的未知食物被認成某個候選類別 41／60 張（說成另一種外國食物，但一樣不會硬配成台灣菜）。
- 已知料理被候選誤認成資料庫沒有的食物 12／175 張。
  最常誤認成：廣式叉燒 2 張、冰淇淋 1 張、重慶小麵 1 張、越南生春捲 1 張、糯米腸 1 張、牛肉燒餅 1 張、夫妻肺片 1 張、韓式泡菜 1 張、雞蛋仔 1 張、美式鬆餅 1 張。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 min_share。

已知料理被誤認的照片（最多列 40 張）：

- bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp → 看起來像 冰淇淋（照片比對第一名 nougat，相似度 0.818）
- danzai-noodles/tw-dataset-2024-擔仔麵-30.webp → 看起來像 重慶小麵（照片比對第一名 shrimp-roll，相似度 0.754）
- fried-spring-roll/food101-spring_rolls-15773.webp → 看起來像 越南生春捲（照片比對第一名 spring-roll，相似度 0.845）
- rice-noodle-soup/tw-dataset-2024-米粉湯-17.webp → 看起來像 廣式叉燒（照片比對第一名 sausage-sticky-rice，相似度 0.825）
- rice-noodle-soup/tw-dataset-2024-米粉湯-18.webp → 看起來像 廣式叉燒（照片比對第一名 braised-pork-belly，相似度 0.849）
- sausage-sticky-rice/tw-dataset-2024-大腸包小腸-17.webp → 看起來像 糯米腸（照片比對第一名 baozi，相似度 0.752）
- shaobing-youtiao/tw-dataset-2024-燒餅油條-45.webp → 看起來像 牛肉燒餅（照片比對第一名 pepper-bun，相似度 0.863）
- spicy-hot-pot/tw-dataset-2024-麻辣鍋-19.webp → 看起來像 夫妻肺片（照片比對第一名 buddha-jumps，相似度 0.691）
- spicy-hot-pot/tw-dataset-2024-麻辣鍋-40.webp → 看起來像 韓式泡菜（照片比對第一名 cold-tofu，相似度 0.850）
- waffle-taiwan/food101-waffles-15430.webp → 看起來像 雞蛋仔（照片比對第一名 waffle-taiwan，相似度 0.886）
- waffle-taiwan/food101-waffles-15458.webp → 看起來像 美式鬆餅（照片比對第一名 waffle-taiwan，相似度 0.883）
- wheel-cake/tw-dataset-2024-紅豆餅-1.webp → 看起來像 銅鑼燒（照片比對第一名 wheel-cake，相似度 0.843）

## 「無法確定」門檻掃描：Chinese-CLIP ViT-L/14（文字維持繁體）

已知料理 175 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | 加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.671 ◆ | 0.577 | 0.034 | 0.598 | 0.000 | 0.560 | 0.103 | 0.578 |
| 0.704 | 0.571 | 0.074 | 0.617 | 0.011 | 0.554 | 0.137 | 0.589 |
| 0.719 | 0.571 | 0.080 | 0.621 | 0.011 | 0.554 | 0.143 | 0.589 |
| 0.735 | 0.571 | 0.080 | 0.621 | 0.011 | 0.554 | 0.143 | 0.589 |
| 0.749 ◀ | 0.554 | 0.103 | 0.618 | 0.011 | 0.537 | 0.166 | 0.589 |
| 0.750 | 0.554 | 0.109 | 0.622 | 0.011 | 0.537 | 0.171 | 0.589 |
| 0.765 | 0.543 | 0.143 | 0.633 | 0.033 | 0.526 | 0.194 | 0.589 |
| 0.780 | 0.531 | 0.160 | 0.633 | 0.078 | 0.514 | 0.211 | 0.600 |
| 0.796 | 0.520 | 0.183 | 0.636 | 0.111 | 0.503 | 0.234 | 0.611 |
| 0.811 | 0.497 | 0.234 | 0.649 | 0.167 | 0.480 | 0.286 | 0.633 |
| 0.826 | 0.469 | 0.291 | 0.661 | 0.278 | 0.451 | 0.331 | 0.689 |
| 0.841 | 0.463 | 0.314 | 0.675 | 0.478 | 0.446 | 0.354 | 0.744 |
| 0.856 | 0.434 | 0.383 | 0.704 | 0.678 | 0.423 | 0.400 | 0.811 |
| 0.872 | 0.400 | 0.469 | 0.753 | 0.844 | 0.389 | 0.480 | 0.900 |
| 0.887 | 0.291 | 0.611 | 0.750 | 0.933 | 0.291 | 0.611 | 0.956 |
| 0.902 | 0.171 | 0.777 | 0.769 | 0.978 | 0.171 | 0.777 | 0.978 |
| 0.917 | 0.063 | 0.914 | 0.733 | 1.000 | 0.063 | 0.914 | 1.000 |

◀ 只用門檻、已知料理誤拒率約 10% 的門檻：0.749（目前 config.json：0.72）。
◆ 門檻加上未收錄類別候選、已知料理誤拒率合計約 10% 的門檻：0.671。
兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。

## 模型比較（同一份測試集）

| 模型 | 圖片查詢數 | Top-1 | Top-3 | Top-5 | MRR | 未知查詢數 | 未知拒答率（config 門檻） | 誤拒 10% 時的未知拒答率 | 加候選、誤拒合計 10% 時的未知拒答率 | 文字→食譜 P@1（只用向量） | 文字→食譜 P@1（完整系統） | 文字→照片 P@1 | 圖片查詢時間 | 文字查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體） | 175 | 0.594 | 0.720 | 0.789 | 0.676 | 90 | 0.011（0.7） | 0.011（0.732） | 0.600（0.684） | 0.846（39） | 0.974（39） | 0.909（11） | 1988 ms | 111 ms |
| OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 | 175 | 0.314 | 0.480 | 0.583 | 0.426 | 90 | 0.378（0.8） | 0.033（0.695） | 候選單獨就超過 10% 誤拒 | 0.692（39） | 0.949（39） | 0.909（11） | 90 ms | 55 ms |
| Chinese-CLIP ViT-B/16（文字轉簡體） | 175 | 0.440 | 0.600 | 0.657 | 0.536 | 90 | 0.011（0.72） | 0.011（0.730） | 0.511（0.650） | 0.897（39） | 0.974（39） | 0.909（11） | 384 ms | 67 ms |
| Chinese-CLIP ViT-B/16（文字維持繁體） | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 0.872（39） | 0.974（39） | 0.909（11） | 同上 | 68 ms |
| Chinese-CLIP ViT-L/14（文字維持繁體） | 175 | 0.577 | 0.754 | 0.823 | 0.673 | 90 | 0.011（0.72） | 0.011（0.749） | 0.578（0.671） | 0.821（39） | 0.949（39） | 0.909（11） | 1706 ms | 68 ms |

「同上」：Chinese-CLIP 繁體與簡體用同一個影像編碼器，圖片結果相同，只重跑文字查詢。
「誤拒 10% 時的未知拒答率」：把門檻設在剛好讓 10% 已知料理照片被拒答的位置，比較兩個模型分辨未知食物的能力（不受各模型分數尺度影響）。
「加候選、誤拒合計 10%」：再加上未收錄類別候選（data/unknown_labels.json），門檻設在兩種拒答合計誤拒 10% 已知料理的位置；候選單獨就超過 10% 時無法設定。

## 建議（不會自動修改 config.json，由你決定）

- 圖片 Top-1（標籤經人工確認正確的測試照片）：chinese-clip-mix 0.813、openai-clip 0.477、chinese-clip 0.654、chinese-clip-large 0.785。
- 圖片 Top-3（標籤經人工確認正確的測試照片）：chinese-clip-mix 0.953、openai-clip 0.692、chinese-clip 0.869、chinese-clip-large 0.963。
- 文字→食譜 P@1（完整系統）：chinese-clip-mix 0.974、openai-clip 0.949、chinese-clip 0.974、chinese-clip-large 0.949。
- 誤拒約 10% 時的未知食物拒答率：chinese-clip-mix 0.600、openai-clip 0.033、chinese-clip 0.511、chinese-clip-large 0.578。
- Chinese-CLIP ViT-B/16 的文字用繁體 0.974、轉簡體 0.974（文字→食譜 P@1，完整系統；目前 config.json 的 chinese_clip_simplified 是 false）。
- 四項裡最好或和最好差不到 0.01 的項數：chinese-clip-mix 4、openai-clip 0、chinese-clip 1、chinese-clip-large 1。建議維持 config.json 目前的 "chinese-clip-mix"。
- Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體） 的建議門檻（已知料理誤拒率約 10%，只用已知料理照片決定）：只用門檻 0.732；加上未收錄類別候選 0.684（已知料理答對率 0.571、未知食物拒答率 0.600）。目前 config.json：0.7，不會自動修改。
- OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 的建議門檻（已知料理誤拒率約 10%，只用已知料理照片決定）：只用門檻 0.695。目前 config.json：0.8，不會自動修改。
- Chinese-CLIP ViT-B/16（文字轉簡體） 的建議門檻（已知料理誤拒率約 10%，只用已知料理照片決定）：只用門檻 0.730；加上未收錄類別候選 0.650（已知料理答對率 0.411、未知食物拒答率 0.511）。目前 config.json：0.72，不會自動修改。
- Chinese-CLIP ViT-L/14（文字維持繁體） 的建議門檻（已知料理誤拒率約 10%，只用已知料理照片決定）：只用門檻 0.749；加上未收錄類別候選 0.671（已知料理答對率 0.560、未知食物拒答率 0.578）。目前 config.json：0.72，不會自動修改。

## 排除標錯照片前後的比較

這次排除 174 張照片（data/photo_exclude.txt），排除的照片從索引和測試集都拿掉，再從同一道菜的其他照片補足。

排除前：0 張排除；排除後：174 張排除。兩次的測試照片不完全相同（排除的照片換成同一道菜的其他照片），差異也包含期間新增的 Wikimedia 照片。

| 模型 | | 索引照片 | 已知測試照片 | 未知測試照片 | 照片 Top-1 | Top-5 | MRR | 門檻 | 已知料理誤拒率 | 未知食物拒答率 | 誤拒約 10% 的門檻 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體） | 排除前 | 沒有這個模型的數字 | | | | | | | | | |
| Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體） | 排除後 2026-12-26 | 1796 | 175 | 90 | 0.594 | 0.789 | 0.676 | 0.7 | 0.120 | 0.600 | 0.732 |
| OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 | 排除前 2026-12-25 | 1035 | 175 | 90 | 0.331 | 0.571 | 0.442 | 0.8 | 0.417 | 0.622 | 0.778 |
| OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器 | 排除後 2026-12-26 | 1796 | 175 | 90 | 0.314 | 0.583 | 0.426 | 0.8 | 0.463 | 0.500 | 0.695 |
| Chinese-CLIP ViT-B/16（文字轉簡體） | 排除前 | 沒有這個模型的數字 | | | | | | | | | |
| Chinese-CLIP ViT-B/16（文字轉簡體） | 排除後 2026-12-26 | 1796 | 175 | 90 | 0.440 | 0.657 | 0.536 | 0.72 | 0.171 | 0.511 | 0.730 |
| Chinese-CLIP ViT-L/14（文字維持繁體） | 排除前 | 沒有這個模型的數字 | | | | | | | | | |
| Chinese-CLIP ViT-L/14（文字維持繁體） | 排除後 2026-12-26 | 1796 | 175 | 90 | 0.577 | 0.823 | 0.673 | 0.72 | 0.143 | 0.589 | 0.749 |

索引照片變少的菜（59 道）：beef-rice-bowl 5→3、beef-roll 5→4、beef-soup-tainan 5→4、beef-stir-fry-satay 5→2、bitter-melon-egg 5→3、braised-chicken 5→2、braised-fish 5→3、braised-tofu 3→2、burning-grass-jelly 5→3、caozai-guo 5→2、chicken-leg-rice 5→2、clam-soup 5→4、coffin-bread 5→4、cold-noodles 5→3、congee-sweet-potato 4→2、duck-blood 5→1、eel-noodles 5→4、eggplant-basil 5→2、fish-soup-rice-noodles 5→3、fried-fish-skin 5→3、fried-milk 5→2、fried-mushroom 5→1、fried-pork-chop 5→4、fried-squid-basil 5→3、fried-sweet-potato 5→2、fruit-tea 5→2、garlic-broccoli 5→1、gong-wan-soup 5→2、iron-egg 5→2、meatball-soup-fish 3→2、mian-xian-pig-intestine 5→4、mongolian-bbq 5→2、mung-bean-cake 5→4、nougat 5→3、oil-tofu-vermicelli 5→1、oolong-tea 5→2、oyster-sauce-lettuce 5→1、papaya-milk 10→7、peanut-mochi 5→3、pork-liver-soup 5→3、pork-ribs-herbal-soup 4→2、pumpkin-rice-noodles 5→2、red-bean-soup 5→4、rice-noodle-soup 10→7、roast-duck 10→9、scallion-bun 4→2、seaweed-egg-soup 5→1、sesame-noodles 5→3、sesame-oil-chicken 4→2、shrimp-wonton 4→2、smoked-duck 4→3、spicy-hot-pot 11→7、spring-roll 10→8、steamed-fish 5→4、stir-fried-cabbage 5→4、sun-cake 5→3、sweet-potato-leaves 4→1、wheel-cake 10→8、winter-melon-tea 5→4

已知料理誤拒率與未知食物拒答率是 config.json 的門檻加上未收錄類別候選的結果。

## 聊天意圖判斷（規則，不用模型）

測試句 48 句（含 18 句追問），意圖正確 48 句，正確率 1.000；條件正確 41／41 句。

<!-- eval-summary {"current": {"exclusions": {"count": 174, "sha": "2db4c1d1442d"}, "models": {"Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.5942857142857143, "Top-5": 0.7885714285714286, "MRR": 0.6761702741702743, "threshold": 0.7, "誤拒率": 0.07428571428571429, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.12, "未知拒答率（加候選）": 0.6, "t10": 0.7324366927146911, "t10_labels": 0.6840252226049249}, "OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.3142857142857143, "Top-5": 0.5828571428571429, "MRR": 0.4261366728509588, "threshold": 0.8, "誤拒率": 0.3028571428571429, "未知拒答率": 0.37777777777777777, "誤拒率（加候選）": 0.46285714285714286, "未知拒答率（加候選）": 0.5, "t10": 0.6949300169944763, "t10_labels": null}, "Chinese-CLIP ViT-B/16（文字轉簡體）": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.44, "Top-5": 0.6571428571428571, "MRR": 0.5361410018552875, "threshold": 0.72, "誤拒率": 0.09142857142857143, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.17142857142857143, "未知拒答率（加候選）": 0.5111111111111111, "t10": 0.7299059748649598, "t10_labels": 0.6500681249991708}, "Chinese-CLIP ViT-L/14（文字維持繁體）": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.5771428571428572, "Top-5": 0.8228571428571428, "MRR": 0.672653267367553, "threshold": 0.72, "誤拒率": 0.08, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.14285714285714285, "未知拒答率（加候選）": 0.5888888888888889, "t10": 0.7492583632469177, "t10_labels": 0.670808531389646}}, "photos": {"aiyu-jelly": 15, "almond-tofu": 16, "baozi": 14, "barbecue-skewers": 14, "bean-curd-roll": 18, "beef-noodles": 18, "beef-rice-bowl": 3, "beef-roll": 4, "beef-soup-tainan": 4, "beef-stir-fry-satay": 2, "bitter-melon-egg": 3, "bitter-melon-soup": 1, "braised-beef-tendon": 3, "braised-chicken": 2, "braised-fish": 3, "braised-pork-belly": 17, "braised-pork-rice": 15, "braised-tofu": 2, "bubble-tea": 17, "buddha-jumps": 5, "burning-grass-jelly": 3, "cabbage-roll": 15, "caozai-guo": 2, "century-egg-congee": 10, "century-egg-tofu": 8, "chiayi-turkey-rice": 7, "chicken-feet": 19, "chicken-leg-rice": 2, "chicken-rice-hainan": 13, "clam-soup": 4, "coffin-bread": 4, "cold-noodles": 3, "cold-tofu": 15, "congee-sweet-potato": 2, "corn-soup": 10, "cotton-candy": 10, "curry-rice": 14, "dan-bing": 11, "dan-dan-noodles": 15, "danzai-noodles": 13, "dongpo-pork": 17, "douhua": 9, "dried-radish-omelette": 2, "drunken-chicken": 17, "duck-blood": 1, "duck-tongue": 5, "eel-noodles": 4, "egg-cake": 5, "egg-drop-soup": 12, "egg-tart": 15, "egg-yolk-pastry": 6, "eggplant-basil": 2, "fish-ball-soup": 15, "fish-soup-rice-noodles": 3, "four-herb-soup": 18, "fried-bun": 5, "fried-chicken-cutlet": 12, "fried-fish-skin": 3, "fried-milk": 2, "fried-mushroom": 1, "fried-noodles": 13, "fried-oyster": 5, "fried-pork-chop": 4, "fried-rice": 17, "fried-rice-noodles": 17, "fried-shrimp-roll": 13, "fried-spring-roll": 16, "fried-squid-basil": 3, "fried-sweet-potato": 2, "fried-tofu": 9, "fruit-tea": 2, "garlic-broccoli": 1, "garlic-clams": 8, "general-tso-chicken": 11, "ginger-duck": 5, "gong-wan-soup": 2, "goose-meat": 6, "grass-jelly": 7, "green-bean-soup": 2, "grilled-corn": 13, "grilled-king-oyster": 1, "grilled-squid": 10, "gua-bao": 17, "hakka-mochi": 5, "hakka-rice-noodles": 12, "hakka-stir-fry": 8, "hot-and-spicy-wonton": 6, "hot-pot-taiwan": 15, "hot-sour-soup": 18, "iron-egg": 2, "kung-pao-chicken": 16, "leek-box": 6, "lei-cha": 6, "lemon-aiyu": 12, "lion-head": 16, "loofah-clams": 1, "lu-wei": 5, "mango-shaved-ice": 11, "mantou": 5, "mapo-tofu": 16, "meatball-soup-fish": 2, "mi-tai-mu": 6, "mian-xian-pig-intestine": 4, "milk-tea": 7, "milkfish-belly-congee": 9, "milkfish-soup": 5, "mixed-noodles-oil": 6, "mongolian-bbq": 2, "moon-cake": 17, "mung-bean-cake": 4, "mutton-hot-pot": 4, "nian-gao": 8, "noodle-soup-meat": 5, "nougat": 3, "oil-tofu-vermicelli": 1, "oolong-tea": 2, "oyster-omelette": 18, "oyster-sauce-lettuce": 1, "oyster-vermicelli": 16, "papaya-milk": 7, "peanut-mochi": 3, "peanut-soup": 1, "pepper-bun": 5, "pepper-steak": 2, "pickled-cucumber": 6, "pineapple-cake": 10, "pineapple-shrimp-balls": 3, "plum-juice": 17, "pork-intestine-stir": 5, "pork-jerky": 11, "pork-knuckle-noodles": 2, "pork-liver-soup": 3, "pork-ribs-herbal-soup": 2, "pork-thick-soup": 6, "potstickers": 17, "pumpkin-rice-noodles": 2, "radish-cake-steamed": 2, "radish-pork-soup": 1, "red-bean-soup": 4, "red-tortoise-cake": 5, "rice-ball-fantuan": 15, "rice-cake-turnip": 14, "rice-noodle-soup": 7, "rice-pudding-wagui": 10, "roast-duck": 9, "rou-yuan": 17, "salt-pepper-shrimp": 11, "salted-chicken": 12, "salty-crispy-chicken": 12, "salty-soy-milk": 8, "sandwich-taiwan": 13, "sausage-sticky-rice": 12, "scallion-bun": 2, "scallion-pancake": 14, "seafood-congee": 6, "seaweed-egg-soup": 1, "seaweed-salad": 4, "sesame-noodles": 3, "sesame-oil-chicken": 2, "shaobing-youtiao": 18, "shaved-ice": 15, "shengjian-bao": 15, "shrimp-fried-rice": 7, "shrimp-roll": 5, "shrimp-wonton": 2, "shuijiao": 12, "smoked-duck": 3, "snow-ice": 10, "spicy-hot-pot": 7, "spring-roll": 8, "squid-thick-soup": 15, "steamed-egg": 13, "steamed-fish": 4, "stewed-pig-trotters": 18, "sticky-rice": 16, "stinky-tofu": 18, "stinky-tofu-hotpot": 2, "stir-fried-bean-sprouts": 3, "stir-fried-cabbage": 4, "stir-fried-water-spinach": 7, "stuffed-tofu": 4, "sugarcane-juice": 8, "sun-cake": 3, "sushi-taiwan": 5, "sweet-potato-balls": 7, "sweet-potato-leaves": 1, "sweet-rice-wine-egg": 16, "sweet-sour-pork": 5, "taiwanese-oden": 17, "tang-yuan": 12, "tanghulu": 13, "taro-balls": 7, "taro-cake": 7, "tea-egg": 5, "tempura-tianbula": 12, "three-cup-chicken": 16, "three-cup-squid": 1, "tofu-pudding-salty": 12, "tomato-egg": 18, "tremella-soup": 1, "twice-cooked-pork": 17, "waffle-taiwan": 11, "wheel-cake": 8, "white-cut-chicken": 22, "winter-melon-tea": 4, "wonton-noodles": 15, "wonton-soup": 19, "xiaolongbao": 15, "youtiao": 18, "zhajiang-noodles": 19, "zongzi": 16}}, "baseline": {"exclusions": {"count": 0, "sha": "e3b0c44298fc"}, "models": {"Chinese-CLIP ViT-B/16（文字維持繁體）": {"date": "2026-12-25", "known": 175, "unknown": 90, "index_photos": 1035, "Top-1": 0.4685714285714286, "Top-5": 0.7428571428571429, "MRR": 0.5792677798392084, "threshold": 0.72, "誤拒率": 0.045714285714285714, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.11428571428571428, "未知拒答率（加候選）": 0.5777777777777777, "t10": 0.7694770812988281, "t10_labels": 0.7156765987536658}, "OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器": {"date": "2026-12-25", "known": 175, "unknown": 90, "index_photos": 1035, "Top-1": 0.3314285714285714, "Top-5": 0.5714285714285714, "MRR": 0.4424831993403425, "threshold": 0.8, "誤拒率": 0.18857142857142858, "未知拒答率": 0.3888888888888889, "誤拒率（加候選）": 0.41714285714285715, "未知拒答率（加候選）": 0.6222222222222222, "t10": 0.7781514883041382, "t10_labels": null}}, "photos": {"aiyu-jelly": 5, "almond-tofu": 5, "baozi": 5, "barbecue-skewers": 5, "bean-curd-roll": 5, "beef-noodles": 11, "beef-rice-bowl": 5, "beef-roll": 5, "beef-soup-tainan": 5, "beef-stir-fry-satay": 5, "bitter-melon-egg": 5, "bitter-melon-soup": 1, "braised-beef-tendon": 0, "braised-chicken": 5, "braised-fish": 5, "braised-pork-belly": 5, "braised-pork-rice": 11, "braised-tofu": 3, "bubble-tea": 11, "buddha-jumps": 5, "burning-grass-jelly": 5, "cabbage-roll": 5, "caozai-guo": 5, "century-egg-congee": 5, "century-egg-tofu": 5, "chiayi-turkey-rice": 5, "chicken-feet": 5, "chicken-leg-rice": 5, "chicken-rice-hainan": 5, "clam-soup": 5, "coffin-bread": 5, "cold-noodles": 5, "cold-tofu": 1, "congee-sweet-potato": 4, "corn-soup": 5, "cotton-candy": 1, "curry-rice": 5, "dan-bing": 10, "dan-dan-noodles": 5, "danzai-noodles": 10, "dongpo-pork": 5, "douhua": 5, "dried-radish-omelette": 2, "drunken-chicken": 5, "duck-blood": 5, "duck-tongue": 5, "eel-noodles": 5, "egg-cake": 5, "egg-drop-soup": 5, "egg-tart": 5, "egg-yolk-pastry": 5, "eggplant-basil": 5, "fish-ball-soup": 5, "fish-soup-rice-noodles": 5, "four-herb-soup": 10, "fried-bun": 5, "fried-chicken-cutlet": 10, "fried-fish-skin": 5, "fried-milk": 5, "fried-mushroom": 5, "fried-noodles": 4, "fried-oyster": 5, "fried-pork-chop": 5, "fried-rice": 10, "fried-rice-noodles": 5, "fried-shrimp-roll": 5, "fried-spring-roll": 10, "fried-squid-basil": 5, "fried-sweet-potato": 5, "fried-tofu": 5, "fruit-tea": 5, "garlic-broccoli": 5, "garlic-clams": 5, "general-tso-chicken": 5, "ginger-duck": 5, "gong-wan-soup": 5, "goose-meat": 5, "grass-jelly": 5, "green-bean-soup": 1, "grilled-corn": 1, "grilled-king-oyster": 0, "grilled-squid": 5, "gua-bao": 11, "hakka-mochi": 5, "hakka-rice-noodles": 5, "hakka-stir-fry": 5, "hot-and-spicy-wonton": 5, "hot-pot-taiwan": 5, "hot-sour-soup": 10, "iron-egg": 5, "kung-pao-chicken": 5, "leek-box": 1, "lei-cha": 5, "lemon-aiyu": 5, "lion-head": 5, "loofah-clams": 0, "lu-wei": 5, "mango-shaved-ice": 5, "mantou": 5, "mapo-tofu": 5, "meatball-soup-fish": 3, "mi-tai-mu": 5, "mian-xian-pig-intestine": 5, "milk-tea": 5, "milkfish-belly-congee": 5, "milkfish-soup": 2, "mixed-noodles-oil": 4, "mongolian-bbq": 5, "moon-cake": 5, "mung-bean-cake": 5, "mutton-hot-pot": 1, "nian-gao": 5, "noodle-soup-meat": 5, "nougat": 5, "oil-tofu-vermicelli": 5, "oolong-tea": 5, "oyster-omelette": 11, "oyster-sauce-lettuce": 5, "oyster-vermicelli": 10, "papaya-milk": 10, "peanut-mochi": 5, "peanut-soup": 0, "pepper-bun": 1, "pepper-steak": 0, "pickled-cucumber": 1, "pineapple-cake": 1, "pineapple-shrimp-balls": 2, "plum-juice": 1, "pork-intestine-stir": 0, "pork-jerky": 5, "pork-knuckle-noodles": 0, "pork-liver-soup": 5, "pork-ribs-herbal-soup": 4, "pork-thick-soup": 5, "potstickers": 10, "pumpkin-rice-noodles": 5, "radish-cake-steamed": 1, "radish-pork-soup": 0, "red-bean-soup": 5, "red-tortoise-cake": 1, "rice-ball-fantuan": 5, "rice-cake-turnip": 10, "rice-noodle-soup": 10, "rice-pudding-wagui": 10, "roast-duck": 10, "rou-yuan": 10, "salt-pepper-shrimp": 0, "salted-chicken": 10, "salty-crispy-chicken": 10, "salty-soy-milk": 1, "sandwich-taiwan": 1, "sausage-sticky-rice": 10, "scallion-bun": 4, "scallion-pancake": 10, "seafood-congee": 4, "seaweed-egg-soup": 5, "seaweed-salad": 3, "sesame-noodles": 5, "sesame-oil-chicken": 4, "shaobing-youtiao": 11, "shaved-ice": 5, "shengjian-bao": 11, "shrimp-fried-rice": 5, "shrimp-roll": 1, "shrimp-wonton": 4, "shuijiao": 11, "smoked-duck": 4, "snow-ice": 5, "spicy-hot-pot": 11, "spring-roll": 10, "squid-thick-soup": 10, "steamed-egg": 1, "steamed-fish": 5, "stewed-pig-trotters": 5, "sticky-rice": 2, "stinky-tofu": 11, "stinky-tofu-hotpot": 2, "stir-fried-bean-sprouts": 2, "stir-fried-cabbage": 5, "stir-fried-water-spinach": 5, "stuffed-tofu": 1, "sugarcane-juice": 1, "sun-cake": 5, "sushi-taiwan": 1, "sweet-potato-balls": 5, "sweet-potato-leaves": 4, "sweet-rice-wine-egg": 0, "sweet-sour-pork": 5, "taiwanese-oden": 1, "tang-yuan": 1, "tanghulu": 11, "taro-balls": 5, "taro-cake": 5, "tea-egg": 5, "tempura-tianbula": 10, "three-cup-chicken": 2, "three-cup-squid": 0, "tofu-pudding-salty": 0, "tomato-egg": 5, "tremella-soup": 0, "twice-cooked-pork": 5, "waffle-taiwan": 10, "wheel-cake": 10, "white-cut-chicken": 1, "winter-melon-tea": 5, "wonton-noodles": 5, "wonton-soup": 5, "xiaolongbao": 1, "youtiao": 5, "zhajiang-noodles": 1, "zongzi": 1}}} -->
