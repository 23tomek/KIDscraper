import os
import time
import requests
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_MBank_Dokumenty'
BASE_URL = "https://www.mbank.pl/pomoc/dokumenty/msp-korporacje/rynki-finansowe/priip/"
DOMAIN = "https://www.mbank.pl"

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
    name = name.replace("(plik PDF, otwiera się w nowej karcie)", "")
    name = name.replace("(plik PDF)", "")
    
    name = name.strip()
    replacements = {'/': '_', '\\': '_', ':': '', '*': '', '?': '', '"': '', '<': '', '>': '', '|': ''}
    for k, v in replacements.items():
        name = name.replace(k, v)
        
    return name[:200]

def download_file_mbank(url, folder, filename):
    try:
        if url.startswith("/"):
            url = DOMAIN + url
            
        if not filename.lower().endswith('.pdf'):
            filename += ".pdf"
            
        path = os.path.join(folder, filename)
        
        if os.path.exists(path):
            return

        print(f"      [POBIERANIE] {filename}")
        headers = {"User-Agent": "Mozilla/5.0"}
        
        with requests.get(url, headers=headers, stream=True) as r:
            if r.status_code == 200:
                with open(path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            else:
                print(f"      [BŁĄD HTTP] {r.status_code}")
    except Exception as e:
        print(f"      [BŁĄD] {e}")

def main():
    driver = setup_driver()
    
    try:
        print(f"Start: {BASE_URL}")
        driver.get(BASE_URL)
        time.sleep(3)

        try:
            cookie_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Zaakceptuj') or contains(text(), 'Zgoda')]")
            force_click(driver, cookie_btn)
            time.sleep(1)
        except: pass

        tabs = driver.find_elements(By.CSS_SELECTOR, "button[role='tab']")
        print(f"Znaleziono {len(tabs)} kategorii. Rozpoczynam pobieranie do jednego folderu...")

        for i in range(len(tabs)):
            tabs = driver.find_elements(By.CSS_SELECTOR, "button[role='tab']")
            if i >= len(tabs): break
            
            current_tab = tabs[i]
            cat_name = current_tab.text
            print(f"\n=== PRZETWARZANIE: {cat_name} ===")
            
            panel_id = current_tab.get_attribute("aria-controls")
            
            force_click(driver, current_tab)
            time.sleep(2)

            try:
                panel = driver.find_element(By.ID, panel_id)
            except:
                continue

            try:
                show_more_btns = panel.find_elements(By.XPATH, ".//button[contains(., 'pokaż więcej')]")
                for btn in show_more_btns:
                    if btn.is_displayed():
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                        force_click(driver, btn)
                        time.sleep(2)
            except: pass

            pdf_links = panel.find_elements(By.XPATH, ".//a[contains(@href, '.pdf')]")
            
            if not pdf_links:
                print("   Brak plików.")
                continue
                
            print(f"   Znaleziono {len(pdf_links)} plików.")
            
            for link in pdf_links:
                try:
                    url = link.get_attribute('href')
                    
                    raw_name = link.get_attribute('aria-label')
                    if not raw_name: raw_name = link.text or url.split('/')[-1]

                    safe_name = sanitize_filename(raw_name)
                    
                    download_file_mbank(url, DOWNLOAD_FOLDER, safe_name)
                    
                except Exception:
                    pass

    except Exception as e:
        print(f"Błąd: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()