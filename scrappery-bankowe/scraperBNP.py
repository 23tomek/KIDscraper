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

DOWNLOAD_FOLDER = 'KID_BNP_Dokumenty'
BASE_URL = "https://www.bnpparibas.pl/repozytorium/priip/dokumenty-zawierajace-kluczowe-informacje-kid/pl"
DOMAIN = "https://www.bnpparibas.pl"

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
    name = "".join(c for c in name if c.isalnum() or c in (' ', '_', '-', ','))
    name = name.replace(' ', '_')
    name = re.sub('_+', '_', name)
    return name[:200]

def download_file_bnp(url, folder, filename):
    try:
        if url.startswith("/"):
            url = DOMAIN + url
        elif not url.startswith("http"):
            url = DOMAIN + "/" + url.lstrip('/')

        if not filename.lower().endswith('.pdf'):
            filename += ".pdf"
            
        path = os.path.join(folder, filename)
        if os.path.exists(path):
            return

        print(f"      [POBIERANIE] {filename}")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        }
        
        with requests.get(url, headers=headers, stream=True, timeout=30) as r:
            if r.status_code == 200:
                with open(path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
                time.sleep(0.5)
            else:
                print(f"      [BŁĄD HTTP] {r.status_code}")
    except Exception as e:
        print(f"      [BŁĄD] {e}")

def main():
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)
    
    try:
        print(f"Start: {BASE_URL}")
        driver.get(BASE_URL)
        
        print("Czekam na załadowanie listy dokumentów...")
        try:
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.file-name")))
            time.sleep(3)
        except:
            print("Nie znaleziono listy dokumentów (timeout).")
            return

        file_name_elements = driver.find_elements(By.CSS_SELECTOR, "div.file-name")
        print(f"Znaleziono {len(file_name_elements)} pozycji na liście.")

        count = 0
        for name_el in file_name_elements:
            try:
                raw_name = name_el.text.strip()
                if not raw_name: continue

                try:
                    link_container = name_el.find_element(By.XPATH, "./following-sibling::div[contains(@class, 'file-link')]")
                    link_element = link_container.find_element(By.TAG_NAME, "a")
                    href = link_element.get_attribute("href")
                except:
                    continue

                if "_fileserver/item/" in href or ".pdf" in href:
                    
                    safe_name = sanitize_filename(raw_name)
                    if len(safe_name) > 5:
                        download_file_bnp(href, DOWNLOAD_FOLDER, safe_name)
                        count += 1
                    else:
                        print(f"   [POMINIĘTO] Zbyt krótka nazwa: {raw_name}")

            except Exception:
                pass
        
        print(f"\nZakończono. Pobrano {count} plików.")

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()