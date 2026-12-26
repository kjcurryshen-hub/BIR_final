# 資料集照片清單

由 `py tools/download_datasets.py` 產生，依 `data/external/raw/` 裡實際下載到的照片計算。照片只供本課程專案的學術使用，不隨專案散布；組員請用同一個指令自行下載。

| 資料集 | 來源 | 取用範圍 | 使用條件 | 類別數 | 照片數 |
| --- | --- | --- | --- | ---: | ---: |
| tw-dataset-2024 | [treeleaves30760/tw-dataset-2024](https://huggingface.co/datasets/treeleaves30760/tw-dataset-2024) | foods/ 類別 | 學術研究、非商業使用（照片來自 Flickr，著作權屬原作者） | 39 | 1950 |
| food101 | [ethz/food101](https://huggingface.co/datasets/ethz/food101) | validation split | 學術研究使用（Food-101，照片來自 foodspotting.com） | 101 | 25250 |
| uec-food256 | [hieupth/uec256_384](https://huggingface.co/datasets/hieupth/uec256_384) | data/photo_extra.txt 列出的照片（逐張看過） | 限非商業研究使用（UEC-Food256，Kawano & Yanai 2014；照片來自網路，著作權屬原作者） | 34 | 409 |
| isia-food500 | [advancedcv/isiafoodcap_all](http://123.57.42.89/FoodComputing-Dataset/ISIA-Food500.html) | data/photo_extra.txt 列出的照片（逐張看過） | 限非商業研究使用（ISIA Food-500，Min 等人 2020；照片來自網路，著作權屬原作者） | 24 | 215 |

## tw-dataset-2024

本機資料夾：`data/external/raw/tw-dataset-2024/foods/`

| 類別 | 張數 |
| --- | ---: |
| 刀削麵 | 50 |
| 刈包 | 50 |
| 割包 | 50 |
| 咖哩魚蛋 | 50 |
| 四神湯 | 50 |
| 大腸包小腸 | 50 |
| 擔仔麵 | 50 |
| 木瓜牛奶 | 50 |
| 潤餅 | 50 |
| 炸春捲 | 50 |
| 煎餃 | 50 |
| 燒餅油條 | 50 |
| 牛肉麵 | 50 |
| 珍珠奶茶 | 50 |
| 甜不辣 | 50 |
| 生煎包 | 50 |
| 當歸鴨 | 50 |
| 碗粿 | 50 |
| 米粉湯 | 50 |
| 糖葫蘆 | 50 |
| 糯米腸 | 50 |
| 紅豆餅 | 50 |
| 肉圓 | 50 |
| 臭豆腐 | 50 |
| 花枝羹 | 50 |
| 蔥油餅 | 50 |
| 蘿蔔糕 | 50 |
| 蚵仔煎 | 50 |
| 蚵仔麵線 | 50 |
| 蛋餅 | 50 |
| 鍋貼 | 50 |
| 雞排 | 50 |
| 魯肉飯 | 50 |
| 魷魚羹 | 50 |
| 鹹酥雞 | 50 |
| 鹽水雞 | 50 |
| 鹽酥雞 | 50 |
| 麻辣鍋 | 50 |
| 鼎邊銼 | 50 |

## food101

本機資料夾：`data/external/raw/food101/`

| 類別 | 張數 |
| --- | ---: |
| apple_pie | 250 |
| baby_back_ribs | 250 |
| baklava | 250 |
| beef_carpaccio | 250 |
| beef_tartare | 250 |
| beet_salad | 250 |
| beignets | 250 |
| bibimbap | 250 |
| bread_pudding | 250 |
| breakfast_burrito | 250 |
| bruschetta | 250 |
| caesar_salad | 250 |
| cannoli | 250 |
| caprese_salad | 250 |
| carrot_cake | 250 |
| ceviche | 250 |
| cheese_plate | 250 |
| cheesecake | 250 |
| chicken_curry | 250 |
| chicken_quesadilla | 250 |
| chicken_wings | 250 |
| chocolate_cake | 250 |
| chocolate_mousse | 250 |
| churros | 250 |
| clam_chowder | 250 |
| club_sandwich | 250 |
| crab_cakes | 250 |
| creme_brulee | 250 |
| croque_madame | 250 |
| cup_cakes | 250 |
| deviled_eggs | 250 |
| donuts | 250 |
| dumplings | 250 |
| edamame | 250 |
| eggs_benedict | 250 |
| escargots | 250 |
| falafel | 250 |
| filet_mignon | 250 |
| fish_and_chips | 250 |
| foie_gras | 250 |
| french_fries | 250 |
| french_onion_soup | 250 |
| french_toast | 250 |
| fried_calamari | 250 |
| fried_rice | 250 |
| frozen_yogurt | 250 |
| garlic_bread | 250 |
| gnocchi | 250 |
| greek_salad | 250 |
| grilled_cheese_sandwich | 250 |
| grilled_salmon | 250 |
| guacamole | 250 |
| gyoza | 250 |
| hamburger | 250 |
| hot_and_sour_soup | 250 |
| hot_dog | 250 |
| huevos_rancheros | 250 |
| hummus | 250 |
| ice_cream | 250 |
| lasagna | 250 |
| lobster_bisque | 250 |
| lobster_roll_sandwich | 250 |
| macaroni_and_cheese | 250 |
| macarons | 250 |
| miso_soup | 250 |
| mussels | 250 |
| nachos | 250 |
| omelette | 250 |
| onion_rings | 250 |
| oysters | 250 |
| pad_thai | 250 |
| paella | 250 |
| pancakes | 250 |
| panna_cotta | 250 |
| peking_duck | 250 |
| pho | 250 |
| pizza | 250 |
| pork_chop | 250 |
| poutine | 250 |
| prime_rib | 250 |
| pulled_pork_sandwich | 250 |
| ramen | 250 |
| ravioli | 250 |
| red_velvet_cake | 250 |
| risotto | 250 |
| samosa | 250 |
| sashimi | 250 |
| scallops | 250 |
| seaweed_salad | 250 |
| shrimp_and_grits | 250 |
| spaghetti_bolognese | 250 |
| spaghetti_carbonara | 250 |
| spring_rolls | 250 |
| steak | 250 |
| strawberry_shortcake | 250 |
| sushi | 250 |
| tacos | 250 |
| takoyaki | 250 |
| tiramisu | 250 |
| tuna_tartare | 250 |
| waffles | 250 |

## uec-food256

本機資料夾：`data/external/raw/uec-food256/`

| 類別 | 張數 |
| --- | ---: |
| almond_jelly | 12 |
| beef_curry | 10 |
| braised_meat_ball | 13 |
| cabbage_roll | 13 |
| chinese_soup | 6 |
| chow_mein | 10 |
| cold_tofu | 13 |
| crullers | 13 |
| custard_tart | 12 |
| fish_ball_soup | 13 |
| fried_rice | 11 |
| fried_shrimp | 12 |
| glutinous_oil_rice | 13 |
| hainan_chicken_rice | 10 |
| hot_pot | 12 |
| hot_sour_soup | 11 |
| inarizushi | 14 |
| kung_pao_chicken | 12 |
| lemon_fig_jelly | 22 |
| mapo_tofu | 12 |
| moon_cake | 12 |
| oden | 14 |
| pork_belly | 16 |
| pork_bun | 7 |
| potage | 4 |
| rice_vermicelli | 13 |
| salt_pepper_shrimp | 10 |
| sandwiches | 12 |
| steamed_egg | 12 |
| three_cup_chicken | 14 |
| twice_cooked_pork | 12 |
| wonton_soup | 15 |
| xiao_long_bao | 12 |
| zha_jiang_mian | 12 |

## isia-food500

本機資料夾：`data/external/raw/isia-food500/`

| 類別 | 張數 |
| --- | ---: |
| Charqui | 5 |
| Congee | 7 |
| Corn_soup | 3 |
| Dandan_noodles | 10 |
| Doufunao | 12 |
| Drunken_chicken | 13 |
| Fried_Tofu | 5 |
| Hongshao_rou | 9 |
| Jiuniang | 16 |
| kebab | 11 |
| Noodle_soup | 1 |
| Pickled_cucumber | 1 |
| Pig_s_trotters | 12 |
| Pineapple_tart | 4 |
| Red_bean_ice | 11 |
| Rice_ball | 13 |
| Shrimp_ball | 1 |
| Steamed_clams | 6 |
| Stir-fried_tomato_and_scrambled_eggs | 13 |
| Suanmeitang | 16 |
| White_cut_chicken | 19 |
| Wonton_noodles | 10 |
| Yeung_Chow_fried_rice | 5 |
| Zongzi | 12 |
