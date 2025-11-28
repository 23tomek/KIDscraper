import os
import time
import requests
import zipfile
import io
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_PEKAO_Dokumenty'
BASE_URL = "https://www.pekao.com.pl/korporacje/produkty-skarbowe/PRIIP.html"
DOMAIN = "https://www.pekao.com.pl"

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

def sanitize_filename(name):
    name = name.strip()
    replacements = {'/': '_', '\\': '_', ':': '', '*': '', '?': '', '"': '', '<': '', '>': '', '|': ''}
    for k, v in replacements.items():
        name = name.replace(k, v)
    return name[:100]

def download_and_unzip(url, target_folder):
    try:
        if url.startswith("/"):
            url = DOMAIN + url
            
        print(f"      [POBIERANIE ZIP] {url}...")
        
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            print(f"      [ROZPAKOWYWANIE] do folderu: {target_folder}")
            
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                z.extractall(target_folder)
                
            print("      [SUKCES] Pliki gotowe.")
        else:
            print(f"      [BŁĄD HTTP] {response.status_code}")
            
    except Exception as e:
        print(f"      [BŁĄD] {e}")

def main():
    driver = setup_driver()
    
    try:
        print(f"Start: {BASE_URL}")
        driver.get(BASE_URL)
        time.sleep(3)
        
        try:
            cookie_btn = driver.find_element(By.CLASS_NAME, "cookie-consent__accept")
            cookie_btn.click()
            time.sleep(1)
        except: pass

        boxes = driver.find_elements(By.CLASS_NAME, "feature-description")
        
        print(f"Znaleziono {len(boxes)} grup produktów.")

        for box in boxes:
            try:
                header_el = box.find_element(By.CLASS_NAME, "description-header")
                category_name = sanitize_filename(header_el.text)
                
                print(f"\n=== KATEGORIA: {category_name} ===")
                
                cat_folder = os.path.join(DOWNLOAD_FOLDER, category_name)
                if not os.path.exists(cat_folder):
                    os.makedirs(cat_folder)

                zip_links = box.find_elements(By.CSS_SELECTOR, "a[href*='.zip']")
                
                if zip_links:
                    current_zip_link = zip_links[0] 
                    zip_url = current_zip_link.get_attribute('href')
                    
                    download_and_unzip(zip_url, cat_folder)
                else:
                    print("   Brak plików ZIP w tej sekcji.")
                    
            except Exception as e:
                print(f"   Błąd przy przetwarzaniu sekcji: {e}")

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()