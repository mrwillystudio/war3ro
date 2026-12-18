# Ro-Online 7.0d02 更新記錄

本版網站依 D02 發行檔與對應的 v63 編輯原圖整理。原圖 SHA-256 為 `e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2`，JASS 為 `05b958545909eac8bc1fb89b1d3b181112571b4dfdd4e268fb6febdb07e41061`。保留 C08 的原生物件繼承基準與渲染紀錄，更新檔在 C08 資料之後、D02 地理校正與職業資料之前載入。未使用後續開發版。

## 收錄範圍

- `#jobs` 有 37 條路線，包含初心者、6 個一轉、21 個二轉與 9 個特殊職業。其中 17 條納入「隱藏分支」篩選，包含特殊職業及需要額外條件的分支。這是攻略分類。流程按實際觸發、選單與物件條件整理。地圖中的變身狀態和 NPC 不另算職業。
- 306 筆公開職業技能對應，265 個技能代碼，238 個不同名稱。不同職業會共用技能。未確認可取得的開發裝備不列入推薦，省略僅依賴該裝備的強化技能。弓箭手二連矢第一級與水鈍的冷卻時間按物件設定校正。技能數值依物件和說明，未逐招進遊戲實測。
- 989 筆玩家物品含變體，30 間商店，78 個配方。克裡希納拳刃與變體、刺客的手銬、暗殺者凱伊售價、羊毛領巾圖示已更新。海洋之聲在掉落池與直接建立事件均有來源，恢復顯示。
- 501 筆掉落含 252 筆一般、19 筆節慶限定、230 筆 MVP 候選。另標出 5 筆生魚片刀加成。節慶以開局劇情事件選擇為準。娛樂模式不祥烏龜將軍有兩筆各自必出的黃金波利轉蛋，額外神秘箱子排除這隻與初代巴基力。
- 40 個人工區域保留於基礎資料，對外依校正顯示 42 區。846 筆固定點、369 個區域矩形逐一比對。舊草稿須符合來源雜湊、魔物、點序、座標與行號差值才更新識別碼。其他草稿沿用待核對提示。
- 189 筆魔物的五張發行單位表內容相同，含 1 筆未公開活動資料。沿用已比對原圖及原生檔案的 189 張靜態圖，核對 500 筆模型及貼圖來源雜湊。暗夜龜在壓縮發行檔有部分綁骨差異，圖鑑沿用與 D02 編輯原圖相符的模型。未比對實機動態粒子。小地圖使用新版內嵌底圖。

## 重建與驗證

以下在儲存庫根目錄操作。準備工作目錄 `../work`、D02 編輯地圖、C08 對應 JASS 與 WPM、遊戲 MPQ 及 Pillow、NumPy。編輯地圖及原生遊戲檔案留在儲存庫外。

```sh
node tools/data-refresh/export_baseline.cjs . ../work/c08.json --c08
python -X utf8 tools/data-refresh/extract/extract_map.py D02.w3x ../work/map_extract
python -X utf8 tools/data-refresh/export_job_skills.py ../work
python -X utf8 tools/data-refresh/build_job_guide.py ../work D02.w3x ../game
python -X utf8 tools/data-refresh/build_d02.py ../work ../work/c08.json ../c08/war3map.j
python -X utf8 tools/data-refresh/geo_d02.py --c08-jass ../c08/war3map.j --c08-wpm ../c08/war3map.wpm --extract ../work/map_extract --out ../work --d02-update atlas-data/update-70d02.js
node tools/catalog/test_catalog_tags.cjs .
node tools/data-refresh/test_prices.cjs .
node tools/data-refresh/test_dom.cjs . ../work/dom.json
```

`geo_d02.py` 在工作目錄產生地圖層。比對後更新 `atlas-data/locations-70d02.js`。若產物變更，請同步更新首頁四個 D02 腳本網址的版本參數，取 LF 內容 SHA-256 前 12 碼。轉職說明與對應行號存於 `job-paths-70d02.json`，換圖須重新核對。模型與部署驗證方式見 [資料維護說明](../tools/data-refresh/README.md)。
