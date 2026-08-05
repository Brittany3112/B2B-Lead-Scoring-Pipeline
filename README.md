# 🚀 B2B Lead Scoring & ETL Automation Pipeline

## 📌 專案簡介 (Project Overview)
這是一個自動化的潛在客戶（Leads）萃取、轉換與分級系統。
專案旨在解決業務團隊手動篩選展會名單的痛點，透過自動化爬蟲與模糊比對演算法，將原本需要數天的資料清洗工作縮短至數分鐘，並自動產出可供業務直接使用的決策儀表板。

## 🛠️ 技術堆疊 (Tech Stack)
* **語言:** Python
* **資料處理 (ETL):** Pandas, XlsxWriter
* **自動化擷取:** Selenium
* **演算法:** thefuzz (Fuzzy String Matching)

## 📂 核心模組 (Core Modules)

### 1. 資料擷取 (Extract) - `scraper_long.py`
* 透過 Selenium 自動化爬取展會官方網站的企業描述。
* 內建防呆機制，每處理 20 筆資料即自動備份為 CSV，防止意外中斷導致資料遺失。

### 2. 資料轉換與模糊比對 (Transform) - `match_kw.py`
* 結合業務邏輯，將爬取到的公司描述與 32 個精準產業關鍵字（如 Smart Energy, Decarbonization 等）進行交叉比對。
* 透過 `thefuzz` 進行字串模糊比對，並依據匹配數量與權重進行自動化評分（Scoring）。

### 3. 決策報表產出 (Load) - `lead_selection.py`
* 讀取前置作業的評分結果，將潛客自動分級為 Tier 1 到 Tier 4。
* 透過 Pandas 與 XlsxWriter，自動產出帶有篩選器（Auto-filter）、凍結窗格的 Excel 儀表板，並預留業務追蹤欄位，實現「資料到決策」的最後一哩路。
