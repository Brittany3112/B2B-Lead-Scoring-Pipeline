import pandas as pd
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# === 1. 環境設定 ===
input_file = 'Construction2.xlsx'
output_file = 'Construction_description.xlsx'

chrome_options = Options()
#chrome_options.add_argument("--headless")  # 不開啟瀏覽器視窗，跑起來更順
# 如果妳想看它自動跑的過程，可以把下面這行註解掉
chrome_options.add_argument("--window-size=1920,1080")

service_obj = ChromeService(ChromeDriverManager().install())
driver = webdriver.Chrome(executable_path=ChromeDriverManager().install(), options=chrome_options)


def get_e_world_description(url,k):
    if pd.isna(url) or not str(url).startswith('http'):
        return "Invalid URL"

    try:
        driver.get(url)
        # 等待 15 秒確保內容加載
        wait = WebDriverWait(driver, 15)
        if k == 0:
            # 2. 先前往登入頁面
            print("請在彈出的瀏覽器中完成登入...")
            driver.get(url)  # 換成該網站的登入網址

            # 3. 給自己 60 秒時間手動登入、按掉 Cookie
            # 你可以根據你的手速調整秒數
            time.sleep(60)

            print("時間到！開始執行爬取任務...")

        # 妳剛才找到的精確門牌號碼 (Class Name)
        # target_css = ".font-normal.text-gray-500.text-sm.leading-6.break-word"
        # --- 替換函數裡的這一行 ---
        target_css = ".text-sm.text-gray-500"
        # 抓取所有符合條件的元素
        elements = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, target_css)))

        # 過濾空字串並找出最長的那段 (通常是公司介紹)
        all_texts = [el.text.strip() for el in elements if el.text.strip()]
        if not all_texts:
            return "No Description Available"

        return max(all_texts, key=len)

    except Exception as e:
        return f"Error/Timeout {e}"


# === 2. 讀取與續傳邏輯 ===
if os.path.exists(output_file):
    df = pd.read_excel(output_file)
    print("偵測到進度檔，將從未完成的部分繼續...")
else:
    df = pd.read_excel(input_file)
    if 'Official_Description' not in df.columns:
        df['Official_Description'] = ""

# === 3. 開始長跑爬取 ===
total_rows = len(df)
print(f"🚀 開始執行！總共需要處理 {total_rows} 筆資料...")

csv_progress_file = '../Scraped_Progress_Construction.csv'
final_excel_file = 'Construction_description.xlsx'

try:
    for i, row in df.iterrows():
        # 如果這一欄已經有內容了（且不是錯誤訊息），就跳過不跑，節省時間
        if pd.notna(row['Official_Description']) and len(str(row['Official_Description'])) > 20:
            continue

        url = row['Reference link']

        desc = get_e_world_description(url,i)
        df.at[i, 'Official_Description'] = desc

        # --- 關鍵修改 1：過程存 CSV (最安全) ---
        if (i + 1) % 20 == 0:

            # 每 20 筆存一次 CSV，即使當機，前面的資料也都在文字檔裡
            df.to_csv(csv_progress_file, index=False, encoding='utf-8-sig')
            print(f"--- 💾 已暫存至第 {i + 1} 筆 (CSV) ---")

        time.sleep(2)

except Exception as e:
    print(f"中途發生錯誤: {e}")

finally:
    # --- 關鍵修改 2：結束存 Excel (最漂亮) ---
    # 這裡放 finally 是為了確保無論是跑完、報錯還是妳手動按停止，都會存最後一版
    try:
        df.to_excel(final_excel_file, index=False)
        print(f"✨ 任務結束！已將所有資料匯出為 Excel: {final_excel_file}")
    except Exception as e:
        print(f"存取 Excel 失敗，請手動檢查 CSV 檔。錯誤: {e}")

    driver.quit()