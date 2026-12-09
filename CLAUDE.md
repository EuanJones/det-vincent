# Det. Vincent（文森特法顧）

單頁、全螢幕、不捲動的黑色電影風像素互動問答，主題是台灣勞動基準法。入口 `index.html`，圖與資料在 `assets/`。
線上 artifact：https://claude.ai/artifact/7dzmyhxtjgBEui4inzwfJu（slug 35c1368c-9bc1-4159-8239-4d3719873646）

## 版面規則（不要改動）
- 開場畫面，進入問答後 logo 縮到左上角。
- 上方只放文森特的一句話提問與選項；左下是完整對話紀錄（你的提問、回答、結論標籤、怎麼做、依據）。
- 左下對話框旁有複製按鈕，點開全畫面紀錄（原生字體、可選取、可複製全部）。
- 右下角免責聲明（小字加底線，點開彈窗）。右下角偵探、多層像素城市、貓、雨、閃電；字體 Cubic 11。
- 手機版（9:16）與電腦版是兩套圖，各有建築燈光資料（assets/windows_p.json、assets/windows.json）。

## 問答內容規則
- 所有回答必須以勞基法條文或真實案例為依據；案例難查證時仍引用勞基法條。
- 結論只有三種：可以、不可以、視情況。
- 資訊足夠就直接給建議，不足就往下問；每條路徑最後都要有「怎麼做」，可結合法條。
- 判決只引用實際查到內容的；未逐條核對原文的條文，對外推廣前要找人核對。
- 問答資料在 index.html 的 `TREE`：每個選項含 label、me、say、v（ok/no/maybe）、adv、cites、next。

## 圖像與 prompt
- 圖由使用者在 Magnific 生成後提供；原圖在 `source/raw/`，處理腳本在 `source/scripts/`，燈光基礎資料在 `source/data/`。
- 手機版圖層網格 576×1028，電腦版 384×216（放大倍數見 index.html 的 setVariant）。
- prompt 避免 rain、mist（會出現不要的雨），避免 torn、wind、hanging pouch、可見光源（會讓雲變形或出現太陽）。

## 工作方式
- 使用繁體中文。
- 改版後用手機 390×844 與電腦 1280×720 截圖確認再發布。
- 測試用 hash：`#play`、`#demo` 加選項字母（例如 `#demoAA`）。
