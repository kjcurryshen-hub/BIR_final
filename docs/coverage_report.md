# 料理完整度

完整料理：照片 ≥ 5 張（索引用的 Wikimedia、自己拍、資料集照片，不含 eval_photos/ 的測試照片）、每樣食材都有克數、每樣食材都對應到食藥署營養資料。

## 照片來源

| 來源 | 照片數 | 有這個來源照片的菜 | 當主照片的菜 |
| --- | ---: | ---: | ---: |
| Wikimedia | 335 | 138 | 138 |
| food101 | 38 | 7 | 5 |
| tw-dataset-2024 | 104 | 26 | 16 |
| 合計 | 477 | 159 | 159 |

## 測試照片（eval_photos/）

| 來源 | 料理 | 未知食物 |
| --- | ---: | ---: |
| food101 | 29 | 75 |
| tw-dataset-2024 | 146 | 15 |

## 完整料理

- 共 211 道。照片 ≥ 5 張：40 道；食材克數齊全：211 道；營養對應齊全：211 道。
- **完整料理 40 道**，離 100 道還差 60 道。
- 比較：照片標準放寬成 ≥ 3 張時，完整料理 84 道，離 100 道還差 16 道。

### 還缺照片的菜（171 道，照片不到 5 張）

之後可以再執行 py tools/fetch_photos.py --per-dish 5 --clip --search-tries 3 補照片，或把自己拍的照片放進 web/images/own/<食譜 id>/。

#### 有照片但不到 5 張（119 道）

杏仁豆腐 4 張、豆皮壽司 4 張、珍珠奶茶 4 張、嘉義火雞肉飯 4 張、咖哩飯 4 張、東坡肉 4 張、醉雞 4 張、炒米粉 4 張、左宗棠雞 4 張、薑母鴨 4 張、紅油抄手 4 張、麻婆豆腐 4 張、年糕 4 張、陽春麵 4 張、鹹水雞 4 張、鹽酥雞 4 張、水餃 4 張、魷魚羹 4 張、芋頭糕 4 張、牛肉湯 3 張、苦瓜炒蛋 3 張、燒仙草 3 張、海南雞飯 3 張、蛤蜊湯 3 張、玉米濃湯 3 張、蛋塔 3 張、水煎包 3 張、雞排 3 張、炸排骨 3 張、蒜蒸蛤蜊 3 張、烤魷魚 3 張、擂茶 3 張、米苔目 3 張、大腸麵線 3 張、虱目魚粥 3 張、乾麵 3 張、綠豆糕 3 張、肉羹湯 3 張、生煎包 3 張、潤餅 3 張、清蒸魚 3 張、炒高麗菜 3 張、糖葫蘆 3 張、冬瓜茶 3 張、肉包 2 張、烤肉串 2 張、牛肉捲餅 2 張、沙茶牛肉 2 張、高麗菜捲 2 張、草仔粿 2 張、雞腳 2 張、雞腿飯 2 張、蛋餅 2 張、炸魚皮 2 張、炸鮮奶 2 張、塔香炒蛤蜊 2 張、炸豆腐 2 張、貢丸湯 2 張、鵝肉 2 張、火鍋 2 張、檸檬愛玉 2 張、滷味 2 張、蒙古烤肉 2 張、鳳梨蝦球 2 張、紅豆湯 2 張、海鮮粥 2 張、蝦仁炒飯 2 張、鮮蝦餛飩 2 張、麻辣鍋 2 張、太陽餅 2 張、甜不辣 2 張、餛飩湯 2 張、牛肉燴飯 1 張、紅燒魚 1 張、涼麵 1 張、棉花糖 1 張、菜脯蛋 1 張、鴨血 1 張、鴨舌 1 張、鱔魚意麵 1 張、雞蛋糕 1 張、炸香菇 1 張、炸蝦 1 張、蒜炒花椰菜 1 張、仙草 1 張、烤玉米 1 張、麻糬 1 張、客家小炒 1 張、韭菜盒 1 張、油豆腐細粉 1 張、花生麻糬 1 張、胡椒餅 1 張、涼拌小黃瓜 1 張、鳳梨酥 1 張、酸梅湯 1 張、豬肉乾 1 張、藥燉排骨 1 張、金瓜米粉 1 張、紅龜粿 1 張、飯糰 1 張、米粉湯 1 張、鹹豆漿 1 張、三明治 1 張、麻醬麵 1 張、麻油雞 1 張、蒸蛋 1 張、油飯 1 張、臭臭鍋 1 張、炒豆芽菜 1 張、鑲豆腐 1 張、甘蔗汁 1 張、壽司 1 張、關東煮 1 張、湯圓 1 張、三杯雞 1 張、白斬雞 1 張、小籠包 1 張、炸醬麵 1 張、粽子 1 張

#### 還沒有照片（52 道）

愛玉（aiyu-jelly）、苦瓜排骨湯（bitter-melon-soup）、紅燒牛筋（braised-beef-tendon）、滷雞腿（braised-chicken）、滷豆腐（braised-tofu）、棺材板（coffin-bread）、涼拌豆腐（cold-tofu）、地瓜粥（congee-sweet-potato）、擔仔麵（danzai-noodles）、塔香茄子（eggplant-basil）、魚丸湯（fish-ball-soup）、魚湯米粉（fish-soup-rice-noodles）、炒麵（fried-noodles）、酥炸蚵仔（fried-oyster）、炸地瓜（fried-sweet-potato）、水果茶（fruit-tea）、綠豆湯（green-bean-soup）、烤杏鮑菇（grilled-king-oyster）、客家粄條（hakka-rice-noodles）、鐵蛋（iron-egg）、獅子頭（lion-head）、絲瓜蛤蜊（loofah-clams）、花枝丸（meatball-soup-fish）、奶茶（milk-tea）、虱目魚湯（milkfish-soup）、羊肉爐（mutton-hot-pot）、牛軋糖（nougat）、烏龍茶（oolong-tea）、蠔油生菜（oyster-sauce-lettuce）、木瓜牛奶（papaya-milk）、花生湯（peanut-soup）、夜市牛排（pepper-steak）、薑絲炒大腸（pork-intestine-stir）、豬腳麵線（pork-knuckle-noodles）、豬肝湯（pork-liver-soup）、菜頭粿（radish-cake-steamed）、蘿蔔排骨湯（radish-pork-soup）、椒鹽蝦（salt-pepper-shrimp）、大腸包小腸（sausage-sticky-rice）、蔥花捲（scallion-bun）、紫菜蛋花湯（seaweed-egg-soup）、涼拌海帶（seaweed-salad）、蝦捲（shrimp-roll）、鴨賞（smoked-duck）、雪花冰（snow-ice）、豬腳（stewed-pig-trotters）、地瓜葉（sweet-potato-leaves）、酒釀蛋（sweet-rice-wine-egg）、三杯中卷（three-cup-squid）、鹹豆花（tofu-pudding-salty）、白木耳湯（tremella-soup）、車輪餅（wheel-cake）
