import pandas as pd
from thefuzz import fuzz
import os

# === 1. 環境設定與參數 ===
input_file = 'SmartCity_description_update.xlsx'
output_file = 'SmartCity_match.xlsx'

# 設定模糊比對的信心分數門檻 (Threshold)
# 若精準度要求較高可調升至 90，若需擴大搜尋範圍可降至 80
THRESHOLD = 60

# === 2. 定義精準產業關鍵字 (業務邏輯) ===
keywords = [
    "Energy Management Platform", "Smart Energy Management", "Digital Energy Infrastructure",
    "Energy Optimization Software", "Distributed Energy Management", "Energy Data Platform",
    "ESG & Energy Reporting", "Asset & Energy Management System", "Centralized Energy Control",
    "Multi-Tenant Energy Management", "Role-Based Energy Access", "Automated Energy Scheduling",
    "Predictor maintenance of HVAC", "Battery operators", "Stadtwerke"
]

# === 3. 核心處理邏輯：多維度模糊比對 ===
def get_multi_fuzzy_matches(row):
    """
    將公司名稱與官方描述合併，並與關鍵字清單進行模糊比對。
    計算符合的關鍵字數量與加權總分，作為潛客分級的依據。
    """
    combined_text = f"{str(row['Company'])} {str(row['Official_Description'])}".lower()
    matched_items = []
    total_fuzzy_score = 0

    for kw in keywords:
        # 使用 partial_ratio 進行比對，適合在長篇幅描述中尋找短字串
        score = fuzz.partial_ratio(kw.lower(), combined_text)

        if score >= THRESHOLD:
            matched_items.append(f"{kw}({score})")
            total_fuzzy_score += score

    return pd.Series([
        ", ".join(matched_items) if matched_items else "None",
        len(matched_items),
        total_fuzzy_score
    ])

# === 4. 資料讀取與 ETL 執行 ===
if not os.path.exists(input_file):
    print(f"❌ 找不到來源檔案：{input_file}")
else:
    df = pd.read_excel(input_file)
    print(f"🚀 開始分析 {len(df)} 筆資料，比對 {len(keywords)} 個關鍵字...")

    # 套用比對邏輯，生成新特徵欄位
    df[['Matched_Keywords_Detail', 'Match_Count', 'Total_Weight']] = df.apply(get_multi_fuzzy_matches, axis=1)

    # 依照符合的關鍵字數量與總分進行降冪排序，篩選出高潛力名單
    df_ranked = df.sort_values(by=['Match_Count', 'Total_Weight'], ascending=False)

    # === 5. 異常處理與資料備份存檔 ===
    try:
        df_ranked.to_excel(output_file, index=False)
        print(f"✨ 分析完成！高潛力名單已儲存至：{output_file}")
    except Exception as e:
        # 發生錯誤時的防呆機制：備份為 CSV 避免資料遺失
        df_ranked.to_csv('Fuzzy_Backup.csv', index=False, encoding='utf-8-sig')
        print(f"⚠️ Excel 儲存失敗，已轉存為 CSV 備份檔。錯誤訊息：{e}")