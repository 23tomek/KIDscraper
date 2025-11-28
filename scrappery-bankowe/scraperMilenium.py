import os
import time
import requests
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_Millennium_Dokumenty'
BASE_URL = "https://www.bankmillennium.pl/o-banku/o-banku/mifid/dokumenty"
DOMAIN = "https://www.bankmillennium.pl"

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
    name = name.replace("otwiera się w nowej karcie", "")
    name = name.replace("link.opens.in.new.window", "")
    name = name.strip()
    
    replacements = {'/': '_', '\\': '_', ':': '', '*': '', '?': '', '"': '', '<': '', '>': '', '|': ''}
    for k, v in replacements.items():
        name = name.replace(k, v)
        
    name = re.sub(' +', ' ', name)
    return name[:200]

def download_file_millennium(url, folder, filename):
    try:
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
    
    try:
        print(f"Start: {BASE_URL}")
        driver.get(BASE_URL)
        time.sleep(3)

        try:
            cookie_btn = driver.find_element(By.XPATH, "//a[contains(text(), 'Akceptuję') or contains(text(), 'Zgadzam')]")
            driver.execute_script("arguments[0].click();", cookie_btn)
            time.sleep(1)
        except: pass

        print("Szukam dokumentów...")
        doc_links = driver.find_elements(By.CSS_SELECTOR, "li.bmp-documents-section__document a")
        
        print(f"Znaleziono łącznie {len(doc_links)} linków na stronie (będę filtrować).")

        count_kid = 0
        for link in doc_links:
            try:
                raw_name = link.get_attribute("textContent")
                
                if "KID" not in raw_name.upper():
                    continue

                url = link.get_attribute('href')
                safe_name = sanitize_filename(raw_name)
                
                download_file_millennium(url, DOWNLOAD_FOLDER, safe_name)
                count_kid += 1
                
            except Exception:
                pass
        
        print(f"\nZakończono. Pobrano {count_kid} właściwych plików KID.")

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()