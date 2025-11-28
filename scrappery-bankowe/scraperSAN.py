import os
import time
import requests
import urllib.parse
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_Santander_Dokumenty'
BASE_URL = "https://www.santander.pl/przydatne-informacje/wyszukiwarka-kid?kiddocuments=1"
DOMAIN = "https://www.santander.pl"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--window-size=1920,1080")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.maximize_window()
    return driver

def force_click(driver, element):
    driver.execute_script("arguments[0].click();", element)

def sanitize_filename(name):
    replacements = {
        'ą': 'a', 'ć': 'c', 'ę': 'e', 'ł': 'l', 'ń': 'n', 'ó': 'o', 'ś': 's', 'ź': 'z', 'ż': 'z',
        'Ą': 'A', 'Ć': 'C', 'Ę': 'E', 'Ł': 'L', 'Ń': 'N', 'Ó': 'O', 'Ś': 'S', 'Ź': 'Z', 'Ż': 'Z'
    }
    for k, v in replacements.items():
        name = name.replace(k, v)
        
    name = re.sub(r'[\\/*?:"<>|]', '_', name)
    name = name.strip().replace(' ', '_').replace('__', '_')
    return name

def download_file_santander(url, folder, custom_name):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        with requests.get(url, headers=headers, stream=True) as r:
            if r.status_code != 200: return
            
            filename = f"{custom_name}.pdf"
            path = os.path.join(folder, filename)
            
            if os.path.exists(path): 
                print(f"         [POMINIĘTO] Już istnieje: {filename}")
                return

            print(f"         [POBIERANIE] {filename}")
            with open(path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
    except Exception as e:
        print(f"         [BŁĄD] {e}")

def process_results_pagination(driver, wait):
    page_num = 1
    while True:
        print(f"      -> Strona wyników: {page_num}")
        time.sleep(2)
        
        rows = driver.find_elements(By.CSS_SELECTOR, "table.kid_product_search__results-table tbody tr")
        
        if rows:
            print(f"         Znaleziono wierszy: {len(rows)}")
            
            for row in rows:
                try:
                    link_el = row.find_elements(By.CLASS_NAME, "kid_product_search__file")
                    if not link_el: continue
                    
                    url = link_el[0].get_attribute('href')
                    if not url: continue
                    if url.startswith("/"): url = DOMAIN + url
                    
                    product_name_el = row.find_elements(By.CLASS_NAME, "kid_product_search__value-product")
                    product_name = product_name_el[0].text.strip() if product_name_el else "Produkt"
                    
                    cols = row.find_elements(By.TAG_NAME, "td")
                    currency = ""
                    if len(cols) > 1:
                        currency = cols[1].text.strip()
                    
                    f_id = url.split("kid_file_id=")[1].split("&")[0] if "kid_file_id=" in url else "id"
                    
                    raw_name = f"{product_name}_{currency}_{f_id}"
                    safe_name = sanitize_filename(raw_name)
                    
                    download_file_santander(url, DOWNLOAD_FOLDER, safe_name)
                    
                except Exception as e:
                    pass
        else:
            print("         Brak danych w tabeli.")

        try:
            next_btn = driver.find_elements(By.CLASS_NAME, "next_page_pointer")
            if next_btn and next_btn[0].is_displayed():
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_btn[0])
                force_click(driver, next_btn[0])
                time.sleep(3)
                page_num += 1
            else:
                break
        except:
            break

def main():
    driver = setup_driver()
    wait = WebDriverWait(driver, 10)
    
    try:
        driver.get(BASE_URL)
        time.sleep(3)
        try:
            force_click(driver, driver.find_element(By.ID, "cookie-policy-agreement-action-accept-all"))
            time.sleep(1)
        except: pass

        category_inputs = driver.find_elements(By.NAME, "productCategory")
        
        for i in range(len(category_inputs)):
            category_inputs = driver.find_elements(By.NAME, "productCategory")
            current_cat_input = category_inputs[i]
            cat_id = current_cat_input.get_attribute("id")
            cat_label = driver.find_element(By.CSS_SELECTOR, f"label[for='{cat_id}']")
            
            print(f"\n=== KATEGORIA: {cat_label.text.strip()} ===")
            force_click(driver, cat_label)
            time.sleep(2)

            group_inputs = driver.find_elements(By.NAME, "productGroup")
            
            if not group_inputs:
                force_click(driver, driver.find_element(By.ID, "submit_form_button"))
                time.sleep(3)
                process_results_pagination(driver, wait)
                continue

            for j in range(len(group_inputs)):
                group_inputs = driver.find_elements(By.NAME, "productGroup")
                if j >= len(group_inputs): break
                
                grp_id = group_inputs[j].get_attribute("id")
                try:
                    grp_label = driver.find_element(By.CSS_SELECTOR, f"label[for='{grp_id}']")
                    print(f"   -> Grupa: {grp_label.text.strip()}")
                    force_click(driver, grp_label)
                except:
                    force_click(driver, group_inputs[j])
                
                time.sleep(1)
                
                try:
                    force_click(driver, driver.find_element(By.ID, "submit_form_button"))
                    time.sleep(3)
                    process_results_pagination(driver, wait)
                except Exception as e:
                    print(f"      Błąd: {e}")

    finally:
        driver.quit()

if __name__ == "__main__":
    main()