import pandas as pd
import os

# === 1. 讀取前置作業產出的比對結果 ===
input_file = 'Telecom_match2.xlsx'
output_file = 'Leads_Selection_Dashboard.xlsx'

if os.path.exists(input_file):
    df = pd.read_excel(input_file)
else:
    # 備援機制：若 Excel 損毀，改讀取 CSV 備份檔
    df = pd.read_csv('Fuzzy_Backup.csv')

# === 2. 結構化欄位擴充 (為業務團隊設計的決策輔助欄位) ===
# 將決策欄位插入至最前方，便於團隊快速審核與分派
df.insert(0, 'Selection_Status', 'To Review')
df.insert(1, 'Priority', '-')
df.insert(2, 'Assignee', '')
df.insert(3, 'Internal_Comments', '')

# === 3. 業務邏輯：依據比對分數自動分級 ===
def suggest_tier(score):
    if score >= 95: return 'Tier 1 (Perfect Match)'
    if score >= 85: return 'Tier 2 (Very Likely)'
    if score >= 70: return 'Tier 3 (Explore)'
    return 'Tier 4 (Low Relevance)'

df['Suggested_Tier'] = df['Total_Weight'].apply(suggest_tier)

# === 4. 使用 XlsxWriter 產出自動化業務儀表板 ===
writer = pd.ExcelWriter(output_file, engine='xlsxwriter')
df.to_excel(writer, sheet_name='Leads_Dashboard', index=False)

workbook  = writer.book
worksheet = writer.sheets['Leads_Dashboard']

# 設定自動過濾器 (Auto-filter) 讓業務端可直接點選漏斗篩選
worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)

# 凍結首列 (Freeze panes) 提升報表閱讀體驗
worksheet.freeze_panes(1, 0)

# 最佳化欄寬設定，避免過長描述影響排版
worksheet.set_column('E:E', 30) # 公司名稱欄位寬度
worksheet.set_column('F:F', 60) # 官方描述欄位寬度
worksheet.set_column('G:G', 40) # 匹配關鍵字欄位寬度

writer.close()
print(f"✨ 互動式儀表板已產出：{output_file}")