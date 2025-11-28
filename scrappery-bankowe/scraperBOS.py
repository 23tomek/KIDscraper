import os
import time
import requests
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_BOS_Dokumenty'
BASE_URL = "https://www.bosbank.pl/korporacje-i-JST/produkty-skarbowe/kid" 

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
    return name[:200]

def download_file_bos(url, folder, filename):
    try:
        if not filename.lower().endswith('.pdf'):
            filename += ".pdf"
            
        path = os.path.join(folder, filename)
        if os.path.exists(path):
            print(f"      [POMINIĘTO] Plik istnieje: {filename}")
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
            cookie_btn = driver.find_element(By.ID, "cookie-policy-agreement-action-accept-all") 
            if not cookie_btn:
                cookie_btn = driver.find_element(By.XPATH, "//a[contains(text(), 'Akceptuję')]")
            driver.execute_script("arguments[0].click();", cookie_btn)
            time.sleep(1)
        except: pass

        print("Szukam plików PDF...")
        pdf_links = driver.find_elements(By.CSS_SELECTOR, "a[href$='.pdf']")
        
        print(f"Znaleziono {len(pdf_links)} potencjalnych plików.")

        for link in pdf_links:
            try:
                url = link.get_attribute('href')
                raw_name = link.text.strip()
                
                if not raw_name:
                    raw_name = url.split('/')[-1]
                
                if len(raw_name) < 3: 
                    continue

                safe_name = sanitize_filename(raw_name)
                
                download_file_bos(url, DOWNLOAD_FOLDER, safe_name)
                
            except Exception as e:
                print(f"Błąd przy linku: {e}")

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()