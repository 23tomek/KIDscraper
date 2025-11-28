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

DOWNLOAD_FOLDER = 'KID_ING_Dokumenty'
BASE_URL = "https://www.ing.pl/regulacje/kid#kid=2"
DOMAIN = "https://www.ing.pl"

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
    name = name.strip()
    name = name.replace("(PDF)", "").strip()
    replacements = {'/': '_', '\\': '_', ':': '', '*': '', '?': '', '"': '', '<': '', '>': '', '|': ''}
    for k, v in replacements.items():
        name = name.replace(k, v)
    return name[:200]

def download_file_ing(url, folder, filename):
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
    except Exception as e:
        print(f"      [BŁĄD] {e}")

def main():
    driver = setup_driver()
    wait = WebDriverWait(driver, 10)
    
    try:
        print(f"Start: {BASE_URL}")
        driver.get(BASE_URL)
        time.sleep(3)

        try:
            cookie_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Zaakceptuj') or contains(text(), 'Zgoda')]")
            force_click(driver, cookie_btn)
            time.sleep(1)
        except: pass

        print("Szukam sekcji 'Dokumentacja KID'...")
        try:
            accordion_btn = driver.find_element(By.XPATH, "//button[contains(., 'Dokumentacja KID')]")
            
            target_id = accordion_btn.get_attribute("aria-controls")
            
            is_expanded = accordion_btn.get_attribute("aria-expanded")
            if is_expanded != "true":
                print("   Rozwijam sekcję...")
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", accordion_btn)
                force_click(driver, accordion_btn)
                time.sleep(2)
            
            content_div = driver.find_element(By.ID, target_id)
            print("   Sekcja zlokalizowana.")

        except Exception as e:
            print(f"   Nie udało się namierzyć sekcji KID: {e}")
            return

        name_elements = content_div.find_elements(By.CSS_SELECTOR, ".file_name")
        
        print(f"Znaleziono {len(name_elements)} nazwanych plików.")

        for name_el in name_elements:
            try:
                raw_name = name_el.text.strip()
                
                if not raw_name:
                    continue

                link_el = name_el.find_element(By.XPATH, "./..")
                url = link_el.get_attribute('href')
                
                if not url: continue
                
                safe_name = sanitize_filename(raw_name)
                download_file_ing(url, DOWNLOAD_FOLDER, safe_name)
                
            except Exception:
                pass

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()