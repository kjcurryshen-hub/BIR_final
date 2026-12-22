# 資料集照片匯入報告

產生日期：2026-12-22。指令：`py tools/import_dataset.py apply --unknown-per-class 3`（隨機種子 2026）。

## 摘要

- 讀取：tw-dataset-2024 1,950 張、food101 8,000 張（只算 dataset_mapping.csv 裡 role 是 dish 或 unknown 的類別）。
- 去除：同一張照片出現在不同的類別 36 張、重複的照片 27 張（感知雜湊 pHash 相差 ≤ 6 位元視為同一張；也和 web/images/ 現有的照片比對）。
- data/photo_exclude.txt 排除：0 張（從同一道菜其他照片補足張數）。
- 進索引 350 張（35 道菜），進測試 eval_photos/<recipe_id>/ 175 張（35 道菜），未知食物 eval_photos/_unknown/ 90 張（30 類）。
- 索引照片存在 data/external/<資料集>/<recipe_id>/，WebP、最長邊 720 px；索引和測試照片不重複。

## 每道菜的照片

「既有」是 Wikimedia 或自己拍的照片（不會被取代）。

| 食譜 | 菜名 | 既有 | tw-dataset-2024 索引 | tw-dataset-2024 測試 | food101 索引 | food101 測試 | 索引合計 | 測試合計 | 備註 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| gua-bao | 台式刈包 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| four-herb-soup | 四神湯 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| sausage-sticky-rice | 大腸包小腸 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| danzai-noodles | 擔仔麵 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| papaya-milk | 木瓜牛奶 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| shuijiao | 水餃 | 1 | 0 | 0 | 10 | 5 | 10 | 5 |  |
| braised-pork-rice | 滷肉飯 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| spring-roll | 潤餅 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| fried-spring-roll | 炸春捲 | 0 | 5 | 3 | 5 | 2 | 10 | 5 |  |
| roast-duck | 烤鴨 | 0 | 0 | 0 | 10 | 5 | 10 | 5 |  |
| shaobing-youtiao | 燒餅油條 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| bubble-tea | 珍珠奶茶 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| tempura-tianbula | 甜不辣 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| shengjian-bao | 生煎包 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| rice-pudding-wagui | 碗粿 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| rice-noodle-soup | 米粉湯 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| tanghulu | 糖葫蘆 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| beef-noodles | 紅燒牛肉麵 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| rou-yuan | 肉圓 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| stinky-tofu | 臭豆腐 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| scallion-pancake | 蔥油餅 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| rice-cake-turnip | 蘿蔔糕 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| oyster-omelette | 蚵仔煎 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| oyster-vermicelli | 蚵仔麵線 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| fried-rice | 蛋炒飯 | 0 | 0 | 0 | 10 | 5 | 10 | 5 |  |
| dan-bing | 蛋餅 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| wheel-cake | 車輪餅 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| hot-sour-soup | 酸辣湯 | 0 | 0 | 0 | 10 | 5 | 10 | 5 |  |
| potstickers | 鍋貼 | 0 | 7 | 3 | 3 | 2 | 10 | 5 |  |
| fried-chicken-cutlet | 雞排 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| waffle-taiwan | 鬆餅 | 0 | 0 | 0 | 10 | 5 | 10 | 5 |  |
| squid-thick-soup | 魷魚羹 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| salted-chicken | 鹹水雞 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| salty-crispy-chicken | 鹽酥雞 | 0 | 10 | 5 | 0 | 0 | 10 | 5 |  |
| spicy-hot-pot | 麻辣鍋 | 1 | 10 | 5 | 0 | 0 | 10 | 5 |  |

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
- tw-dataset-2024／雞排：14 張
- tw-dataset-2024／鹹酥雞：14 張
- tw-dataset-2024／鹽酥雞：1 張

## 沒有任何照片的菜（138 道，共 211 道）

愛玉（aiyu-jelly）、杏仁豆腐（almond-tofu）、肉包（baozi）、烤肉串（barbecue-skewers）、豆皮壽司（bean-curd-roll）、牛肉燴飯（beef-rice-bowl）、牛肉捲餅（beef-roll）、牛肉湯（beef-soup-tainan）、沙茶牛肉（beef-stir-fry-satay）、苦瓜炒蛋（bitter-melon-egg）、苦瓜排骨湯（bitter-melon-soup）、紅燒牛筋（braised-beef-tendon）、滷雞腿（braised-chicken）、紅燒魚（braised-fish）、滷五花肉（braised-pork-belly）、滷豆腐（braised-tofu）、佛跳牆（buddha-jumps）、燒仙草（burning-grass-jelly）、高麗菜捲（cabbage-roll）、皮蛋瘦肉粥（century-egg-congee）、皮蛋豆腐（century-egg-tofu）、雞腳（chicken-feet）、雞腿飯（chicken-leg-rice）、蛤蜊湯（clam-soup）、涼拌豆腐（cold-tofu）、地瓜粥（congee-sweet-potato）、玉米濃湯（corn-soup）、咖哩飯（curry-rice）、東坡肉（dongpo-pork）、豆花（douhua）、菜脯蛋（dried-radish-omelette）、鴨舌（duck-tongue）、鱔魚意麵（eel-noodles）、雞蛋糕（egg-cake）、蛋花湯（egg-drop-soup）、蛋塔（egg-tart）、蛋黃酥（egg-yolk-pastry）、塔香茄子（eggplant-basil）、魚丸湯（fish-ball-soup）、魚湯米粉（fish-soup-rice-noodles）、水煎包（fried-bun）、炸魚皮（fried-fish-skin）、炸鮮奶（fried-milk）、炸香菇（fried-mushroom）、酥炸蚵仔（fried-oyster）、炸排骨（fried-pork-chop）、炸蝦（fried-shrimp-roll）、塔香炒蛤蜊（fried-squid-basil）、炸地瓜（fried-sweet-potato）、炸豆腐（fried-tofu）、水果茶（fruit-tea）、蒜炒花椰菜（garlic-broccoli）、蒜蒸蛤蜊（garlic-clams）、薑母鴨（ginger-duck）、貢丸湯（gong-wan-soup）、鵝肉（goose-meat）、仙草（grass-jelly）、綠豆湯（green-bean-soup）、烤玉米（grilled-corn）、烤杏鮑菇（grilled-king-oyster）、烤魷魚（grilled-squid）、麻糬（hakka-mochi）、客家小炒（hakka-stir-fry）、鐵蛋（iron-egg）、宮保雞丁（kung-pao-chicken）、韭菜盒（leek-box）、擂茶（lei-cha）、檸檬愛玉（lemon-aiyu）、獅子頭（lion-head）、絲瓜蛤蜊（loofah-clams）、滷味（lu-wei）、饅頭（mantou）、大腸麵線（mian-xian-pig-intestine）、奶茶（milk-tea）、虱目魚粥（milkfish-belly-congee）、虱目魚湯（milkfish-soup）、乾麵（mixed-noodles-oil）、蒙古烤肉（mongolian-bbq）、綠豆糕（mung-bean-cake）、羊肉爐（mutton-hot-pot）、年糕（nian-gao）、陽春麵（noodle-soup-meat）、牛軋糖（nougat）、油豆腐細粉（oil-tofu-vermicelli）、烏龍茶（oolong-tea）、蠔油生菜（oyster-sauce-lettuce）、花生麻糬（peanut-mochi）、花生湯（peanut-soup）、夜市牛排（pepper-steak）、涼拌小黃瓜（pickled-cucumber）、鳳梨蝦球（pineapple-shrimp-balls）、酸梅湯（plum-juice）、薑絲炒大腸（pork-intestine-stir）、豬腳麵線（pork-knuckle-noodles）、豬肝湯（pork-liver-soup）、藥燉排骨（pork-ribs-herbal-soup）、肉羹湯（pork-thick-soup）、金瓜米粉（pumpkin-rice-noodles）、蘿蔔排骨湯（radish-pork-soup）、紅豆湯（red-bean-soup）、紅龜粿（red-tortoise-cake）、飯糰（rice-ball-fantuan）、椒鹽蝦（salt-pepper-shrimp）、鹹豆漿（salty-soy-milk）、蔥花捲（scallion-bun）、海鮮粥（seafood-congee）、紫菜蛋花湯（seaweed-egg-soup）、涼拌海帶（seaweed-salad）、麻醬麵（sesame-noodles）、麻油雞（sesame-oil-chicken）、剉冰（shaved-ice）、蝦仁炒飯（shrimp-fried-rice）、蝦捲（shrimp-roll）、鮮蝦餛飩（shrimp-wonton）、鴨賞（smoked-duck）、雪花冰（snow-ice）、清蒸魚（steamed-fish）、油飯（sticky-rice）、臭臭鍋（stinky-tofu-hotpot）、炒豆芽菜（stir-fried-bean-sprouts）、炒高麗菜（stir-fried-cabbage）、炒空心菜（stir-fried-water-spinach）、太陽餅（sun-cake）、壽司（sushi-taiwan）、地瓜球（sweet-potato-balls）、地瓜葉（sweet-potato-leaves）、酒釀蛋（sweet-rice-wine-egg）、芋圓（taro-balls）、芋頭糕（taro-cake）、三杯雞（three-cup-chicken）、三杯中卷（three-cup-squid）、鹹豆花（tofu-pudding-salty）、番茄炒蛋（tomato-egg）、白木耳湯（tremella-soup）、回鍋肉（twice-cooked-pork）、冬瓜茶（winter-melon-tea）、餛飩湯（wonton-soup）、油條（youtiao）
