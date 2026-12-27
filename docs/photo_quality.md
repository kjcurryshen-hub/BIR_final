# 照片品質檢查

> 2026-12-27：只有 1 張照片的 14 道菜已經刪除（名單在 `CHANGES.md`），下面是刪除前的紀錄。

由 `py tools/photo_quality.py` 產生。停用的照片沒有刪除，只是網站和索引不用（`data/photo_quarantine.txt`）。

## 1. 摘要

| 項目 | 數量 |
| --- | ---: |
| 檢查的照片 | 1035 張（198 道菜） |
| 停用的照片 | 558 張 |
| 　其中看圖就不正確 | 506 張 |
| 　其中看圖正確、只是分數低（建議加回） | 52 張 |
| 繼續使用的照片 | 477 張 |
| 一張正確照片都沒有的菜（第 2 節，等你決定） | 29 道 |
| 現在沒有照片、加回建議的照片就有的菜 | 10 道 |
| 原本就沒有照片的菜 | 13 道 |

每張照片的三個分數和判斷標準：

- (a) 和「一張〈菜名〉的照片」的相似度：在全部照片的後 10%（低於 0.392）就是不確定。
- (b) 和同一道菜其他照片的平均相似度：在後 10%（低於 0.630）就是不確定。只有一張照片的菜沒有這個分數。
- (c) 211 道菜名裡，自己的菜名排第幾：不在前 5 名就是不確定。
- 看圖：三個分數分不出「很像但不是」的照片（例如墨西哥捲餅皮和牛肉捲餅），所以每張照片都另外看過一次，結果在 `data/photo_visual_check.csv`。

| 抓到的方式 | 停用張數 |
| --- | ---: |
| 三個分數有抓到 | 311 |
| 分數沒抓到、看圖才發現 | 247 |

**怎麼加回誤判的照片**：執行 `py tools/photo_review.py --serve`，勾「只看停用的照片」，把正確的照片取消勾選「停用」，按「儲存停用清單」，再重新啟動 `py app.py`。「建議加回的都取消停用」可以一次加回第 3 節的照片。

## 2. 沒有正確照片的菜（等你決定）

這些菜目前沒有刪除，也沒有改資料，只是不顯示照片。請決定每一道要：**刪掉這道菜**、**保留但不顯示照片**，還是**等你自己拍**（自己拍的照片放 `web/images/own/<食譜 ID>/`）。

### 2.1 照片全部停用（29 道）

| 菜名 | 食譜 ID | 原本幾張 | 為什麼都停用 |
| --- | --- | ---: | --- |
| 苦瓜排骨湯 | bitter-melon-soup | 1 | 看圖不正確：其他料理，或看不出是這道菜（1 張） |
| 滷雞腿 | braised-chicken | 5 | 看圖不正確：外國料理或外國做法（3 張）；看圖不正確：書上的插圖（2 張） |
| 滷豆腐 | braised-tofu | 3 | 看圖不正確：其他料理，或看不出是這道菜（2 張）；看圖不正確：店面、招牌、街景或人，看不到這道菜（1 張） |
| 涼拌豆腐 | cold-tofu | 1 | 看圖不正確：外國料理或外國做法（1 張） |
| 地瓜粥 | congee-sweet-potato | 4 | 看圖不正確：外國料理或外國做法（2 張）；看圖不正確：其他料理，或看不出是這道菜（2 張） |
| 塔香茄子 | eggplant-basil | 5 | 看圖不正確：外國料理或外國做法（5 張） |
| 魚丸湯 | fish-ball-soup | 5 | 看圖不正確：其他料理，或看不出是這道菜（4 張）；看圖不正確：外國料理或外國做法（1 張） |
| 魚湯米粉 | fish-soup-rice-noodles | 5 | 看圖不正確：其他料理，或看不出是這道菜（4 張）；看圖不正確：外國料理或外國做法（1 張） |
| 炒麵 | fried-noodles | 4 | 看圖不正確：外國料理或外國做法（4 張） |
| 酥炸蚵仔 | fried-oyster | 5 | 看圖不正確：外國料理或外國做法（4 張）；看圖不正確：其他料理，或看不出是這道菜（1 張） |
| 炸地瓜 | fried-sweet-potato | 5 | 看圖不正確：其他料理，或看不出是這道菜（2 張）；看圖不正確：植物、生鮮或原料，不是做好的料理（2 張）；看圖不正確：外國料理或外國做法（1 張） |
| 水果茶 | fruit-tea | 5 | 看圖不正確：其他料理，或看不出是這道菜（3 張）；看圖不正確：植物、生鮮或原料，不是做好的料理（2 張） |
| 綠豆湯 | green-bean-soup | 1 | 看圖不正確：外國料理或外國做法（1 張） |
| 花枝丸 | meatball-soup-fish | 3 | 看圖不正確：其他料理，或看不出是這道菜（3 張） |
| 奶茶 | milk-tea | 5 | 看圖不正確：外國料理或外國做法（5 張） |
| 虱目魚湯 | milkfish-soup | 2 | 看圖不正確：外國料理或外國做法（1 張）；看圖不正確：其他料理，或看不出是這道菜（1 張） |
| 牛軋糖 | nougat | 5 | 看圖不正確：外國料理或外國做法（5 張） |
| 烏龍茶 | oolong-tea | 5 | 看圖不正確：植物、生鮮或原料，不是做好的料理（5 張） |
| 蠔油生菜 | oyster-sauce-lettuce | 5 | 看圖不正確：植物、生鮮或原料，不是做好的料理（4 張）；看圖不正確：其他料理，或看不出是這道菜（1 張） |
| 豬肝湯 | pork-liver-soup | 5 | 看圖不正確：外國料理或外國做法（5 張） |
| 菜頭粿 | radish-cake-steamed | 1 | 看圖不正確：其他料理，或看不出是這道菜（1 張） |
| 蔥花捲 | scallion-bun | 4 | 看圖不正確：龍蝦堡，不是花捲（4 張） |
| 紫菜蛋花湯 | seaweed-egg-soup | 5 | 看圖不正確：外國料理或外國做法（5 張） |
| 涼拌海帶 | seaweed-salad | 3 | 看圖不正確：外國料理或外國做法（3 張） |
| 蝦捲 | shrimp-roll | 1 | 看圖不正確：店面、招牌、街景或人，看不到這道菜（1 張） |
| 鴨賞 | smoked-duck | 4 | 看圖不正確：外國料理或外國做法（4 張） |
| 雪花冰 | snow-ice | 5 | 看圖不正確：雪花結晶，不是冰品（5 張） |
| 豬腳 | stewed-pig-trotters | 5 | 看圖不正確：植物、生鮮或原料，不是做好的料理（4 張）；看圖不正確：外國料理或外國做法（1 張） |
| 地瓜葉 | sweet-potato-leaves | 4 | 看圖不正確：植物、生鮮或原料，不是做好的料理（4 張） |

### 2.2 原本就沒有照片（13 道）

紅燒牛筋、烤杏鮑菇、絲瓜蛤蜊、花生湯、夜市牛排、薑絲炒大腸、豬腳麵線、蘿蔔排骨湯、椒鹽蝦、酒釀蛋、三杯中卷、鹹豆花、白木耳湯

### 2.3 加回建議的照片就有照片（10 道）

這些菜不用刪，只要同意加回第 3 節的照片：愛玉、棺材板、擔仔麵、客家粄條、鐵蛋、獅子頭、羊肉爐、木瓜牛奶、大腸包小腸、車輪餅

## 3. 建議加回的照片（52 張）

分數低所以先停用，但是看圖是這道菜。

| 菜名 | 照片 | 檔名 | 停用原因 |
| --- | --- | --- | --- |
| 愛玉 | <a href="../web/images/dishes/aiyu-jelly/4e39366e1ca1.webp"><img src="../web/images/dishes/aiyu-jelly/4e39366e1ca1.webp" height="90"></a> | Aiyu jelly by abon.jpg | 菜名排名第 88（最像酸辣湯）；和菜名的相似度低（0.360） |
| 愛玉 | <a href="../web/images/dishes/aiyu-jelly/69644256b3c6.webp"><img src="../web/images/dishes/aiyu-jelly/69644256b3c6.webp" height="90"></a> | Food AiyuLemonJelly.JPG | 菜名排名第 116（最像檸檬愛玉）；和菜名的相似度低（0.381） |
| 愛玉 | <a href="../web/images/dishes/aiyu-jelly/a3d9f5d71bb5.webp"><img src="../web/images/dishes/aiyu-jelly/a3d9f5d71bb5.webp" height="90"></a> | Aiyu jelly by abon in Taiwan.jpg | 菜名排名第 151（最像冬瓜茶）；和菜名的相似度低（0.351） |
| 豆皮壽司 | <a href="../web/images/dishes/bean-curd-roll/e25c5e1273e7.webp"><img src="../web/images/dishes/bean-curd-roll/e25c5e1273e7.webp" height="90"></a> | Inarizushi by Hachimaki near Piccadilly Circus in London.jpg | 菜名排名第 8（最像雞排） |
| 嘉義火雞肉飯 | <a href="../web/images/dishes/chiayi-turkey-rice/15ad8d1ef1c9.webp"><img src="../web/images/dishes/chiayi-turkey-rice/15ad8d1ef1c9.webp" height="90"></a> | Bowl of Chiayi turkey rice 2006-10-07.jpg | 菜名排名第 12（最像麻醬麵） |
| 雞腳 | <a href="../web/images/dishes/chicken-feet/7a3366b43ede.webp"><img src="../web/images/dishes/chicken-feet/7a3366b43ede.webp" height="90"></a> | Chicken feet. Hong Kong. (16841735339).jpg | 菜名排名第 15（最像糖葫蘆） |
| 棺材板 | <a href="../web/images/dishes/coffin-bread.webp"><img src="../web/images/dishes/coffin-bread.webp" height="90"></a> | Coffin sandwich 2, Dec 06.JPG | 菜名排名第 77（最像臭豆腐） |
| 棺材板 | <a href="../web/images/dishes/coffin-bread/e32a7d23021c.webp"><img src="../web/images/dishes/coffin-bread/e32a7d23021c.webp" height="90"></a> | Coffin bread - Tainan, Taiwan (2017).jpg | 菜名排名第 19（最像蝦捲） |
| 棺材板 | <a href="../web/images/dishes/coffin-bread/336631df1eb2.webp"><img src="../web/images/dishes/coffin-bread/336631df1eb2.webp" height="90"></a> | 2010-02-18 Coffin Sandwich.jpg | 菜名排名第 90（最像米粉湯） |
| 棺材板 | <a href="../web/images/dishes/coffin-bread/ed6def51febe.webp"><img src="../web/images/dishes/coffin-bread/ed6def51febe.webp" height="90"></a> | Kuangtsaibang.jpg | 菜名排名第 12（最像炸鮮奶） |
| 棺材板 | <a href="../web/images/dishes/coffin-bread/0057b4a84e4a.webp"><img src="../web/images/dishes/coffin-bread/0057b4a84e4a.webp" height="90"></a> | Coffin bread model at Black Bridge Sausage Museum 20131103.jpg | 菜名排名第 31（最像饅頭） |
| 涼麵 | <a href="../web/images/dishes/cold-noodles/9ac2798e2b07.webp"><img src="../web/images/dishes/cold-noodles/9ac2798e2b07.webp" height="90"></a> | Taiwanese food Cold Peanut Noodles, Sesame Noodles, white Paocai.jpg | 菜名排名第 10（最像擔擔麵） |
| 擔仔麵 | <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-31.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-31.webp" height="90"></a> | 擔仔麵-31.jpg | 菜名排名第 9（最像乾麵）；和同一道菜的其他照片不像（0.545） |
| 擔仔麵 | <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-32.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-32.webp" height="90"></a> | 擔仔麵-32.jpg | 和同一道菜的其他照片不像（0.611） |
| 鴨舌 | <a href="../web/images/dishes/duck-tongue/60fb057db31e.webp"><img src="../web/images/dishes/duck-tongue/60fb057db31e.webp" height="90"></a> | Duck tongue, cooked - 01.jpg | 菜名排名第 6（最像滷味） |
| 鴨舌 | <a href="../web/images/dishes/duck-tongue/d4a0739a0800.webp"><img src="../web/images/dishes/duck-tongue/d4a0739a0800.webp" height="90"></a> | Duck tongue, cooked - 02.jpg | 菜名排名第 6（最像滷味） |
| 四神湯 | <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-22.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-22.webp" height="90"></a> | 四神湯-22.jpg | 菜名排名第 21（最像油豆腐細粉） |
| 雞排 | <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-27.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-27.webp" height="90"></a> | 雞排-27.jpg | 菜名排名第 9（最像酥炸蚵仔） |
| 炸排骨 | <a href="../web/images/dishes/fried-pork-chop/a469870c7145.webp"><img src="../web/images/dishes/fried-pork-chop/a469870c7145.webp" height="90"></a> | 2581Foods Fruits Vegetables Cuisine Bulacan 15.jpg | 菜名排名第 8（最像雞排） |
| 炸豆腐 | <a href="../web/images/dishes/fried-tofu/47e6a551807a.webp"><img src="../web/images/dishes/fried-tofu/47e6a551807a.webp" height="90"></a> | HK MK Mongkok Market Bean Curd a.jpg | 菜名排名第 9（最像燒餅油條） |
| 薑母鴨 | <a href="../web/images/dishes/ginger-duck/5959b7bd6a83.webp"><img src="../web/images/dishes/ginger-duck/5959b7bd6a83.webp" height="90"></a> | 嘉味薑母鴨 (25363067049).jpg | 菜名排名第 10（最像牛肉湯） |
| 仙草 | <a href="../web/images/dishes/grass-jelly/c3d6f928ba69.webp"><img src="../web/images/dishes/grass-jelly/c3d6f928ba69.webp" height="90"></a> | Glass Jelly Noodle with Assorted Fruits.jpg | 菜名排名第 9（最像燒仙草） |
| 仙草 | <a href="../web/images/dishes/grass-jelly/9c3cf69c8f7b.webp"><img src="../web/images/dishes/grass-jelly/9c3cf69c8f7b.webp" height="90"></a> | Grass jelly dessert in Perth 2023.jpg | 菜名排名第 6（最像燒仙草） |
| 麻糬 | <a href="../web/images/dishes/hakka-mochi/9740ab90d11a.webp"><img src="../web/images/dishes/hakka-mochi/9740ab90d11a.webp" height="90"></a> | Bánh giầy giò.JPG | 菜名排名第 10（最像草仔粿） |
| 客家粄條 | <a href="../web/images/dishes/hakka-rice-noodles/ce87e490a839.webp"><img src="../web/images/dishes/hakka-rice-noodles/ce87e490a839.webp" height="90"></a> | 美濃客家飲食 粄條.jpg | 菜名排名第 8（最像炒豆芽菜）；和同一道菜的其他照片不像（0.619） |
| 紅油抄手 | <a href="../web/images/dishes/hot-and-spicy-wonton/6982b54774d3.webp"><img src="../web/images/dishes/hot-and-spicy-wonton/6982b54774d3.webp" height="90"></a> | Food (42944030462).jpg | 菜名排名第 8（最像油豆腐細粉） |
| 火鍋 | <a href="../web/images/dishes/hot-pot-taiwan/8f6181bceff5.webp"><img src="../web/images/dishes/hot-pot-taiwan/8f6181bceff5.webp" height="90"></a> | Pork with Pickled Cabbage Hot Pot (Taiwan).jpg | 菜名排名第 14（最像炒米粉） |
| 酸辣湯 | <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21698.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21698.webp" height="90"></a> | 21698.jpg | 菜名排名第 6（最像炸醬麵） |
| 鐵蛋 | <a href="../web/images/dishes/iron-egg/0b5c0919b01b.webp"><img src="../web/images/dishes/iron-egg/0b5c0919b01b.webp" height="90"></a> | Iron Eggs clone compared to a 5 minutes coocked and peeled chicken egg IMG 0263.jpg | 和同一道菜的其他照片不像（0.469） |
| 檸檬愛玉 | <a href="../web/images/dishes/lemon-aiyu/5809e54d37a9.webp"><img src="../web/images/dishes/lemon-aiyu/5809e54d37a9.webp" height="90"></a> | Food 檸檬愛玉, 黑豆花, 城中市場, 台北 (15553248504).jpg | 菜名排名第 10（最像芋圓） |
| 檸檬愛玉 | <a href="../web/images/dishes/lemon-aiyu/a238f19f0e05.webp"><img src="../web/images/dishes/lemon-aiyu/a238f19f0e05.webp" height="90"></a> | Climbing Fig Tofu.jpg | 菜名排名第 21（最像紅油抄手） |
| 獅子頭 | <a href="../web/images/dishes/lion-head/8bc758c65c36.webp"><img src="../web/images/dishes/lion-head/8bc758c65c36.webp" height="90"></a> | Lions head meatballs in brown sauce.jpg | 菜名排名第 102（最像大腸包小腸）；和菜名的相似度低（0.367） |
| 獅子頭 | <a href="../web/images/dishes/lion-head/9b8249eaa11e.webp"><img src="../web/images/dishes/lion-head/9b8249eaa11e.webp" height="90"></a> | Lions-head-MCB.jpg | 菜名排名第 101（最像肉圓）；和菜名的相似度低（0.375） |
| 獅子頭 | <a href="../web/images/dishes/lion-head/777bdae845ea.webp"><img src="../web/images/dishes/lion-head/777bdae845ea.webp" height="90"></a> | Gusu Impressions - Food 2nd - Red-fried meat-balls.jpg | 菜名排名第 104（最像肉圓）；和菜名的相似度低（0.339） |
| 羊肉爐 | <a href="../web/images/dishes/mutton-hot-pot/056f66e82eef.webp"><img src="../web/images/dishes/mutton-hot-pot/056f66e82eef.webp" height="90"></a> | 乾麵線, 當歸燉肉湯, 蔡記岡山羊肉, 台北 (16278998197).jpg | 菜名排名第 20（最像陽春麵） |
| 年糕 | <a href="../web/images/dishes/nian-gao/2bfdbe0700f5.webp"><img src="../web/images/dishes/nian-gao/2bfdbe0700f5.webp" height="90"></a> | Goreng kue keranjang.JPG | 菜名排名第 22（最像鍋貼） |
| 木瓜牛奶 | <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-7.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-7.webp" height="90"></a> | 木瓜牛奶-7.jpg | 和同一道菜的其他照片不像（0.490） |
| 木瓜牛奶 | <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-44.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-44.webp" height="90"></a> | 木瓜牛奶-44.jpg | 和同一道菜的其他照片不像（0.606） |
| 藥燉排骨 | <a href="../web/images/dishes/pork-ribs-herbal-soup/269541304797.webp"><img src="../web/images/dishes/pork-ribs-herbal-soup/269541304797.webp" height="90"></a> | 藥燉排骨.JPG | 和同一道菜的其他照片不像（0.586） |
| 肉羹湯 | <a href="../web/images/dishes/pork-thick-soup/908e62c1c6b9.webp"><img src="../web/images/dishes/pork-thick-soup/908e62c1c6b9.webp" height="90"></a> | Chinese-style geng with meat, fish cakes, and squid.jpg | 菜名排名第 8（最像餛飩湯） |
| 米粉湯 | <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-32.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-32.webp" height="90"></a> | 米粉湯-32.jpg | 菜名排名第 13（最像鹹豆漿） |
| 碗粿 | <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-30.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-30.webp" height="90"></a> | 碗粿-30.jpg | 菜名排名第 11（最像台式刈包） |
| 肉圓 | <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-10.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-10.webp" height="90"></a> | 肉圓-10.jpg | 菜名排名第 12（最像碗粿） |
| 肉圓 | <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-9.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-9.webp" height="90"></a> | 肉圓-9.jpg | 菜名排名第 6（最像碗粿） |
| 大腸包小腸 | <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-7.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-7.webp" height="90"></a> | 大腸包小腸-7.jpg | 菜名排名第 9（最像胡椒餅） |
| 大腸包小腸 | <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-13.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-13.webp" height="90"></a> | 大腸包小腸-13.jpg | 菜名排名第 9（最像飯糰） |
| 麻油雞 | <a href="../web/images/dishes/sesame-oil-chicken/514575fb35ab.webp"><img src="../web/images/dishes/sesame-oil-chicken/514575fb35ab.webp" height="90"></a> | 雞胇 (6191596572).jpg | 菜名排名第 7（最像餛飩麵） |
| 芋頭糕 | <a href="../web/images/dishes/taro-cake/e11fec58aa7c.webp"><img src="../web/images/dishes/taro-cake/e11fec58aa7c.webp" height="90"></a> | A Taro cake.jpg | 菜名排名第 12（最像地瓜粥） |
| 甜不辣 | <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-13.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-13.webp" height="90"></a> | 甜不辣-13.jpg | 菜名排名第 6（最像紅油抄手）；和同一道菜的其他照片不像（0.607） |
| 甜不辣 | <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-6.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-6.webp" height="90"></a> | 甜不辣-6.jpg | 菜名排名第 58（最像碗粿） |
| 三杯雞 | <a href="../web/images/dishes/three-cup-chicken/644862098d9b.webp"><img src="../web/images/dishes/three-cup-chicken/644862098d9b.webp" height="90"></a> | Sanbeiji.jpg | 菜名排名第 9（最像塔香炒蛤蜊） |
| 車輪餅 | <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-23.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-23.webp" height="90"></a> | 紅豆餅-23.jpg | 和同一道菜的其他照片不像（0.599） |

## 4. 每道菜的停用照片

點縮圖可以看大圖。(a)(b)(c) 是第 1 節的三個分數。

### 愛玉（aiyu-jelly）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/aiyu-jelly/ff44bdb2dc40.webp"><img src="../web/images/dishes/aiyu-jelly/ff44bdb2dc40.webp" height="90"></a> | Awkeotsang Makino Corner.JPG | 0.365 | 0.651 | 17 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 17（最像檸檬愛玉）；和菜名的相似度低（0.365） |
| <a href="../web/images/dishes/aiyu-jelly/4e39366e1ca1.webp"><img src="../web/images/dishes/aiyu-jelly/4e39366e1ca1.webp" height="90"></a> | Aiyu jelly by abon.jpg | 0.360 | 0.735 | 88 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 88（最像酸辣湯）；和菜名的相似度低（0.360） |
| <a href="../web/images/dishes/aiyu-jelly/69644256b3c6.webp"><img src="../web/images/dishes/aiyu-jelly/69644256b3c6.webp" height="90"></a> | Food AiyuLemonJelly.JPG | 0.381 | 0.736 | 116 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 116（最像檸檬愛玉）；和菜名的相似度低（0.381） |
| <a href="../web/images/dishes/aiyu-jelly/a3d9f5d71bb5.webp"><img src="../web/images/dishes/aiyu-jelly/a3d9f5d71bb5.webp" height="90"></a> | Aiyu jelly by abon in Taiwan.jpg | 0.351 | 0.760 | 151 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 151（最像冬瓜茶）；和菜名的相似度低（0.351） |
| <a href="../web/images/dishes/aiyu-jelly/93ff0d4230f0.webp"><img src="../web/images/dishes/aiyu-jelly/93ff0d4230f0.webp" height="90"></a> | F pumila.jpg | 0.381 | 0.681 | 148 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 148（最像胡椒餅）；和菜名的相似度低（0.381） |

### 杏仁豆腐（almond-tofu）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/almond-tofu/9cd8b48515b3.webp"><img src="../web/images/dishes/almond-tofu/9cd8b48515b3.webp" height="60"></a> <a href="../web/images/dishes/almond-tofu/6047f5484726.webp"><img src="../web/images/dishes/almond-tofu/6047f5484726.webp" height="60"></a> <a href="../web/images/dishes/almond-tofu/72b57492dbbe.webp"><img src="../web/images/dishes/almond-tofu/72b57492dbbe.webp" height="60"></a> <a href="../web/images/dishes/almond-tofu/682e6989d22b.webp"><img src="../web/images/dishes/almond-tofu/682e6989d22b.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/almond-tofu/921dcf259d72.webp"><img src="../web/images/dishes/almond-tofu/921dcf259d72.webp" height="90"></a> | Almond jelly by rhosoi in Yokohama Chinatown.jpg | 0.507 | 0.824 | 1 | 看圖不正確：外國料理或外國做法 |

### 肉包（baozi）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/baozi/ca25abeaa5ba.webp"><img src="../web/images/dishes/baozi/ca25abeaa5ba.webp" height="60"></a> <a href="../web/images/dishes/baozi/e19234a9c733.webp"><img src="../web/images/dishes/baozi/e19234a9c733.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/baozi/05cf233ba201.webp"><img src="../web/images/dishes/baozi/05cf233ba201.webp" height="90"></a> | Chinese-Dumplings-BoaZi-4914.jpg | 0.447 | 0.827 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/baozi/4052b8e5c53b.webp"><img src="../web/images/dishes/baozi/4052b8e5c53b.webp" height="90"></a> | Binzhou-Baozi.jpg | 0.486 | 0.809 | 2 | 看圖不正確：包裝或還沒煮的半成品 |
| <a href="../web/images/dishes/baozi/bd03f4977e23.webp"><img src="../web/images/dishes/baozi/bd03f4977e23.webp" height="90"></a> | Cuisine of China 0050.JPG | 0.455 | 0.804 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |

### 烤肉串（barbecue-skewers）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/barbecue-skewers/eb16164772e7.webp"><img src="../web/images/dishes/barbecue-skewers/eb16164772e7.webp" height="60"></a> <a href="../web/images/dishes/barbecue-skewers/d74e68cf7798.webp"><img src="../web/images/dishes/barbecue-skewers/d74e68cf7798.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/barbecue-skewers/f9e809df8d62.webp"><img src="../web/images/dishes/barbecue-skewers/f9e809df8d62.webp" height="90"></a> | Cooked shashlik 0376.jpg | 0.446 | 0.645 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/barbecue-skewers/8307f33897a9.webp"><img src="../web/images/dishes/barbecue-skewers/8307f33897a9.webp" height="90"></a> | Bamboo Skewers.jpg | 0.352 | 0.651 | 23 | 看圖不正確：空的竹籤，沒有食物；菜名排名第 23（最像乾麵）；和菜名的相似度低（0.352） |
| <a href="../web/images/dishes/barbecue-skewers/e2edb5b9723e.webp"><img src="../web/images/dishes/barbecue-skewers/e2edb5b9723e.webp" height="90"></a> | Wooden skewers.jpg | 0.351 | 0.678 | 25 | 看圖不正確：空的竹籤，沒有食物；菜名排名第 25（最像乾麵）；和菜名的相似度低（0.351） |

### 豆皮壽司（bean-curd-roll）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/bean-curd-roll/69620a2554d1.webp"><img src="../web/images/dishes/bean-curd-roll/69620a2554d1.webp" height="60"></a> <a href="../web/images/dishes/bean-curd-roll/57fdffb362e4.webp"><img src="../web/images/dishes/bean-curd-roll/57fdffb362e4.webp" height="60"></a> <a href="../web/images/dishes/bean-curd-roll/3748d4aee48b.webp"><img src="../web/images/dishes/bean-curd-roll/3748d4aee48b.webp" height="60"></a> <a href="../web/images/dishes/bean-curd-roll/0a7c42ef1131.webp"><img src="../web/images/dishes/bean-curd-roll/0a7c42ef1131.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/bean-curd-roll/e25c5e1273e7.webp"><img src="../web/images/dishes/bean-curd-roll/e25c5e1273e7.webp" height="90"></a> | Inarizushi by Hachimaki near Piccadilly Circus in London.jpg | 0.437 | 0.794 | 8 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 8（最像雞排） |

### 紅燒牛肉麵（beef-noodles）：11 張停用 5 張

繼續使用：<a href="../web/images/beef.webp"><img src="../web/images/beef.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-13.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-13.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-14.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-14.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-9.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-9.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-48.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-48.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-18.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-18.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-11.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-11.webp" height="90"></a> | 牛肉麵/牛肉麵-11.jpg | 0.504 | 0.761 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-20.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-20.webp" height="90"></a> | 牛肉麵/牛肉麵-20.jpg | 0.399 | 0.703 | 6 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 6（最像炸醬麵） |
| <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-0.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-0.webp" height="90"></a> | 牛肉麵/牛肉麵-0.jpg | 0.457 | 0.724 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-15.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-15.webp" height="90"></a> | 牛肉麵/牛肉麵-15.jpg | 0.488 | 0.772 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-42.webp"><img src="../data/external/tw-dataset-2024/beef-noodles/%E7%89%9B%E8%82%89%E9%BA%B5-42.webp" height="90"></a> | 牛肉麵/牛肉麵-42.jpg | 0.349 | 0.634 | 149 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 149（最像魷魚羹）；和菜名的相似度低（0.349） |

### 牛肉燴飯（beef-rice-bowl）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/beef-rice-bowl/70abba8d7ed3.webp"><img src="../web/images/dishes/beef-rice-bowl/70abba8d7ed3.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/beef-rice-bowl/530263c28cb4.webp"><img src="../web/images/dishes/beef-rice-bowl/530263c28cb4.webp" height="90"></a> | Grilled Beef Medallions with Rice and Vegetables.JPG | 0.443 | 0.787 | 2 | 看圖不正確：西式牛排配飯，不是燴飯 |
| <a href="../web/images/dishes/beef-rice-bowl/522ba374c60b.webp"><img src="../web/images/dishes/beef-rice-bowl/522ba374c60b.webp" height="90"></a> | Sirloin Steak with Rice.JPG | 0.473 | 0.855 | 3 | 看圖不正確：西式牛排配飯，不是燴飯 |
| <a href="../web/images/dishes/beef-rice-bowl/e5fdbfdad040.webp"><img src="../web/images/dishes/beef-rice-bowl/e5fdbfdad040.webp" height="90"></a> | Vietnamese Beef Cube Red Rice.jpg | 0.464 | 0.854 | 1 | 看圖不正確：越南牛肉粒紅飯，不是燴飯 |
| <a href="../web/images/dishes/beef-rice-bowl/924c775059fb.webp"><img src="../web/images/dishes/beef-rice-bowl/924c775059fb.webp" height="90"></a> | HK Wan Chai Hennessy Road 新森林 茶餐廳 New Forest restaurant food beef rice Feb-2012.jpg | 0.456 | 0.860 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |

### 牛肉捲餅（beef-roll）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/beef-roll/24219114ec49.webp"><img src="../web/images/dishes/beef-roll/24219114ec49.webp" height="60"></a> <a href="../web/images/dishes/beef-roll/3a8d5efaaa47.webp"><img src="../web/images/dishes/beef-roll/3a8d5efaaa47.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/beef-roll/a01505ef201f.webp"><img src="../web/images/dishes/beef-roll/a01505ef201f.webp" height="90"></a> | Smoked chicken and avocado wrap.jpg | 0.468 | 0.741 | 1 | 看圖不正確：歐美的墨西哥捲餅皮，不是牛肉捲餅 |
| <a href="../web/images/dishes/beef-roll/093c8b4ed3e8.webp"><img src="../web/images/dishes/beef-roll/093c8b4ed3e8.webp" height="90"></a> | Mmm... Italian beef with giardiniera on a fresh baked roll. (6689875427).jpg | 0.475 | 0.708 | 1 | 看圖不正確：義式牛肉三明治，不是牛肉捲餅 |
| <a href="../web/images/dishes/beef-roll/7d7e2849c6a3.webp"><img src="../web/images/dishes/beef-roll/7d7e2849c6a3.webp" height="90"></a> | Beef maki sushi roll.jpg | 0.382 | 0.705 | 5 | 看圖不正確：牛肉壽司捲，不是牛肉捲餅；和菜名的相似度低（0.382） |

### 牛肉湯（beef-soup-tainan）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/beef-soup-tainan/2f63bdd3f21d.webp"><img src="../web/images/dishes/beef-soup-tainan/2f63bdd3f21d.webp" height="60"></a> <a href="../web/images/dishes/beef-soup-tainan/ff91c638dcb9.webp"><img src="../web/images/dishes/beef-soup-tainan/ff91c638dcb9.webp" height="60"></a> <a href="../web/images/dishes/beef-soup-tainan/f75c26eb8f26.webp"><img src="../web/images/dishes/beef-soup-tainan/f75c26eb8f26.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/beef-soup-tainan/204e505ee49f.webp"><img src="../web/images/dishes/beef-soup-tainan/204e505ee49f.webp" height="90"></a> | Soup and bread.jpg | 0.442 | 0.619 | 2 | 看圖不正確：其他料理，或看不出是這道菜；和同一道菜的其他照片不像（0.619） |
| <a href="../web/images/dishes/beef-soup-tainan/c86ff679c53d.webp"><img src="../web/images/dishes/beef-soup-tainan/c86ff679c53d.webp" height="90"></a> | Beef ribs soup.jpg | 0.438 | 0.756 | 11 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 11（最像苦瓜排骨湯） |

### 沙茶牛肉（beef-stir-fry-satay）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/beef-stir-fry-satay/39cc3dcbd4c7.webp"><img src="../web/images/dishes/beef-stir-fry-satay/39cc3dcbd4c7.webp" height="60"></a> <a href="../web/images/dishes/beef-stir-fry-satay/c45dfd67ed21.webp"><img src="../web/images/dishes/beef-stir-fry-satay/c45dfd67ed21.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/beef-stir-fry-satay/87997ff84acf.webp"><img src="../web/images/dishes/beef-stir-fry-satay/87997ff84acf.webp" height="90"></a> | Chaoshan Beef Hot Pot at Baheli Haiji, ZGC1 (20221003132726).jpg | 0.422 | 0.706 | 6 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 6（最像火鍋） |
| <a href="../web/images/dishes/beef-stir-fry-satay/54a1a9a75b94.webp"><img src="../web/images/dishes/beef-stir-fry-satay/54a1a9a75b94.webp" height="90"></a> | Beef Ball Soup and Shacha Noodle - 20170301.jpg | 0.383 | 0.728 | 66 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 66（最像餛飩麵）；和菜名的相似度低（0.383） |
| <a href="../web/images/dishes/beef-stir-fry-satay/6d1034708cd2.webp"><img src="../web/images/dishes/beef-stir-fry-satay/6d1034708cd2.webp" height="90"></a> | Shacha Beef Fried Rice (Taichung).jpg | 0.370 | 0.698 | 129 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 129（最像飯糰）；和菜名的相似度低（0.370） |

### 苦瓜炒蛋（bitter-melon-egg）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/bitter-melon-egg/1686e8b7395f.webp"><img src="../web/images/dishes/bitter-melon-egg/1686e8b7395f.webp" height="60"></a> <a href="../web/images/dishes/bitter-melon-egg/fd02206468b0.webp"><img src="../web/images/dishes/bitter-melon-egg/fd02206468b0.webp" height="60"></a> <a href="../web/images/dishes/bitter-melon-egg/ca4829118433.webp"><img src="../web/images/dishes/bitter-melon-egg/ca4829118433.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/bitter-melon-egg/bf1107e442a1.webp"><img src="../web/images/dishes/bitter-melon-egg/bf1107e442a1.webp" height="90"></a> | Plain rice with egg curry dal bhorta & bitter melon fry.jpg | 0.404 | 0.706 | 44 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 44（最像油飯） |
| <a href="../web/images/dishes/bitter-melon-egg/e87f69fa8fbd.webp"><img src="../web/images/dishes/bitter-melon-egg/e87f69fa8fbd.webp" height="90"></a> | HK SW Sheung Wan Wing Lok Street 1150am August 2026 N13P 104.jpg | 0.373 | 0.608 | 76 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 76（最像生煎包）；和菜名的相似度低（0.373）；和同一道菜的其他照片不像（0.608） |

### 苦瓜排骨湯（bitter-melon-soup）：1 張停用 1 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/bitter-melon-soup/34ed8ba76d95.webp"><img src="../web/images/dishes/bitter-melon-soup/34ed8ba76d95.webp" height="90"></a> | Food 魯肉飯, 筒仔米糕, 排骨酥湯, 苦瓜排骨湯, 魯白菜, 油豆腐, 魯蛋, 五分埔食堂, 五分埔魯肉飯館, 台北 (24018219410).jpg | 0.398 | — | 43 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 43（最像滷肉飯） |

### 滷雞腿（braised-chicken）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/braised-chicken/2a7097179e16.webp"><img src="../web/images/dishes/braised-chicken/2a7097179e16.webp" height="90"></a> | Poulet braisé 25122024.jpg | 0.427 | 0.643 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/braised-chicken/834cbc5b5def.webp"><img src="../web/images/dishes/braised-chicken/834cbc5b5def.webp" height="90"></a> | Coxa de Frango 02.jpg | 0.434 | 0.715 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/braised-chicken/674035b85a97.webp"><img src="../web/images/dishes/braised-chicken/674035b85a97.webp" height="90"></a> | Miss Parloa's young housekeeper - designed especially to aid beginners. (1894) (14781384654).jpg | 0.435 | 0.589 | 3 | 看圖不正確：書上的插圖；和同一道菜的其他照片不像（0.589） |
| <a href="../web/images/dishes/braised-chicken/c9b4cc0af718.webp"><img src="../web/images/dishes/braised-chicken/c9b4cc0af718.webp" height="90"></a> | Coxa de Frango 01.jpg | 0.407 | 0.694 | 15 | 看圖不正確：外國料理或外國做法；菜名排名第 15（最像夜市牛排） |
| <a href="../web/images/dishes/braised-chicken/af0cd9304e7f.webp"><img src="../web/images/dishes/braised-chicken/af0cd9304e7f.webp" height="90"></a> | Memoirs and recollections of C. W. Goodlander of the early days of Fort Scott, from April 29, 1858, to January 1, 1870, covering the time prior to the advent of the railroad and during the days of the (14574443057).jpg | 0.304 | 0.511 | 150 | 看圖不正確：書上的插圖；菜名排名第 150（最像三杯中卷）；和菜名的相似度低（0.304）；和同一道菜的其他照片不像（0.511） |

### 紅燒魚（braised-fish）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/braised-fish/9b961bad956d.webp"><img src="../web/images/dishes/braised-fish/9b961bad956d.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/braised-fish/eb8d2d9f0296.webp"><img src="../web/images/dishes/braised-fish/eb8d2d9f0296.webp" height="90"></a> | Sinaing na tulingan (braised fish).jpg | 0.469 | 0.707 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/braised-fish/2008f9d56ddd.webp"><img src="../web/images/dishes/braised-fish/2008f9d56ddd.webp" height="90"></a> | Sinaing na Tulingan (braised fish).jpg | 0.453 | 0.729 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/braised-fish/58badb1383ef.webp"><img src="../web/images/dishes/braised-fish/58badb1383ef.webp" height="90"></a> | Korean braised cutlass fish-Galchi jorim-02.jpg | 0.423 | 0.751 | 19 | 看圖不正確：外國料理或外國做法；菜名排名第 19（最像薑母鴨） |
| <a href="../web/images/dishes/braised-fish/26b8285a0af3.webp"><img src="../web/images/dishes/braised-fish/26b8285a0af3.webp" height="90"></a> | Braised fish head casserole.jpg | 0.421 | 0.700 | 6 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 6（最像左宗棠雞） |

### 滷肉飯（braised-pork-rice）：11 張停用 4 張

繼續使用：<a href="../web/images/pork.webp"><img src="../web/images/pork.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-1.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-1.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-26.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-26.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-19.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-19.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-20.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-20.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-44.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-44.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-35.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-35.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-24.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-24.webp" height="90"></a> | 魯肉飯/魯肉飯-24.jpg | 0.465 | 0.711 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-46.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-46.webp" height="90"></a> | 魯肉飯/魯肉飯-46.jpg | 0.425 | 0.631 | 6 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 6（最像肉圓） |
| <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-45.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-45.webp" height="90"></a> | 魯肉飯/魯肉飯-45.jpg | 0.422 | 0.547 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.547） |
| <a href="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-17.webp"><img src="../data/external/tw-dataset-2024/braised-pork-rice/%E9%AD%AF%E8%82%89%E9%A3%AF-17.webp" height="90"></a> | 魯肉飯/魯肉飯-17.jpg | 0.451 | 0.696 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 滷豆腐（braised-tofu）：3 張停用 3 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/braised-tofu/a9577e546335.webp"><img src="../web/images/dishes/braised-tofu/a9577e546335.webp" height="90"></a> | Food 魚皮湯, 煎魚腸, 滷豆腐, 煎魚肚, 魚鬆飯, 古早味乾麵線, 景庭, 景庭虱目魚專賣店, 景庭台南古早味, 台北 (14286554643).jpg | 0.405 | 0.680 | 46 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 46（最像陽春麵） |
| <a href="../web/images/dishes/braised-tofu/4fcfff44f000.webp"><img src="../web/images/dishes/braised-tofu/4fcfff44f000.webp" height="90"></a> | Skyline view from Dadaocheng Wharf 20130827.jpg | 0.323 | 0.547 | 172 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 172（最像饅頭）；和菜名的相似度低（0.323）；和同一道菜的其他照片不像（0.547） |
| <a href="../web/images/dishes/braised-tofu/0e520effda74.webp"><img src="../web/images/dishes/braised-tofu/0e520effda74.webp" height="90"></a> | Food 滷肉飯, 海鮮粥, 海產粥, 煎魚肚, 煎魚腸, 肉燥油條, 滷油豆腐, 滷丸, 香腸, 荷包蛋, 南明肉燥飯, 自強夜市, 高雄 (15749506952).jpg | 0.368 | 0.678 | 70 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 70（最像虱目魚粥）；和菜名的相似度低（0.368） |

### 珍珠奶茶（bubble-tea）：11 張停用 7 張

繼續使用：<a href="../web/images/tea.webp"><img src="../web/images/tea.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-29.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-29.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-10.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-10.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-25.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-25.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-34.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-34.webp" height="90"></a> | 珍珠奶茶/珍珠奶茶-34.jpg | 0.408 | 0.551 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.551） |
| <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-31.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-31.webp" height="90"></a> | 珍珠奶茶/珍珠奶茶-31.jpg | 0.476 | 0.672 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-45.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-45.webp" height="90"></a> | 珍珠奶茶/珍珠奶茶-45.jpg | 0.470 | 0.668 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-22.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-22.webp" height="90"></a> | 珍珠奶茶/珍珠奶茶-22.jpg | 0.415 | 0.635 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-23.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-23.webp" height="90"></a> | 珍珠奶茶/珍珠奶茶-23.jpg | 0.387 | 0.584 | 71 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 71（最像燒仙草）；和菜名的相似度低（0.387）；和同一道菜的其他照片不像（0.584） |
| <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-2.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-2.webp" height="90"></a> | 珍珠奶茶/珍珠奶茶-2.jpg | 0.471 | 0.659 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-20.webp"><img src="../data/external/tw-dataset-2024/bubble-tea/%E7%8F%8D%E7%8F%A0%E5%A5%B6%E8%8C%B6-20.webp" height="90"></a> | 珍珠奶茶/珍珠奶茶-20.jpg | 0.310 | 0.582 | 125 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 125（最像年糕）；和菜名的相似度低（0.310）；和同一道菜的其他照片不像（0.582） |

### 燒仙草（burning-grass-jelly）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/burning-grass-jelly/6188ceb38f8e.webp"><img src="../web/images/dishes/burning-grass-jelly/6188ceb38f8e.webp" height="60"></a> <a href="../web/images/dishes/burning-grass-jelly/f0ecd651d0c5.webp"><img src="../web/images/dishes/burning-grass-jelly/f0ecd651d0c5.webp" height="60"></a> <a href="../web/images/dishes/burning-grass-jelly/2659cbbd9a4b.webp"><img src="../web/images/dishes/burning-grass-jelly/2659cbbd9a4b.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/burning-grass-jelly/9de0d9757a3c.webp"><img src="../web/images/dishes/burning-grass-jelly/9de0d9757a3c.webp" height="90"></a> | Grass Jelly-1.JPG | 0.505 | 0.764 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/burning-grass-jelly/744ca9ef1dc8.webp"><img src="../web/images/dishes/burning-grass-jelly/744ca9ef1dc8.webp" height="90"></a> | YosriCincau.jpg | 0.485 | 0.795 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |

### 高麗菜捲（cabbage-roll）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/cabbage-roll/0aa6ad5f4d10.webp"><img src="../web/images/dishes/cabbage-roll/0aa6ad5f4d10.webp" height="60"></a> <a href="../web/images/dishes/cabbage-roll/738919655d14.webp"><img src="../web/images/dishes/cabbage-roll/738919655d14.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/cabbage-roll/3f7a5477b95c.webp"><img src="../web/images/dishes/cabbage-roll/3f7a5477b95c.webp" height="90"></a> | Kalam dolmasi Azerbaijan.jpg | 0.448 | 0.749 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/cabbage-roll/1f315b7feca5.webp"><img src="../web/images/dishes/cabbage-roll/1f315b7feca5.webp" height="90"></a> | Postna sarma (vegetarian sarma, Cuisine of Serbia).jpg | 0.447 | 0.753 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/cabbage-roll/d57509b442e5.webp"><img src="../web/images/dishes/cabbage-roll/d57509b442e5.webp" height="90"></a> | Korean cuisine-Baechuseon-01.jpg | 0.477 | 0.749 | 2 | 看圖不正確：外國料理或外國做法 |

### 草仔粿（caozai-guo）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/caozai-guo.webp"><img src="../web/images/dishes/caozai-guo.webp" height="60"></a> <a href="../web/images/dishes/caozai-guo/3dbaac5df766.webp"><img src="../web/images/dishes/caozai-guo/3dbaac5df766.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/caozai-guo/f705c5c69709.webp"><img src="../web/images/dishes/caozai-guo/f705c5c69709.webp" height="90"></a> | 仁利菜包店頭照片.jpg | 0.442 | 0.628 | 3 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；和同一道菜的其他照片不像（0.628） |
| <a href="../web/images/dishes/caozai-guo/8841b97f9e84.webp"><img src="../web/images/dishes/caozai-guo/8841b97f9e84.webp" height="90"></a> | 鹹花豆.jpg | 0.463 | 0.682 | 4 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/caozai-guo/23e63d9c4a33.webp"><img src="../web/images/dishes/caozai-guo/23e63d9c4a33.webp" height="90"></a> | Distributing auspicious offerings at the Yuanjiao Festival of Nanliao Fumei Temple.jpg | 0.357 | 0.580 | 28 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 28（最像鹹水雞）；和菜名的相似度低（0.357）；和同一道菜的其他照片不像（0.580） |

### 嘉義火雞肉飯（chiayi-turkey-rice）：5 張停用 1 張

繼續使用：<a href="../web/images/chicken.webp"><img src="../web/images/chicken.webp" height="60"></a> <a href="../web/images/dishes/chiayi-turkey-rice/b94c4f7e8c2e.webp"><img src="../web/images/dishes/chiayi-turkey-rice/b94c4f7e8c2e.webp" height="60"></a> <a href="../web/images/dishes/chiayi-turkey-rice/afaa18992fea.webp"><img src="../web/images/dishes/chiayi-turkey-rice/afaa18992fea.webp" height="60"></a> <a href="../web/images/dishes/chiayi-turkey-rice/a12f54a67147.webp"><img src="../web/images/dishes/chiayi-turkey-rice/a12f54a67147.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/chiayi-turkey-rice/15ad8d1ef1c9.webp"><img src="../web/images/dishes/chiayi-turkey-rice/15ad8d1ef1c9.webp" height="90"></a> | Bowl of Chiayi turkey rice 2006-10-07.jpg | 0.475 | 0.845 | 12 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 12（最像麻醬麵） |

### 雞腳（chicken-feet）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/chicken-feet/903c2521cdea.webp"><img src="../web/images/dishes/chicken-feet/903c2521cdea.webp" height="60"></a> <a href="../web/images/dishes/chicken-feet/c616a9fdc618.webp"><img src="../web/images/dishes/chicken-feet/c616a9fdc618.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/chicken-feet/7a3366b43ede.webp"><img src="../web/images/dishes/chicken-feet/7a3366b43ede.webp" height="90"></a> | Chicken feet. Hong Kong. (16841735339).jpg | 0.418 | 0.692 | 15 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 15（最像糖葫蘆） |
| <a href="../web/images/dishes/chicken-feet/1d9425c532c4.webp"><img src="../web/images/dishes/chicken-feet/1d9425c532c4.webp" height="90"></a> | Chicken foot on rice.jpg | 0.459 | 0.702 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/chicken-feet/28478cc4c86f.webp"><img src="../web/images/dishes/chicken-feet/28478cc4c86f.webp" height="90"></a> | Chicken feet packaged.jpg | 0.426 | 0.646 | 2 | 看圖不正確：包裝或還沒煮的半成品 |

### 雞腿飯（chicken-leg-rice）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/chicken-leg-rice/ea40ec19cec1.webp"><img src="../web/images/dishes/chicken-leg-rice/ea40ec19cec1.webp" height="60"></a> <a href="../web/images/dishes/chicken-leg-rice/1dc633615409.webp"><img src="../web/images/dishes/chicken-leg-rice/1dc633615409.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/chicken-leg-rice/ec350e198966.webp"><img src="../web/images/dishes/chicken-leg-rice/ec350e198966.webp" height="90"></a> | HK KFC 肯德基 food product February chicken leg and homemade rice 2022 SS2 01.jpg | 0.506 | 0.863 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/chicken-leg-rice/40b76b49358d.webp"><img src="../web/images/dishes/chicken-leg-rice/40b76b49358d.webp" height="90"></a> | HK KFC 肯德基 food product February chicken leg and homemade rice 2022 SS2 02.jpg | 0.508 | 0.849 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/chicken-leg-rice/0714922e2972.webp"><img src="../web/images/dishes/chicken-leg-rice/0714922e2972.webp" height="90"></a> | Fried Chicken Leg & Fried Egg with Rice.jpg | 0.506 | 0.827 | 1 | 看圖不正確：外國料理或外國做法 |

### 海南雞飯（chicken-rice-hainan）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/chicken-rice-hainan.webp"><img src="../web/images/dishes/chicken-rice-hainan.webp" height="60"></a> <a href="../web/images/dishes/chicken-rice-hainan/0e3abbea7505.webp"><img src="../web/images/dishes/chicken-rice-hainan/0e3abbea7505.webp" height="60"></a> <a href="../web/images/dishes/chicken-rice-hainan/6325664b9e3f.webp"><img src="../web/images/dishes/chicken-rice-hainan/6325664b9e3f.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/chicken-rice-hainan/a9829b790ab4.webp"><img src="../web/images/dishes/chicken-rice-hainan/a9829b790ab4.webp" height="90"></a> | Hainanese Chicken Rice, with asparagus.jpg | 0.524 | 0.883 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/chicken-rice-hainan/4d2bdc786de4.webp"><img src="../web/images/dishes/chicken-rice-hainan/4d2bdc786de4.webp" height="90"></a> | Hainanese Chicken Rice, with fried egg and buttermilk fried chicken skin.jpg | 0.491 | 0.863 | 1 | 看圖不正確：外國料理或外國做法 |

### 蛤蜊湯（clam-soup）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/clam-soup/f118f9b2d1d9.webp"><img src="../web/images/dishes/clam-soup/f118f9b2d1d9.webp" height="60"></a> <a href="../web/images/dishes/clam-soup/530ffe55bf0f.webp"><img src="../web/images/dishes/clam-soup/530ffe55bf0f.webp" height="60"></a> <a href="../web/images/dishes/clam-soup/241c3c566fce.webp"><img src="../web/images/dishes/clam-soup/241c3c566fce.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/clam-soup/85f296863384.webp"><img src="../web/images/dishes/clam-soup/85f296863384.webp" height="90"></a> | Korean clam soup with spinach.jpg | 0.491 | 0.843 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/clam-soup/067f7037f2b4.webp"><img src="../web/images/dishes/clam-soup/067f7037f2b4.webp" height="90"></a> | Korean cuisine-Jeju Island-Obunjagi ttukbaegi-01.jpg | 0.467 | 0.820 | 1 | 看圖不正確：外國料理或外國做法 |

### 棺材板（coffin-bread）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/coffin-bread.webp"><img src="../web/images/dishes/coffin-bread.webp" height="90"></a> | Coffin sandwich 2, Dec 06.JPG | 0.405 | 0.816 | 77 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 77（最像臭豆腐） |
| <a href="../web/images/dishes/coffin-bread/e32a7d23021c.webp"><img src="../web/images/dishes/coffin-bread/e32a7d23021c.webp" height="90"></a> | Coffin bread - Tainan, Taiwan (2017).jpg | 0.418 | 0.836 | 19 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 19（最像蝦捲） |
| <a href="../web/images/dishes/coffin-bread/336631df1eb2.webp"><img src="../web/images/dishes/coffin-bread/336631df1eb2.webp" height="90"></a> | 2010-02-18 Coffin Sandwich.jpg | 0.404 | 0.821 | 90 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 90（最像米粉湯） |
| <a href="../web/images/dishes/coffin-bread/ed6def51febe.webp"><img src="../web/images/dishes/coffin-bread/ed6def51febe.webp" height="90"></a> | Kuangtsaibang.jpg | 0.427 | 0.833 | 12 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 12（最像炸鮮奶） |
| <a href="../web/images/dishes/coffin-bread/0057b4a84e4a.webp"><img src="../web/images/dishes/coffin-bread/0057b4a84e4a.webp" height="90"></a> | Coffin bread model at Black Bridge Sausage Museum 20131103.jpg | 0.415 | 0.808 | 31 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 31（最像饅頭） |

### 涼麵（cold-noodles）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/cold-noodles.webp"><img src="../web/images/dishes/cold-noodles.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/cold-noodles/9ac2798e2b07.webp"><img src="../web/images/dishes/cold-noodles/9ac2798e2b07.webp" height="90"></a> | Taiwanese food Cold Peanut Noodles, Sesame Noodles, white Paocai.jpg | 0.426 | 0.755 | 10 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 10（最像擔擔麵） |
| <a href="../web/images/dishes/cold-noodles/9f4ad7659c83.webp"><img src="../web/images/dishes/cold-noodles/9f4ad7659c83.webp" height="90"></a> | Hiyashi chuka 001.jpg | 0.472 | 0.804 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/cold-noodles/0a010fbe5160.webp"><img src="../web/images/dishes/cold-noodles/0a010fbe5160.webp" height="90"></a> | Hiyashi chuka 002.jpg | 0.456 | 0.802 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/cold-noodles/dd78b4bc4d32.webp"><img src="../web/images/dishes/cold-noodles/dd78b4bc4d32.webp" height="90"></a> | Hiyashi chuka 02.jpg | 0.461 | 0.797 | 1 | 看圖不正確：外國料理或外國做法 |

### 涼拌豆腐（cold-tofu）：1 張停用 1 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/cold-tofu/9c2ece119e11.webp"><img src="../web/images/dishes/cold-tofu/9c2ece119e11.webp" height="90"></a> | Dinner at Terre à Terre 2023-07-30.jpg | 0.372 | — | 30 | 看圖不正確：外國料理或外國做法；菜名排名第 30（最像三杯中卷）；和菜名的相似度低（0.372） |

### 地瓜粥（congee-sweet-potato）：4 張停用 4 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/congee-sweet-potato/b3b3bda858e2.webp"><img src="../web/images/dishes/congee-sweet-potato/b3b3bda858e2.webp" height="90"></a> | Make corn porridge 2021-02-05.jpg | 0.450 | 0.638 | 4 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/congee-sweet-potato/529dfd2d5c43.webp"><img src="../web/images/dishes/congee-sweet-potato/529dfd2d5c43.webp" height="90"></a> | Make corn porridge 2021-02-05 1.jpg | 0.421 | 0.619 | 21 | 看圖不正確：外國料理或外國做法；菜名排名第 21（最像臭豆腐）；和同一道菜的其他照片不像（0.619） |
| <a href="../web/images/dishes/congee-sweet-potato/72dc72b1169d.webp"><img src="../web/images/dishes/congee-sweet-potato/72dc72b1169d.webp" height="90"></a> | Purple sweet potato and black rice porridge.jpg | 0.333 | 0.566 | 43 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 43（最像擂茶）；和菜名的相似度低（0.333）；和同一道菜的其他照片不像（0.566） |
| <a href="../web/images/dishes/congee-sweet-potato/a0c851c3dbfa.webp"><img src="../web/images/dishes/congee-sweet-potato/a0c851c3dbfa.webp" height="90"></a> | Yonghui purple sweet potato and black rice porridge.jpg | 0.351 | 0.545 | 27 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 27（最像芋圓）；和菜名的相似度低（0.351）；和同一道菜的其他照片不像（0.545） |

### 玉米濃湯（corn-soup）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/corn-soup/89dfe01ab653.webp"><img src="../web/images/dishes/corn-soup/89dfe01ab653.webp" height="60"></a> <a href="../web/images/dishes/corn-soup/a42ee331882e.webp"><img src="../web/images/dishes/corn-soup/a42ee331882e.webp" height="60"></a> <a href="../web/images/dishes/corn-soup/2b09f602e4b9.webp"><img src="../web/images/dishes/corn-soup/2b09f602e4b9.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/corn-soup/382647094b04.webp"><img src="../web/images/dishes/corn-soup/382647094b04.webp" height="90"></a> | Corn soup.jpg | 0.490 | 0.778 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/corn-soup/c1c1e88dac4d.webp"><img src="../web/images/dishes/corn-soup/c1c1e88dac4d.webp" height="90"></a> | Crawfish Corn Bisque at Cafe Rue Orleans.jpg | 0.466 | 0.804 | 1 | 看圖不正確：外國料理或外國做法 |

### 咖哩飯（curry-rice）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/curry-rice/d3a06b2d25e5.webp"><img src="../web/images/dishes/curry-rice/d3a06b2d25e5.webp" height="60"></a> <a href="../web/images/dishes/curry-rice/761ec4b6d7fc.webp"><img src="../web/images/dishes/curry-rice/761ec4b6d7fc.webp" height="60"></a> <a href="../web/images/dishes/curry-rice/bcf02cbcd756.webp"><img src="../web/images/dishes/curry-rice/bcf02cbcd756.webp" height="60"></a> <a href="../web/images/dishes/curry-rice/4224366cf1e9.webp"><img src="../web/images/dishes/curry-rice/4224366cf1e9.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/curry-rice/16530500ae34.webp"><img src="../web/images/dishes/curry-rice/16530500ae34.webp" height="90"></a> | Curry Beef Omelette Rice (Taiwan).jpg | 0.447 | 0.725 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |

### 蛋餅（dan-bing）：10 張停用 8 張

繼續使用：<a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-13.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-13.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-10.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-10.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-3.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-3.webp" height="90"></a> | 蛋餅/蛋餅-3.jpg | 0.414 | 0.600 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.600） |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-26.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-26.webp" height="90"></a> | 蛋餅/蛋餅-26.jpg | 0.438 | 0.658 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-14.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-14.webp" height="90"></a> | 蛋餅/蛋餅-14.jpg | 0.493 | 0.677 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-42.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-42.webp" height="90"></a> | 蛋餅/蛋餅-42.jpg | 0.364 | 0.569 | 50 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 50（最像豆花）；和菜名的相似度低（0.364）；和同一道菜的其他照片不像（0.569） |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-21.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-21.webp" height="90"></a> | 蛋餅/蛋餅-21.jpg | 0.442 | 0.681 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-7.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-7.webp" height="90"></a> | 蛋餅/蛋餅-7.jpg | 0.430 | 0.539 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.539） |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-17.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-17.webp" height="90"></a> | 蛋餅/蛋餅-17.jpg | 0.403 | 0.570 | 15 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 15（最像米苔目）；和同一道菜的其他照片不像（0.570） |
| <a href="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-37.webp"><img src="../data/external/tw-dataset-2024/dan-bing/%E8%9B%8B%E9%A4%85-37.webp" height="90"></a> | 蛋餅/蛋餅-37.jpg | 0.390 | 0.659 | 23 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 23（最像鳳梨蝦球）；和菜名的相似度低（0.390） |

### 擔仔麵（danzai-noodles）：10 張停用 10 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-26.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-26.webp" height="90"></a> | 擔仔麵/擔仔麵-26.jpg | 0.447 | 0.654 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-13.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-13.webp" height="90"></a> | 擔仔麵/擔仔麵-13.jpg | 0.377 | 0.606 | 29 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 29（最像仙草）；和菜名的相似度低（0.377）；和同一道菜的其他照片不像（0.606） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-10.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-10.webp" height="90"></a> | 擔仔麵/擔仔麵-10.jpg | 0.418 | 0.606 | 14 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 14（最像關東煮）；和同一道菜的其他照片不像（0.606） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-6.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-6.webp" height="90"></a> | 擔仔麵/擔仔麵-6.jpg | 0.389 | 0.605 | 21 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 21（最像海南雞飯）；和菜名的相似度低（0.389）；和同一道菜的其他照片不像（0.605） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-41.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-41.webp" height="90"></a> | 擔仔麵/擔仔麵-41.jpg | 0.363 | 0.569 | 12 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 12（最像仙草）；和菜名的相似度低（0.363）；和同一道菜的其他照片不像（0.569） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-31.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-31.webp" height="90"></a> | 擔仔麵/擔仔麵-31.jpg | 0.398 | 0.545 | 9 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 9（最像乾麵）；和同一道菜的其他照片不像（0.545） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-32.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-32.webp" height="90"></a> | 擔仔麵/擔仔麵-32.jpg | 0.451 | 0.611 | 2 | 建議加回：看圖是這道菜，只是分數低；和同一道菜的其他照片不像（0.611） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-29.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-29.webp" height="90"></a> | 擔仔麵/擔仔麵-29.jpg | 0.374 | 0.570 | 36 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 36（最像太陽餅）；和菜名的相似度低（0.374）；和同一道菜的其他照片不像（0.570） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-28.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-28.webp" height="90"></a> | 擔仔麵/擔仔麵-28.jpg | 0.372 | 0.570 | 19 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 19（最像花枝丸）；和菜名的相似度低（0.372）；和同一道菜的其他照片不像（0.570） |
| <a href="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-37.webp"><img src="../data/external/tw-dataset-2024/danzai-noodles/%E6%93%94%E4%BB%94%E9%BA%B5-37.webp" height="90"></a> | 擔仔麵/擔仔麵-37.jpg | 0.413 | 0.653 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 東坡肉（dongpo-pork）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/dongpo-pork/ebcbd824f323.webp"><img src="../web/images/dishes/dongpo-pork/ebcbd824f323.webp" height="60"></a> <a href="../web/images/dishes/dongpo-pork/c7a4eda601f1.webp"><img src="../web/images/dishes/dongpo-pork/c7a4eda601f1.webp" height="60"></a> <a href="../web/images/dishes/dongpo-pork/53045b7773f3.webp"><img src="../web/images/dishes/dongpo-pork/53045b7773f3.webp" height="60"></a> <a href="../web/images/dishes/dongpo-pork/e3c2f93cc68e.webp"><img src="../web/images/dishes/dongpo-pork/e3c2f93cc68e.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/dongpo-pork/8fdd421b5f1a.webp"><img src="../web/images/dishes/dongpo-pork/8fdd421b5f1a.webp" height="90"></a> | 東坡肉.jpg | 0.449 | 0.770 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |

### 菜脯蛋（dried-radish-omelette）：2 張停用 1 張

繼續使用：<a href="../web/images/dishes/dried-radish-omelette/8defc9fbe8b6.webp"><img src="../web/images/dishes/dried-radish-omelette/8defc9fbe8b6.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/dried-radish-omelette/0355a25e7f8f.webp"><img src="../web/images/dishes/dried-radish-omelette/0355a25e7f8f.webp" height="90"></a> | Vermicelles, œufs au radis salé et marmite de mouton.jpg | 0.380 | 0.675 | 101 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 101（最像魚湯米粉）；和菜名的相似度低（0.380） |

### 醉雞（drunken-chicken）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/drunken-chicken.webp"><img src="../web/images/dishes/drunken-chicken.webp" height="60"></a> <a href="../web/images/dishes/drunken-chicken/5dd099809b27.webp"><img src="../web/images/dishes/drunken-chicken/5dd099809b27.webp" height="60"></a> <a href="../web/images/dishes/drunken-chicken/3b1a2ab60419.webp"><img src="../web/images/dishes/drunken-chicken/3b1a2ab60419.webp" height="60"></a> <a href="../web/images/dishes/drunken-chicken/5be7ba2d44ff.webp"><img src="../web/images/dishes/drunken-chicken/5be7ba2d44ff.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/drunken-chicken/5e706fed80c6.webp"><img src="../web/images/dishes/drunken-chicken/5e706fed80c6.webp" height="90"></a> | Kai rom khwan.jpg | 0.466 | 0.794 | 1 | 看圖不正確：外國料理或外國做法 |

### 鴨血（duck-blood）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/duck-blood.webp"><img src="../web/images/dishes/duck-blood.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/duck-blood/63c5107b76fe.webp"><img src="../web/images/dishes/duck-blood/63c5107b76fe.webp" height="90"></a> | Tiết canh vịt (92161).jpg | 0.468 | 0.794 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/duck-blood/4adc1ee66b70.webp"><img src="../web/images/dishes/duck-blood/4adc1ee66b70.webp" height="90"></a> | Tiết canh vịt (46800).jpg | 0.405 | 0.766 | 13 | 看圖不正確：外國料理或外國做法；菜名排名第 13（最像擂茶） |
| <a href="../web/images/dishes/duck-blood/3b3d798ede68.webp"><img src="../web/images/dishes/duck-blood/3b3d798ede68.webp" height="90"></a> | Duck blood brick.jpg | 0.436 | 0.652 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/duck-blood/1812c039f49f.webp"><img src="../web/images/dishes/duck-blood/1812c039f49f.webp" height="90"></a> | Tiết canh vịt.jpg | 0.419 | 0.752 | 7 | 看圖不正確：外國料理或外國做法；菜名排名第 7（最像草仔粿） |

### 鴨舌（duck-tongue）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/duck-tongue/3dc3830960e0.webp"><img src="../web/images/dishes/duck-tongue/3dc3830960e0.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/duck-tongue/946ce61f5d47.webp"><img src="../web/images/dishes/duck-tongue/946ce61f5d47.webp" height="90"></a> | Chilled duck tongue.jpg | 0.473 | 0.803 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/duck-tongue/60fb057db31e.webp"><img src="../web/images/dishes/duck-tongue/60fb057db31e.webp" height="90"></a> | Duck tongue, cooked - 01.jpg | 0.437 | 0.831 | 6 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 6（最像滷味） |
| <a href="../web/images/dishes/duck-tongue/d258df00c567.webp"><img src="../web/images/dishes/duck-tongue/d258df00c567.webp" height="90"></a> | Duck tongue.jpg | 0.435 | 0.794 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/duck-tongue/d4a0739a0800.webp"><img src="../web/images/dishes/duck-tongue/d4a0739a0800.webp" height="90"></a> | Duck tongue, cooked - 02.jpg | 0.432 | 0.839 | 6 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 6（最像滷味） |

### 鱔魚意麵（eel-noodles）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/eel-noodles/11f25d2b6c77.webp"><img src="../web/images/dishes/eel-noodles/11f25d2b6c77.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/eel-noodles/5ceb1a2eade7.webp"><img src="../web/images/dishes/eel-noodles/5ceb1a2eade7.webp" height="90"></a> | 台南土魠魚羹 (14370940821).jpg | 0.394 | 0.703 | 42 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 42（最像魚湯米粉） |
| <a href="../web/images/dishes/eel-noodles/9db8899f2eda.webp"><img src="../web/images/dishes/eel-noodles/9db8899f2eda.webp" height="90"></a> | 蚵仔煎 (2171257403).jpg | 0.475 | 0.732 | 8 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 8（最像蚵仔煎） |
| <a href="../web/images/dishes/eel-noodles/a82f560c2e6b.webp"><img src="../web/images/dishes/eel-noodles/a82f560c2e6b.webp" height="90"></a> | 15-台南早餐富盛號碗粿 (29484620896).jpg | 0.397 | 0.718 | 73 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 73（最像碗粿） |
| <a href="../web/images/dishes/eel-noodles/a51dbe180c9f.webp"><img src="../web/images/dishes/eel-noodles/a51dbe180c9f.webp" height="90"></a> | 丹丹漢堡 Dain Dain Burger (30957912775).jpg | 0.331 | 0.655 | 177 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 177（最像甜不辣）；和菜名的相似度低（0.331） |

### 雞蛋糕（egg-cake）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/egg-cake/ebb84ddea318.webp"><img src="../web/images/dishes/egg-cake/ebb84ddea318.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/egg-cake/0edf2ab6dee5.webp"><img src="../web/images/dishes/egg-cake/0edf2ab6dee5.webp" height="90"></a> | In suite breakfast experience (3119861609).jpg | 0.331 | 0.618 | 43 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 43（最像鳳梨蝦球）；和菜名的相似度低（0.331）；和同一道菜的其他照片不像（0.618） |
| <a href="../web/images/dishes/egg-cake/ea08a7decc93.webp"><img src="../web/images/dishes/egg-cake/ea08a7decc93.webp" height="90"></a> | Food 雞蛋糕, 原味雞蛋糕, 韓國雞蛋糕, 韓味不二, 台北 (13918186339).jpg | 0.449 | 0.725 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/egg-cake/79e123ed8ccb.webp"><img src="../web/images/dishes/egg-cake/79e123ed8ccb.webp" height="90"></a> | HK Food Egg-Cake 雞蛋糕.jpg | 0.441 | 0.679 | 18 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 18（最像鳳梨酥） |
| <a href="../web/images/dishes/egg-cake/a7b012ea6e13.webp"><img src="../web/images/dishes/egg-cake/a7b012ea6e13.webp" height="90"></a> | 20250806 202503 Daqing night market eggcake booth.jpg | 0.449 | 0.659 | 2 | 看圖不正確：店面、招牌、街景或人，看不到這道菜 |

### 蛋塔（egg-tart）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/egg-tart/9634041dede3.webp"><img src="../web/images/dishes/egg-tart/9634041dede3.webp" height="60"></a> <a href="../web/images/dishes/egg-tart/609a5379ae6e.webp"><img src="../web/images/dishes/egg-tart/609a5379ae6e.webp" height="60"></a> <a href="../web/images/dishes/egg-tart/d0a3241554be.webp"><img src="../web/images/dishes/egg-tart/d0a3241554be.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/egg-tart/8d041d03db6b.webp"><img src="../web/images/dishes/egg-tart/8d041d03db6b.webp" height="90"></a> | Porto -i---i- (40992589741).jpg | 0.438 | 0.763 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/egg-tart/4cda75a2af04.webp"><img src="../web/images/dishes/egg-tart/4cda75a2af04.webp" height="90"></a> | Pastéis de Belém -1.jpg | 0.454 | 0.741 | 2 | 看圖不正確：外國料理或外國做法 |

### 塔香茄子（eggplant-basil）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/eggplant-basil/be98c7aa33d2.webp"><img src="../web/images/dishes/eggplant-basil/be98c7aa33d2.webp" height="90"></a> | Fried egg plant with Japanese basil (9291002707).jpg | 0.480 | 0.730 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/eggplant-basil/5f3c665907ca.webp"><img src="../web/images/dishes/eggplant-basil/5f3c665907ca.webp" height="90"></a> | Penne with eggplant and basil in yogurt-tomato sauce.jpg | 0.436 | 0.724 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/eggplant-basil/c19a9846cb68.webp"><img src="../web/images/dishes/eggplant-basil/c19a9846cb68.webp" height="90"></a> | Vegan Thai Basil Eggplant (14271347306).jpg | 0.434 | 0.706 | 6 | 看圖不正確：外國料理或外國做法；菜名排名第 6（最像宮保雞丁） |
| <a href="../web/images/dishes/eggplant-basil/e1d6e771b843.webp"><img src="../web/images/dishes/eggplant-basil/e1d6e771b843.webp" height="90"></a> | Pizza with roasted eggplant, marinara, spicy breadcrumbs, parmigiana, basil - San Francisco, CA.jpg | 0.416 | 0.733 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/eggplant-basil/ba5ad49e9718.webp"><img src="../web/images/dishes/eggplant-basil/ba5ad49e9718.webp" height="90"></a> | The Food at Davids Kitchen 029.jpg | 0.401 | 0.717 | 6 | 看圖不正確：外國料理或外國做法；菜名排名第 6（最像烤杏鮑菇） |

### 魚丸湯（fish-ball-soup）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fish-ball-soup/335625bb4c15.webp"><img src="../web/images/dishes/fish-ball-soup/335625bb4c15.webp" height="90"></a> | Beef Balls and Fish Ball with Huaishan Noodle Soup.jpg | 0.453 | 0.795 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fish-ball-soup/2ffa4ca63029.webp"><img src="../web/images/dishes/fish-ball-soup/2ffa4ca63029.webp" height="90"></a> | Fish Ball Hor Fun Rice Noodle Soup Salt-Baked Chicken Rice - Hakka Teahouse, Glen Waverley AUD9 lunch special.jpg | 0.460 | 0.825 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fish-ball-soup/419fd023a899.webp"><img src="../web/images/dishes/fish-ball-soup/419fd023a899.webp" height="90"></a> | Beef briskets and Octopus balls and Fish Dumplings with noodle soup in Causeway Bay.jpg | 0.451 | 0.804 | 14 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 14（最像豬腳麵線） |
| <a href="../web/images/dishes/fish-ball-soup/5803e9a0f91d.webp"><img src="../web/images/dishes/fish-ball-soup/5803e9a0f91d.webp" height="90"></a> | Tomyam fish ball and Chinese fried fish saugage noodle soup.jpg | 0.441 | 0.807 | 15 | 看圖不正確：外國料理或外國做法；菜名排名第 15（最像米苔目） |
| <a href="../web/images/dishes/fish-ball-soup/be3245852a79.webp"><img src="../web/images/dishes/fish-ball-soup/be3245852a79.webp" height="90"></a> | Fish ball soup noodle.jpg | 0.453 | 0.824 | 7 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 7（最像陽春麵） |

### 魚湯米粉（fish-soup-rice-noodles）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fish-soup-rice-noodles/79f8a4054410.webp"><img src="../web/images/dishes/fish-soup-rice-noodles/79f8a4054410.webp" height="90"></a> | Cantonese style fishballs and fish eggs rice noodles at Tseuen Wan.jpg | 0.491 | 0.877 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fish-soup-rice-noodles/eda972386d41.webp"><img src="../web/images/dishes/fish-soup-rice-noodles/eda972386d41.webp" height="90"></a> | Cantonese Fishballs and Fish Silces Rice Noodles Soup.jpg | 0.490 | 0.883 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fish-soup-rice-noodles/80abdf4d7243.webp"><img src="../web/images/dishes/fish-soup-rice-noodles/80abdf4d7243.webp" height="90"></a> | Fish Head Noodle in Malaysia.jpg | 0.504 | 0.817 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fish-soup-rice-noodles/963b01f12906.webp"><img src="../web/images/dishes/fish-soup-rice-noodles/963b01f12906.webp" height="90"></a> | Noodles soup with fish bars and fish dumpling and octopus ball.jpg | 0.487 | 0.856 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fish-soup-rice-noodles/071b350f72c3.webp"><img src="../web/images/dishes/fish-soup-rice-noodles/071b350f72c3.webp" height="90"></a> | Fish Dumplings and Beef brisket and Octopus Ball Rice Noodle Soup from Fu Hing Noodle Shop in Yuen Long.jpg | 0.478 | 0.854 | 6 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 6（最像陽春麵） |

### 四神湯（four-herb-soup）：10 張停用 4 張

繼續使用：<a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-11.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-11.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-32.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-32.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-19.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-19.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-10.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-10.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-49.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-49.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-26.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-26.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-22.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-22.webp" height="90"></a> | 四神湯/四神湯-22.jpg | 0.420 | 0.704 | 21 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 21（最像油豆腐細粉） |
| <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-3.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-3.webp" height="90"></a> | 四神湯/四神湯-3.jpg | 0.388 | 0.602 | 6 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 6（最像杏仁豆腐）；和菜名的相似度低（0.388）；和同一道菜的其他照片不像（0.602） |
| <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-42.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-42.webp" height="90"></a> | 四神湯/四神湯-42.jpg | 0.464 | 0.578 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.578） |
| <a href="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-24.webp"><img src="../data/external/tw-dataset-2024/four-herb-soup/%E5%9B%9B%E7%A5%9E%E6%B9%AF-24.webp" height="90"></a> | 四神湯/四神湯-24.jpg | 0.335 | 0.566 | 132 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 132（最像烏龍茶）；和菜名的相似度低（0.335）；和同一道菜的其他照片不像（0.566） |

### 水煎包（fried-bun）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/fried-bun/db6b89ac237b.webp"><img src="../web/images/dishes/fried-bun/db6b89ac237b.webp" height="60"></a> <a href="../web/images/dishes/fried-bun/6709480be60d.webp"><img src="../web/images/dishes/fried-bun/6709480be60d.webp" height="60"></a> <a href="../web/images/dishes/fried-bun/31a051b7030f.webp"><img src="../web/images/dishes/fried-bun/31a051b7030f.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-bun/7dd64bd7ee0a.webp"><img src="../web/images/dishes/fried-bun/7dd64bd7ee0a.webp" height="90"></a> | A clerk is readying shui jian bao in Taipei.jpg | 0.435 | 0.730 | 7 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 7（最像車輪餅） |
| <a href="../web/images/dishes/fried-bun/5974b5a917bb.webp"><img src="../web/images/dishes/fried-bun/5974b5a917bb.webp" height="90"></a> | Sunjingbao shop by Jim Epler in Taipei.jpg | 0.461 | 0.685 | 5 | 看圖不正確：店面、招牌、街景或人，看不到這道菜 |

### 雞排（fried-chicken-cutlet）：10 張停用 7 張

繼續使用：<a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-23.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-23.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-24.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-24.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-2.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-2.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-27.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-27.webp" height="90"></a> | 雞排/雞排-27.jpg | 0.439 | 0.690 | 9 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 9（最像酥炸蚵仔） |
| <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-21.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-21.webp" height="90"></a> | 雞排/雞排-21.jpg | 0.436 | 0.710 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-12.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-12.webp" height="90"></a> | 雞排/雞排-12.jpg | 0.354 | 0.517 | 81 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 81（最像客家小炒）；和菜名的相似度低（0.354）；和同一道菜的其他照片不像（0.517） |
| <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-11.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-11.webp" height="90"></a> | 雞排/雞排-11.jpg | 0.415 | 0.686 | 12 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 12（最像三杯雞） |
| <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-6.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-6.webp" height="90"></a> | 雞排/雞排-6.jpg | 0.460 | 0.705 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-0.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-0.webp" height="90"></a> | 雞排/雞排-0.jpg | 0.437 | 0.681 | 23 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 23（最像甜不辣） |
| <a href="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-47.webp"><img src="../data/external/tw-dataset-2024/fried-chicken-cutlet/%E9%9B%9E%E6%8E%92-47.webp" height="90"></a> | 雞排/雞排-47.jpg | 0.404 | 0.632 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 炸魚皮（fried-fish-skin）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/fried-fish-skin/dd663637f987.webp"><img src="../web/images/dishes/fried-fish-skin/dd663637f987.webp" height="60"></a> <a href="../web/images/dishes/fried-fish-skin/1602cb5ea9de.webp"><img src="../web/images/dishes/fried-fish-skin/1602cb5ea9de.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-fish-skin/b09cbcd18eeb.webp"><img src="../web/images/dishes/fried-fish-skin/b09cbcd18eeb.webp" height="90"></a> | HK 荃灣 Tsuen Wan 大壩街 Tai Pa Street restaurant 油炸魚皮 fried dried fish skin November 2021 SS2 01.jpg | 0.501 | 0.739 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fried-fish-skin/9f654fd42f8b.webp"><img src="../web/images/dishes/fried-fish-skin/9f654fd42f8b.webp" height="90"></a> | Triodon macropterus JNC2989 Spot.JPG | 0.382 | 0.605 | 14 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 14（最像壽司）；和菜名的相似度低（0.382）；和同一道菜的其他照片不像（0.605） |
| <a href="../web/images/dishes/fried-fish-skin/d3e6f131047c.webp"><img src="../web/images/dishes/fried-fish-skin/d3e6f131047c.webp" height="90"></a> | マルハゲの皮を剥いた姿PB112236.jpg | 0.400 | 0.655 | 6 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 6（最像紅燒魚） |

### 炸鮮奶（fried-milk）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/fried-milk/8eb403c20b6f.webp"><img src="../web/images/dishes/fried-milk/8eb403c20b6f.webp" height="60"></a> <a href="../web/images/dishes/fried-milk/95539a0a9afa.webp"><img src="../web/images/dishes/fried-milk/95539a0a9afa.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-milk/75a94d80b7f2.webp"><img src="../web/images/dishes/fried-milk/75a94d80b7f2.webp" height="90"></a> | Leche frita.jpg | 0.486 | 0.763 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-milk/7a4f3a0e1510.webp"><img src="../web/images/dishes/fried-milk/7a4f3a0e1510.webp" height="90"></a> | GD 廣東 Guangdong 佛山 Foshan 順德 Shunde 四季炖湯 Siji Duntang Chinese Restaurant food 炸鮮奶 fried milk January 2024 R12S 01.jpg | 0.395 | 0.737 | 5 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fried-milk/afab7e5ebeca.webp"><img src="../web/images/dishes/fried-milk/afab7e5ebeca.webp" height="90"></a> | French fries and halo-halo.jpg | 0.413 | 0.744 | 2 | 看圖不正確：外國料理或外國做法 |

### 炸香菇（fried-mushroom）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/fried-mushroom/f79c916125c4.webp"><img src="../web/images/dishes/fried-mushroom/f79c916125c4.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-mushroom/9975231890bb.webp"><img src="../web/images/dishes/fried-mushroom/9975231890bb.webp" height="90"></a> | Beer Food (2615195757).jpg | 0.465 | 0.687 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-mushroom/1b0ad042631e.webp"><img src="../web/images/dishes/fried-mushroom/1b0ad042631e.webp" height="90"></a> | Easy vegan pho (48839662497).jpg | 0.395 | 0.626 | 19 | 看圖不正確：外國料理或外國做法；菜名排名第 19（最像紅燒牛肉麵）；和同一道菜的其他照片不像（0.626） |
| <a href="../web/images/dishes/fried-mushroom/bd22d9e15ccd.webp"><img src="../web/images/dishes/fried-mushroom/bd22d9e15ccd.webp" height="90"></a> | Beef and Pea Pod Stir Fry (4423896316).jpg | 0.369 | 0.669 | 42 | 看圖不正確：外國料理或外國做法；菜名排名第 42（最像牛肉燴飯）；和菜名的相似度低（0.369） |
| <a href="../web/images/dishes/fried-mushroom/1b34c4f8a4cd.webp"><img src="../web/images/dishes/fried-mushroom/1b34c4f8a4cd.webp" height="90"></a> | Vegan BBQ Boss Loaded Waffle Fries - Brewhouse & Kitchen, Worthing 2026-06-08.jpg | 0.383 | 0.688 | 29 | 看圖不正確：外國料理或外國做法；菜名排名第 29（最像牛肉捲餅）；和菜名的相似度低（0.383） |

### 炒麵（fried-noodles）：4 張停用 4 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-noodles.webp"><img src="../web/images/dishes/fried-noodles.webp" height="90"></a> | Chow mein con carne y verduras - Restaurante chino «Mimi» de Puerto Iguazú.jpg | 0.472 | 0.778 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-noodles/2ef6969ccc64.webp"><img src="../web/images/dishes/fried-noodles/2ef6969ccc64.webp" height="90"></a> | Pancit bihon - seafood stir fried rice noodles.jpg | 0.455 | 0.812 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-noodles/980715b80f94.webp"><img src="../web/images/dishes/fried-noodles/980715b80f94.webp" height="90"></a> | TPE Cathay Pacific Business Class Lounge (4875285976).jpg | 0.435 | 0.748 | 14 | 看圖不正確：外國料理或外國做法；菜名排名第 14（最像擔仔麵） |
| <a href="../web/images/dishes/fried-noodles/4906d4cddb0b.webp"><img src="../web/images/dishes/fried-noodles/4906d4cddb0b.webp" height="90"></a> | Kung Pao Chicken (in Fresno, California) - 宮保雞丁（在加利福尼亞州的弗雷斯諾）.jpg | 0.380 | 0.761 | 44 | 看圖不正確：外國料理或外國做法；菜名排名第 44（最像宮保雞丁）；和菜名的相似度低（0.380） |

### 酥炸蚵仔（fried-oyster）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-oyster/96e25b97fd98.webp"><img src="../web/images/dishes/fried-oyster/96e25b97fd98.webp" height="90"></a> | DFC 0810 Crispy pan-fried oyster omelette topped with fresh bean sprouts and chopped scallions served sizzling on a hot cast-iron plate.jpg | 0.427 | 0.746 | 8 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 8（最像炸排骨） |
| <a href="../web/images/dishes/fried-oyster/3cd578f05e7e.webp"><img src="../web/images/dishes/fried-oyster/3cd578f05e7e.webp" height="90"></a> | Jamur crispy.jpg | 0.445 | 0.690 | 9 | 看圖不正確：外國料理或外國做法；菜名排名第 9（最像炸蝦） |
| <a href="../web/images/dishes/fried-oyster/ffb19016693a.webp"><img src="../web/images/dishes/fried-oyster/ffb19016693a.webp" height="90"></a> | DZ3 0635 Crispy Thai-style oyster omelette topped with fresh scallions - a savory street-food favorite from Sattahip.jpg | 0.397 | 0.710 | 34 | 看圖不正確：外國料理或外國做法；菜名排名第 34（最像蔥花捲） |
| <a href="../web/images/dishes/fried-oyster/cbf30bf8b50e.webp"><img src="../web/images/dishes/fried-oyster/cbf30bf8b50e.webp" height="90"></a> | Green Curry with Crispy Pulled Pork - Eem (cropped).jpg | 0.378 | 0.756 | 101 | 看圖不正確：外國料理或外國做法；菜名排名第 101（最像牛肉湯）；和菜名的相似度低（0.378） |
| <a href="../web/images/dishes/fried-oyster/d689771ef69f.webp"><img src="../web/images/dishes/fried-oyster/d689771ef69f.webp" height="90"></a> | Green Curry with Crispy Pulled Pork - Eem.jpg | 0.397 | 0.743 | 52 | 看圖不正確：外國料理或外國做法；菜名排名第 52（最像清蒸魚） |

### 炸排骨（fried-pork-chop）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/fried-pork-chop/5e71a0681b16.webp"><img src="../web/images/dishes/fried-pork-chop/5e71a0681b16.webp" height="60"></a> <a href="../web/images/dishes/fried-pork-chop/e4dba71048d0.webp"><img src="../web/images/dishes/fried-pork-chop/e4dba71048d0.webp" height="60"></a> <a href="../web/images/dishes/fried-pork-chop/dee7c704268f.webp"><img src="../web/images/dishes/fried-pork-chop/dee7c704268f.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-pork-chop/ef6c220472b0.webp"><img src="../web/images/dishes/fried-pork-chop/ef6c220472b0.webp" height="90"></a> | Noodle soup with fried pork chop of DinTaiFung Xinyi Restaurant.jpg | 0.440 | 0.758 | 23 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 23（最像油豆腐細粉） |
| <a href="../web/images/dishes/fried-pork-chop/a469870c7145.webp"><img src="../web/images/dishes/fried-pork-chop/a469870c7145.webp" height="90"></a> | 2581Foods Fruits Vegetables Cuisine Bulacan 15.jpg | 0.438 | 0.769 | 8 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 8（最像雞排） |

### 蛋炒飯（fried-rice）：10 張停用 5 張

繼續使用：<a href="../data/external/food101/fried-rice/fried_rice-04360.webp"><img src="../data/external/food101/fried-rice/fried_rice-04360.webp" height="60"></a> <a href="../data/external/food101/fried-rice/fried_rice-04323.webp"><img src="../data/external/food101/fried-rice/fried_rice-04323.webp" height="60"></a> <a href="../data/external/food101/fried-rice/fried_rice-04335.webp"><img src="../data/external/food101/fried-rice/fried_rice-04335.webp" height="60"></a> <a href="../data/external/food101/fried-rice/fried_rice-04332.webp"><img src="../data/external/food101/fried-rice/fried_rice-04332.webp" height="60"></a> <a href="../data/external/food101/fried-rice/fried_rice-04439.webp"><img src="../data/external/food101/fried-rice/fried_rice-04439.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/food101/fried-rice/fried_rice-04338.webp"><img src="../data/external/food101/fried-rice/fried_rice-04338.webp" height="90"></a> | fried_rice/04338.jpg | 0.438 | 0.822 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/fried-rice/fried_rice-04378.webp"><img src="../data/external/food101/fried-rice/fried_rice-04378.webp" height="90"></a> | fried_rice/04378.jpg | 0.432 | 0.833 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/fried-rice/fried_rice-04462.webp"><img src="../data/external/food101/fried-rice/fried_rice-04462.webp" height="90"></a> | fried_rice/04462.jpg | 0.436 | 0.787 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/fried-rice/fried_rice-04322.webp"><img src="../data/external/food101/fried-rice/fried_rice-04322.webp" height="90"></a> | fried_rice/04322.jpg | 0.459 | 0.757 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/fried-rice/fried_rice-04252.webp"><img src="../data/external/food101/fried-rice/fried_rice-04252.webp" height="90"></a> | fried_rice/04252.jpg | 0.414 | 0.728 | 12 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 12（最像蒙古烤肉） |

### 炒米粉（fried-rice-noodles）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/fried-rice-noodles/ae52e73da17d.webp"><img src="../web/images/dishes/fried-rice-noodles/ae52e73da17d.webp" height="60"></a> <a href="../web/images/dishes/fried-rice-noodles/4b3d11d1a5b0.webp"><img src="../web/images/dishes/fried-rice-noodles/4b3d11d1a5b0.webp" height="60"></a> <a href="../web/images/dishes/fried-rice-noodles/de5f48299053.webp"><img src="../web/images/dishes/fried-rice-noodles/de5f48299053.webp" height="60"></a> <a href="../web/images/dishes/fried-rice-noodles/153a2b3286d5.webp"><img src="../web/images/dishes/fried-rice-noodles/153a2b3286d5.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-rice-noodles.webp"><img src="../web/images/dishes/fried-rice-noodles.webp" height="90"></a> | 鸡蛋炒宽粉.jpg | 0.411 | 0.742 | 5 | 看圖不正確：其他料理，或看不出是這道菜 |

### 炸蝦（fried-shrimp-roll）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/fried-shrimp-roll/a3de847f1a7c.webp"><img src="../web/images/dishes/fried-shrimp-roll/a3de847f1a7c.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-shrimp-roll/913b84824898.webp"><img src="../web/images/dishes/fried-shrimp-roll/913b84824898.webp" height="90"></a> | Fritto misto.JPG | 0.475 | 0.797 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-shrimp-roll/ca73dd3aa078.webp"><img src="../web/images/dishes/fried-shrimp-roll/ca73dd3aa078.webp" height="90"></a> | Deep-fried foods with dipping sauce.jpg | 0.475 | 0.759 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fried-shrimp-roll/b2868ff48128.webp"><img src="../web/images/dishes/fried-shrimp-roll/b2868ff48128.webp" height="90"></a> | FriedShrimp.jpg | 0.461 | 0.765 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fried-shrimp-roll/2ea25af39b8c.webp"><img src="../web/images/dishes/fried-shrimp-roll/2ea25af39b8c.webp" height="90"></a> | Fried banana shrimp.JPG | 0.450 | 0.704 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |

### 炸春捲（fried-spring-roll）：10 張停用 5 張

繼續使用：<a href="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-35.webp"><img src="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-35.webp" height="60"></a> <a href="../data/external/food101/fried-spring-roll/spring_rolls-15896.webp"><img src="../data/external/food101/fried-spring-roll/spring_rolls-15896.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-23.webp"><img src="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-23.webp" height="60"></a> <a href="../data/external/food101/fried-spring-roll/spring_rolls-15943.webp"><img src="../data/external/food101/fried-spring-roll/spring_rolls-15943.webp" height="60"></a> <a href="../data/external/food101/fried-spring-roll/spring_rolls-15886.webp"><img src="../data/external/food101/fried-spring-roll/spring_rolls-15886.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-48.webp"><img src="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-48.webp" height="90"></a> | 炸春捲/炸春捲-48.jpg | 0.426 | 0.734 | 9 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 9（最像米苔目） |
| <a href="../data/external/food101/fried-spring-roll/spring_rolls-15754.webp"><img src="../data/external/food101/fried-spring-roll/spring_rolls-15754.webp" height="90"></a> | spring_rolls/15754.jpg | 0.421 | 0.752 | 9 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 9（最像三杯中卷） |
| <a href="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-37.webp"><img src="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-37.webp" height="90"></a> | 炸春捲/炸春捲-37.jpg | 0.448 | 0.780 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/fried-spring-roll/spring_rolls-15856.webp"><img src="../data/external/food101/fried-spring-roll/spring_rolls-15856.webp" height="90"></a> | spring_rolls/15856.jpg | 0.462 | 0.776 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-47.webp"><img src="../data/external/tw-dataset-2024/fried-spring-roll/%E7%82%B8%E6%98%A5%E6%8D%B2-47.webp" height="90"></a> | 炸春捲/炸春捲-47.jpg | 0.437 | 0.715 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 塔香炒蛤蜊（fried-squid-basil）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/fried-squid-basil/caf0cdab8e20.webp"><img src="../web/images/dishes/fried-squid-basil/caf0cdab8e20.webp" height="60"></a> <a href="../web/images/dishes/fried-squid-basil/0e3c7829b333.webp"><img src="../web/images/dishes/fried-squid-basil/0e3c7829b333.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-squid-basil/0f365dc17fe1.webp"><img src="../web/images/dishes/fried-squid-basil/0f365dc17fe1.webp" height="90"></a> | Hoi Lai Pad Phrik Pao75.jpg | 0.443 | 0.790 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-squid-basil/48c1629a9b40.webp"><img src="../web/images/dishes/fried-squid-basil/48c1629a9b40.webp" height="90"></a> | ผัดกระเพราหอยเสียบราดข้าว .jpg | 0.433 | 0.738 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-squid-basil/d0d324e67f5f.webp"><img src="../web/images/dishes/fried-squid-basil/d0d324e67f5f.webp" height="90"></a> | Machas.jpg | 0.417 | 0.740 | 9 | 看圖不正確：外國料理或外國做法；菜名排名第 9（最像蒜蒸蛤蜊） |

### 炸地瓜（fried-sweet-potato）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-sweet-potato/301e4e5c4b72.webp"><img src="../web/images/dishes/fried-sweet-potato/301e4e5c4b72.webp" height="90"></a> | Basi digua 2009 03.jpg | 0.460 | 0.767 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fried-sweet-potato/ec50480ae975.webp"><img src="../web/images/dishes/fried-sweet-potato/ec50480ae975.webp" height="90"></a> | Basi potato.jpeg | 0.449 | 0.731 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fried-sweet-potato/8e24c4fe6c1a.webp"><img src="../web/images/dishes/fried-sweet-potato/8e24c4fe6c1a.webp" height="90"></a> | Recette paléo steak haché + patates douces (15852910182).jpg | 0.437 | 0.756 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-sweet-potato/276aa43853f3.webp"><img src="../web/images/dishes/fried-sweet-potato/276aa43853f3.webp" height="90"></a> | Frying sweet potato.jpg | 0.427 | 0.750 | 2 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/fried-sweet-potato/6f245529ccac.webp"><img src="../web/images/dishes/fried-sweet-potato/6f245529ccac.webp" height="90"></a> | Sweet.potato.2018.jpg | 0.420 | 0.778 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |

### 炸豆腐（fried-tofu）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/fried-tofu/2541b34c86c9.webp"><img src="../web/images/dishes/fried-tofu/2541b34c86c9.webp" height="60"></a> <a href="../web/images/dishes/fried-tofu/cf2f514d60a7.webp"><img src="../web/images/dishes/fried-tofu/cf2f514d60a7.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fried-tofu/2ac7d8138c14.webp"><img src="../web/images/dishes/fried-tofu/2ac7d8138c14.webp" height="90"></a> | Agedashi tofu, fried tofu with broth.jpg | 0.472 | 0.755 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/fried-tofu/3db854eea15b.webp"><img src="../web/images/dishes/fried-tofu/3db854eea15b.webp" height="90"></a> | Fried Pieces of Tofu-1.JPG | 0.437 | 0.702 | 5 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fried-tofu/47e6a551807a.webp"><img src="../web/images/dishes/fried-tofu/47e6a551807a.webp" height="90"></a> | HK MK Mongkok Market Bean Curd a.jpg | 0.414 | 0.726 | 9 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 9（最像燒餅油條） |

### 水果茶（fruit-tea）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/fruit-tea/fd0fde0b20e6.webp"><img src="../web/images/dishes/fruit-tea/fd0fde0b20e6.webp" height="90"></a> | Mixture for herbal tea 01.jpg | 0.437 | 0.676 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/fruit-tea/4f62d9fa5e5a.webp"><img src="../web/images/dishes/fruit-tea/4f62d9fa5e5a.webp" height="90"></a> | Lapacho als Tee zubereitet.jpg | 0.451 | 0.748 | 2 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/fruit-tea/890e35d49af3.webp"><img src="../web/images/dishes/fruit-tea/890e35d49af3.webp" height="90"></a> | Fruit tea (hot).jpg | 0.484 | 0.750 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fruit-tea/5441884de8e4.webp"><img src="../web/images/dishes/fruit-tea/5441884de8e4.webp" height="90"></a> | Blended black tea with fruit and honey, Ai Petri Plateau, Crimea.jpg | 0.464 | 0.740 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/fruit-tea/4adbc404edf5.webp"><img src="../web/images/dishes/fruit-tea/4adbc404edf5.webp" height="90"></a> | Pomegranate and Berries Tea.jpg | 0.438 | 0.752 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |

### 蒜炒花椰菜（garlic-broccoli）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/garlic-broccoli/2b3df0f56067.webp"><img src="../web/images/dishes/garlic-broccoli/2b3df0f56067.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/garlic-broccoli/6679a3851aad.webp"><img src="../web/images/dishes/garlic-broccoli/6679a3851aad.webp" height="90"></a> | Beef and broccoli stir fry.jpg | 0.430 | 0.764 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/garlic-broccoli/d6d2f1ca3b84.webp"><img src="../web/images/dishes/garlic-broccoli/d6d2f1ca3b84.webp" height="90"></a> | Black pan with stir-fried vegetables (broccoli, onion, red pepper).jpg | 0.468 | 0.695 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/garlic-broccoli/398524713c92.webp"><img src="../web/images/dishes/garlic-broccoli/398524713c92.webp" height="90"></a> | Noodle stir fry with chicken, shrimp, and broccoli (18471621051).jpg | 0.444 | 0.765 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/garlic-broccoli/eef4da18e636.webp"><img src="../web/images/dishes/garlic-broccoli/eef4da18e636.webp" height="90"></a> | HK CWB 銅鑼灣廣場 Causeway Bay Plaza 太湖海鮮城 Tai Woo Seafood Restaurant food Jan 2017 Lnv2 西蘭花炒蝦仁球 prawn n vegetable.jpg | 0.421 | 0.749 | 5 | 看圖不正確：其他料理，或看不出是這道菜 |

### 蒜蒸蛤蜊（garlic-clams）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/garlic-clams/c32dc19311ba.webp"><img src="../web/images/dishes/garlic-clams/c32dc19311ba.webp" height="60"></a> <a href="../web/images/dishes/garlic-clams/5a6b8e324798.webp"><img src="../web/images/dishes/garlic-clams/5a6b8e324798.webp" height="60"></a> <a href="../web/images/dishes/garlic-clams/516af453e177.webp"><img src="../web/images/dishes/garlic-clams/516af453e177.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/garlic-clams/6be23c8b71e9.webp"><img src="../web/images/dishes/garlic-clams/6be23c8b71e9.webp" height="90"></a> | Steamedclams.jpg | 0.455 | 0.833 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/garlic-clams/c83864990301.webp"><img src="../web/images/dishes/garlic-clams/c83864990301.webp" height="90"></a> | Yummy bowl of steamed clams in broth.jpg | 0.492 | 0.781 | 2 | 看圖不正確：外國料理或外國做法 |

### 左宗棠雞（general-tso-chicken）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/general-tso-chicken.webp"><img src="../web/images/dishes/general-tso-chicken.webp" height="60"></a> <a href="../web/images/dishes/general-tso-chicken/4c7f29ee4c1f.webp"><img src="../web/images/dishes/general-tso-chicken/4c7f29ee4c1f.webp" height="60"></a> <a href="../web/images/dishes/general-tso-chicken/78d6bf7e23bf.webp"><img src="../web/images/dishes/general-tso-chicken/78d6bf7e23bf.webp" height="60"></a> <a href="../web/images/dishes/general-tso-chicken/2dff5d7234c6.webp"><img src="../web/images/dishes/general-tso-chicken/2dff5d7234c6.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/general-tso-chicken/a69fd9d0aff6.webp"><img src="../web/images/dishes/general-tso-chicken/a69fd9d0aff6.webp" height="90"></a> | General Tso's Chicken, The Great Wall Bar & Restaurant, Tilbury, Ontario, 2026-09-07 02.jpg | 0.453 | 0.837 | 2 | 看圖不正確：外國料理或外國做法 |

### 薑母鴨（ginger-duck）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/ginger-duck/d4ed0352ffaf.webp"><img src="../web/images/dishes/ginger-duck/d4ed0352ffaf.webp" height="60"></a> <a href="../web/images/dishes/ginger-duck/aaa9ea48e5dc.webp"><img src="../web/images/dishes/ginger-duck/aaa9ea48e5dc.webp" height="60"></a> <a href="../web/images/dishes/ginger-duck/6f6dfd8f9ec4.webp"><img src="../web/images/dishes/ginger-duck/6f6dfd8f9ec4.webp" height="60"></a> <a href="../web/images/dishes/ginger-duck/bc2c4b09b079.webp"><img src="../web/images/dishes/ginger-duck/bc2c4b09b079.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/ginger-duck/5959b7bd6a83.webp"><img src="../web/images/dishes/ginger-duck/5959b7bd6a83.webp" height="90"></a> | 嘉味薑母鴨 (25363067049).jpg | 0.403 | 0.791 | 10 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 10（最像牛肉湯） |

### 貢丸湯（gong-wan-soup）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/gong-wan-soup/a1275c3cf7d9.webp"><img src="../web/images/dishes/gong-wan-soup/a1275c3cf7d9.webp" height="60"></a> <a href="../web/images/dishes/gong-wan-soup/6cb8ab94c06f.webp"><img src="../web/images/dishes/gong-wan-soup/6cb8ab94c06f.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/gong-wan-soup/3500474fe593.webp"><img src="../web/images/dishes/gong-wan-soup/3500474fe593.webp" height="90"></a> | Miswajf7582.JPG | 0.470 | 0.776 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/gong-wan-soup/9de9c98f1280.webp"><img src="../web/images/dishes/gong-wan-soup/9de9c98f1280.webp" height="90"></a> | Bun Moc Ha Noi.jpg | 0.476 | 0.826 | 4 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/gong-wan-soup/eefdbeba1011.webp"><img src="../web/images/dishes/gong-wan-soup/eefdbeba1011.webp" height="90"></a> | Bakmi Bangka Bakso Kuah 3.jpg | 0.444 | 0.780 | 14 | 看圖不正確：外國料理或外國做法；菜名排名第 14（最像魚湯米粉） |

### 鵝肉（goose-meat）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/goose-meat/8d0c042c8ec4.webp"><img src="../web/images/dishes/goose-meat/8d0c042c8ec4.webp" height="60"></a> <a href="../web/images/dishes/goose-meat/5733a780f74e.webp"><img src="../web/images/dishes/goose-meat/5733a780f74e.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/goose-meat/abfc84dda9ad.webp"><img src="../web/images/dishes/goose-meat/abfc84dda9ad.webp" height="90"></a> | Roasted goose full.jpg | 0.439 | 0.710 | 5 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/goose-meat/6f66025fd613.webp"><img src="../web/images/dishes/goose-meat/6f66025fd613.webp" height="90"></a> | Roast pork Sunday roast at The Stag, Little Easton, Essex, England.jpg | 0.384 | 0.729 | 77 | 看圖不正確：外國料理或外國做法；菜名排名第 77（最像佛跳牆）；和菜名的相似度低（0.384） |
| <a href="../web/images/dishes/goose-meat/7a5070148d2a.webp"><img src="../web/images/dishes/goose-meat/7a5070148d2a.webp" height="90"></a> | Roast beef Sunday roast at The Stag, Little Easton, Essex, England.jpg | 0.403 | 0.704 | 16 | 看圖不正確：外國料理或外國做法；菜名排名第 16（最像豬腳） |

### 仙草（grass-jelly）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/grass-jelly/c16fbd54f333.webp"><img src="../web/images/dishes/grass-jelly/c16fbd54f333.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/grass-jelly/acf77af0932d.webp"><img src="../web/images/dishes/grass-jelly/acf77af0932d.webp" height="90"></a> | Grass jelly es cincau hijau.jpg | 0.421 | 0.736 | 11 | 看圖不正確：外國料理或外國做法；菜名排名第 11（最像涼拌海帶） |
| <a href="../web/images/dishes/grass-jelly/c3d6f928ba69.webp"><img src="../web/images/dishes/grass-jelly/c3d6f928ba69.webp" height="90"></a> | Glass Jelly Noodle with Assorted Fruits.jpg | 0.457 | 0.745 | 9 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 9（最像燒仙草） |
| <a href="../web/images/dishes/grass-jelly/9c3cf69c8f7b.webp"><img src="../web/images/dishes/grass-jelly/9c3cf69c8f7b.webp" height="90"></a> | Grass jelly dessert in Perth 2023.jpg | 0.429 | 0.721 | 6 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 6（最像燒仙草） |
| <a href="../web/images/dishes/grass-jelly/16607b486759.webp"><img src="../web/images/dishes/grass-jelly/16607b486759.webp" height="90"></a> | Food 仙草, 米苔目, 呷二嘴, 台北 (18285267406).jpg | 0.420 | 0.735 | 36 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 36（最像米苔目） |

### 綠豆湯（green-bean-soup）：1 張停用 1 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/green-bean-soup/62ca2b5b504f.webp"><img src="../web/images/dishes/green-bean-soup/62ca2b5b504f.webp" height="90"></a> | Bubur Kacang Hijau (Sorba).jpg | 0.431 | — | 4 | 看圖不正確：外國料理或外國做法 |

### 烤魷魚（grilled-squid）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/grilled-squid/1b00293afa15.webp"><img src="../web/images/dishes/grilled-squid/1b00293afa15.webp" height="60"></a> <a href="../web/images/dishes/grilled-squid/07b88395c30f.webp"><img src="../web/images/dishes/grilled-squid/07b88395c30f.webp" height="60"></a> <a href="../web/images/dishes/grilled-squid/6a34ae16029b.webp"><img src="../web/images/dishes/grilled-squid/6a34ae16029b.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/grilled-squid/46d1ca0c09c2.webp"><img src="../web/images/dishes/grilled-squid/46d1ca0c09c2.webp" height="90"></a> | Grilled squid (2780333847).jpg | 0.429 | 0.758 | 4 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/grilled-squid/7a332ada0f52.webp"><img src="../web/images/dishes/grilled-squid/7a332ada0f52.webp" height="90"></a> | CodazziIkanoMaruyaki1.jpg | 0.512 | 0.682 | 1 | 看圖不正確：外國料理或外國做法 |

### 台式刈包（gua-bao）：11 張停用 4 張

繼續使用：<a href="../web/images/bao.webp"><img src="../web/images/bao.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-10.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-10.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-25.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-25.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-26.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-26.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-43.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-43.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-11.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-11.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-28.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-28.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-17.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-17.webp" height="90"></a> | 割包/割包-17.jpg | 0.415 | 0.641 | 28 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 28（最像佛跳牆） |
| <a href="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-18.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-18.webp" height="90"></a> | 刈包/刈包-18.jpg | 0.351 | 0.532 | 71 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 71（最像鴨賞）；和菜名的相似度低（0.351）；和同一道菜的其他照片不像（0.532） |
| <a href="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-32.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%88%88%E5%8C%85-32.webp" height="90"></a> | 刈包/刈包-32.jpg | 0.356 | 0.655 | 67 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 67（最像客家粄條）；和菜名的相似度低（0.356） |
| <a href="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-36.webp"><img src="../data/external/tw-dataset-2024/gua-bao/%E5%89%B2%E5%8C%85-36.webp" height="90"></a> | 割包/割包-36.jpg | 0.362 | 0.583 | 6 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 6（最像豆花）；和菜名的相似度低（0.362）；和同一道菜的其他照片不像（0.583） |

### 麻糬（hakka-mochi）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/hakka-mochi/549c2829e374.webp"><img src="../web/images/dishes/hakka-mochi/549c2829e374.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/hakka-mochi/9740ab90d11a.webp"><img src="../web/images/dishes/hakka-mochi/9740ab90d11a.webp" height="90"></a> | Bánh giầy giò.JPG | 0.437 | 0.671 | 10 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 10（最像草仔粿） |
| <a href="../web/images/dishes/hakka-mochi/ceb9aaaa9874.webp"><img src="../web/images/dishes/hakka-mochi/ceb9aaaa9874.webp" height="90"></a> | Kirimochi.kakumochi.jpg | 0.430 | 0.674 | 9 | 看圖不正確：外國料理或外國做法；菜名排名第 9（最像鳳梨酥） |
| <a href="../web/images/dishes/hakka-mochi/2521a815da39.webp"><img src="../web/images/dishes/hakka-mochi/2521a815da39.webp" height="90"></a> | Noshimochi.kirimochi.kakumochi.jpg | 0.442 | 0.727 | 6 | 看圖不正確：外國料理或外國做法；菜名排名第 6（最像杏仁豆腐） |
| <a href="../web/images/dishes/hakka-mochi/445fd1f630d4.webp"><img src="../web/images/dishes/hakka-mochi/445fd1f630d4.webp" height="90"></a> | Zoni by atmo in Nagoya, with rice cake.jpg | 0.425 | 0.681 | 9 | 看圖不正確：外國料理或外國做法；菜名排名第 9（最像關東煮） |

### 客家粄條（hakka-rice-noodles）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/hakka-rice-noodles.webp"><img src="../web/images/dishes/hakka-rice-noodles.webp" height="90"></a> | HofanUpClose.jpg | 0.514 | 0.572 | 1 | 看圖不正確：其他料理，或看不出是這道菜；和同一道菜的其他照片不像（0.572） |
| <a href="../web/images/dishes/hakka-rice-noodles/ce87e490a839.webp"><img src="../web/images/dishes/hakka-rice-noodles/ce87e490a839.webp" height="90"></a> | 美濃客家飲食 粄條.jpg | 0.459 | 0.619 | 8 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 8（最像炒豆芽菜）；和同一道菜的其他照片不像（0.619） |
| <a href="../web/images/dishes/hakka-rice-noodles/137a960d2add.webp"><img src="../web/images/dishes/hakka-rice-noodles/137a960d2add.webp" height="90"></a> | 113年貓裏客家粄條節-苗栗農工.jpg | 0.296 | 0.543 | 39 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 39（最像鴨賞）；和菜名的相似度低（0.296）；和同一道菜的其他照片不像（0.543） |
| <a href="../web/images/dishes/hakka-rice-noodles/d487702f8e6a.webp"><img src="../web/images/dishes/hakka-rice-noodles/d487702f8e6a.webp" height="90"></a> | 113年貓裏客家粄條節 苗栗農工.jpg | 0.273 | 0.519 | 100 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 100（最像鴨賞）；和菜名的相似度低（0.273）；和同一道菜的其他照片不像（0.519） |
| <a href="../web/images/dishes/hakka-rice-noodles/d3d16093e3d1.webp"><img src="../web/images/dishes/hakka-rice-noodles/d3d16093e3d1.webp" height="90"></a> | Flat noodles.jpg | 0.467 | 0.529 | 1 | 看圖不正確：其他料理，或看不出是這道菜；和同一道菜的其他照片不像（0.529） |

### 客家小炒（hakka-stir-fry）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/hakka-stir-fry/68628555e7b2.webp"><img src="../web/images/dishes/hakka-stir-fry/68628555e7b2.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/hakka-stir-fry/4d14879e2988.webp"><img src="../web/images/dishes/hakka-stir-fry/4d14879e2988.webp" height="90"></a> | Hakka Mee, Ipoh, Malaysia.JPG | 0.455 | 0.781 | 12 | 看圖不正確：外國料理或外國做法；菜名排名第 12（最像炒米粉） |
| <a href="../web/images/dishes/hakka-stir-fry/7956f8f8fbf8.webp"><img src="../web/images/dishes/hakka-stir-fry/7956f8f8fbf8.webp" height="90"></a> | Hakka noodles.JPG | 0.418 | 0.750 | 9 | 看圖不正確：外國料理或外國做法；菜名排名第 9（最像炒豆芽菜） |
| <a href="../web/images/dishes/hakka-stir-fry/8c3366349c17.webp"><img src="../web/images/dishes/hakka-stir-fry/8c3366349c17.webp" height="90"></a> | Fried Rice and Hakka Noodles.jpg | 0.409 | 0.762 | 22 | 看圖不正確：外國料理或外國做法；菜名排名第 22（最像炒麵） |
| <a href="../web/images/dishes/hakka-stir-fry/e663e3ddf710.webp"><img src="../web/images/dishes/hakka-stir-fry/e663e3ddf710.webp" height="90"></a> | Hakka yong tau foo.jpg | 0.417 | 0.803 | 22 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 22（最像麻醬麵） |

### 紅油抄手（hot-and-spicy-wonton）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/hot-and-spicy-wonton.webp"><img src="../web/images/dishes/hot-and-spicy-wonton.webp" height="60"></a> <a href="../web/images/dishes/hot-and-spicy-wonton/cd0e9630697e.webp"><img src="../web/images/dishes/hot-and-spicy-wonton/cd0e9630697e.webp" height="60"></a> <a href="../web/images/dishes/hot-and-spicy-wonton/e41451e78068.webp"><img src="../web/images/dishes/hot-and-spicy-wonton/e41451e78068.webp" height="60"></a> <a href="../web/images/dishes/hot-and-spicy-wonton/194a0589f586.webp"><img src="../web/images/dishes/hot-and-spicy-wonton/194a0589f586.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/hot-and-spicy-wonton/6982b54774d3.webp"><img src="../web/images/dishes/hot-and-spicy-wonton/6982b54774d3.webp" height="90"></a> | Food (42944030462).jpg | 0.434 | 0.795 | 8 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 8（最像油豆腐細粉） |

### 火鍋（hot-pot-taiwan）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/hot-pot-taiwan.webp"><img src="../web/images/dishes/hot-pot-taiwan.webp" height="60"></a> <a href="../web/images/dishes/hot-pot-taiwan/33dd6da865eb.webp"><img src="../web/images/dishes/hot-pot-taiwan/33dd6da865eb.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/hot-pot-taiwan/bcd4b766b2bf.webp"><img src="../web/images/dishes/hot-pot-taiwan/bcd4b766b2bf.webp" height="90"></a> | Taiwanese hot-pot.jpg | 0.438 | 0.766 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/hot-pot-taiwan/1aa9da10e4c8.webp"><img src="../web/images/dishes/hot-pot-taiwan/1aa9da10e4c8.webp" height="90"></a> | Hot pot restaurant.jpg | 0.450 | 0.748 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/hot-pot-taiwan/8f6181bceff5.webp"><img src="../web/images/dishes/hot-pot-taiwan/8f6181bceff5.webp" height="90"></a> | Pork with Pickled Cabbage Hot Pot (Taiwan).jpg | 0.408 | 0.769 | 14 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 14（最像炒米粉） |

### 酸辣湯（hot-sour-soup）：10 張停用 4 張

繼續使用：<a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21532.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21532.webp" height="60"></a> <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21547.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21547.webp" height="60"></a> <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21508.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21508.webp" height="60"></a> <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21565.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21565.webp" height="60"></a> <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21578.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21578.webp" height="60"></a> <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21640.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21640.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21708.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21708.webp" height="90"></a> | hot_and_sour_soup/21708.jpg | 0.434 | 0.817 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21698.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21698.webp" height="90"></a> | hot_and_sour_soup/21698.jpg | 0.423 | 0.805 | 6 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 6（最像炸醬麵） |
| <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21742.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21742.webp" height="90"></a> | hot_and_sour_soup/21742.jpg | 0.453 | 0.790 | 9 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 9（最像魷魚羹） |
| <a href="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21711.webp"><img src="../data/external/food101/hot-sour-soup/hot_and_sour_soup-21711.webp" height="90"></a> | hot_and_sour_soup/21711.jpg | 0.459 | 0.838 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 鐵蛋（iron-egg）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/iron-egg/0b5c0919b01b.webp"><img src="../web/images/dishes/iron-egg/0b5c0919b01b.webp" height="90"></a> | Iron Eggs clone compared to a 5 minutes coocked and peeled chicken egg IMG 0263.jpg | 0.449 | 0.469 | 2 | 建議加回：看圖是這道菜，只是分數低；和同一道菜的其他照片不像（0.469） |
| <a href="../web/images/dishes/iron-egg/dda8f832c0d4.webp"><img src="../web/images/dishes/iron-egg/dda8f832c0d4.webp" height="90"></a> | Tamsui 淡水老街 - panoramio (15).jpg | 0.357 | 0.736 | 135 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 135（最像花生麻糬）；和菜名的相似度低（0.357） |
| <a href="../web/images/dishes/iron-egg/f441a16e8b19.webp"><img src="../web/images/dishes/iron-egg/f441a16e8b19.webp" height="90"></a> | 淡水老街的小巷 - panoramio.jpg | 0.340 | 0.736 | 180 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 180（最像蚵仔煎）；和菜名的相似度低（0.340） |
| <a href="../web/images/dishes/iron-egg/7d210ccab956.webp"><img src="../web/images/dishes/iron-egg/7d210ccab956.webp" height="90"></a> | Tamsui 淡水老街 - panoramio (2).jpg | 0.353 | 0.707 | 181 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 181（最像蚵仔煎）；和菜名的相似度低（0.353） |
| <a href="../web/images/dishes/iron-egg/804e39019ec0.webp"><img src="../web/images/dishes/iron-egg/804e39019ec0.webp" height="90"></a> | Shop selling the "iron eggs" at Tamsui 2007-07-09.jpg | 0.334 | 0.697 | 194 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 194（最像蚵仔麵線）；和菜名的相似度低（0.334） |

### 擂茶（lei-cha）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/lei-cha/41c3f7f7011c.webp"><img src="../web/images/dishes/lei-cha/41c3f7f7011c.webp" height="60"></a> <a href="../web/images/dishes/lei-cha/2cd00a0392b5.webp"><img src="../web/images/dishes/lei-cha/2cd00a0392b5.webp" height="60"></a> <a href="../web/images/dishes/lei-cha/9353f4cfc5bf.webp"><img src="../web/images/dishes/lei-cha/9353f4cfc5bf.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/lei-cha/f1489b6f1427.webp"><img src="../web/images/dishes/lei-cha/f1489b6f1427.webp" height="90"></a> | Lei Cha in Vegeterian Restaurant.jpg | 0.466 | 0.775 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/lei-cha/b0a97af94a86.webp"><img src="../web/images/dishes/lei-cha/b0a97af94a86.webp" height="90"></a> | Thunder tea.jpg | 0.438 | 0.771 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |

### 檸檬愛玉（lemon-aiyu）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/lemon-aiyu/fbbdf6d3eb22.webp"><img src="../web/images/dishes/lemon-aiyu/fbbdf6d3eb22.webp" height="60"></a> <a href="../web/images/dishes/lemon-aiyu/5d82e2703ff6.webp"><img src="../web/images/dishes/lemon-aiyu/5d82e2703ff6.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/lemon-aiyu/5809e54d37a9.webp"><img src="../web/images/dishes/lemon-aiyu/5809e54d37a9.webp" height="90"></a> | Food 檸檬愛玉, 黑豆花, 城中市場, 台北 (15553248504).jpg | 0.435 | 0.725 | 10 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 10（最像芋圓） |
| <a href="../web/images/dishes/lemon-aiyu/a238f19f0e05.webp"><img src="../web/images/dishes/lemon-aiyu/a238f19f0e05.webp" height="90"></a> | Climbing Fig Tofu.jpg | 0.420 | 0.730 | 21 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 21（最像紅油抄手） |
| <a href="../web/images/dishes/lemon-aiyu/f221a68d25e2.webp"><img src="../web/images/dishes/lemon-aiyu/f221a68d25e2.webp" height="90"></a> | Making home made aiyu jelly.jpg | 0.393 | 0.647 | 9 | 看圖不正確：製作過程，不是成品；菜名排名第 9（最像剉冰） |

### 獅子頭（lion-head）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/lion-head/8bc758c65c36.webp"><img src="../web/images/dishes/lion-head/8bc758c65c36.webp" height="90"></a> | Lions head meatballs in brown sauce.jpg | 0.367 | 0.647 | 102 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 102（最像大腸包小腸）；和菜名的相似度低（0.367） |
| <a href="../web/images/dishes/lion-head/8f7529254008.webp"><img src="../web/images/dishes/lion-head/8f7529254008.webp" height="90"></a> | Shizi District Administration Center Pingtung County.jpg | 0.380 | 0.486 | 8 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 8（最像左宗棠雞）；和菜名的相似度低（0.380）；和同一道菜的其他照片不像（0.486） |
| <a href="../web/images/dishes/lion-head/9b8249eaa11e.webp"><img src="../web/images/dishes/lion-head/9b8249eaa11e.webp" height="90"></a> | Lions-head-MCB.jpg | 0.375 | 0.668 | 101 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 101（最像肉圓）；和菜名的相似度低（0.375） |
| <a href="../web/images/dishes/lion-head/777bdae845ea.webp"><img src="../web/images/dishes/lion-head/777bdae845ea.webp" height="90"></a> | Gusu Impressions - Food 2nd - Red-fried meat-balls.jpg | 0.339 | 0.668 | 104 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 104（最像肉圓）；和菜名的相似度低（0.339） |
| <a href="../web/images/dishes/lion-head/71461a53b069.webp"><img src="../web/images/dishes/lion-head/71461a53b069.webp" height="90"></a> | V31-20170701-072 (35492858753).jpg | 0.316 | 0.478 | 25 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 25（最像仙草）；和菜名的相似度低（0.316）；和同一道菜的其他照片不像（0.478） |

### 滷味（lu-wei）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/lu-wei/22c271643d5b.webp"><img src="../web/images/dishes/lu-wei/22c271643d5b.webp" height="60"></a> <a href="../web/images/dishes/lu-wei/e6b6f4d24213.webp"><img src="../web/images/dishes/lu-wei/e6b6f4d24213.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/lu-wei/a14ab508e411.webp"><img src="../web/images/dishes/lu-wei/a14ab508e411.webp" height="90"></a> | PigsearJellyfish.jpg | 0.443 | 0.727 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/lu-wei/c10a223a5afe.webp"><img src="../web/images/dishes/lu-wei/c10a223a5afe.webp" height="90"></a> | HK STT 石塘咀 Shek Tong Tsui 皇后大道西 Queen's Road West shop 唐順興 Tang Shun Hing siu mei January 2022 Px3.jpg | 0.439 | 0.709 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/lu-wei/9690c6202ba5.webp"><img src="../web/images/dishes/lu-wei/9690c6202ba5.webp" height="90"></a> | Vegetarian mock meat (braised mock meat).JPG | 0.421 | 0.732 | 7 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 7（最像滷肉飯） |

### 麻婆豆腐（mapo-tofu）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/mapo-tofu.webp"><img src="../web/images/dishes/mapo-tofu.webp" height="60"></a> <a href="../web/images/dishes/mapo-tofu/ecbae3a58b27.webp"><img src="../web/images/dishes/mapo-tofu/ecbae3a58b27.webp" height="60"></a> <a href="../web/images/dishes/mapo-tofu/411c1209bc60.webp"><img src="../web/images/dishes/mapo-tofu/411c1209bc60.webp" height="60"></a> <a href="../web/images/dishes/mapo-tofu/8edc7c923245.webp"><img src="../web/images/dishes/mapo-tofu/8edc7c923245.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/mapo-tofu/e40a23a6bf93.webp"><img src="../web/images/dishes/mapo-tofu/e40a23a6bf93.webp" height="90"></a> | Vendels förlags planeringshelg 2–4 maj 2025 14.jpg | 0.475 | 0.846 | 1 | 看圖不正確：外國料理或外國做法 |

### 花枝丸（meatball-soup-fish）：3 張停用 3 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/meatball-soup-fish.webp"><img src="../web/images/dishes/meatball-soup-fish.webp" height="90"></a> | Fishball.jpg | 0.412 | 0.636 | 29 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 29（最像地瓜球） |
| <a href="../web/images/dishes/meatball-soup-fish/b2a90aebbe13.webp"><img src="../web/images/dishes/meatball-soup-fish/b2a90aebbe13.webp" height="90"></a> | Homemade bento.jpg | 0.404 | 0.765 | 10 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 10（最像米苔目） |
| <a href="../web/images/dishes/meatball-soup-fish/e95709e69d4f.webp"><img src="../web/images/dishes/meatball-soup-fish/e95709e69d4f.webp" height="90"></a> | Udon- Cuttlefish Bento (2786018434).jpg | 0.406 | 0.767 | 20 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 20（最像米苔目） |

### 米苔目（mi-tai-mu）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/mi-tai-mu.webp"><img src="../web/images/dishes/mi-tai-mu.webp" height="60"></a> <a href="../web/images/dishes/mi-tai-mu/ff63e0e9ca59.webp"><img src="../web/images/dishes/mi-tai-mu/ff63e0e9ca59.webp" height="60"></a> <a href="../web/images/dishes/mi-tai-mu/32f552fc4f83.webp"><img src="../web/images/dishes/mi-tai-mu/32f552fc4f83.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/mi-tai-mu/120b5dee7719.webp"><img src="../web/images/dishes/mi-tai-mu/120b5dee7719.webp" height="90"></a> | Loh Shi Fun Soup.jpg | 0.409 | 0.670 | 11 | 看圖不正確：外國料理或外國做法；菜名排名第 11（最像魚丸湯） |
| <a href="../web/images/dishes/mi-tai-mu/fce3ab8c5d18.webp"><img src="../web/images/dishes/mi-tai-mu/fce3ab8c5d18.webp" height="90"></a> | Dinner in Semua Semua, Sham Shui Po.jpg | 0.436 | 0.661 | 6 | 看圖不正確：外國料理或外國做法；菜名排名第 6（最像鹹豆花） |

### 大腸麵線（mian-xian-pig-intestine）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/mian-xian-pig-intestine/de03b43e0245.webp"><img src="../web/images/dishes/mian-xian-pig-intestine/de03b43e0245.webp" height="60"></a> <a href="../web/images/dishes/mian-xian-pig-intestine/a220c741e91f.webp"><img src="../web/images/dishes/mian-xian-pig-intestine/a220c741e91f.webp" height="60"></a> <a href="../web/images/dishes/mian-xian-pig-intestine/18b552fc55ce.webp"><img src="../web/images/dishes/mian-xian-pig-intestine/18b552fc55ce.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/mian-xian-pig-intestine/1c284bc76e59.webp"><img src="../web/images/dishes/mian-xian-pig-intestine/1c284bc76e59.webp" height="90"></a> | Food (43644131025).jpg | 0.473 | 0.861 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/mian-xian-pig-intestine/1d92c81318cc.webp"><img src="../web/images/dishes/mian-xian-pig-intestine/1d92c81318cc.webp" height="90"></a> | Oystervermicelli lugang.jpg | 0.493 | 0.835 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |

### 奶茶（milk-tea）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/milk-tea/1b4a043bd7c4.webp"><img src="../web/images/dishes/milk-tea/1b4a043bd7c4.webp" height="90"></a> | Nice Cup of Tea.jpg | 0.467 | 0.729 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/milk-tea/c625983c5cd6.webp"><img src="../web/images/dishes/milk-tea/c625983c5cd6.webp" height="90"></a> | Tea and Milk.jpeg | 0.419 | 0.752 | 4 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/milk-tea/b046d17dd186.webp"><img src="../web/images/dishes/milk-tea/b046d17dd186.webp" height="90"></a> | Classic bubble tea.jpg | 0.467 | 0.805 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/milk-tea/f4f1639e340d.webp"><img src="../web/images/dishes/milk-tea/f4f1639e340d.webp" height="90"></a> | משקה עם כדורי טפיוקה (cropped).jpg | 0.436 | 0.747 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/milk-tea/6f28a3481a32.webp"><img src="../web/images/dishes/milk-tea/6f28a3481a32.webp" height="90"></a> | Home-Brewed Thai Tea with Tapioca - Rosa's Thai 2025-07-22.jpg | 0.466 | 0.779 | 2 | 看圖不正確：外國料理或外國做法 |

### 虱目魚粥（milkfish-belly-congee）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/milkfish-belly-congee/a1eed07d697e.webp"><img src="../web/images/dishes/milkfish-belly-congee/a1eed07d697e.webp" height="60"></a> <a href="../web/images/dishes/milkfish-belly-congee/c48e4f0760f6.webp"><img src="../web/images/dishes/milkfish-belly-congee/c48e4f0760f6.webp" height="60"></a> <a href="../web/images/dishes/milkfish-belly-congee/63ab0efe41ba.webp"><img src="../web/images/dishes/milkfish-belly-congee/63ab0efe41ba.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/milkfish-belly-congee/0f7f6684d3e1.webp"><img src="../web/images/dishes/milkfish-belly-congee/0f7f6684d3e1.webp" height="90"></a> | 臺南飲食 虱目魚肚.jpg | 0.482 | 0.811 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/milkfish-belly-congee/d0fa11d6c211.webp"><img src="../web/images/dishes/milkfish-belly-congee/d0fa11d6c211.webp" height="90"></a> | Food 蚵仔煎, 煎虱目魚肚, 東石吳蚵仔煎小吃店, 南機場夜市, 台北 (21489256048).jpg | 0.460 | 0.778 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |

### 虱目魚湯（milkfish-soup）：2 張停用 2 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/milkfish-soup/94f654753375.webp"><img src="../web/images/dishes/milkfish-soup/94f654753375.webp" height="90"></a> | Susu at Giant Hypermarket Kota Damansara 20230203 105744.jpg | 0.394 | 0.538 | 5 | 看圖不正確：外國料理或外國做法；和同一道菜的其他照片不像（0.538） |
| <a href="../web/images/dishes/milkfish-soup/fd4611329f31.webp"><img src="../web/images/dishes/milkfish-soup/fd4611329f31.webp" height="90"></a> | Food 雞肉飯, 魯肉飯, 金針赤肉湯, 虱目魚湯, 梁記嘉義雞肉飯, 台北 (24266650095).jpg | 0.421 | 0.538 | 15 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 15（最像嘉義火雞肉飯）；和同一道菜的其他照片不像（0.538） |

### 乾麵（mixed-noodles-oil）：4 張停用 1 張

繼續使用：<a href="../web/images/dishes/mixed-noodles-oil/eed949a3e5fb.webp"><img src="../web/images/dishes/mixed-noodles-oil/eed949a3e5fb.webp" height="60"></a> <a href="../web/images/dishes/mixed-noodles-oil/560506d42831.webp"><img src="../web/images/dishes/mixed-noodles-oil/560506d42831.webp" height="60"></a> <a href="../web/images/dishes/mixed-noodles-oil/61effbf4b009.webp"><img src="../web/images/dishes/mixed-noodles-oil/61effbf4b009.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/mixed-noodles-oil/0e29a2286441.webp"><img src="../web/images/dishes/mixed-noodles-oil/0e29a2286441.webp" height="90"></a> | 曾家公園乾麵.jpg | 0.337 | 0.511 | 115 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 115（最像小籠包）；和菜名的相似度低（0.337）；和同一道菜的其他照片不像（0.511） |

### 蒙古烤肉（mongolian-bbq）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/mongolian-bbq/aaf55284e455.webp"><img src="../web/images/dishes/mongolian-bbq/aaf55284e455.webp" height="60"></a> <a href="../web/images/dishes/mongolian-bbq/305362491270.webp"><img src="../web/images/dishes/mongolian-bbq/305362491270.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/mongolian-bbq/6a98f6fa19d9.webp"><img src="../web/images/dishes/mongolian-bbq/6a98f6fa19d9.webp" height="90"></a> | Mongolian Barbeque 05.JPG | 0.496 | 0.814 | 1 | 看圖不正確：店家的鐵板和廚師，看不清楚料理 |
| <a href="../web/images/dishes/mongolian-bbq/b227773dcae6.webp"><img src="../web/images/dishes/mongolian-bbq/b227773dcae6.webp" height="90"></a> | Mongolian Barbeque 04.JPG | 0.491 | 0.788 | 1 | 看圖不正確：店家的鐵板和廚師，看不清楚料理 |
| <a href="../web/images/dishes/mongolian-bbq/64acebb9635d.webp"><img src="../web/images/dishes/mongolian-bbq/64acebb9635d.webp" height="90"></a> | Mongolian Barbeque 06.JPG | 0.491 | 0.813 | 1 | 看圖不正確：店家的鐵板和廚師，看不清楚料理 |

### 綠豆糕（mung-bean-cake）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/mung-bean-cake/012ed2146d15.webp"><img src="../web/images/dishes/mung-bean-cake/012ed2146d15.webp" height="60"></a> <a href="../web/images/dishes/mung-bean-cake/aa74d94d8008.webp"><img src="../web/images/dishes/mung-bean-cake/aa74d94d8008.webp" height="60"></a> <a href="../web/images/dishes/mung-bean-cake/a68080413558.webp"><img src="../web/images/dishes/mung-bean-cake/a68080413558.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/mung-bean-cake/d02652d43520.webp"><img src="../web/images/dishes/mung-bean-cake/d02652d43520.webp" height="90"></a> | Mung bean cake at Bac Ha Sunday Market in Vietnam.jpg | 0.428 | 0.758 | 12 | 看圖不正確：外國料理或外國做法；菜名排名第 12（最像饅頭） |
| <a href="../web/images/dishes/mung-bean-cake/e5e4db06efae.webp"><img src="../web/images/dishes/mung-bean-cake/e5e4db06efae.webp" height="90"></a> | Bánh đậu xanh.jpg | 0.452 | 0.776 | 2 | 看圖不正確：外國料理或外國做法 |

### 羊肉爐（mutton-hot-pot）：1 張停用 1 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/mutton-hot-pot/056f66e82eef.webp"><img src="../web/images/dishes/mutton-hot-pot/056f66e82eef.webp" height="90"></a> | 乾麵線, 當歸燉肉湯, 蔡記岡山羊肉, 台北 (16278998197).jpg | 0.434 | — | 20 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 20（最像陽春麵） |

### 年糕（nian-gao）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/nian-gao/4959be6084f4.webp"><img src="../web/images/dishes/nian-gao/4959be6084f4.webp" height="60"></a> <a href="../web/images/dishes/nian-gao/e5fc87fbb5d7.webp"><img src="../web/images/dishes/nian-gao/e5fc87fbb5d7.webp" height="60"></a> <a href="../web/images/dishes/nian-gao/b166be4aedaf.webp"><img src="../web/images/dishes/nian-gao/b166be4aedaf.webp" height="60"></a> <a href="../web/images/dishes/nian-gao/826ba51aa7e4.webp"><img src="../web/images/dishes/nian-gao/826ba51aa7e4.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/nian-gao/2bfdbe0700f5.webp"><img src="../web/images/dishes/nian-gao/2bfdbe0700f5.webp" height="90"></a> | Goreng kue keranjang.JPG | 0.426 | 0.739 | 22 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 22（最像鍋貼） |

### 陽春麵（noodle-soup-meat）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/noodle-soup-meat/2e13a1479abd.webp"><img src="../web/images/dishes/noodle-soup-meat/2e13a1479abd.webp" height="60"></a> <a href="../web/images/dishes/noodle-soup-meat/d28b14771cdc.webp"><img src="../web/images/dishes/noodle-soup-meat/d28b14771cdc.webp" height="60"></a> <a href="../web/images/dishes/noodle-soup-meat/be5f8ce8e864.webp"><img src="../web/images/dishes/noodle-soup-meat/be5f8ce8e864.webp" height="60"></a> <a href="../web/images/dishes/noodle-soup-meat/97cc0d5ecf4c.webp"><img src="../web/images/dishes/noodle-soup-meat/97cc0d5ecf4c.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/noodle-soup-meat/02e3eac556f5.webp"><img src="../web/images/dishes/noodle-soup-meat/02e3eac556f5.webp" height="90"></a> | Flickr - cyclonebill - Nudelsuppe (1).jpg | 0.449 | 0.806 | 3 | 看圖不正確：外國料理或外國做法 |

### 牛軋糖（nougat）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/nougat/e28617b72b6d.webp"><img src="../web/images/dishes/nougat/e28617b72b6d.webp" height="90"></a> | Nougat.jpg | 0.440 | 0.685 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/nougat/f58e7e235f48.webp"><img src="../web/images/dishes/nougat/f58e7e235f48.webp" height="90"></a> | Breton Nougat Salon Du Chocolat (55775652).jpeg | 0.421 | 0.729 | 3 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/nougat/a458598ab07d.webp"><img src="../web/images/dishes/nougat/a458598ab07d.webp" height="90"></a> | Bruges Belgium Belgian-Nougat-01.jpg | 0.428 | 0.672 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/nougat/9db9348b40e4.webp"><img src="../web/images/dishes/nougat/9db9348b40e4.webp" height="90"></a> | Nougats-Prague.jpg | 0.461 | 0.737 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/nougat/4fec6549c1ca.webp"><img src="../web/images/dishes/nougat/4fec6549c1ca.webp" height="90"></a> | Nougat de Montélimar.JPG | 0.421 | 0.686 | 10 | 看圖不正確：外國料理或外國做法；菜名排名第 10（最像鹹豆花） |

### 油豆腐細粉（oil-tofu-vermicelli）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/oil-tofu-vermicelli/e7e294f4ca85.webp"><img src="../web/images/dishes/oil-tofu-vermicelli/e7e294f4ca85.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/oil-tofu-vermicelli/5e3b71a2a22e.webp"><img src="../web/images/dishes/oil-tofu-vermicelli/5e3b71a2a22e.webp" height="90"></a> | Duck blood and vermicelli soup (20150819124849).JPG | 0.477 | 0.780 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/oil-tofu-vermicelli/c5307d09bdc4.webp"><img src="../web/images/dishes/oil-tofu-vermicelli/c5307d09bdc4.webp" height="90"></a> | Duck blood vermicelli soup and soup-filled buns in Nanjing (20190224120657).jpg | 0.398 | 0.802 | 40 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 40（最像小籠包） |
| <a href="../web/images/dishes/oil-tofu-vermicelli/66b1a21686b2.webp"><img src="../web/images/dishes/oil-tofu-vermicelli/66b1a21686b2.webp" height="90"></a> | Xiaolongbao & Duck blood and vermicelli soup.JPG | 0.392 | 0.788 | 54 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 54（最像餛飩湯） |
| <a href="../web/images/dishes/oil-tofu-vermicelli/023949fcd509.webp"><img src="../web/images/dishes/oil-tofu-vermicelli/023949fcd509.webp" height="90"></a> | Dinner at Pho Brighton 2023-09-04.jpg | 0.393 | 0.710 | 45 | 看圖不正確：外國料理或外國做法；菜名排名第 45（最像海南雞飯） |

### 烏龍茶（oolong-tea）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/oolong-tea/13e34f9a0b47.webp"><img src="../web/images/dishes/oolong-tea/13e34f9a0b47.webp" height="90"></a> | Dung-ti-oolong-gross.jpg | 0.475 | 0.885 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oolong-tea/6b4e784997f6.webp"><img src="../web/images/dishes/oolong-tea/6b4e784997f6.webp" height="90"></a> | HGY Oolong tea leaf close.jpg | 0.449 | 0.909 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oolong-tea/23f2d0675b83.webp"><img src="../web/images/dishes/oolong-tea/23f2d0675b83.webp" height="90"></a> | Ban Tian Yao Oolong tea leaf.jpg | 0.455 | 0.929 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oolong-tea/0ca472ffeb12.webp"><img src="../web/images/dishes/oolong-tea/0ca472ffeb12.webp" height="90"></a> | Ban Tian Yao Oolong tea leaf close.jpg | 0.440 | 0.907 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oolong-tea/bcbbf7b67e80.webp"><img src="../web/images/dishes/oolong-tea/bcbbf7b67e80.webp" height="90"></a> | BZC Oolong tea leaf.jpg | 0.459 | 0.924 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |

### 蚵仔煎（oyster-omelette）：11 張停用 4 張

繼續使用：<a href="../web/images/oyster.webp"><img src="../web/images/oyster.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-34.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-34.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-32.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-32.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-11.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-11.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-23.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-23.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-43.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-43.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-33.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-33.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-48.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-48.webp" height="90"></a> | 蚵仔煎/蚵仔煎-48.jpg | 0.491 | 0.739 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-15.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-15.webp" height="90"></a> | 蚵仔煎/蚵仔煎-15.jpg | 0.477 | 0.646 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-6.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-6.webp" height="90"></a> | 蚵仔煎/蚵仔煎-6.jpg | 0.464 | 0.696 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-39.webp"><img src="../data/external/tw-dataset-2024/oyster-omelette/%E8%9A%B5%E4%BB%94%E7%85%8E-39.webp" height="90"></a> | 蚵仔煎/蚵仔煎-39.jpg | 0.481 | 0.732 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 蠔油生菜（oyster-sauce-lettuce）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/oyster-sauce-lettuce/e71406fb87e7.webp"><img src="../web/images/dishes/oyster-sauce-lettuce/e71406fb87e7.webp" height="90"></a> | Lactuca sativa 1 2018-06-17.JPG | 0.465 | 0.821 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oyster-sauce-lettuce/e904d5cfae7f.webp"><img src="../web/images/dishes/oyster-sauce-lettuce/e904d5cfae7f.webp" height="90"></a> | Lactuca sativa结球莴苣 包心生菜 Iceberg lettuce1.jpg | 0.476 | 0.827 | 2 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oyster-sauce-lettuce/4daaab8ec5cd.webp"><img src="../web/images/dishes/oyster-sauce-lettuce/4daaab8ec5cd.webp" height="90"></a> | Romaine lettuce.jpg | 0.463 | 0.837 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oyster-sauce-lettuce/04d1a7a3b27a.webp"><img src="../web/images/dishes/oyster-sauce-lettuce/04d1a7a3b27a.webp" height="90"></a> | AlfaceDSC7235.jpg | 0.439 | 0.812 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/oyster-sauce-lettuce/ed3f7038afba.webp"><img src="../web/images/dishes/oyster-sauce-lettuce/ed3f7038afba.webp" height="90"></a> | HK YTM Jordan Road n Canton Road 青葉海鮮酒家 Holly Seafood Restaurant diner sauce oyster n salt prawn n vegetable June 2025 R12S.jpg | 0.416 | 0.686 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |

### 蚵仔麵線（oyster-vermicelli）：10 張停用 5 張

繼續使用：<a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-21.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-21.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-18.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-18.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-32.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-32.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-10.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-10.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-23.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-23.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-34.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-34.webp" height="90"></a> | 蚵仔麵線/蚵仔麵線-34.jpg | 0.456 | 0.724 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-30.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-30.webp" height="90"></a> | 蚵仔麵線/蚵仔麵線-30.jpg | 0.392 | 0.629 | 31 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 31（最像米苔目）；和同一道菜的其他照片不像（0.629） |
| <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-3.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-3.webp" height="90"></a> | 蚵仔麵線/蚵仔麵線-3.jpg | 0.459 | 0.716 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像魚湯米粉） |
| <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-16.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-16.webp" height="90"></a> | 蚵仔麵線/蚵仔麵線-16.jpg | 0.415 | 0.682 | 38 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 38（最像蚵仔煎） |
| <a href="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-37.webp"><img src="../data/external/tw-dataset-2024/oyster-vermicelli/%E8%9A%B5%E4%BB%94%E9%BA%B5%E7%B7%9A-37.webp" height="90"></a> | 蚵仔麵線/蚵仔麵線-37.jpg | 0.453 | 0.721 | 6 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 6（最像大腸麵線） |

### 木瓜牛奶（papaya-milk）：10 張停用 10 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-41.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-41.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-41.jpg | 0.362 | 0.614 | 37 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 37（最像車輪餅）；和菜名的相似度低（0.362）；和同一道菜的其他照片不像（0.614） |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-4.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-4.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-4.jpg | 0.491 | 0.647 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-35.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-35.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-35.jpg | 0.437 | 0.685 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-10.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-10.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-10.jpg | 0.438 | 0.614 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.614） |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-34.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-34.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-34.jpg | 0.366 | 0.632 | 54 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 54（最像潤餅）；和菜名的相似度低（0.366） |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-19.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-19.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-19.jpg | 0.371 | 0.630 | 103 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 103（最像台式刈包）；和菜名的相似度低（0.371） |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-38.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-38.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-38.jpg | 0.506 | 0.569 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.569） |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-49.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-49.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-49.jpg | 0.350 | 0.628 | 201 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 201（最像鹽酥雞）；和菜名的相似度低（0.350）；和同一道菜的其他照片不像（0.628） |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-7.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-7.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-7.jpg | 0.482 | 0.490 | 1 | 建議加回：看圖是這道菜，只是分數低；和同一道菜的其他照片不像（0.490） |
| <a href="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-44.webp"><img src="../data/external/tw-dataset-2024/papaya-milk/%E6%9C%A8%E7%93%9C%E7%89%9B%E5%A5%B6-44.webp" height="90"></a> | 木瓜牛奶/木瓜牛奶-44.jpg | 0.473 | 0.606 | 1 | 建議加回：看圖是這道菜，只是分數低；和同一道菜的其他照片不像（0.606） |

### 花生麻糬（peanut-mochi）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/peanut-mochi/1530acb17242.webp"><img src="../web/images/dishes/peanut-mochi/1530acb17242.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/peanut-mochi/c48987f3ece9.webp"><img src="../web/images/dishes/peanut-mochi/c48987f3ece9.webp" height="90"></a> | Kue Moci Kacang.jpg | 0.473 | 0.692 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/peanut-mochi/9b17607e623c.webp"><img src="../web/images/dishes/peanut-mochi/9b17607e623c.webp" height="90"></a> | Peanuts Mochi - 1.jpg | 0.445 | 0.761 | 1 | 看圖不正確：包裝或還沒煮的半成品 |
| <a href="../web/images/dishes/peanut-mochi/5c87db9732e3.webp"><img src="../web/images/dishes/peanut-mochi/5c87db9732e3.webp" height="90"></a> | Various mochi icecream.jpg | 0.442 | 0.691 | 6 | 看圖不正確：外國料理或外國做法；菜名排名第 6（最像杏仁豆腐） |
| <a href="../web/images/dishes/peanut-mochi/93c159d0e44d.webp"><img src="../web/images/dishes/peanut-mochi/93c159d0e44d.webp" height="90"></a> | Peanuts Mochi - 2.jpg | 0.454 | 0.791 | 4 | 看圖不正確：包裝或還沒煮的半成品 |

### 豬肉乾（pork-jerky）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/pork-jerky/20440e2b861e.webp"><img src="../web/images/dishes/pork-jerky/20440e2b861e.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/pork-jerky.webp"><img src="../web/images/dishes/pork-jerky.webp" height="90"></a> | Beef-jerky.jpg | 0.437 | 0.552 | 1 | 看圖不正確：牛肉乾，不是豬肉乾；和同一道菜的其他照片不像（0.552） |
| <a href="../web/images/dishes/pork-jerky/cc87c7a136fb.webp"><img src="../web/images/dishes/pork-jerky/cc87c7a136fb.webp" height="90"></a> | HK SW 上環 Sheung Wan 文咸街 Bonham Strand shop CNY Chinese New Year food January 2021 SS2 08.jpg | 0.455 | 0.640 | 1 | 看圖不正確：包裝或還沒煮的半成品 |
| <a href="../web/images/dishes/pork-jerky/2cf8773a4f59.webp"><img src="../web/images/dishes/pork-jerky/2cf8773a4f59.webp" height="90"></a> | Super G Dong booth and Hou Li Shu booth 20250810.jpg | 0.417 | 0.664 | 2 | 看圖不正確：店面、招牌、街景或人，看不到這道菜 |
| <a href="../web/images/dishes/pork-jerky/31d883ae1f40.webp"><img src="../web/images/dishes/pork-jerky/31d883ae1f40.webp" height="90"></a> | Hou Li Shu booth, Super G Dong booth and baby carriage 20251017.jpg | 0.373 | 0.618 | 1 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；和菜名的相似度低（0.373）；和同一道菜的其他照片不像（0.618） |

### 豬肝湯（pork-liver-soup）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/pork-liver-soup/8cfe495f322e.webp"><img src="../web/images/dishes/pork-liver-soup/8cfe495f322e.webp" height="90"></a> | Kaolao.jpg | 0.465 | 0.774 | 7 | 看圖不正確：外國料理或外國做法；菜名排名第 7（最像虱目魚湯） |
| <a href="../web/images/dishes/pork-liver-soup/b7204ccb4bb5.webp"><img src="../web/images/dishes/pork-liver-soup/b7204ccb4bb5.webp" height="90"></a> | 金边粉 Cambodian Rice Noodle Soup - Thanh Ha AUD7.50 (3438081634).jpg | 0.461 | 0.736 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/pork-liver-soup/dee03b8390e8.webp"><img src="../web/images/dishes/pork-liver-soup/dee03b8390e8.webp" height="90"></a> | Mykyrokka.jpg | 0.442 | 0.724 | 12 | 看圖不正確：外國料理或外國做法；菜名排名第 12（最像四神湯） |
| <a href="../web/images/dishes/pork-liver-soup/b5d9a4733744.webp"><img src="../web/images/dishes/pork-liver-soup/b5d9a4733744.webp" height="90"></a> | Vegetable pork barley soup with chicken livers and sour cream, by Silar 2010 I.JPG | 0.406 | 0.675 | 27 | 看圖不正確：外國料理或外國做法；菜名排名第 27（最像綠豆湯） |
| <a href="../web/images/dishes/pork-liver-soup/da8cf003355d.webp"><img src="../web/images/dishes/pork-liver-soup/da8cf003355d.webp" height="90"></a> | Batchoy.jpg | 0.396 | 0.752 | 43 | 看圖不正確：外國料理或外國做法；菜名排名第 43（最像米粉湯） |

### 藥燉排骨（pork-ribs-herbal-soup）：4 張停用 3 張

繼續使用：<a href="../web/images/dishes/pork-ribs-herbal-soup/e24ffa0a1466.webp"><img src="../web/images/dishes/pork-ribs-herbal-soup/e24ffa0a1466.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/pork-ribs-herbal-soup/269541304797.webp"><img src="../web/images/dishes/pork-ribs-herbal-soup/269541304797.webp" height="90"></a> | 藥燉排骨.JPG | 0.482 | 0.586 | 1 | 建議加回：看圖是這道菜，只是分數低；和同一道菜的其他照片不像（0.586） |
| <a href="../web/images/dishes/pork-ribs-herbal-soup/4bc3a4068145.webp"><img src="../web/images/dishes/pork-ribs-herbal-soup/4bc3a4068145.webp" height="90"></a> | 藥燉排骨 (37606124825).jpg | 0.382 | 0.695 | 161 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 161（最像鹽酥雞）；和菜名的相似度低（0.382） |
| <a href="../web/images/dishes/pork-ribs-herbal-soup/34af82a9aae9.webp"><img src="../web/images/dishes/pork-ribs-herbal-soup/34af82a9aae9.webp" height="90"></a> | 藥燉排骨攤販 (52445026978).jpg | 0.360 | 0.658 | 175 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 175（最像蚵仔煎）；和菜名的相似度低（0.360） |

### 肉羹湯（pork-thick-soup）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/pork-thick-soup/6cdc09fa2e1b.webp"><img src="../web/images/dishes/pork-thick-soup/6cdc09fa2e1b.webp" height="60"></a> <a href="../web/images/dishes/pork-thick-soup/ba7ba612d9cc.webp"><img src="../web/images/dishes/pork-thick-soup/ba7ba612d9cc.webp" height="60"></a> <a href="../web/images/dishes/pork-thick-soup/6923e06a75ba.webp"><img src="../web/images/dishes/pork-thick-soup/6923e06a75ba.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/pork-thick-soup/908e62c1c6b9.webp"><img src="../web/images/dishes/pork-thick-soup/908e62c1c6b9.webp" height="90"></a> | Chinese-style geng with meat, fish cakes, and squid.jpg | 0.467 | 0.810 | 8 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 8（最像餛飩湯） |
| <a href="../web/images/dishes/pork-thick-soup/b8a85965c0a4.webp"><img src="../web/images/dishes/pork-thick-soup/b8a85965c0a4.webp" height="90"></a> | FarmSoup.jpg | 0.499 | 0.840 | 1 | 看圖不正確：外國料理或外國做法 |

### 鍋貼（potstickers）：10 張停用 5 張

繼續使用：<a href="../data/external/food101/potstickers/gyoza-21312.webp"><img src="../data/external/food101/potstickers/gyoza-21312.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/potstickers/%E9%8D%8B%E8%B2%BC-44.webp"><img src="../data/external/tw-dataset-2024/potstickers/%E9%8D%8B%E8%B2%BC-44.webp" height="60"></a> <a href="../data/external/food101/potstickers/gyoza-21356.webp"><img src="../data/external/food101/potstickers/gyoza-21356.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-46.webp"><img src="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-46.webp" height="60"></a> <a href="../data/external/food101/potstickers/gyoza-21358.webp"><img src="../data/external/food101/potstickers/gyoza-21358.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-15.webp"><img src="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-15.webp" height="90"></a> | 煎餃/煎餃-15.jpg | 0.436 | 0.740 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像紅油抄手） |
| <a href="../data/external/tw-dataset-2024/potstickers/%E9%8D%8B%E8%B2%BC-13.webp"><img src="../data/external/tw-dataset-2024/potstickers/%E9%8D%8B%E8%B2%BC-13.webp" height="90"></a> | 鍋貼/鍋貼-13.jpg | 0.346 | 0.570 | 69 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 69（最像薑母鴨）；和菜名的相似度低（0.346）；和同一道菜的其他照片不像（0.570） |
| <a href="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-47.webp"><img src="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-47.webp" height="90"></a> | 煎餃/煎餃-47.jpg | 0.404 | 0.697 | 52 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 52（最像海鮮粥） |
| <a href="../data/external/tw-dataset-2024/potstickers/%E9%8D%8B%E8%B2%BC-26.webp"><img src="../data/external/tw-dataset-2024/potstickers/%E9%8D%8B%E8%B2%BC-26.webp" height="90"></a> | 鍋貼/鍋貼-26.jpg | 0.341 | 0.656 | 128 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 128（最像蛋黃酥）；和菜名的相似度低（0.341） |
| <a href="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-25.webp"><img src="../data/external/tw-dataset-2024/potstickers/%E7%85%8E%E9%A4%83-25.webp" height="90"></a> | 煎餃/煎餃-25.jpg | 0.417 | 0.771 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像水餃） |

### 金瓜米粉（pumpkin-rice-noodles）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/pumpkin-rice-noodles/52e8a755862b.webp"><img src="../web/images/dishes/pumpkin-rice-noodles/52e8a755862b.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/pumpkin-rice-noodles/dec3f5288d7c.webp"><img src="../web/images/dishes/pumpkin-rice-noodles/dec3f5288d7c.webp" height="90"></a> | 貢丸米粉湯.jpg | 0.482 | 0.798 | 12 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 12（最像大腸麵線） |
| <a href="../web/images/dishes/pumpkin-rice-noodles/b084108ef250.webp"><img src="../web/images/dishes/pumpkin-rice-noodles/b084108ef250.webp" height="90"></a> | Food 涼麵, 炒米粉, 貢丸湯, 三好一公道涼麵攤, 台北 (23477768174).jpg | 0.437 | 0.754 | 7 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 7（最像涼麵） |
| <a href="../web/images/dishes/pumpkin-rice-noodles/5e88e87e9900.webp"><img src="../web/images/dishes/pumpkin-rice-noodles/5e88e87e9900.webp" height="90"></a> | Rice Vermicelli (Rice Noodle) of Taiwan.JPG | 0.452 | 0.761 | 16 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 16（最像魚湯米粉） |
| <a href="../web/images/dishes/pumpkin-rice-noodles/469cdfbacae9.webp"><img src="../web/images/dishes/pumpkin-rice-noodles/469cdfbacae9.webp" height="90"></a> | Luodong Rice Noodles.jpg | 0.432 | 0.766 | 17 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 17（最像陽春麵） |

### 菜頭粿（radish-cake-steamed）：1 張停用 1 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/radish-cake-steamed.webp"><img src="../web/images/dishes/radish-cake-steamed.webp" height="90"></a> | Chai tow kway.jpg | 0.412 | — | 30 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 30（最像客家小炒） |

### 紅豆湯（red-bean-soup）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/red-bean-soup/da0a28f43b17.webp"><img src="../web/images/dishes/red-bean-soup/da0a28f43b17.webp" height="60"></a> <a href="../web/images/dishes/red-bean-soup/3414c211dcd2.webp"><img src="../web/images/dishes/red-bean-soup/3414c211dcd2.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/red-bean-soup/c23d567625b2.webp"><img src="../web/images/dishes/red-bean-soup/c23d567625b2.webp" height="90"></a> | Black bean soup.jpg | 0.470 | 0.770 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/red-bean-soup/cbb510e532fa.webp"><img src="../web/images/dishes/red-bean-soup/cbb510e532fa.webp" height="90"></a> | Black Bean Soup Cup Ruby Slipper NOLA.JPG | 0.483 | 0.775 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/red-bean-soup/7fd4dad08e5a.webp"><img src="../web/images/dishes/red-bean-soup/7fd4dad08e5a.webp" height="90"></a> | Habitas con Jamón-Granada.jpg | 0.477 | 0.782 | 2 | 看圖不正確：外國料理或外國做法 |

### 飯糰（rice-ball-fantuan）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/rice-ball-fantuan/0fb0162632dc.webp"><img src="../web/images/dishes/rice-ball-fantuan/0fb0162632dc.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/rice-ball-fantuan/e348d396aecb.webp"><img src="../web/images/dishes/rice-ball-fantuan/e348d396aecb.webp" height="90"></a> | Onigiri combo meal from Minneapolis, Minnesota.jpg | 0.478 | 0.708 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/rice-ball-fantuan/04c7688dae80.webp"><img src="../web/images/dishes/rice-ball-fantuan/04c7688dae80.webp" height="90"></a> | Spam rice ball from convenience store in Ishigaki.jpg | 0.497 | 0.707 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/rice-ball-fantuan/e8251f4bfe9f.webp"><img src="../web/images/dishes/rice-ball-fantuan/e8251f4bfe9f.webp" height="90"></a> | Poha Cutlet.jpg | 0.425 | 0.706 | 12 | 看圖不正確：外國料理或外國做法；菜名排名第 12（最像水煎包） |
| <a href="../web/images/dishes/rice-ball-fantuan/73ae568b1b33.webp"><img src="../web/images/dishes/rice-ball-fantuan/73ae568b1b33.webp" height="90"></a> | Taiwanese rice balls.jpg | 0.464 | 0.648 | 1 | 看圖不正確：包裝或還沒煮的半成品 |

### 蘿蔔糕（rice-cake-turnip）：10 張停用 3 張

繼續使用：<a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-49.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-49.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-27.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-27.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-17.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-17.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-39.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-39.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-16.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-16.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-25.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-25.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-29.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-29.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-19.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-19.webp" height="90"></a> | 蘿蔔糕/蘿蔔糕-19.jpg | 0.411 | 0.715 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-14.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-14.webp" height="90"></a> | 蘿蔔糕/蘿蔔糕-14.jpg | 0.424 | 0.666 | 10 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 10（最像臭豆腐） |
| <a href="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-42.webp"><img src="../data/external/tw-dataset-2024/rice-cake-turnip/%E8%98%BF%E8%94%94%E7%B3%95-42.webp" height="90"></a> | 蘿蔔糕/蘿蔔糕-42.jpg | 0.442 | 0.666 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 米粉湯（rice-noodle-soup）：10 張停用 9 張

繼續使用：<a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-45.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-45.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-20.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-20.webp" height="90"></a> | 米粉湯/米粉湯-20.jpg | 0.373 | 0.702 | 37 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 37（最像蝦捲）；和菜名的相似度低（0.373） |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-2.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-2.webp" height="90"></a> | 米粉湯/米粉湯-2.jpg | 0.406 | 0.715 | 47 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 47（最像魷魚羹） |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-32.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-32.webp" height="90"></a> | 米粉湯/米粉湯-32.jpg | 0.401 | 0.718 | 13 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 13（最像鹹豆漿） |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-42.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-42.webp" height="90"></a> | 米粉湯/米粉湯-42.jpg | 0.308 | 0.624 | 135 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 135（最像海南雞飯）；和菜名的相似度低（0.308）；和同一道菜的其他照片不像（0.624） |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-19.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-19.webp" height="90"></a> | 米粉湯/米粉湯-19.jpg | 0.409 | 0.697 | 20 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 20（最像滷肉飯） |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-1.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-1.webp" height="90"></a> | 米粉湯/米粉湯-1.jpg | 0.385 | 0.708 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和菜名的相似度低（0.385） |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-9.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-9.webp" height="90"></a> | 米粉湯/米粉湯-9.jpg | 0.401 | 0.638 | 99 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 99（最像鱔魚意麵） |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-0.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-0.webp" height="90"></a> | 米粉湯/米粉湯-0.jpg | 0.504 | 0.696 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-10.webp"><img src="../data/external/tw-dataset-2024/rice-noodle-soup/%E7%B1%B3%E7%B2%89%E6%B9%AF-10.webp" height="90"></a> | 米粉湯/米粉湯-10.jpg | 0.380 | 0.606 | 54 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 54（最像滷五花肉）；和菜名的相似度低（0.380）；和同一道菜的其他照片不像（0.606） |

### 碗粿（rice-pudding-wagui）：10 張停用 5 張

繼續使用：<a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-26.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-26.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-48.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-48.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-8.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-8.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-2.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-2.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-43.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-43.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-29.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-29.webp" height="90"></a> | 碗粿/碗粿-29.jpg | 0.433 | 0.727 | 27 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 27（最像台式刈包） |
| <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-12.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-12.webp" height="90"></a> | 碗粿/碗粿-12.jpg | 0.388 | 0.653 | 12 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 12（最像胡椒餅）；和菜名的相似度低（0.388） |
| <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-42.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-42.webp" height="90"></a> | 碗粿/碗粿-42.jpg | 0.325 | 0.541 | 93 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 93（最像嘉義火雞肉飯）；和菜名的相似度低（0.325）；和同一道菜的其他照片不像（0.541） |
| <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-47.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-47.webp" height="90"></a> | 碗粿/碗粿-47.jpg | 0.404 | 0.743 | 17 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 17（最像鴨血） |
| <a href="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-30.webp"><img src="../data/external/tw-dataset-2024/rice-pudding-wagui/%E7%A2%97%E7%B2%BF-30.webp" height="90"></a> | 碗粿/碗粿-30.jpg | 0.453 | 0.710 | 11 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 11（最像台式刈包） |

### 烤鴨（roast-duck）：10 張停用 2 張

繼續使用：<a href="../data/external/food101/roast-duck/peking_duck-18997.webp"><img src="../data/external/food101/roast-duck/peking_duck-18997.webp" height="60"></a> <a href="../data/external/food101/roast-duck/peking_duck-18795.webp"><img src="../data/external/food101/roast-duck/peking_duck-18795.webp" height="60"></a> <a href="../data/external/food101/roast-duck/peking_duck-18942.webp"><img src="../data/external/food101/roast-duck/peking_duck-18942.webp" height="60"></a> <a href="../data/external/food101/roast-duck/peking_duck-18871.webp"><img src="../data/external/food101/roast-duck/peking_duck-18871.webp" height="60"></a> <a href="../data/external/food101/roast-duck/peking_duck-18879.webp"><img src="../data/external/food101/roast-duck/peking_duck-18879.webp" height="60"></a> <a href="../data/external/food101/roast-duck/peking_duck-18958.webp"><img src="../data/external/food101/roast-duck/peking_duck-18958.webp" height="60"></a> <a href="../data/external/food101/roast-duck/peking_duck-18985.webp"><img src="../data/external/food101/roast-duck/peking_duck-18985.webp" height="60"></a> <a href="../data/external/food101/roast-duck/peking_duck-18943.webp"><img src="../data/external/food101/roast-duck/peking_duck-18943.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/food101/roast-duck/peking_duck-18908.webp"><img src="../data/external/food101/roast-duck/peking_duck-18908.webp" height="90"></a> | peking_duck/18908.jpg | 0.396 | 0.744 | 55 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 55（最像牛肉捲餅） |
| <a href="../data/external/food101/roast-duck/peking_duck-18774.webp"><img src="../data/external/food101/roast-duck/peking_duck-18774.webp" height="90"></a> | peking_duck/18774.jpg | 0.458 | 0.800 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 肉圓（rou-yuan）：10 張停用 5 張

繼續使用：<a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-36.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-36.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-13.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-13.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-2.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-2.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-42.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-42.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-8.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-8.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-33.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-33.webp" height="90"></a> | 肉圓/肉圓-33.jpg | 0.468 | 0.715 | 8 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 8（最像生煎包） |
| <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-49.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-49.webp" height="90"></a> | 肉圓/肉圓-49.jpg | 0.451 | 0.591 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.591） |
| <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-10.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-10.webp" height="90"></a> | 肉圓/肉圓-10.jpg | 0.451 | 0.783 | 12 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 12（最像碗粿） |
| <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-9.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-9.webp" height="90"></a> | 肉圓/肉圓-9.jpg | 0.458 | 0.780 | 6 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 6（最像碗粿） |
| <a href="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-19.webp"><img src="../data/external/tw-dataset-2024/rou-yuan/%E8%82%89%E5%9C%93-19.webp" height="90"></a> | 肉圓/肉圓-19.jpg | 0.483 | 0.706 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 鹹水雞（salted-chicken）：10 張停用 6 張

繼續使用：<a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-24.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-24.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-13.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-13.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-1.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-1.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-8.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-8.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-49.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-49.webp" height="90"></a> | 鹽水雞/鹽水雞-49.jpg | 0.436 | 0.700 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-47.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-47.webp" height="90"></a> | 鹽水雞/鹽水雞-47.jpg | 0.402 | 0.679 | 13 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 13（最像蚵仔煎） |
| <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-28.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-28.webp" height="90"></a> | 鹽水雞/鹽水雞-28.jpg | 0.402 | 0.650 | 17 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 17（最像車輪餅） |
| <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-5.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-5.webp" height="90"></a> | 鹽水雞/鹽水雞-5.jpg | 0.469 | 0.737 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-27.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-27.webp" height="90"></a> | 鹽水雞/鹽水雞-27.jpg | 0.430 | 0.748 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-41.webp"><img src="../data/external/tw-dataset-2024/salted-chicken/%E9%B9%BD%E6%B0%B4%E9%9B%9E-41.webp" height="90"></a> | 鹽水雞/鹽水雞-41.jpg | 0.434 | 0.650 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 鹽酥雞（salty-crispy-chicken）：10 張停用 6 張

繼續使用：<a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-14.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-14.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-6.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-6.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-38.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-38.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-38.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-38.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-41.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-41.webp" height="90"></a> | 鹹酥雞/鹹酥雞-41.jpg | 0.405 | 0.621 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.621） |
| <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-2.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-2.webp" height="90"></a> | 鹹酥雞/鹹酥雞-2.jpg | 0.428 | 0.710 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-40.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-40.webp" height="90"></a> | 鹹酥雞/鹹酥雞-40.jpg | 0.422 | 0.663 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-12.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-12.webp" height="90"></a> | 鹽酥雞/鹽酥雞-12.jpg | 0.452 | 0.677 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像胡椒餅） |
| <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-49.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%B9%E9%85%A5%E9%9B%9E-49.webp" height="90"></a> | 鹹酥雞/鹹酥雞-49.jpg | 0.481 | 0.676 | 6 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 6（最像花生麻糬） |
| <a href="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-47.webp"><img src="../data/external/tw-dataset-2024/salty-crispy-chicken/%E9%B9%BD%E9%85%A5%E9%9B%9E-47.webp" height="90"></a> | 鹽酥雞/鹽酥雞-47.jpg | 0.429 | 0.666 | 13 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 13（最像鹹水雞） |

### 大腸包小腸（sausage-sticky-rice）：10 張停用 10 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-22.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-22.webp" height="90"></a> | 大腸包小腸/大腸包小腸-22.jpg | 0.456 | 0.698 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-7.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-7.webp" height="90"></a> | 大腸包小腸/大腸包小腸-7.jpg | 0.461 | 0.678 | 9 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 9（最像胡椒餅） |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-31.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-31.webp" height="90"></a> | 大腸包小腸/大腸包小腸-31.jpg | 0.456 | 0.715 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-13.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-13.webp" height="90"></a> | 大腸包小腸/大腸包小腸-13.jpg | 0.440 | 0.692 | 9 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 9（最像飯糰） |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-36.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-36.webp" height="90"></a> | 大腸包小腸/大腸包小腸-36.jpg | 0.439 | 0.623 | 14 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 14（最像胡椒餅）；和同一道菜的其他照片不像（0.623） |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-25.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-25.webp" height="90"></a> | 大腸包小腸/大腸包小腸-25.jpg | 0.436 | 0.701 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-5.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-5.webp" height="90"></a> | 大腸包小腸/大腸包小腸-5.jpg | 0.447 | 0.640 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-34.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-34.webp" height="90"></a> | 大腸包小腸/大腸包小腸-34.jpg | 0.461 | 0.624 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.624） |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-49.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-49.webp" height="90"></a> | 大腸包小腸/大腸包小腸-49.jpg | 0.474 | 0.644 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-16.webp"><img src="../data/external/tw-dataset-2024/sausage-sticky-rice/%E5%A4%A7%E8%85%B8%E5%8C%85%E5%B0%8F%E8%85%B8-16.webp" height="90"></a> | 大腸包小腸/大腸包小腸-16.jpg | 0.439 | 0.642 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 蔥花捲（scallion-bun）：4 張停用 4 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/scallion-bun/573b44a207da.webp"><img src="../web/images/dishes/scallion-bun/573b44a207da.webp" height="90"></a> | Sam's Anchor Cafe - April 2019 - Stierch 05.jpg | 0.372 | 0.731 | 20 | 看圖不正確：龍蝦堡，不是花捲；菜名排名第 20（最像三明治）；和菜名的相似度低（0.372） |
| <a href="../web/images/dishes/scallion-bun/3c7df6abefc7.webp"><img src="../web/images/dishes/scallion-bun/3c7df6abefc7.webp" height="90"></a> | Sam's Anchor Cafe - April 2019 - Stierch 08.jpg | 0.391 | 0.776 | 26 | 看圖不正確：龍蝦堡，不是花捲；菜名排名第 26（最像三明治）；和菜名的相似度低（0.391） |
| <a href="../web/images/dishes/scallion-bun/ca1f38617051.webp"><img src="../web/images/dishes/scallion-bun/ca1f38617051.webp" height="90"></a> | Lobster Roll at the Lobster Claw, Bar Harbor.jpg | 0.394 | 0.769 | 74 | 看圖不正確：龍蝦堡，不是花捲；菜名排名第 74（最像蝦捲） |
| <a href="../web/images/dishes/scallion-bun/8ea4c8fda0c8.webp"><img src="../web/images/dishes/scallion-bun/8ea4c8fda0c8.webp" height="90"></a> | Cousins Maine Lobster - SF Bay Area - June 2023 - Sarah Stierch 03.jpg | 0.346 | 0.764 | 95 | 看圖不正確：龍蝦堡，不是花捲；菜名排名第 95（最像大腸包小腸）；和菜名的相似度低（0.346） |

### 蔥油餅（scallion-pancake）：10 張停用 5 張

繼續使用：<a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-23.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-23.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-39.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-39.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-4.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-4.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-22.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-22.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-2.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-2.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-19.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-19.webp" height="90"></a> | 蔥油餅/蔥油餅-19.jpg | 0.331 | 0.536 | 83 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 83（最像鹹水雞）；和菜名的相似度低（0.331）；和同一道菜的其他照片不像（0.536） |
| <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-30.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-30.webp" height="90"></a> | 蔥油餅/蔥油餅-30.jpg | 0.402 | 0.575 | 21 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 21（最像台式刈包）；和同一道菜的其他照片不像（0.575） |
| <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-11.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-11.webp" height="90"></a> | 蔥油餅/蔥油餅-11.jpg | 0.450 | 0.662 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-31.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-31.webp" height="90"></a> | 蔥油餅/蔥油餅-31.jpg | 0.474 | 0.596 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.596） |
| <a href="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-34.webp"><img src="../data/external/tw-dataset-2024/scallion-pancake/%E8%94%A5%E6%B2%B9%E9%A4%85-34.webp" height="90"></a> | 蔥油餅/蔥油餅-34.jpg | 0.428 | 0.645 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 海鮮粥（seafood-congee）：4 張停用 2 張

繼續使用：<a href="../web/images/dishes/seafood-congee/11b7defc9883.webp"><img src="../web/images/dishes/seafood-congee/11b7defc9883.webp" height="60"></a> <a href="../web/images/dishes/seafood-congee/1e887896f7fa.webp"><img src="../web/images/dishes/seafood-congee/1e887896f7fa.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/seafood-congee/1f4dafbc92b9.webp"><img src="../web/images/dishes/seafood-congee/1f4dafbc92b9.webp" height="90"></a> | Food 炸四破魚, 炸虱目魚, 鮑魚海鮮粥, 嘉義鮑魚海產粥, 台北 (25362628825).jpg | 0.412 | 0.794 | 33 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 33（最像炸魚皮） |
| <a href="../web/images/dishes/seafood-congee/64ac970d7edb.webp"><img src="../web/images/dishes/seafood-congee/64ac970d7edb.webp" height="90"></a> | Food 炸蝦仁酥, 炸四破魚, 炸虱目魚, 鮑魚海鮮粥, 嘉義鮑魚海產粥, 台北 (25244376422).jpg | 0.396 | 0.808 | 101 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 101（最像酥炸蚵仔） |

### 紫菜蛋花湯（seaweed-egg-soup）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/seaweed-egg-soup/af0b85403d2b.webp"><img src="../web/images/dishes/seaweed-egg-soup/af0b85403d2b.webp" height="90"></a> | Clear Soup 2018-04-02 (1).jpg | 0.435 | 0.805 | 4 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/seaweed-egg-soup/247271909ecd.webp"><img src="../web/images/dishes/seaweed-egg-soup/247271909ecd.webp" height="90"></a> | Aosa-misoshiru.jpg | 0.444 | 0.762 | 7 | 看圖不正確：外國料理或外國做法；菜名排名第 7（最像餛飩湯） |
| <a href="../web/images/dishes/seaweed-egg-soup/5c2ce3e8ea6f.webp"><img src="../web/images/dishes/seaweed-egg-soup/5c2ce3e8ea6f.webp" height="90"></a> | Japanese Raw Aonori Misoshiru.JPG | 0.447 | 0.750 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/seaweed-egg-soup/a374e5b47529.webp"><img src="../web/images/dishes/seaweed-egg-soup/a374e5b47529.webp" height="90"></a> | Clear Soup 2018-04-02 (2).jpg | 0.392 | 0.759 | 20 | 看圖不正確：外國料理或外國做法；菜名排名第 20（最像皮蛋豆腐）；和菜名的相似度低（0.392） |
| <a href="../web/images/dishes/seaweed-egg-soup/e03a5697157a.webp"><img src="../web/images/dishes/seaweed-egg-soup/e03a5697157a.webp" height="90"></a> | Chicken and egg domburi over brown rice with seaweed and scallion miso soup 玄米の親子丼とワカメとネギの味噌汁.jpg | 0.404 | 0.734 | 34 | 看圖不正確：外國料理或外國做法；菜名排名第 34（最像菜脯蛋） |

### 涼拌海帶（seaweed-salad）：3 張停用 3 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/seaweed-salad/1301b3970f8b.webp"><img src="../web/images/dishes/seaweed-salad/1301b3970f8b.webp" height="90"></a> | Dasima-salad.jpg | 0.485 | 0.535 | 1 | 看圖不正確：外國料理或外國做法；和同一道菜的其他照片不像（0.535） |
| <a href="../web/images/dishes/seaweed-salad/c76adc67211b.webp"><img src="../web/images/dishes/seaweed-salad/c76adc67211b.webp" height="90"></a> | SARP Flikr 23 (36065403843).jpg | 0.350 | 0.487 | 5 | 看圖不正確：外國料理或外國做法；和菜名的相似度低（0.350）；和同一道菜的其他照片不像（0.487） |
| <a href="../web/images/dishes/seaweed-salad/38aa544b4149.webp"><img src="../web/images/dishes/seaweed-salad/38aa544b4149.webp" height="90"></a> | Tendon set by avlxyz.jpg | 0.355 | 0.528 | 130 | 看圖不正確：外國料理或外國做法；菜名排名第 130（最像擔仔麵）；和菜名的相似度低（0.355）；和同一道菜的其他照片不像（0.528） |

### 麻醬麵（sesame-noodles）：5 張停用 4 張

繼續使用：<a href="../web/images/dishes/sesame-noodles/47c845c0f0b1.webp"><img src="../web/images/dishes/sesame-noodles/47c845c0f0b1.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/sesame-noodles/7ab4f42e56bb.webp"><img src="../web/images/dishes/sesame-noodles/7ab4f42e56bb.webp" height="90"></a> | SZ 深圳 Shenzhen 龍華 Longhua Metro 騰龍路 Tenglong Road shop 三津湯包 Sam Chun Tong Bao Food restaurant Re gan mian 熱干麵 Hot Dry Noodle September 2023 R12S 02.jpg | 0.424 | 0.810 | 4 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/sesame-noodles/8b3240d1e8ff.webp"><img src="../web/images/dishes/sesame-noodles/8b3240d1e8ff.webp" height="90"></a> | Reganmian and Danjiu.jpeg | 0.419 | 0.813 | 9 | 看圖不正確：其他料理，或看不出是這道菜；菜名排名第 9（最像鹹豆花） |
| <a href="../web/images/dishes/sesame-noodles/a4245e4a63bc.webp"><img src="../web/images/dishes/sesame-noodles/a4245e4a63bc.webp" height="90"></a> | Hot dry noodles, doupi and soy milk provided by Cailinji.jpg | 0.414 | 0.807 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/sesame-noodles/168621cd80f0.webp"><img src="../web/images/dishes/sesame-noodles/168621cd80f0.webp" height="90"></a> | SZ 深圳 Shenzhen 龍萃 Longhua 慶員外熱干麵 Qing Yuenwei Re Gan Mian Noodle Shop lunch June 2023 Px3 04.jpg | 0.455 | 0.770 | 3 | 看圖不正確：其他料理，或看不出是這道菜 |

### 麻油雞（sesame-oil-chicken）：4 張停用 3 張

繼續使用：<a href="../web/images/dishes/sesame-oil-chicken/8ba7ce32a260.webp"><img src="../web/images/dishes/sesame-oil-chicken/8ba7ce32a260.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/sesame-oil-chicken/514575fb35ab.webp"><img src="../web/images/dishes/sesame-oil-chicken/514575fb35ab.webp" height="90"></a> | 雞胇 (6191596572).jpg | 0.448 | 0.650 | 7 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 7（最像餛飩麵） |
| <a href="../web/images/dishes/sesame-oil-chicken/5a0658e4c315.webp"><img src="../web/images/dishes/sesame-oil-chicken/5a0658e4c315.webp" height="90"></a> | Sesame oil chicken (4849352485).jpg | 0.417 | 0.639 | 12 | 看圖不正確：外國料理或外國做法；菜名排名第 12（最像雞腿飯） |
| <a href="../web/images/dishes/sesame-oil-chicken/75db9cc8c053.webp"><img src="../web/images/dishes/sesame-oil-chicken/75db9cc8c053.webp" height="90"></a> | 環記麻油雞 20080415.jpg | 0.398 | 0.546 | 63 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 63（最像陽春麵）；和同一道菜的其他照片不像（0.546） |

### 燒餅油條（shaobing-youtiao）：11 張停用 5 張

繼續使用：<a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-34.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-34.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-46.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-46.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-26.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-26.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-5.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-5.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-1.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-1.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-25.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-25.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/shaobing-youtiao.webp"><img src="../web/images/dishes/shaobing-youtiao.webp" height="90"></a> | Shaobing5.jpg | 0.449 | 0.725 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-43.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-43.webp" height="90"></a> | 燒餅油條/燒餅油條-43.jpg | 0.492 | 0.714 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-44.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-44.webp" height="90"></a> | 燒餅油條/燒餅油條-44.jpg | 0.467 | 0.675 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-17.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-17.webp" height="90"></a> | 燒餅油條/燒餅油條-17.jpg | 0.401 | 0.668 | 23 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 23（最像鹹水雞） |
| <a href="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-14.webp"><img src="../data/external/tw-dataset-2024/shaobing-youtiao/%E7%87%92%E9%A4%85%E6%B2%B9%E6%A2%9D-14.webp" height="90"></a> | 燒餅油條/燒餅油條-14.jpg | 0.488 | 0.705 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 生煎包（shengjian-bao）：11 張停用 8 張

繼續使用：<a href="../web/images/dishes/shengjian-bao.webp"><img src="../web/images/dishes/shengjian-bao.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-16.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-16.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-20.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-20.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-38.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-38.webp" height="90"></a> | 生煎包/生煎包-38.jpg | 0.487 | 0.728 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-29.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-29.webp" height="90"></a> | 生煎包/生煎包-29.jpg | 0.426 | 0.644 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-0.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-0.webp" height="90"></a> | 生煎包/生煎包-0.jpg | 0.466 | 0.729 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-27.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-27.webp" height="90"></a> | 生煎包/生煎包-27.jpg | 0.480 | 0.759 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-19.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-19.webp" height="90"></a> | 生煎包/生煎包-19.jpg | 0.468 | 0.732 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-25.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-25.webp" height="90"></a> | 生煎包/生煎包-25.jpg | 0.493 | 0.735 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-33.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-33.webp" height="90"></a> | 生煎包/生煎包-33.jpg | 0.394 | 0.687 | 66 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 66（最像炸魚皮） |
| <a href="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-23.webp"><img src="../data/external/tw-dataset-2024/shengjian-bao/%E7%94%9F%E7%85%8E%E5%8C%85-23.webp" height="90"></a> | 生煎包/生煎包-23.jpg | 0.476 | 0.771 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 蝦仁炒飯（shrimp-fried-rice）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/shrimp-fried-rice/c3e5bf9687b0.webp"><img src="../web/images/dishes/shrimp-fried-rice/c3e5bf9687b0.webp" height="60"></a> <a href="../web/images/dishes/shrimp-fried-rice/8668a9ed39b4.webp"><img src="../web/images/dishes/shrimp-fried-rice/8668a9ed39b4.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/shrimp-fried-rice/edea3ab041ce.webp"><img src="../web/images/dishes/shrimp-fried-rice/edea3ab041ce.webp" height="90"></a> | Fried Rice in Pineapple.jpg | 0.453 | 0.757 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/shrimp-fried-rice/212f299e9a13.webp"><img src="../web/images/dishes/shrimp-fried-rice/212f299e9a13.webp" height="90"></a> | Fried shrimp sandwich with rice and beans.jpg | 0.441 | 0.741 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/shrimp-fried-rice/aa6d6a44df1c.webp"><img src="../web/images/dishes/shrimp-fried-rice/aa6d6a44df1c.webp" height="90"></a> | Fried Rice with Abalone & Scallop.jpg | 0.489 | 0.773 | 1 | 看圖不正確：其他料理，或看不出是這道菜 |

### 蝦捲（shrimp-roll）：1 張停用 1 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/shrimp-roll/8e25c7288b62.webp"><img src="../web/images/dishes/shrimp-roll/8e25c7288b62.webp" height="90"></a> | ChousShrimpRoll1.jpg | 0.374 | — | 72 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 72（最像擔仔麵）；和菜名的相似度低（0.374） |

### 鮮蝦餛飩（shrimp-wonton）：4 張停用 2 張

繼續使用：<a href="../web/images/dishes/shrimp-wonton/f859649858b5.webp"><img src="../web/images/dishes/shrimp-wonton/f859649858b5.webp" height="60"></a> <a href="../web/images/dishes/shrimp-wonton/e4911ddc5cbe.webp"><img src="../web/images/dishes/shrimp-wonton/e4911ddc5cbe.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/shrimp-wonton/ed9948ec8381.webp"><img src="../web/images/dishes/shrimp-wonton/ed9948ec8381.webp" height="90"></a> | Lotus of siam shrimp wontons.jpg | 0.414 | 0.677 | 41 | 看圖不正確：外國料理或外國做法；菜名排名第 41（最像炸春捲） |
| <a href="../web/images/dishes/shrimp-wonton/ed9abd84a88e.webp"><img src="../web/images/dishes/shrimp-wonton/ed9abd84a88e.webp" height="90"></a> | Soi Sathon 12, cart-style shrimp wonton noodles stall.jpg | 0.396 | 0.628 | 70 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 70（最像鹹水雞）；和同一道菜的其他照片不像（0.628） |

### 水餃（shuijiao）：11 張停用 7 張

繼續使用：<a href="../web/images/dishes/shuijiao.webp"><img src="../web/images/dishes/shuijiao.webp" height="60"></a> <a href="../data/external/food101/shuijiao/dumplings-11994.webp"><img src="../data/external/food101/shuijiao/dumplings-11994.webp" height="60"></a> <a href="../data/external/food101/shuijiao/dumplings-11782.webp"><img src="../data/external/food101/shuijiao/dumplings-11782.webp" height="60"></a> <a href="../data/external/food101/shuijiao/dumplings-11912.webp"><img src="../data/external/food101/shuijiao/dumplings-11912.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/food101/shuijiao/dumplings-11761.webp"><img src="../data/external/food101/shuijiao/dumplings-11761.webp" height="90"></a> | dumplings/11761.jpg | 0.437 | 0.841 | 9 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 9（最像小籠包） |
| <a href="../data/external/food101/shuijiao/dumplings-11860.webp"><img src="../data/external/food101/shuijiao/dumplings-11860.webp" height="90"></a> | dumplings/11860.jpg | 0.407 | 0.882 | 8 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 8（最像小籠包） |
| <a href="../data/external/food101/shuijiao/dumplings-11894.webp"><img src="../data/external/food101/shuijiao/dumplings-11894.webp" height="90"></a> | dumplings/11894.jpg | 0.407 | 0.855 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像小籠包） |
| <a href="../data/external/food101/shuijiao/dumplings-11868.webp"><img src="../data/external/food101/shuijiao/dumplings-11868.webp" height="90"></a> | dumplings/11868.jpg | 0.436 | 0.886 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/shuijiao/dumplings-11985.webp"><img src="../data/external/food101/shuijiao/dumplings-11985.webp" height="90"></a> | dumplings/11985.jpg | 0.437 | 0.885 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/food101/shuijiao/dumplings-11840.webp"><img src="../data/external/food101/shuijiao/dumplings-11840.webp" height="90"></a> | dumplings/11840.jpg | 0.416 | 0.869 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像小籠包） |
| <a href="../data/external/food101/shuijiao/dumplings-11774.webp"><img src="../data/external/food101/shuijiao/dumplings-11774.webp" height="90"></a> | dumplings/11774.jpg | 0.429 | 0.894 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 鴨賞（smoked-duck）：4 張停用 4 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/smoked-duck/094f6e1b0818.webp"><img src="../web/images/dishes/smoked-duck/094f6e1b0818.webp" height="90"></a> | Zhangcha Duck at Restaurant Zen, Qianmen (20211008185323).jpg | 0.376 | 0.703 | 34 | 看圖不正確：外國料理或外國做法；菜名排名第 34（最像烤鴨）；和菜名的相似度低（0.376） |
| <a href="../web/images/dishes/smoked-duck/cab2acd0e36c.webp"><img src="../web/images/dishes/smoked-duck/cab2acd0e36c.webp" height="90"></a> | Zhangcha tea smoked duck.jpg | 0.370 | 0.740 | 73 | 看圖不正確：外國料理或外國做法；菜名排名第 73（最像鵝肉）；和菜名的相似度低（0.370） |
| <a href="../web/images/dishes/smoked-duck/e5437f5e0368.webp"><img src="../web/images/dishes/smoked-duck/e5437f5e0368.webp" height="90"></a> | Sichuan smoked duck.JPG | 0.398 | 0.720 | 121 | 看圖不正確：外國料理或外國做法；菜名排名第 121（最像牛肉捲餅） |
| <a href="../web/images/dishes/smoked-duck/c44121b0168a.webp"><img src="../web/images/dishes/smoked-duck/c44121b0168a.webp" height="90"></a> | Smoked Duck Breast Pizza.jpg | 0.287 | 0.614 | 49 | 看圖不正確：外國料理或外國做法；菜名排名第 49（最像牛肉捲餅）；和菜名的相似度低（0.287）；和同一道菜的其他照片不像（0.614） |

### 雪花冰（snow-ice）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/snow-ice/c185005d80a0.webp"><img src="../web/images/dishes/snow-ice/c185005d80a0.webp" height="90"></a> | Snowflake - Flickr - Alexey Kljatov.jpg | 0.438 | 0.901 | 1 | 看圖不正確：雪花結晶，不是冰品 |
| <a href="../web/images/dishes/snow-ice/1cce8aa3fe21.webp"><img src="../web/images/dishes/snow-ice/1cce8aa3fe21.webp" height="90"></a> | Snowflake macro photography 1.jpg | 0.439 | 0.907 | 1 | 看圖不正確：雪花結晶，不是冰品 |
| <a href="../web/images/dishes/snow-ice/02bfcb916736.webp"><img src="../web/images/dishes/snow-ice/02bfcb916736.webp" height="90"></a> | Snowflake (lumehelves).jpg | 0.436 | 0.904 | 1 | 看圖不正確：雪花結晶，不是冰品 |
| <a href="../web/images/dishes/snow-ice/496ed2778d7f.webp"><img src="../web/images/dishes/snow-ice/496ed2778d7f.webp" height="90"></a> | Flacher Eiskristall.jpg | 0.470 | 0.814 | 1 | 看圖不正確：雪花結晶，不是冰品 |
| <a href="../web/images/dishes/snow-ice/812e0c5f0067.webp"><img src="../web/images/dishes/snow-ice/812e0c5f0067.webp" height="90"></a> | Fernlike stellar dendrite snowflake, brightfield, focus stack.jpg | 0.440 | 0.878 | 1 | 看圖不正確：雪花結晶，不是冰品 |

### 麻辣鍋（spicy-hot-pot）：11 張停用 9 張

繼續使用：<a href="../web/images/dishes/spicy-hot-pot.webp"><img src="../web/images/dishes/spicy-hot-pot.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-5.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-5.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-6.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-6.webp" height="90"></a> | 麻辣鍋/麻辣鍋-6.jpg | 0.370 | 0.678 | 26 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 26（最像花枝丸）；和菜名的相似度低（0.370） |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-42.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-42.webp" height="90"></a> | 麻辣鍋/麻辣鍋-42.jpg | 0.429 | 0.755 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-48.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-48.webp" height="90"></a> | 麻辣鍋/麻辣鍋-48.jpg | 0.370 | 0.689 | 64 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 64（最像花生麻糬）；和菜名的相似度低（0.370） |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-44.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-44.webp" height="90"></a> | 麻辣鍋/麻辣鍋-44.jpg | 0.410 | 0.740 | 13 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 13（最像蝦捲） |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-22.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-22.webp" height="90"></a> | 麻辣鍋/麻辣鍋-22.jpg | 0.387 | 0.690 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和菜名的相似度低（0.387） |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-23.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-23.webp" height="90"></a> | 麻辣鍋/麻辣鍋-23.jpg | 0.325 | 0.557 | 68 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 68（最像木瓜牛奶）；和菜名的相似度低（0.325）；和同一道菜的其他照片不像（0.557） |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-3.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-3.webp" height="90"></a> | 麻辣鍋/麻辣鍋-3.jpg | 0.350 | 0.671 | 30 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 30（最像三杯中卷）；和菜名的相似度低（0.350） |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-46.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-46.webp" height="90"></a> | 麻辣鍋/麻辣鍋-46.jpg | 0.411 | 0.730 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-4.webp"><img src="../data/external/tw-dataset-2024/spicy-hot-pot/%E9%BA%BB%E8%BE%A3%E9%8D%8B-4.webp" height="90"></a> | 麻辣鍋/麻辣鍋-4.jpg | 0.392 | 0.757 | 32 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 32（最像滷味）；和菜名的相似度低（0.392） |

### 潤餅（spring-roll）：10 張停用 7 張

繼續使用：<a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-41.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-41.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-34.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-34.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-26.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-26.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-4.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-4.webp" height="90"></a> | 潤餅/潤餅-4.jpg | 0.440 | 0.611 | 4 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.611） |
| <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-32.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-32.webp" height="90"></a> | 潤餅/潤餅-32.jpg | 0.493 | 0.651 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-39.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-39.webp" height="90"></a> | 潤餅/潤餅-39.jpg | 0.421 | 0.718 | 14 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 14（最像客家粄條） |
| <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-6.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-6.webp" height="90"></a> | 潤餅/潤餅-6.jpg | 0.442 | 0.659 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-29.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-29.webp" height="90"></a> | 潤餅/潤餅-29.jpg | 0.466 | 0.680 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-30.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-30.webp" height="90"></a> | 潤餅/潤餅-30.jpg | 0.417 | 0.717 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像客家小炒） |
| <a href="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-36.webp"><img src="../data/external/tw-dataset-2024/spring-roll/%E6%BD%A4%E9%A4%85-36.webp" height="90"></a> | 潤餅/潤餅-36.jpg | 0.347 | 0.665 | 64 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 64（最像薑絲炒大腸）；和菜名的相似度低（0.347） |

### 魷魚羹（squid-thick-soup）：10 張停用 6 張

繼續使用：<a href="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-10.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-10.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-9.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-9.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-20.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-20.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-38.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-38.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-11.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-11.webp" height="90"></a> | 魷魚羹/魷魚羹-11.jpg | 0.394 | 0.577 | 11 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 11（最像米苔目）；和同一道菜的其他照片不像（0.577） |
| <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-24.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-24.webp" height="90"></a> | 魷魚羹/魷魚羹-24.jpg | 0.424 | 0.649 | 18 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 18（最像紅油抄手） |
| <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-29.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-29.webp" height="90"></a> | 花枝羹/花枝羹-29.jpg | 0.449 | 0.651 | 14 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 14（最像雞排） |
| <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-29.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-29.webp" height="90"></a> | 魷魚羹/魷魚羹-29.jpg | 0.485 | 0.696 | 2 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-16.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E9%AD%B7%E9%AD%9A%E7%BE%B9-16.webp" height="90"></a> | 魷魚羹/魷魚羹-16.jpg | 0.340 | 0.527 | 44 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 44（最像麻糬）；和菜名的相似度低（0.340）；和同一道菜的其他照片不像（0.527） |
| <a href="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-42.webp"><img src="../data/external/tw-dataset-2024/squid-thick-soup/%E8%8A%B1%E6%9E%9D%E7%BE%B9-42.webp" height="90"></a> | 花枝羹/花枝羹-42.jpg | 0.411 | 0.707 | 19 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 19（最像鮮蝦餛飩） |

### 清蒸魚（steamed-fish）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/steamed-fish/314b682f2b7d.webp"><img src="../web/images/dishes/steamed-fish/314b682f2b7d.webp" height="60"></a> <a href="../web/images/dishes/steamed-fish/df2f2b253364.webp"><img src="../web/images/dishes/steamed-fish/df2f2b253364.webp" height="60"></a> <a href="../web/images/dishes/steamed-fish/81ea48850f9c.webp"><img src="../web/images/dishes/steamed-fish/81ea48850f9c.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/steamed-fish/c92963d0276e.webp"><img src="../web/images/dishes/steamed-fish/c92963d0276e.webp" height="90"></a> | Thai steamed fish with lime juice-2.jpg | 0.475 | 0.787 | 1 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/steamed-fish/0e8efc839965.webp"><img src="../web/images/dishes/steamed-fish/0e8efc839965.webp" height="90"></a> | Fish stuffed with Thai herbs.jpg | 0.459 | 0.735 | 1 | 看圖不正確：外國料理或外國做法 |

### 豬腳（stewed-pig-trotters）：5 張停用 5 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/stewed-pig-trotters.webp"><img src="../web/images/dishes/stewed-pig-trotters.webp" height="90"></a> | Jokbal 2.jpg | 0.420 | 0.557 | 3 | 看圖不正確：外國料理或外國做法；和同一道菜的其他照片不像（0.557） |
| <a href="../web/images/dishes/stewed-pig-trotters/6c417d5ae133.webp"><img src="../web/images/dishes/stewed-pig-trotters/6c417d5ae133.webp" height="90"></a> | Machilus thunbergii.jpg | 0.354 | 0.753 | 19 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 19（最像仙草）；和菜名的相似度低（0.354） |
| <a href="../web/images/dishes/stewed-pig-trotters/b6825a0651dd.webp"><img src="../web/images/dishes/stewed-pig-trotters/b6825a0651dd.webp" height="90"></a> | Machilus thunbergii3.jpg | 0.345 | 0.775 | 50 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 50（最像地瓜葉）；和菜名的相似度低（0.345） |
| <a href="../web/images/dishes/stewed-pig-trotters/213b250747cb.webp"><img src="../web/images/dishes/stewed-pig-trotters/213b250747cb.webp" height="90"></a> | 후박나무 (1).jpg | 0.342 | 0.789 | 51 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 51（最像仙草）；和菜名的相似度低（0.342） |
| <a href="../web/images/dishes/stewed-pig-trotters/8b058412b66f.webp"><img src="../web/images/dishes/stewed-pig-trotters/8b058412b66f.webp" height="90"></a> | Machilus thunbergii2.jpg | 0.322 | 0.787 | 46 | 看圖不正確：植物、生鮮或原料，不是做好的料理；菜名排名第 46（最像仙草）；和菜名的相似度低（0.322） |

### 油飯（sticky-rice）：2 張停用 1 張

繼續使用：<a href="../web/images/dishes/sticky-rice/a328ddf082ac.webp"><img src="../web/images/dishes/sticky-rice/a328ddf082ac.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/sticky-rice/fdcc7940bc25.webp"><img src="../web/images/dishes/sticky-rice/fdcc7940bc25.webp" height="90"></a> | 202503 用報紙包覆一份用塑膠袋包裝的油飯(Photo by Junyu-K).jpg | 0.424 | 0.744 | 32 | 看圖不正確：包裝或還沒煮的半成品；菜名排名第 32（最像胡椒餅） |

### 臭豆腐（stinky-tofu）：11 張停用 3 張

繼續使用：<a href="../web/images/dishes/stinky-tofu.webp"><img src="../web/images/dishes/stinky-tofu.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-24.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-24.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-19.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-19.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-3.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-3.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-20.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-20.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-4.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-4.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-18.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-18.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-9.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-9.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-27.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-27.webp" height="90"></a> | 臭豆腐/臭豆腐-27.jpg | 0.461 | 0.727 | 22 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 22（最像魷魚羹） |
| <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-35.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-35.webp" height="90"></a> | 臭豆腐/臭豆腐-35.jpg | 0.467 | 0.679 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-13.webp"><img src="../data/external/tw-dataset-2024/stinky-tofu/%E8%87%AD%E8%B1%86%E8%85%90-13.webp" height="90"></a> | 臭豆腐/臭豆腐-13.jpg | 0.511 | 0.745 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 臭臭鍋（stinky-tofu-hotpot）：2 張停用 1 張

繼續使用：<a href="../web/images/dishes/stinky-tofu-hotpot/7f9517f48e05.webp"><img src="../web/images/dishes/stinky-tofu-hotpot/7f9517f48e05.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/stinky-tofu-hotpot/c11ad244b2af.webp"><img src="../web/images/dishes/stinky-tofu-hotpot/c11ad244b2af.webp" height="90"></a> | 斗南 文元街 - panoramio.jpg | 0.382 | 0.630 | 32 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 32（最像米苔目）；和菜名的相似度低（0.382） |

### 炒豆芽菜（stir-fried-bean-sprouts）：2 張停用 1 張

繼續使用：<a href="../web/images/dishes/stir-fried-bean-sprouts/0e43f85d2156.webp"><img src="../web/images/dishes/stir-fried-bean-sprouts/0e43f85d2156.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/stir-fried-bean-sprouts/086baf4491f3.webp"><img src="../web/images/dishes/stir-fried-bean-sprouts/086baf4491f3.webp" height="90"></a> | Teppanyaki Pepper Pork with Vegetables, Rice and Miso Soup 20180404.jpg | 0.394 | 0.714 | 46 | 看圖不正確：外國料理或外國做法；菜名排名第 46（最像雞腿飯） |

### 炒高麗菜（stir-fried-cabbage）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/stir-fried-cabbage/b380bacb6aa9.webp"><img src="../web/images/dishes/stir-fried-cabbage/b380bacb6aa9.webp" height="60"></a> <a href="../web/images/dishes/stir-fried-cabbage/688fb5a2a86a.webp"><img src="../web/images/dishes/stir-fried-cabbage/688fb5a2a86a.webp" height="60"></a> <a href="../web/images/dishes/stir-fried-cabbage/5bf5af22a5e1.webp"><img src="../web/images/dishes/stir-fried-cabbage/5bf5af22a5e1.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/stir-fried-cabbage/c39935c8d156.webp"><img src="../web/images/dishes/stir-fried-cabbage/c39935c8d156.webp" height="90"></a> | Plates of stir-fried vegetables in Din Tai Fung.jpg | 0.450 | 0.840 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |
| <a href="../web/images/dishes/stir-fried-cabbage/4e00f2adca82.webp"><img src="../web/images/dishes/stir-fried-cabbage/4e00f2adca82.webp" height="90"></a> | Kangkungblacan.jpg | 0.363 | 0.786 | 47 | 看圖不正確：外國料理或外國做法；菜名排名第 47（最像炒空心菜）；和菜名的相似度低（0.363） |

### 太陽餅（sun-cake）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/sun-cake/cdfc78af39d3.webp"><img src="../web/images/dishes/sun-cake/cdfc78af39d3.webp" height="60"></a> <a href="../web/images/dishes/sun-cake/5b745e3340a5.webp"><img src="../web/images/dishes/sun-cake/5b745e3340a5.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/sun-cake/907ed1dea940.webp"><img src="../web/images/dishes/sun-cake/907ed1dea940.webp" height="90"></a> | Baking suncake at the culinary class in Baozhong Junior High School 20130301.jpg | 0.398 | 0.635 | 2 | 看圖不正確：製作過程，不是成品 |
| <a href="../web/images/dishes/sun-cake/6d75c90ccb93.webp"><img src="../web/images/dishes/sun-cake/6d75c90ccb93.webp" height="90"></a> | Recipe of suncake at the culinary class in Baozhong Junior High School 20130301.jpg | 0.418 | 0.623 | 36 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 36（最像潤餅）；和同一道菜的其他照片不像（0.623） |
| <a href="../web/images/dishes/sun-cake/aad3ac18f2cb.webp"><img src="../web/images/dishes/sun-cake/aad3ac18f2cb.webp" height="90"></a> | Suncakes in taichung.jpg | 0.396 | 0.607 | 13 | 看圖不正確：店面、招牌、街景或人，看不到這道菜；菜名排名第 13（最像紅龜粿）；和同一道菜的其他照片不像（0.607） |

### 地瓜葉（sweet-potato-leaves）：4 張停用 4 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/sweet-potato-leaves/a982cee20b07.webp"><img src="../web/images/dishes/sweet-potato-leaves/a982cee20b07.webp" height="90"></a> | Sweet potato leaves insect damage.jpg | 0.428 | 0.763 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/sweet-potato-leaves/2466cf5e55b4.webp"><img src="../web/images/dishes/sweet-potato-leaves/2466cf5e55b4.webp" height="90"></a> | Ipomoea batatas (Sweet Potato) Flower.jpg | 0.433 | 0.722 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/sweet-potato-leaves/92773eb63c30.webp"><img src="../web/images/dishes/sweet-potato-leaves/92773eb63c30.webp" height="90"></a> | Framed by Sweet Potato Leaves, A Cat in Nature’s Circle.jpg | 0.423 | 0.823 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |
| <a href="../web/images/dishes/sweet-potato-leaves/54042500cdab.webp"><img src="../web/images/dishes/sweet-potato-leaves/54042500cdab.webp" height="90"></a> | Framed by Sweet Potato Leaves – A Cat in Nature’s Circle.jpg | 0.408 | 0.812 | 1 | 看圖不正確：植物、生鮮或原料，不是做好的料理 |

### 糖葫蘆（tanghulu）：11 張停用 8 張

繼續使用：<a href="../web/images/dishes/tanghulu.webp"><img src="../web/images/dishes/tanghulu.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-21.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-21.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-35.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-35.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-16.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-16.webp" height="90"></a> | 糖葫蘆/糖葫蘆-16.jpg | 0.321 | 0.514 | 140 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 140（最像花枝丸）；和菜名的相似度低（0.321）；和同一道菜的其他照片不像（0.514） |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-25.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-25.webp" height="90"></a> | 糖葫蘆/糖葫蘆-25.jpg | 0.439 | 0.547 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.547） |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-23.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-23.webp" height="90"></a> | 糖葫蘆/糖葫蘆-23.jpg | 0.473 | 0.559 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.559） |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-41.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-41.webp" height="90"></a> | 糖葫蘆/糖葫蘆-41.jpg | 0.488 | 0.619 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.619） |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-5.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-5.webp" height="90"></a> | 糖葫蘆/糖葫蘆-5.jpg | 0.509 | 0.640 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-46.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-46.webp" height="90"></a> | 糖葫蘆/糖葫蘆-46.jpg | 0.512 | 0.690 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-31.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-31.webp" height="90"></a> | 糖葫蘆/糖葫蘆-31.jpg | 0.339 | 0.527 | 12 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 12（最像紅龜粿）；和菜名的相似度低（0.339）；和同一道菜的其他照片不像（0.527） |
| <a href="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-15.webp"><img src="../data/external/tw-dataset-2024/tanghulu/%E7%B3%96%E8%91%AB%E8%98%86-15.webp" height="90"></a> | 糖葫蘆/糖葫蘆-15.jpg | 0.537 | 0.662 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |

### 芋頭糕（taro-cake）：5 張停用 1 張

繼續使用：<a href="../web/images/dishes/taro-cake/dda39ab88414.webp"><img src="../web/images/dishes/taro-cake/dda39ab88414.webp" height="60"></a> <a href="../web/images/dishes/taro-cake/c8b11276d5f0.webp"><img src="../web/images/dishes/taro-cake/c8b11276d5f0.webp" height="60"></a> <a href="../web/images/dishes/taro-cake/48065668fb78.webp"><img src="../web/images/dishes/taro-cake/48065668fb78.webp" height="60"></a> <a href="../web/images/dishes/taro-cake/feee1d53caf6.webp"><img src="../web/images/dishes/taro-cake/feee1d53caf6.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/taro-cake/e11fec58aa7c.webp"><img src="../web/images/dishes/taro-cake/e11fec58aa7c.webp" height="90"></a> | A Taro cake.jpg | 0.426 | 0.733 | 12 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 12（最像地瓜粥） |

### 甜不辣（tempura-tianbula）：10 張停用 8 張

繼續使用：<a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-36.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-36.webp" height="60"></a> <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-12.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-12.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-43.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-43.webp" height="90"></a> | 甜不辣/甜不辣-43.jpg | 0.412 | 0.634 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像花枝丸） |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-26.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-26.webp" height="90"></a> | 甜不辣/甜不辣-26.jpg | 0.395 | 0.516 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.516） |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-42.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-42.webp" height="90"></a> | 甜不辣/甜不辣-42.jpg | 0.411 | 0.592 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.592） |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-13.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-13.webp" height="90"></a> | 甜不辣/甜不辣-13.jpg | 0.440 | 0.607 | 6 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 6（最像紅油抄手）；和同一道菜的其他照片不像（0.607） |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-10.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-10.webp" height="90"></a> | 甜不辣/甜不辣-10.jpg | 0.460 | 0.640 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理 |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-45.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-45.webp" height="90"></a> | 甜不辣/甜不辣-45.jpg | 0.465 | 0.622 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.622） |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-48.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-48.webp" height="90"></a> | 甜不辣/甜不辣-48.jpg | 0.372 | 0.562 | 3 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和菜名的相似度低（0.372）；和同一道菜的其他照片不像（0.562） |
| <a href="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-6.webp"><img src="../data/external/tw-dataset-2024/tempura-tianbula/%E7%94%9C%E4%B8%8D%E8%BE%A3-6.webp" height="90"></a> | 甜不辣/甜不辣-6.jpg | 0.429 | 0.654 | 58 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 58（最像碗粿） |

### 三杯雞（three-cup-chicken）：2 張停用 1 張

繼續使用：<a href="../web/images/dishes/three-cup-chicken/2ada2ed6d62c.webp"><img src="../web/images/dishes/three-cup-chicken/2ada2ed6d62c.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/three-cup-chicken/644862098d9b.webp"><img src="../web/images/dishes/three-cup-chicken/644862098d9b.webp" height="90"></a> | Sanbeiji.jpg | 0.417 | 0.781 | 9 | 建議加回：看圖是這道菜，只是分數低；菜名排名第 9（最像塔香炒蛤蜊） |

### 車輪餅（wheel-cake）：10 張停用 10 張

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-36.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-36.webp" height="90"></a> | 紅豆餅/紅豆餅-36.jpg | 0.309 | 0.615 | 191 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 191（最像愛玉）；和菜名的相似度低（0.309）；和同一道菜的其他照片不像（0.615） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-45.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-45.webp" height="90"></a> | 紅豆餅/紅豆餅-45.jpg | 0.373 | 0.569 | 26 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 26（最像棉花糖）；和菜名的相似度低（0.373）；和同一道菜的其他照片不像（0.569） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-16.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-16.webp" height="90"></a> | 紅豆餅/紅豆餅-16.jpg | 0.419 | 0.571 | 7 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 7（最像肉包）；和同一道菜的其他照片不像（0.571） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-29.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-29.webp" height="90"></a> | 紅豆餅/紅豆餅-29.jpg | 0.316 | 0.594 | 150 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 150（最像愛玉）；和菜名的相似度低（0.316）；和同一道菜的其他照片不像（0.594） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-24.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-24.webp" height="90"></a> | 紅豆餅/紅豆餅-24.jpg | 0.461 | 0.537 | 6 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 6（最像胡椒餅）；和同一道菜的其他照片不像（0.537） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-8.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-8.webp" height="90"></a> | 紅豆餅/紅豆餅-8.jpg | 0.530 | 0.599 | 1 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.599） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-44.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-44.webp" height="90"></a> | 紅豆餅/紅豆餅-44.jpg | 0.324 | 0.608 | 81 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 81（最像雞腳）；和菜名的相似度低（0.324）；和同一道菜的其他照片不像（0.608） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-37.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-37.webp" height="90"></a> | 紅豆餅/紅豆餅-37.jpg | 0.320 | 0.572 | 126 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；菜名排名第 126（最像愛玉）；和菜名的相似度低（0.320）；和同一道菜的其他照片不像（0.572） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-23.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-23.webp" height="90"></a> | 紅豆餅/紅豆餅-23.jpg | 0.499 | 0.599 | 1 | 建議加回：看圖是這道菜，只是分數低；和同一道菜的其他照片不像（0.599） |
| <a href="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-47.webp"><img src="../data/external/tw-dataset-2024/wheel-cake/%E7%B4%85%E8%B1%86%E9%A4%85-47.webp" height="90"></a> | 紅豆餅/紅豆餅-47.jpg | 0.424 | 0.584 | 5 | 看圖不正確：資料集標錯：招牌、人、店面，或其他料理；和同一道菜的其他照片不像（0.584） |

### 冬瓜茶（winter-melon-tea）：5 張停用 2 張

繼續使用：<a href="../web/images/dishes/winter-melon-tea/bab7fda0a243.webp"><img src="../web/images/dishes/winter-melon-tea/bab7fda0a243.webp" height="60"></a> <a href="../web/images/dishes/winter-melon-tea/5ba310dfcf31.webp"><img src="../web/images/dishes/winter-melon-tea/5ba310dfcf31.webp" height="60"></a> <a href="../web/images/dishes/winter-melon-tea/d893cf843055.webp"><img src="../web/images/dishes/winter-melon-tea/d893cf843055.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/winter-melon-tea/0d86c1a673fd.webp"><img src="../web/images/dishes/winter-melon-tea/0d86c1a673fd.webp" height="90"></a> | Popcorn iced latte - Iydea 2025-06-21.jpg | 0.431 | 0.706 | 2 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/winter-melon-tea/100682a1e6da.webp"><img src="../web/images/dishes/winter-melon-tea/100682a1e6da.webp" height="90"></a> | Winter Melon Tea (Taiwan).jpg | 0.438 | 0.735 | 2 | 看圖不正確：其他料理，或看不出是這道菜 |

### 餛飩湯（wonton-soup）：5 張停用 3 張

繼續使用：<a href="../web/images/dishes/wonton-soup/777b1eb23e4c.webp"><img src="../web/images/dishes/wonton-soup/777b1eb23e4c.webp" height="60"></a> <a href="../web/images/dishes/wonton-soup/462903e25c1e.webp"><img src="../web/images/dishes/wonton-soup/462903e25c1e.webp" height="60"></a>

| 照片 | 檔名 | (a) | (b) | (c) | 原因 |
| --- | --- | ---: | ---: | ---: | --- |
| <a href="../web/images/dishes/wonton-soup/582eda5ff3da.webp"><img src="../web/images/dishes/wonton-soup/582eda5ff3da.webp" height="90"></a> | Salmon Ravioli - tall - Green Tangerine VND169k set lunch (4730428704).jpg | 0.382 | 0.824 | 28 | 看圖不正確：外國料理或外國做法；菜名排名第 28（最像紅油抄手）；和菜名的相似度低（0.382） |
| <a href="../web/images/dishes/wonton-soup/19e5e1d4cc65.webp"><img src="../web/images/dishes/wonton-soup/19e5e1d4cc65.webp" height="90"></a> | Kuai Tiau Pak Mo.jpg | 0.432 | 0.868 | 5 | 看圖不正確：外國料理或外國做法 |
| <a href="../web/images/dishes/wonton-soup/e7667729050d.webp"><img src="../web/images/dishes/wonton-soup/e7667729050d.webp" height="90"></a> | Wonton pork-crab.JPG | 0.417 | 0.873 | 8 | 看圖不正確：外國料理或外國做法；菜名排名第 8（最像水餃） |

## 5. 照片都沒有問題的菜（44 道）

滷五花肉、佛跳牆、皮蛋瘦肉粥、皮蛋豆腐、棉花糖、擔擔麵、豆花、蛋花湯、蛋黃酥、烤玉米、宮保雞丁、韭菜盒、芒果冰、饅頭、月餅、胡椒餅、涼拌小黃瓜、鳳梨酥、鳳梨蝦球、酸梅湯、紅龜粿、鹹豆漿、三明治、剉冰、蒸蛋、炒空心菜、鑲豆腐、甘蔗汁、壽司、地瓜球、糖醋排骨、關東煮、湯圓、芋圓、茶葉蛋、番茄炒蛋、回鍋肉、鬆餅、白斬雞、餛飩麵、小籠包、油條、炸醬麵、粽子

## 6. 標籤錯誤的測試照片（68 張，已處理）

2026-12-27：5 張改放到正確的菜，63 張不用來測試，逐張寫在 `data/eval_labels.txt`。現在 `eval_photos/` 有 112 張標籤正確的照片。

`eval_photos/` 的測試照片來自同一個資料集，也有招牌、人、店面和其他料理。只看照片和標籤判斷，沒有參考模型答對或答錯。這些照片會讓準確率偏低；要不要從測試集拿掉，等你決定（見 `docs/TODO.md`）。

| 測試照片 | 看到的內容 |
| --- | --- |
| beef-noodles/tw-dataset-2024-牛肉麵-24.webp | 招牌、菜單或包裝，沒有食物 |
| beef-noodles/tw-dataset-2024-牛肉麵-33.webp | 其他料理或食材 |
| braised-pork-rice/tw-dataset-2024-魯肉飯-47.webp | 其他料理或食材 |
| bubble-tea/tw-dataset-2024-珍珠奶茶-18.webp | 其他料理或食材 |
| bubble-tea/tw-dataset-2024-珍珠奶茶-19.webp | 招牌、菜單或包裝，沒有食物 |
| bubble-tea/tw-dataset-2024-珍珠奶茶-28.webp | 招牌、菜單或包裝，沒有食物 |
| dan-bing/tw-dataset-2024-蛋餅-40.webp | 人像，看不到這道菜 |
| dan-bing/tw-dataset-2024-蛋餅-43.webp | 其他料理或食材 |
| danzai-noodles/tw-dataset-2024-擔仔麵-3.webp | 店面、攤位或街景，看不到這道菜 |
| danzai-noodles/tw-dataset-2024-擔仔麵-30.webp | 店面、攤位或街景，看不到這道菜 |
| four-herb-soup/tw-dataset-2024-四神湯-28.webp | 其他料理或食材 |
| four-herb-soup/tw-dataset-2024-四神湯-34.webp | 其他料理或食材 |
| fried-chicken-cutlet/tw-dataset-2024-雞排-14.webp | 招牌、菜單或包裝，沒有食物 |
| fried-chicken-cutlet/tw-dataset-2024-雞排-16.webp | 店面、攤位或街景，看不到這道菜 |
| fried-chicken-cutlet/tw-dataset-2024-雞排-34.webp | 其他料理或食材 |
| fried-chicken-cutlet/tw-dataset-2024-雞排-4.webp | 人像，看不到這道菜 |
| fried-rice/food101-fried_rice-04361.webp | 其他料理或食材 |
| fried-spring-roll/food101-spring_rolls-15773.webp | 其他料理或食材 |
| gua-bao/tw-dataset-2024-刈包-47.webp | 人像，看不到這道菜 |
| oyster-omelette/tw-dataset-2024-蚵仔煎-38.webp | 人像，看不到這道菜 |
| oyster-vermicelli/tw-dataset-2024-蚵仔麵線-19.webp | 店面、攤位或街景，看不到這道菜 |
| papaya-milk/tw-dataset-2024-木瓜牛奶-12.webp | 招牌、菜單或包裝，沒有食物 |
| papaya-milk/tw-dataset-2024-木瓜牛奶-15.webp | 店面、攤位或街景，看不到這道菜 |
| papaya-milk/tw-dataset-2024-木瓜牛奶-28.webp | 店面、攤位或街景，看不到這道菜 |
| papaya-milk/tw-dataset-2024-木瓜牛奶-33.webp | 招牌、菜單或包裝，沒有食物 |
| rice-noodle-soup/tw-dataset-2024-米粉湯-17.webp | 其他料理或食材 |
| rice-noodle-soup/tw-dataset-2024-米粉湯-18.webp | 其他料理或食材 |
| rice-noodle-soup/tw-dataset-2024-米粉湯-44.webp | 其他料理或食材 |
| rice-noodle-soup/tw-dataset-2024-米粉湯-47.webp | 其他料理或食材 |
| rice-pudding-wagui/tw-dataset-2024-碗粿-40.webp | 人像，看不到這道菜 |
| rice-pudding-wagui/tw-dataset-2024-碗粿-46.webp | 招牌、菜單或包裝，沒有食物 |
| rou-yuan/tw-dataset-2024-肉圓-32.webp | 人像，看不到這道菜 |
| rou-yuan/tw-dataset-2024-肉圓-7.webp | 其他料理或食材 |
| salted-chicken/tw-dataset-2024-鹽水雞-17.webp | 招牌、菜單或包裝，沒有食物 |
| salted-chicken/tw-dataset-2024-鹽水雞-21.webp | 店面、攤位或街景，看不到這道菜 |
| salted-chicken/tw-dataset-2024-鹽水雞-39.webp | 店面、攤位或街景，看不到這道菜 |
| salted-chicken/tw-dataset-2024-鹽水雞-46.webp | 店面、攤位或街景，看不到這道菜 |
| salty-crispy-chicken/tw-dataset-2024-鹹酥雞-18.webp | 其他料理或食材 |
| sausage-sticky-rice/tw-dataset-2024-大腸包小腸-17.webp | 店面、攤位或街景，看不到這道菜 |
| sausage-sticky-rice/tw-dataset-2024-大腸包小腸-2.webp | 店面、攤位或街景，看不到這道菜 |
| sausage-sticky-rice/tw-dataset-2024-大腸包小腸-43.webp | 店面、攤位或街景，看不到這道菜 |
| scallion-pancake/tw-dataset-2024-蔥油餅-44.webp | 店面、攤位或街景，看不到這道菜 |
| shaobing-youtiao/tw-dataset-2024-燒餅油條-15.webp | 其他料理或食材 |
| shaobing-youtiao/tw-dataset-2024-燒餅油條-16.webp | 店面、攤位或街景，看不到這道菜 |
| shaobing-youtiao/tw-dataset-2024-燒餅油條-9.webp | 店面、攤位或街景，看不到這道菜 |
| shuijiao/food101-dumplings-11762.webp | 其他料理或食材 |
| shuijiao/food101-dumplings-11797.webp | 其他料理或食材 |
| shuijiao/food101-dumplings-11823.webp | 其他料理或食材 |
| shuijiao/food101-dumplings-11887.webp | 其他料理或食材 |
| shuijiao/food101-dumplings-11905.webp | 其他料理或食材 |
| spicy-hot-pot/tw-dataset-2024-麻辣鍋-19.webp | 人像，看不到這道菜 |
| spicy-hot-pot/tw-dataset-2024-麻辣鍋-40.webp | 其他料理或食材 |
| spicy-hot-pot/tw-dataset-2024-麻辣鍋-47.webp | 其他料理或食材 |
| spicy-hot-pot/tw-dataset-2024-麻辣鍋-9.webp | 招牌、菜單或包裝，沒有食物 |
| spring-roll/tw-dataset-2024-潤餅-2.webp | 其他料理或食材 |
| spring-roll/tw-dataset-2024-潤餅-3.webp | 人像，看不到這道菜 |
| spring-roll/tw-dataset-2024-潤餅-31.webp | 其他料理或食材 |
| spring-roll/tw-dataset-2024-潤餅-5.webp | 店面、攤位或街景，看不到這道菜 |
| squid-thick-soup/tw-dataset-2024-花枝羹-31.webp | 其他料理或食材 |
| squid-thick-soup/tw-dataset-2024-花枝羹-35.webp | 店面、攤位或街景，看不到這道菜 |
| stinky-tofu/tw-dataset-2024-臭豆腐-40.webp | 店面、攤位或街景，看不到這道菜 |
| tanghulu/tw-dataset-2024-糖葫蘆-29.webp | 人像，看不到這道菜 |
| tanghulu/tw-dataset-2024-糖葫蘆-9.webp | 店面、攤位或街景，看不到這道菜 |
| tempura-tianbula/tw-dataset-2024-甜不辣-20.webp | 其他料理或食材 |
| tempura-tianbula/tw-dataset-2024-甜不辣-31.webp | 人像，看不到這道菜 |
| wheel-cake/tw-dataset-2024-紅豆餅-22.webp | 店面、攤位或街景，看不到這道菜 |
| wheel-cake/tw-dataset-2024-紅豆餅-39.webp | 人像，看不到這道菜 |
| wheel-cake/tw-dataset-2024-紅豆餅-9.webp | 店面、攤位或街景，看不到這道菜 |
