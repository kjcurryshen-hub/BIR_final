# 資料集照片匯入報告

產生日期：2026-12-27。指令：`py tools/import_dataset.py apply`（隨機種子 2026）。

## 摘要

- 讀取：tw-dataset-2024 1,950 張、food101 8,000 張、uec-food256 0 張、isia-food500 0 張（只算 dataset_mapping.csv 裡 role 是 dish 或 unknown 的類別）。
- 去除：同一張照片出現在不同的類別 34 張、和現有的照片重複 2 張、重複的照片 27 張（感知雜湊 pHash 相差 ≤ 6 位元視為同一張；也和 web/images/ 現有的照片比對）。
- data/photo_exclude.txt 排除：0 張（從同一道菜其他照片補足張數）。
- 進索引 1186 張（94 道菜），進測試 eval_photos/<recipe_id>/ 112 張（35 道菜），未知食物 eval_photos/_unknown/ 90 張（30 類）。
- 索引照片存在 data/external/<資料集>/<recipe_id>/，WebP、最長邊 720 px；索引和測試照片不重複。

## 每道菜的照片

「既有」是 Wikimedia 或自己拍的照片（不會被取代）。

| 食譜 | 菜名 | 既有 | tw-dataset-2024 索引 | tw-dataset-2024 測試 | food101 索引 | food101 測試 | uec-food256 索引 | uec-food256 測試 | isia-food500 索引 | isia-food500 測試 | 索引合計 | 測試合計 | 備註 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| sandwich-taiwan | 三明治 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| three-cup-chicken | 三杯雞 | 1 | 0 | 0 | 0 | 0 | 14 | 0 | 0 | 0 | 14 | 0 |  |
| shaved-ice | 剉冰 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 10 | 0 |  |
| gua-bao | 台式刈包 | 1 | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 5 |  |
| curry-rice | 咖哩飯 | 1 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 10 | 0 |  |
| four-herb-soup | 四神湯 | 1 | 20 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 3 |  |
| twice-cooked-pork | 回鍋肉 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| fried-squid-basil | 塔香炒蛤蜊 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |  |
| sausage-sticky-rice | 大腸包小腸 | 1 | 18 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 2 |  |
| kung-pao-chicken | 宮保雞丁 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| xiaolongbao | 小籠包 | 1 | 0 | 0 | 0 | 3 | 12 | 0 | 0 | 0 | 12 | 3 |  |
| aiyu-jelly | 愛玉 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| danzai-noodles | 擔仔麵 | 1 | 17 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 3 |  |
| dan-dan-noodles | 擔擔麵 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 10 | 0 |  |
| moon-cake | 月餅 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| papaya-milk | 木瓜牛奶 | 1 | 14 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 14 | 1 |  |
| almond-tofu | 杏仁豆腐 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| dongpo-pork | 東坡肉 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| salt-pepper-shrimp | 椒鹽蝦 | 1 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 10 | 0 |  |
| lemon-aiyu | 檸檬愛玉 | 1 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 10 | 0 |  |
| shuijiao | 水餃 | 1 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 0 |  |
| youtiao | 油條 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| sticky-rice | 油飯 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| chicken-rice-hainan | 海南雞飯 | 1 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 10 | 0 |  |
| seafood-congee | 海鮮粥 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 2 | 0 |  |
| pickled-cucumber | 涼拌小黃瓜 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |  |
| cold-tofu | 涼拌豆腐 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| braised-pork-belly | 滷五花肉 | 1 | 0 | 0 | 0 | 0 | 3 | 0 | 9 | 0 | 12 | 0 |  |
| braised-pork-rice | 滷肉飯 | 1 | 16 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 4 |  |
| spring-roll | 潤餅 | 1 | 13 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 1 |  |
| hot-pot-taiwan | 火鍋 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| fried-rice-noodles | 炒米粉 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| fried-noodles | 炒麵 | 1 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 10 | 0 |  |
| fried-spring-roll | 炸春捲 | 1 | 15 | 3 | 5 | 1 | 0 | 0 | 0 | 0 | 20 | 4 |  |
| fried-shrimp-roll | 炸蝦 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| fried-tofu | 炸豆腐 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 5 | 0 |  |
| zhajiang-noodles | 炸醬麵 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| barbecue-skewers | 烤肉串 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 11 | 0 |  |
| roast-duck | 烤鴨 | 1 | 0 | 0 | 10 | 5 | 0 | 0 | 0 | 0 | 10 | 5 |  |
| shaobing-youtiao | 燒餅油條 | 1 | 21 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 21 | 2 |  |
| lion-head | 獅子頭 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| corn-soup | 玉米濃湯 | 1 | 0 | 0 | 0 | 0 | 4 | 0 | 3 | 0 | 7 | 0 |  |
| bubble-tea | 珍珠奶茶 | 1 | 18 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 2 |  |
| tempura-tianbula | 甜不辣 | 1 | 18 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 3 |  |
| shengjian-bao | 生煎包 | 1 | 20 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 5 |  |
| tomato-egg | 番茄炒蛋 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 0 | 13 | 0 |  |
| white-cut-chicken | 白斬雞 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 19 | 0 |  |
| century-egg-congee | 皮蛋瘦肉粥 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 5 | 0 |  |
| rice-pudding-wagui | 碗粿 | 1 | 10 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 3 |  |
| rice-noodle-soup | 米粉湯 | 1 | 13 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 1 |  |
| zongzi | 粽子 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 12 | 0 |  |
| tanghulu | 糖葫蘆 | 1 | 20 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 3 |  |
| beef-noodles | 紅燒牛肉麵 | 1 | 16 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 3 |  |
| baozi | 肉包 | 1 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 7 | 0 |  |
| rou-yuan | 肉圓 | 1 | 10 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 3 |  |
| stinky-tofu | 臭豆腐 | 1 | 17 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 4 |  |
| garlic-clams | 蒜蒸蛤蜊 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 5 | 0 |  |
| steamed-egg | 蒸蛋 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| scallion-pancake | 蔥油餅 | 1 | 18 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 4 |  |
| rice-cake-turnip | 蘿蔔糕 | 1 | 16 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 5 |  |
| oyster-omelette | 蚵仔煎 | 1 | 20 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 4 |  |
| oyster-vermicelli | 蚵仔麵線 | 1 | 20 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 4 |  |
| egg-tart | 蛋塔 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| fried-rice | 蛋炒飯 | 1 | 0 | 0 | 10 | 4 | 11 | 0 | 0 | 0 | 21 | 4 |  |
| egg-drop-soup | 蛋花湯 | 1 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 6 | 0 |  |
| dan-bing | 蛋餅 | 1 | 18 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 3 |  |
| shrimp-fried-rice | 蝦仁炒飯 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 5 | 0 |  |
| bean-curd-roll | 豆皮壽司 | 1 | 0 | 0 | 0 | 0 | 14 | 0 | 0 | 0 | 14 | 0 |  |
| pork-jerky | 豬肉乾 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 5 | 0 |  |
| stewed-pig-trotters | 豬腳 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 12 | 0 |  |
| wheel-cake | 車輪餅 | 1 | 16 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 2 |  |
| sweet-rice-wine-egg | 酒釀蛋 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 16 | 0 |  |
| plum-juice | 酸梅湯 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 16 | 0 |  |
| hot-sour-soup | 酸辣湯 | 1 | 0 | 0 | 10 | 5 | 11 | 0 | 0 | 0 | 21 | 5 |  |
| drunken-chicken | 醉雞 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 0 | 13 | 0 |  |
| potstickers | 鍋貼 | 1 | 17 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 20 | 6 |  |
| taiwanese-oden | 關東煮 | 1 | 0 | 0 | 0 | 0 | 14 | 0 | 0 | 0 | 14 | 0 |  |
| noodle-soup-meat | 陽春麵 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |  |
| fried-chicken-cutlet | 雞排 | 1 | 16 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 1 |  |
| snow-ice | 雪花冰 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |  |
| rice-ball-fantuan | 飯糰 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 0 | 13 | 0 |  |
| wonton-soup | 餛飩湯 | 1 | 0 | 0 | 0 | 0 | 15 | 0 | 0 | 0 | 15 | 0 |  |
| wonton-noodles | 餛飩麵 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 10 | 0 |  |
| cabbage-roll | 高麗菜捲 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| waffle-taiwan | 鬆餅 | 1 | 0 | 0 | 10 | 5 | 0 | 0 | 0 | 0 | 10 | 5 |  |
| fish-ball-soup | 魚丸湯 | 1 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 13 | 0 |  |
| squid-thick-soup | 魷魚羹 | 1 | 18 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 3 |  |
| pineapple-shrimp-balls | 鳳梨蝦球 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |  |
| pineapple-cake | 鳳梨酥 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 4 | 0 |  |
| salted-chicken | 鹹水雞 | 1 | 17 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 1 |  |
| tofu-pudding-salty | 鹹豆花 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 12 | 0 |  |
| salty-crispy-chicken | 鹽酥雞 | 1 | 17 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 4 |  |
| mapo-tofu | 麻婆豆腐 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 12 | 0 |  |
| spicy-hot-pot | 麻辣鍋 | 1 | 15 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 1 |  |

## 照片少於 6 張、全部進索引的菜（0 道）

- 無

## 未知食物（eval_photos/_unknown/）

| 資料集 | 類別 | 可用 | 取用 |
| --- | --- | ---: | ---: |
| tw-dataset-2024 | 刀削麵 | 50 | 3 |
| tw-dataset-2024 | 咖哩魚蛋 | 50 | 3 |
| tw-dataset-2024 | 當歸鴨 | 50 | 3 |
| tw-dataset-2024 | 糯米腸 | 49 | 3 |
| tw-dataset-2024 | 鼎邊銼 | 50 | 3 |
| food101 | bibimbap | 250 | 3 |
| food101 | chicken_curry | 250 | 3 |
| food101 | chicken_wings | 250 | 3 |
| food101 | churros | 250 | 3 |
| food101 | clam_chowder | 250 | 3 |
| food101 | club_sandwich | 250 | 3 |
| food101 | donuts | 250 | 3 |
| food101 | french_fries | 250 | 3 |
| food101 | fried_calamari | 250 | 3 |
| food101 | grilled_cheese_sandwich | 250 | 3 |
| food101 | hot_dog | 250 | 3 |
| food101 | ice_cream | 250 | 3 |
| food101 | miso_soup | 250 | 3 |
| food101 | omelette | 250 | 3 |
| food101 | oysters | 250 | 3 |
| food101 | pad_thai | 250 | 3 |
| food101 | pancakes | 250 | 3 |
| food101 | pho | 250 | 3 |
| food101 | pork_chop | 250 | 3 |
| food101 | ramen | 250 | 3 |
| food101 | samosa | 250 | 3 |
| food101 | seaweed_salad | 250 | 3 |
| food101 | steak | 250 | 3 |
| food101 | sushi | 250 | 3 |
| food101 | takoyaki | 250 | 3 |

## 同一張照片出現在不同類別（全部不用）

- tw-dataset-2024／刈包：1 張
- tw-dataset-2024／四神湯：1 張
- tw-dataset-2024／生煎包：1 張
- tw-dataset-2024／糯米腸：1 張
- tw-dataset-2024／花枝羹：1 張
- tw-dataset-2024／蚵仔煎：1 張
- tw-dataset-2024／鍋貼：1 張
- tw-dataset-2024／雞排：12 張
- tw-dataset-2024／鹹酥雞：14 張
- tw-dataset-2024／鹽酥雞：1 張

## 沒有任何照片的菜（0 道，共 197 道）

無
