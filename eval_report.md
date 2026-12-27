# 檢索評估報告

產生日期：2026-12-27。指令：`py evaluate.py --sweep --chat --plate --report eval_report.md`。預設模型（config.json）：chinese-clip-mix。所有模型都只用預訓練權重，沒有 fine-tune。

測試資料：eval_photos/ 已知料理 112 張（35 道菜，其中 own_ 0 張）、未知食物 90 張；文字與圖文查詢 52 句（eval_queries.json）。

## 模型：Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）

### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）

| 實驗 | 查詢數 | Top-1 | Top-3 | Top-5 | P@1 | MRR | nDCG@3 | 誤拒率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 圖片→食譜｜eval_photos 全部獨立照片 | 112 | 0.821 | 0.955 | 0.982 | 0.821 | 0.892 | 0.902 | 0.000 | 2603 ms |
| 圖片→食譜｜tw-dataset-2024 測試照片 | 86 | 0.779 | 0.942 | 0.977 | 0.779 | 0.865 | 0.877 | 0.000 | 2644 ms |
| 圖片→食譜｜food101 測試照片 | 26 | 0.962 | 1.000 | 1.000 | 0.962 | 0.981 | 0.986 | 0.000 | 2467 ms |

誤拒率：自己資料庫有的菜，最高相似度低於門檻 0.7 而回答「無法確定」的比例。
這些照片的標籤都逐張看過；標籤錯誤的列在 data/eval_labels.txt，已改標或不使用。
照片搜尋只列出夠像的菜：標籤經人工確認的 112 張平均列出 5.0 道，正確的菜在清單裡的比例 0.991。
目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。

### 未知食物拒答率

| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |
| --- | ---: | ---: | ---: | ---: |
| eval_photos/_unknown/ | 90 | 0.7 | 0.011 | 2519 ms |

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
- food101-french_fries-13735.webp → fried-sweet-potato（0.784）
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
| 文字→食譜｜只用 CLIP 向量 | 39 | 0.846 | 0.949 | 1.000 | 0.846 | 0.902 | 0.904 | — | 173 ms |
| 文字→食譜｜＋菜名／食材加分 | 39 | 0.974 | 0.974 | 1.000 | 0.974 | 0.981 | 0.974 | — | 93 ms |
| 文字→食譜｜＋條件篩選（完整系統） | 39 | 0.974 | 1.000 | 1.000 | 0.974 | 0.987 | 0.991 | — | 93 ms |
| 文字→照片｜完整系統 | 11 | 0.909 | 1.000 | 1.000 | 0.909 | 0.955 | 0.966 | — | 107 ms |
| 圖文→食譜｜只看文字 | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 2391 ms |
| 圖文→食譜｜只看圖片 | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 2396 ms |
| 圖文→食譜｜圖文相加（完整系統） | 2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | — | 2390 ms |
| 照片＋兩種食材｜只看文字 | 112 | 0.777 | 0.946 | 0.955 | 0.777 | 0.865 | 0.879 | — | — |
| 照片＋兩種食材｜只看圖片 | 112 | 0.946 | 0.991 | 1.000 | 0.946 | 0.971 | 0.975 | — | — |
| 照片＋兩種食材｜名次相加（RRF） | 112 | 0.964 | 0.991 | 1.000 | 0.964 | 0.977 | 0.979 | — | — |
| 照片＋兩種食材｜分數相加（完整系統） | 112 | 0.982 | 0.991 | 1.000 | 0.982 | 0.988 | 0.988 | — | — |
| 照片＋一種食材｜只看文字 | 112 | 0.500 | 0.696 | 0.804 | 0.500 | 0.617 | 0.612 | — | — |
| 照片＋一種食材｜只看圖片 | 112 | 0.929 | 0.991 | 1.000 | 0.929 | 0.962 | 0.968 | — | — |
| 照片＋一種食材｜名次相加（RRF） | 112 | 0.920 | 0.991 | 1.000 | 0.920 | 0.952 | 0.960 | — | — |
| 照片＋一種食材｜分數相加（完整系統） | 112 | 0.955 | 0.991 | 1.000 | 0.955 | 0.975 | 0.978 | — | — |
| 照片＋外觀｜只看文字 | 112 | 0.304 | 0.500 | 0.571 | 0.304 | 0.424 | 0.422 | — | — |
| 照片＋外觀｜只看圖片 | 112 | 0.830 | 0.964 | 0.982 | 0.830 | 0.900 | 0.913 | — | — |
| 照片＋外觀｜名次相加（RRF） | 112 | 0.679 | 0.893 | 0.982 | 0.679 | 0.800 | 0.807 | — | — |
| 照片＋外觀｜分數相加（完整系統） | 112 | 0.866 | 0.964 | 0.991 | 0.866 | 0.919 | 0.927 | — | — |
| sanity check｜資料增強（原照片在索引裡） | 197 | 0.964 | 0.995 | 0.995 | 0.964 | 0.979 | 0.983 | 0.000 | 2231 ms |

sanity check 用索引裡照片的變形版本當查詢（每道菜一張），只確認變形後仍找得到，不代表對新照片的準確率。

第一名沒有命中的查詢（最多列 40 筆）：

- 圖片→食譜｜eval_photos 全部獨立照片：braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → ['braised-pork-belly', 'braised-pork-rice', 'stewed-pig-trotters']
- 圖片→食譜｜eval_photos 全部獨立照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'zhajiang-noodles', 'danzai-noodles']
- 圖片→食譜｜eval_photos 全部獨立照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['gong-wan-soup', 'pork-thick-soup', 'fish-ball-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-rice/food101-fried_rice-04444.webp → ['braised-pork-rice', 'fried-rice', 'sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → ['shrimp-roll', 'fried-spring-roll', 'bean-curd-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：fried-spring-roll/tw-dataset-2024-炸春捲-26.webp → ['shrimp-roll', 'fried-spring-roll', 'sausage-sticky-rice']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'baozi', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：gua-bao/tw-dataset-2024-割包-41.webp → ['baozi', 'fried-bun', 'scallion-bun']
- 圖片→食譜｜eval_photos 全部獨立照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-43.webp → ['mian-xian-pig-intestine', 'oyster-vermicelli', 'squid-thick-soup']
- 圖片→食譜｜eval_photos 全部獨立照片：rice-pudding-wagui/tw-dataset-2024-碗粿-39.webp → ['rou-yuan', 'rice-ball-fantuan', 'rice-pudding-wagui']
- 圖片→食譜｜eval_photos 全部獨立照片：rou-yuan/tw-dataset-2024-肉圓-38.webp → ['baozi', 'rou-yuan', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：salted-chicken/tw-dataset-2024-鹽水雞-18.webp → ['drunken-chicken', 'white-cut-chicken', 'sesame-oil-chicken']
- 圖片→食譜｜eval_photos 全部獨立照片：scallion-pancake/tw-dataset-2024-蔥油餅-42.webp → ['dan-bing', 'scallion-pancake', 'spring-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：scallion-pancake/tw-dataset-2024-蔥油餅-48.webp → ['shaobing-youtiao', 'scallion-pancake', 'dan-bing']
- 圖片→食譜｜eval_photos 全部獨立照片：shaobing-youtiao/tw-dataset-2024-燒餅油條-45.webp → ['pepper-bun', 'shaobing-youtiao', 'beef-roll']
- 圖片→食譜｜eval_photos 全部獨立照片：shengjian-bao/tw-dataset-2024-生煎包-48.webp → ['fried-bun', 'shengjian-bao', 'gua-bao']
- 圖片→食譜｜eval_photos 全部獨立照片：squid-thick-soup/tw-dataset-2024-花枝羹-19.webp → ['douhua', 'lemon-aiyu', 'aiyu-jelly']
- 圖片→食譜｜eval_photos 全部獨立照片：stinky-tofu/tw-dataset-2024-臭豆腐-44.webp → ['fried-tofu', 'stinky-tofu', 'tofu-pudding-salty']
- 圖片→食譜｜eval_photos 全部獨立照片：tempura-tianbula/tw-dataset-2024-甜不辣-4.webp → ['fried-oyster', 'stinky-tofu', 'fried-tofu']
- 圖片→食譜｜eval_photos 全部獨立照片：tempura-tianbula/tw-dataset-2024-甜不辣-5.webp → ['rou-yuan', 'tempura-tianbula', 'rice-pudding-wagui']
- 圖片→食譜｜tw-dataset-2024 測試照片：braised-pork-rice/tw-dataset-2024-魯肉飯-3.webp → ['braised-pork-belly', 'braised-pork-rice', 'stewed-pig-trotters']
- 圖片→食譜｜tw-dataset-2024 測試照片：danzai-noodles/tw-dataset-2024-擔仔麵-14.webp → ['dan-dan-noodles', 'zhajiang-noodles', 'danzai-noodles']
- 圖片→食譜｜tw-dataset-2024 測試照片：four-herb-soup/tw-dataset-2024-四神湯-16.webp → ['gong-wan-soup', 'pork-thick-soup', 'fish-ball-soup']
- 圖片→食譜｜tw-dataset-2024 測試照片：fried-spring-roll/tw-dataset-2024-炸春捲-24.webp → ['shrimp-roll', 'fried-spring-roll', 'bean-curd-roll']
- 圖片→食譜｜tw-dataset-2024 測試照片：fried-spring-roll/tw-dataset-2024-炸春捲-26.webp → ['shrimp-roll', 'fried-spring-roll', 'sausage-sticky-rice']
- 圖片→食譜｜tw-dataset-2024 測試照片：gua-bao/tw-dataset-2024-刈包-25.webp → ['mantou', 'baozi', 'gua-bao']
- 圖片→食譜｜tw-dataset-2024 測試照片：gua-bao/tw-dataset-2024-割包-41.webp → ['baozi', 'fried-bun', 'scallion-bun']
- 圖片→食譜｜tw-dataset-2024 測試照片：oyster-vermicelli/tw-dataset-2024-蚵仔麵線-43.webp → ['mian-xian-pig-intestine', 'oyster-vermicelli', 'squid-thick-soup']
- 圖片→食譜｜tw-dataset-2024 測試照片：rice-pudding-wagui/tw-dataset-2024-碗粿-39.webp → ['rou-yuan', 'rice-ball-fantuan', 'rice-pudding-wagui']
- 圖片→食譜｜tw-dataset-2024 測試照片：rou-yuan/tw-dataset-2024-肉圓-38.webp → ['baozi', 'rou-yuan', 'gua-bao']
- 圖片→食譜｜tw-dataset-2024 測試照片：salted-chicken/tw-dataset-2024-鹽水雞-18.webp → ['drunken-chicken', 'white-cut-chicken', 'sesame-oil-chicken']
- 圖片→食譜｜tw-dataset-2024 測試照片：scallion-pancake/tw-dataset-2024-蔥油餅-42.webp → ['dan-bing', 'scallion-pancake', 'spring-roll']
- 圖片→食譜｜tw-dataset-2024 測試照片：scallion-pancake/tw-dataset-2024-蔥油餅-48.webp → ['shaobing-youtiao', 'scallion-pancake', 'dan-bing']
- 圖片→食譜｜tw-dataset-2024 測試照片：shaobing-youtiao/tw-dataset-2024-燒餅油條-45.webp → ['pepper-bun', 'shaobing-youtiao', 'beef-roll']
- 圖片→食譜｜tw-dataset-2024 測試照片：shengjian-bao/tw-dataset-2024-生煎包-48.webp → ['fried-bun', 'shengjian-bao', 'gua-bao']
- 圖片→食譜｜tw-dataset-2024 測試照片：squid-thick-soup/tw-dataset-2024-花枝羹-19.webp → ['douhua', 'lemon-aiyu', 'aiyu-jelly']
- 圖片→食譜｜tw-dataset-2024 測試照片：stinky-tofu/tw-dataset-2024-臭豆腐-44.webp → ['fried-tofu', 'stinky-tofu', 'tofu-pudding-salty']
- 圖片→食譜｜tw-dataset-2024 測試照片：tempura-tianbula/tw-dataset-2024-甜不辣-4.webp → ['fried-oyster', 'stinky-tofu', 'fried-tofu']
- 圖片→食譜｜tw-dataset-2024 測試照片：tempura-tianbula/tw-dataset-2024-甜不辣-5.webp → ['rou-yuan', 'tempura-tianbula', 'rice-pudding-wagui']
- 圖片→食譜｜food101 測試照片：fried-rice/food101-fried_rice-04444.webp → ['braised-pork-rice', 'fried-rice', 'sticky-rice']
- …另有 16 筆

## 手機照片的常見狀況（Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體））

> 這一節是 2026-12-26 測的：當時有 211 道菜、1,796 張索引照片、107 張標籤正確的測試照片。其他章節是現在的 197 道菜。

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

data/search_queries.json 共 223 句，每一句都列出所有符合的菜。「調整用」99 句用來決定 retrieval.py 的加分，「只拿來測試」124 句沒有拿來決定加分的數值，看後者才準。句子和答案都是為這個專案寫的，沒有請外部使用者判定，和真實使用者的問法可能不同。

P@1：第一名就符合；P@5：前五名裡找到的正確菜色比例（分母是正確菜色數，最多 5）；MRR：第一個正確答案名次的倒數。

| 設定 | 句子 | 句數 | P@1 | P@5 | MRR |
| --- | --- | ---: | ---: | ---: | ---: |
| 只用 CLIP 向量 | 調整用・描述一道菜 | 51 | 0.804 | 0.892 | 0.851 |
| 只用 CLIP 向量 | 只拿來測試・描述一道菜 | 85 | 0.776 | 0.947 | 0.855 |
| 只用 CLIP 向量 | 調整用・多個條件、多個答案 | 48 | 0.875 | 0.781 | 0.922 |
| 只用 CLIP 向量 | 只拿來測試・多個條件、多個答案 | 39 | 0.821 | 0.776 | 0.892 |
| ＋文字模型 | 調整用・描述一道菜 | 51 | 0.784 | 0.912 | 0.841 |
| ＋文字模型 | 只拿來測試・描述一道菜 | 85 | 0.835 | 0.941 | 0.888 |
| ＋文字模型 | 調整用・多個條件、多個答案 | 48 | 0.958 | 0.854 | 0.971 |
| ＋文字模型 | 只拿來測試・多個條件、多個答案 | 39 | 0.897 | 0.848 | 0.932 |
| ＋菜名、食材、做法與口感 | 調整用・描述一道菜 | 51 | 0.843 | 1.000 | 0.907 |
| ＋菜名、食材、做法與口感 | 只拿來測試・描述一道菜 | 85 | 0.918 | 0.976 | 0.948 |
| ＋菜名、食材、做法與口感 | 調整用・多個條件、多個答案 | 48 | 0.979 | 0.896 | 0.990 |
| ＋菜名、食材、做法與口感 | 只拿來測試・多個條件、多個答案 | 39 | 0.949 | 0.874 | 0.964 |
| ＋條件篩選（完整系統） | 調整用・描述一道菜 | 51 | 0.843 | 1.000 | 0.909 |
| ＋條件篩選（完整系統） | 只拿來測試・描述一道菜 | 85 | 0.929 | 0.976 | 0.952 |
| ＋條件篩選（完整系統） | 調整用・多個條件、多個答案 | 48 | 0.979 | 0.954 | 0.990 |
| ＋條件篩選（完整系統） | 只拿來測試・多個條件、多個答案 | 39 | 1.000 | 0.935 | 1.000 |

### 搜尋結果清單（完整系統）

頁面只列出夠相符的菜（retrieval.py 的 FIT_SHOWN，至少 3 道、最多 12 道），和每次都列滿 12 道比較。清單準確率：列出的菜裡真的符合的比例；找到比例：符合的菜（最多算 12 道）有列出來的比例。

| 句子 | 平均列出 | 清單準確率 | 找到比例 | 列滿 12 道的準確率 | 列滿 12 道的找到比例 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 調整用・描述一道菜 | 4.1 道 | 0.312 | 0.990 | 0.090 | 1.000 |
| 只拿來測試・描述一道菜 | 4.1 道 | 0.338 | 0.988 | 0.097 | 1.000 |
| 調整用・多個條件、多個答案 | 9.0 道 | 0.885 | 0.868 | 0.722 | 0.925 |
| 只拿來測試・多個條件、多個答案 | 7.3 道 | 0.860 | 0.742 | 0.673 | 0.916 |

「只拿來測試」裡第一名不符合的句子：

- steamed bun with braised pork belly and peanut powder → ['braised-pork-belly', 'scallion-bun', 'baozi']
- crispy fried chicken bites with basil → ['fried-oyster', 'fried-chicken-cutlet', 'salty-crispy-chicken']
- thin noodles with oysters in thick soup → ['noodle-soup-meat', 'rice-noodle-soup', 'fish-soup-rice-noodles']
- fresh spring roll with peanut powder and vegetables, not fried → ['fried-spring-roll', 'cabbage-roll', 'spring-roll']
- grilled sausage wrapped in sticky rice → ['sticky-rice', 'sausage-sticky-rice', 'grilled-squid']
- 白色軟軟的豆製甜點加糖水 → ['almond-tofu', 'douhua', 'grass-jelly']

## 未收錄類別候選（zero-shot 拒答）加入前後：Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）

候選文字：資料庫 197 道菜和 290 種資料庫沒有的食物，各一句「一張某某的照片」。照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。
測試照片：已知料理 112 張；未知食物 90 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，所以這一欄偏樂觀）；未列入候選的未知食物 60 張（Food-101 另外 20 類，例如披薩、漢堡，候選名單裡沒有）。

| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 加入前（只用門檻，config.json） | 0.700 | 0.821 | 0.000 | 0.821 | 0.011 | 0.000 |
| 加入後（門檻＋候選，config.json） | 0.700 | 0.795 | 0.036 | 0.824 | 0.600 | 0.700 |
| 加入前（只用門檻，誤拒約 10%） | 0.834 | 0.732 | 0.107 | 0.820 | 0.467 | 0.850 |
| 加入後（門檻＋候選，誤拒合計約 10%） | 0.822 | 0.732 | 0.107 | 0.820 | 0.722 | 0.900 |

- 未知食物（30 類）被候選認出 53／90 張，其中類別也說對 36 張。
- 未列入候選的未知食物被認成某個候選類別 42／60 張（說成另一種外國食物，但一樣不會硬配成台灣菜）。
- 已知料理被候選誤認成資料庫沒有的食物 4／112 張。
  最常誤認成：牛肉燒餅 1 張、雞蛋仔 1 張、美式鬆餅 1 張、銅鑼燒 1 張。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 min_share。

已知料理被誤認的照片（最多列 40 張）：

- shaobing-youtiao/tw-dataset-2024-燒餅油條-45.webp → 看起來像 牛肉燒餅（照片比對第一名 pepper-bun，相似度 0.850）
- waffle-taiwan/food101-waffles-15430.webp → 看起來像 雞蛋仔（照片比對第一名 waffle-taiwan，相似度 0.878）
- waffle-taiwan/food101-waffles-15458.webp → 看起來像 美式鬆餅（照片比對第一名 waffle-taiwan，相似度 0.885）
- wheel-cake/tw-dataset-2024-紅豆餅-1.webp → 看起來像 銅鑼燒（照片比對第一名 wheel-cake，相似度 0.827）

## 便當和餐盤：切出每樣菜（plates.py）

data/plate_photos.json 的 45 張便當照片（Wikimedia Commons，作者和授權列在檔案裡），每一塊是什麼菜、每張有哪些菜都是人工看照片標的。數值只用「調整用」的照片決定，但 2026-12-27 決定要不要換成新做法時看過全部 45 張；算分數時不和同一位攝影者的照片比對。SAM 2.1 和 Chinese-CLIP 都只用預訓練權重。

| 照片 | 張數 | 菜的區塊認對 | 背景當成菜 | 列出的菜正確 | 照片裡的菜有找到 | 總熱量平均誤差 | 誤差 25% 以內的照片 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 調整用 | 23 | 0.654 | 0.029 | 0.766 | 0.726 | 0.130 | 0.826 |
| 只拿來測試 | 22 | 0.673 | 0.000 | 0.756 | 0.685 | 0.164 | 0.818 |

總熱量誤差只算認錯或漏掉菜造成的差（兩邊都用每樣菜的標準份量）。照片沒有秤重資料，份量大小的誤差無法評估，實際誤差會更大。標準份量下的總熱量平均調整用高估 0.9%、只拿來測試高估 3.8%。

自動判斷是不是便當：只拿來測試的 22 張便當漏掉 1 張（全部 45 張漏掉 2 張）；1782 張單道菜的照片有 11 張（0.6%）被當成便當（左宗棠雞 3、滷雞腿 2、雞腿飯 2、滷五花肉 1、滷味 1、夜市牛排 1、鹹水雞 1），沒有用來調整的 112 張測試照片（標籤經人工確認）有 1 張。判斷錯時，聊天頁可以改按「便當：每樣菜分開算」，或回「這是一道菜」。

### 只拿來測試的照片

| 照片 | 認對 | 認錯或多出 | 漏掉 |
| --- | --- | --- | --- |
| 2015 THSR Bneto 02 | 白飯、玉米粒、炒高麗菜、炒冬粉 | 排骨、地瓜 | 炒肉片、紅蘿蔔、四季豆 |
| Lunch box of Taiwan High Speed Rail | 地瓜、小黃瓜、四季豆、白飯、南瓜、炒青菜 | 炒高麗菜、焢肉、排骨、筍絲、香腸 | 番茄、滷白蘿蔔、毛豆、木耳、炒肉片 |
| A Chihshang Boxed Meal by the Chuan Mei Hang Restaurant at Chihshang, Taitung 20190816 01 | 滷蛋、香腸、肉燥、炒肉片、炒高麗菜、白飯 | 炒洋蔥、排骨 | 炸雞塊 |
| Taitung Chishang WU-TAU boxed meal | 排骨、炒高麗菜、白飯 | － | 滷蛋、火腿片、黃蘿蔔 |
| Fenchihu Station Ekiben02 | 排骨、炒青菜、黃蘿蔔、白飯 | 滷蛋、炒高麗菜、炒洋蔥 | 筍絲、酸菜（雪菜）、菇類 |
| Fenchihu Station Ekiben06 | 紅色醃蘿蔔絲、排骨、滷蛋、黃蘿蔔、四季豆、白飯 | 小黃瓜、筍絲、玉米粒 | 炒高麗菜 |
| Fenchihu Station Ekiben08 | 紅色醃蘿蔔絲、四季豆、筍絲、滷雞腿、白飯 | 炒洋蔥、火腿片 | 排骨、滷蛋、炒高麗菜 |
| Fengqihu Lunchbox | 紅色醃蘿蔔絲、排骨、炸雞腿、炒青菜、滷蛋、白飯 | － | － |
| 奮起湖便當 (7234648990) | 排骨、滷雞腿、滷蛋、白飯 | － | － |
| Fulong Bento 2007-07-10 | 滷蛋、酸菜（雪菜）、焢肉、炒高麗菜、炒肉片、白飯 | 炒洋蔥、排骨 | 香腸、甜不辣（魚漿片） |
| Fulong Station Ekiben 02 | 滷蛋、炒青菜、酸菜（雪菜）、焢肉、炒高麗菜、白飯 | 排骨 | 香腸、甜不辣（魚漿片） |
| TRA Bento IMG 1075 (8475618327) | 排骨、滷蛋、白飯 | 筍絲 | 炒青菜、三色蔬菜 |
| TRA Bento pork ribs rice from Xizhi inside 20130316 | 滷蛋、排骨、炒青菜、白飯 | － | 滷豆干、甜不辣（魚漿片） |
| TRA Pork Ribs Rice Bento (Taichung) 02 | 滷蛋、白飯、青花菜、排骨、黃蘿蔔 | 炒洋蔥 | 炒高麗菜 |
| TRA Taipei Railways Restaurant pork ribs rice box 20120826 | 排骨、滷蛋、白飯、炒青菜 | － | 三色蔬菜 |
| 台鐵便當 (6926230169) | 滷蛋、排骨、白飯、炒青菜、火腿片 | － | 滷豆皮、甜不辣（魚漿片） |
| 福井食堂鐵路便當鐵路排骨飯 | 附湯、白飯、炒高麗菜、排骨、紅蘿蔔炒蛋 | 滷蛋 | 炒肉片、肉丸子 |
| Food (28528392220) | 白飯、排骨、炒青菜、炒高麗菜、滷雞腿 | 附湯、青花菜 | 海帶 |
| Jiangshao Dapai cold-chain set meal by HTLF on G14 (20260928143122) | 白飯、排骨 | 炒高麗菜 | 三色蔬菜、三色蔬菜 |
| Pork chop rice by HTLF on G14 (20260108125101) | 白飯 | 排骨 | 番茄炒蛋、菇類、煎鯖魚 |
| Pork chops served with rice | 排骨、白飯、四季豆 | － | － |
| Porkjf4181 11 | 排骨、白飯、小黃瓜 | 四季豆、炒高麗菜、酸菜（雪菜）、筍絲 | － |

## 「無法確定」門檻掃描：Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）

已知料理 112 張、未知食物 90 張。答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。

| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | 加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.771 | 0.795 | 0.027 | 0.817 | 0.078 | 0.768 | 0.062 | 0.622 |
| 0.782 | 0.786 | 0.036 | 0.815 | 0.089 | 0.759 | 0.071 | 0.633 |
| 0.792 | 0.786 | 0.036 | 0.815 | 0.133 | 0.759 | 0.071 | 0.633 |
| 0.803 | 0.777 | 0.045 | 0.813 | 0.167 | 0.750 | 0.080 | 0.656 |
| 0.813 | 0.768 | 0.062 | 0.819 | 0.267 | 0.741 | 0.098 | 0.678 |
| 0.822 ◆ | 0.759 | 0.071 | 0.817 | 0.344 | 0.732 | 0.107 | 0.722 |
| 0.824 | 0.759 | 0.080 | 0.825 | 0.356 | 0.732 | 0.116 | 0.733 |
| 0.834 ◀ | 0.741 | 0.098 | 0.822 | 0.467 | 0.723 | 0.125 | 0.778 |
| 0.845 | 0.723 | 0.143 | 0.844 | 0.633 | 0.705 | 0.170 | 0.822 |
| 0.855 | 0.696 | 0.196 | 0.867 | 0.789 | 0.679 | 0.214 | 0.856 |
| 0.865 | 0.634 | 0.277 | 0.877 | 0.844 | 0.616 | 0.295 | 0.889 |
| 0.876 | 0.571 | 0.375 | 0.914 | 0.922 | 0.554 | 0.393 | 0.922 |
| 0.886 | 0.438 | 0.527 | 0.925 | 0.956 | 0.438 | 0.527 | 0.956 |
| 0.897 | 0.312 | 0.679 | 0.972 | 0.978 | 0.312 | 0.679 | 0.978 |
| 0.907 | 0.188 | 0.804 | 0.955 | 0.989 | 0.188 | 0.804 | 0.989 |
| 0.918 | 0.089 | 0.911 | 1.000 | 1.000 | 0.089 | 0.911 | 1.000 |

◀ 只用門檻、已知料理誤拒率約 10% 的門檻：0.834（目前 config.json：0.7）。
◆ 門檻加上未收錄類別候選、已知料理誤拒率合計約 10% 的門檻：0.822。
兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。

## 模型比較（同一份測試集）

> 這一節是 2026-12-26 測的：當時有 211 道菜、1,796 張索引照片、175 張測試照片（其中 68 張標籤錯誤，所以分數偏低）。其他章節是現在的 197 道菜。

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

> 這一節是 2026-12-26 測的：當時有 211 道菜、1,796 張索引照片、107 張標籤正確的測試照片。其他章節是現在的 197 道菜。

- 圖片 Top-1（標籤經人工確認正確的測試照片）：chinese-clip-mix 0.813、openai-clip 0.477、chinese-clip 0.654、chinese-clip-large 0.785。
- 圖片 Top-3（標籤經人工確認正確的測試照片）：chinese-clip-mix 0.953、openai-clip 0.692、chinese-clip 0.869、chinese-clip-large 0.963。
- 文字→食譜 P@1（完整系統）：chinese-clip-mix 0.974、openai-clip 0.949、chinese-clip 0.974、chinese-clip-large 0.949。
- 誤拒約 10% 時的未知食物拒答率：chinese-clip-mix 0.600、openai-clip 0.033、chinese-clip 0.511、chinese-clip-large 0.578。
- Chinese-CLIP ViT-B/16 的文字用繁體 0.974、轉簡體 0.974（文字→食譜 P@1，完整系統；目前 config.json 的 chinese_clip_simplified 是 false）。
- 四項裡最好或和最好差不到 0.01 的項數：chinese-clip-mix 4、openai-clip 0、chinese-clip 1、chinese-clip-large 1。建議維持 config.json 目前的 "chinese-clip-mix"。

## 排除標錯照片前後的比較

這次排除 155 張照片（data/photo_exclude.txt），排除的照片從索引和測試集都拿掉，再從同一道菜的其他照片補足。

排除前：174 張排除；排除後：155 張排除。兩次的測試照片不完全相同（排除的照片換成同一道菜的其他照片），差異也包含期間新增的 Wikimedia 照片。

| 模型 | | 索引照片 | 已知測試照片 | 未知測試照片 | 照片 Top-1 | Top-5 | MRR | 門檻 | 已知料理誤拒率 | 未知食物拒答率 | 誤拒約 10% 的門檻 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體） | 排除前 2026-12-26 | 1796 | 175 | 90 | 0.594 | 0.789 | 0.676 | 0.7 | 0.120 | 0.600 | 0.732 |
| Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體） | 排除後 2026-12-27 | 1782 | 112 | 90 | 0.821 | 0.982 | 0.892 | 0.7 | 0.036 | 0.600 | 0.834 |

已知料理誤拒率與未知食物拒答率是 config.json 的門檻加上未收錄類別候選的結果。

這次的測試照片也換成標籤正確的 112 張（之前 175 張裡有 68 張標籤錯誤），所以分數上升主要來自測試照片，不是模型變準。

## 聊天意圖判斷（規則，不用模型）

測試句 48 句（含 18 句追問），意圖正確 48 句，正確率 1.000；條件正確 41／41 句。

<!-- eval-summary {"current": {"exclusions": {"count": 155, "sha": "4de8d04c0665"}, "models": {"Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）": {"date": "2026-12-27", "known": 112, "unknown": 90, "index_photos": 1782, "Top-1": 0.8214285714285714, "Top-5": 0.9821428571428571, "MRR": 0.8916666666666667, "threshold": 0.7, "誤拒率": 0.0, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.03571428571428571, "未知拒答率（加候選）": 0.6, "t10": 0.8342606127262115, "t10_labels": 0.8216992179552715}}, "photos": {"aiyu-jelly": 15, "almond-tofu": 16, "baozi": 14, "barbecue-skewers": 14, "bean-curd-roll": 18, "beef-noodles": 18, "beef-rice-bowl": 3, "beef-roll": 4, "beef-soup-tainan": 4, "beef-stir-fry-satay": 2, "bitter-melon-egg": 3, "braised-beef-tendon": 3, "braised-chicken": 2, "braised-fish": 3, "braised-pork-belly": 17, "braised-pork-rice": 15, "braised-tofu": 2, "bubble-tea": 17, "buddha-jumps": 5, "burning-grass-jelly": 3, "cabbage-roll": 15, "caozai-guo": 2, "century-egg-congee": 10, "century-egg-tofu": 8, "chiayi-turkey-rice": 7, "chicken-feet": 19, "chicken-leg-rice": 2, "chicken-rice-hainan": 13, "clam-soup": 4, "coffin-bread": 4, "cold-noodles": 3, "cold-tofu": 15, "congee-sweet-potato": 2, "corn-soup": 10, "cotton-candy": 10, "curry-rice": 14, "dan-bing": 11, "dan-dan-noodles": 15, "danzai-noodles": 13, "dongpo-pork": 17, "douhua": 9, "dried-radish-omelette": 2, "drunken-chicken": 17, "duck-tongue": 5, "eel-noodles": 4, "egg-cake": 5, "egg-drop-soup": 12, "egg-tart": 15, "egg-yolk-pastry": 6, "eggplant-basil": 2, "fish-ball-soup": 15, "fish-soup-rice-noodles": 3, "four-herb-soup": 18, "fried-bun": 5, "fried-chicken-cutlet": 12, "fried-fish-skin": 3, "fried-milk": 2, "fried-noodles": 13, "fried-oyster": 5, "fried-pork-chop": 4, "fried-rice": 17, "fried-rice-noodles": 17, "fried-shrimp-roll": 13, "fried-spring-roll": 16, "fried-squid-basil": 3, "fried-sweet-potato": 2, "fried-tofu": 9, "fruit-tea": 2, "garlic-clams": 8, "general-tso-chicken": 11, "ginger-duck": 5, "gong-wan-soup": 2, "goose-meat": 6, "grass-jelly": 7, "green-bean-soup": 2, "grilled-corn": 13, "grilled-squid": 10, "gua-bao": 17, "hakka-mochi": 5, "hakka-rice-noodles": 12, "hakka-stir-fry": 8, "hot-and-spicy-wonton": 6, "hot-pot-taiwan": 15, "hot-sour-soup": 18, "iron-egg": 2, "kung-pao-chicken": 16, "leek-box": 6, "lei-cha": 6, "lemon-aiyu": 12, "lion-head": 16, "lu-wei": 5, "mango-shaved-ice": 11, "mantou": 5, "mapo-tofu": 16, "meatball-soup-fish": 2, "mi-tai-mu": 6, "mian-xian-pig-intestine": 4, "milk-tea": 7, "milkfish-belly-congee": 9, "milkfish-soup": 5, "mixed-noodles-oil": 6, "mongolian-bbq": 2, "moon-cake": 17, "mung-bean-cake": 4, "mutton-hot-pot": 4, "nian-gao": 8, "noodle-soup-meat": 5, "nougat": 3, "oolong-tea": 2, "oyster-omelette": 18, "oyster-vermicelli": 16, "papaya-milk": 7, "peanut-mochi": 3, "pepper-bun": 5, "pepper-steak": 2, "pickled-cucumber": 6, "pineapple-cake": 10, "pineapple-shrimp-balls": 3, "plum-juice": 17, "pork-intestine-stir": 5, "pork-jerky": 11, "pork-knuckle-noodles": 2, "pork-liver-soup": 3, "pork-ribs-herbal-soup": 2, "pork-thick-soup": 6, "potstickers": 17, "pumpkin-rice-noodles": 2, "radish-cake-steamed": 2, "red-bean-soup": 4, "red-tortoise-cake": 5, "rice-ball-fantuan": 15, "rice-cake-turnip": 14, "rice-noodle-soup": 7, "rice-pudding-wagui": 10, "roast-duck": 9, "rou-yuan": 17, "salt-pepper-shrimp": 11, "salted-chicken": 12, "salty-crispy-chicken": 12, "salty-soy-milk": 8, "sandwich-taiwan": 13, "sausage-sticky-rice": 12, "scallion-bun": 2, "scallion-pancake": 14, "seafood-congee": 6, "seaweed-salad": 4, "sesame-noodles": 3, "sesame-oil-chicken": 2, "shaobing-youtiao": 18, "shaved-ice": 15, "shengjian-bao": 15, "shrimp-fried-rice": 7, "shrimp-roll": 5, "shrimp-wonton": 2, "shuijiao": 12, "smoked-duck": 3, "snow-ice": 10, "spicy-hot-pot": 7, "spring-roll": 8, "squid-thick-soup": 15, "steamed-egg": 13, "steamed-fish": 4, "stewed-pig-trotters": 18, "sticky-rice": 16, "stinky-tofu": 18, "stinky-tofu-hotpot": 2, "stir-fried-bean-sprouts": 3, "stir-fried-cabbage": 4, "stir-fried-water-spinach": 7, "stuffed-tofu": 4, "sugarcane-juice": 8, "sun-cake": 3, "sushi-taiwan": 5, "sweet-potato-balls": 7, "sweet-rice-wine-egg": 16, "sweet-sour-pork": 5, "taiwanese-oden": 17, "tang-yuan": 12, "tanghulu": 13, "taro-balls": 7, "taro-cake": 7, "tea-egg": 5, "tempura-tianbula": 12, "three-cup-chicken": 16, "tofu-pudding-salty": 12, "tomato-egg": 18, "twice-cooked-pork": 17, "waffle-taiwan": 11, "wheel-cake": 8, "white-cut-chicken": 22, "winter-melon-tea": 4, "wonton-noodles": 15, "wonton-soup": 19, "xiaolongbao": 15, "youtiao": 18, "zhajiang-noodles": 19, "zongzi": 16}}, "baseline": {"exclusions": {"count": 174, "sha": "2db4c1d1442d"}, "models": {"Chinese-CLIP ViT-B/16 ＋ ViT-L/14（文字維持繁體）": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.5942857142857143, "Top-5": 0.7885714285714286, "MRR": 0.6761702741702743, "threshold": 0.7, "誤拒率": 0.07428571428571429, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.12, "未知拒答率（加候選）": 0.6, "t10": 0.7324366927146911, "t10_labels": 0.6840252226049249}, "OpenAI CLIP ViT-B/32 ＋ 多語文字編碼器": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.3142857142857143, "Top-5": 0.5828571428571429, "MRR": 0.4261366728509588, "threshold": 0.8, "誤拒率": 0.3028571428571429, "未知拒答率": 0.37777777777777777, "誤拒率（加候選）": 0.46285714285714286, "未知拒答率（加候選）": 0.5, "t10": 0.6949300169944763, "t10_labels": null}, "Chinese-CLIP ViT-B/16（文字轉簡體）": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.44, "Top-5": 0.6571428571428571, "MRR": 0.5361410018552875, "threshold": 0.72, "誤拒率": 0.09142857142857143, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.17142857142857143, "未知拒答率（加候選）": 0.5111111111111111, "t10": 0.7299059748649598, "t10_labels": 0.6500681249991708}, "Chinese-CLIP ViT-L/14（文字維持繁體）": {"date": "2026-12-26", "known": 175, "unknown": 90, "index_photos": 1796, "Top-1": 0.5771428571428572, "Top-5": 0.8228571428571428, "MRR": 0.672653267367553, "threshold": 0.72, "誤拒率": 0.08, "未知拒答率": 0.011111111111111112, "誤拒率（加候選）": 0.14285714285714285, "未知拒答率（加候選）": 0.5888888888888889, "t10": 0.7492583632469177, "t10_labels": 0.670808531389646}}, "photos": {"aiyu-jelly": 15, "almond-tofu": 16, "baozi": 14, "barbecue-skewers": 14, "bean-curd-roll": 18, "beef-noodles": 18, "beef-rice-bowl": 3, "beef-roll": 4, "beef-soup-tainan": 4, "beef-stir-fry-satay": 2, "bitter-melon-egg": 3, "bitter-melon-soup": 1, "braised-beef-tendon": 3, "braised-chicken": 2, "braised-fish": 3, "braised-pork-belly": 17, "braised-pork-rice": 15, "braised-tofu": 2, "bubble-tea": 17, "buddha-jumps": 5, "burning-grass-jelly": 3, "cabbage-roll": 15, "caozai-guo": 2, "century-egg-congee": 10, "century-egg-tofu": 8, "chiayi-turkey-rice": 7, "chicken-feet": 19, "chicken-leg-rice": 2, "chicken-rice-hainan": 13, "clam-soup": 4, "coffin-bread": 4, "cold-noodles": 3, "cold-tofu": 15, "congee-sweet-potato": 2, "corn-soup": 10, "cotton-candy": 10, "curry-rice": 14, "dan-bing": 11, "dan-dan-noodles": 15, "danzai-noodles": 13, "dongpo-pork": 17, "douhua": 9, "dried-radish-omelette": 2, "drunken-chicken": 17, "duck-blood": 1, "duck-tongue": 5, "eel-noodles": 4, "egg-cake": 5, "egg-drop-soup": 12, "egg-tart": 15, "egg-yolk-pastry": 6, "eggplant-basil": 2, "fish-ball-soup": 15, "fish-soup-rice-noodles": 3, "four-herb-soup": 18, "fried-bun": 5, "fried-chicken-cutlet": 12, "fried-fish-skin": 3, "fried-milk": 2, "fried-mushroom": 1, "fried-noodles": 13, "fried-oyster": 5, "fried-pork-chop": 4, "fried-rice": 17, "fried-rice-noodles": 17, "fried-shrimp-roll": 13, "fried-spring-roll": 16, "fried-squid-basil": 3, "fried-sweet-potato": 2, "fried-tofu": 9, "fruit-tea": 2, "garlic-broccoli": 1, "garlic-clams": 8, "general-tso-chicken": 11, "ginger-duck": 5, "gong-wan-soup": 2, "goose-meat": 6, "grass-jelly": 7, "green-bean-soup": 2, "grilled-corn": 13, "grilled-king-oyster": 1, "grilled-squid": 10, "gua-bao": 17, "hakka-mochi": 5, "hakka-rice-noodles": 12, "hakka-stir-fry": 8, "hot-and-spicy-wonton": 6, "hot-pot-taiwan": 15, "hot-sour-soup": 18, "iron-egg": 2, "kung-pao-chicken": 16, "leek-box": 6, "lei-cha": 6, "lemon-aiyu": 12, "lion-head": 16, "loofah-clams": 1, "lu-wei": 5, "mango-shaved-ice": 11, "mantou": 5, "mapo-tofu": 16, "meatball-soup-fish": 2, "mi-tai-mu": 6, "mian-xian-pig-intestine": 4, "milk-tea": 7, "milkfish-belly-congee": 9, "milkfish-soup": 5, "mixed-noodles-oil": 6, "mongolian-bbq": 2, "moon-cake": 17, "mung-bean-cake": 4, "mutton-hot-pot": 4, "nian-gao": 8, "noodle-soup-meat": 5, "nougat": 3, "oil-tofu-vermicelli": 1, "oolong-tea": 2, "oyster-omelette": 18, "oyster-sauce-lettuce": 1, "oyster-vermicelli": 16, "papaya-milk": 7, "peanut-mochi": 3, "peanut-soup": 1, "pepper-bun": 5, "pepper-steak": 2, "pickled-cucumber": 6, "pineapple-cake": 10, "pineapple-shrimp-balls": 3, "plum-juice": 17, "pork-intestine-stir": 5, "pork-jerky": 11, "pork-knuckle-noodles": 2, "pork-liver-soup": 3, "pork-ribs-herbal-soup": 2, "pork-thick-soup": 6, "potstickers": 17, "pumpkin-rice-noodles": 2, "radish-cake-steamed": 2, "radish-pork-soup": 1, "red-bean-soup": 4, "red-tortoise-cake": 5, "rice-ball-fantuan": 15, "rice-cake-turnip": 14, "rice-noodle-soup": 7, "rice-pudding-wagui": 10, "roast-duck": 9, "rou-yuan": 17, "salt-pepper-shrimp": 11, "salted-chicken": 12, "salty-crispy-chicken": 12, "salty-soy-milk": 8, "sandwich-taiwan": 13, "sausage-sticky-rice": 12, "scallion-bun": 2, "scallion-pancake": 14, "seafood-congee": 6, "seaweed-egg-soup": 1, "seaweed-salad": 4, "sesame-noodles": 3, "sesame-oil-chicken": 2, "shaobing-youtiao": 18, "shaved-ice": 15, "shengjian-bao": 15, "shrimp-fried-rice": 7, "shrimp-roll": 5, "shrimp-wonton": 2, "shuijiao": 12, "smoked-duck": 3, "snow-ice": 10, "spicy-hot-pot": 7, "spring-roll": 8, "squid-thick-soup": 15, "steamed-egg": 13, "steamed-fish": 4, "stewed-pig-trotters": 18, "sticky-rice": 16, "stinky-tofu": 18, "stinky-tofu-hotpot": 2, "stir-fried-bean-sprouts": 3, "stir-fried-cabbage": 4, "stir-fried-water-spinach": 7, "stuffed-tofu": 4, "sugarcane-juice": 8, "sun-cake": 3, "sushi-taiwan": 5, "sweet-potato-balls": 7, "sweet-potato-leaves": 1, "sweet-rice-wine-egg": 16, "sweet-sour-pork": 5, "taiwanese-oden": 17, "tang-yuan": 12, "tanghulu": 13, "taro-balls": 7, "taro-cake": 7, "tea-egg": 5, "tempura-tianbula": 12, "three-cup-chicken": 16, "three-cup-squid": 1, "tofu-pudding-salty": 12, "tomato-egg": 18, "tremella-soup": 1, "twice-cooked-pork": 17, "waffle-taiwan": 11, "wheel-cake": 8, "white-cut-chicken": 22, "winter-melon-tea": 4, "wonton-noodles": 15, "wonton-soup": 19, "xiaolongbao": 15, "youtiao": 18, "zhajiang-noodles": 19, "zongzi": 16}}} -->
