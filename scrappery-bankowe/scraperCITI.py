import os
import time
import requests
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_CITI_Dokumenty'
BASE_URL = "https://www.citibank.pl/poland/homepage/polish/priip.htm"
DOMAIN = "https://www.citibank.pl"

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
    name = name.strip().replace(',', '_')
    replacements = {'/': '_', '\\': '_', ':': '', '*': '', '?': '', '"': '', '<': '', '>': '', '|': ''}
    for k, v in replacements.items():
        name = name.replace(k, v)
    return name[:200]

def download_file_citi(url, folder, filename):
    try:
        if url.startswith("/"):
            url = DOMAIN + url
            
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
            cookie_btn = driver.find_element(By.XPATH, "//a[contains(@class, 'cm-btn-accept')]")
            force_click(driver, cookie_btn)
            time.sleep(1)
        except: pass

        print("Analiza struktury strony...")
        
        try:
            start_header = driver.find_element(By.XPATH, "//*[contains(text(), 'Aktualne Dokumenty')]")
            start_y = start_header.location['y']
        except:
            start_y = 0
            
        try:
            end_header = driver.find_element(By.XPATH, "//*[contains(text(), 'Archiwum') and not(self::a)]")
            end_y = end_header.location['y']
            print(f"Zdefiniowano obszar pobierania: od {start_y} px do {end_y} px.")
        except:
            end_y = float('inf')
            print("Nie znaleziono sekcji Archiwum - pobieram wszystko od nagłówka Aktualne.")

        all_containers = driver.find_elements(By.CLASS_NAME, "el-to-exp")
        
        valid_containers = []
        
        for container in all_containers:
            loc_y = container.location['y']
            if loc_y > start_y and loc_y < end_y:
                valid_containers.append(container)
        
        print(f"Znaleziono {len(valid_containers)} sekcji w strefie 'Aktualne'.")

        for container in valid_containers:
            try:
                title_el = container.find_element(By.CLASS_NAME, "md-bl-tit")
                section_title = sanitize_filename(title_el.text)
                print(f"\n=== SEKCJA: {section_title} ===")

                expand_btn = container.find_element(By.CSS_SELECTOR, ".eb-1")
                if expand_btn.is_displayed():
                    force_click(driver, expand_btn)
                    time.sleep(1)

                sub_tabs = container.find_elements(By.CSS_SELECTOR, ".fl-tab")
                
                if sub_tabs:
                    print(f"   Znaleziono {len(sub_tabs)} podkategorii. Rozwijam...")
                    for tab in sub_tabs:
                        force_click(driver, tab)
                        time.sleep(0.5)
                    time.sleep(1)

                links = container.find_elements(By.CSS_SELECTOR, "ul.list-style_arrow a")
                
                if not links:
                    print("   Brak linków w tej sekcji.")
                    continue
                    
                print(f"   Znaleziono {len(links)} plików.")

                for link in links:
                    if not link.is_displayed(): continue
                    
                    url = link.get_attribute('href')
                    if not url or "pdf" not in url: continue
                    
                    raw_name = link.text.strip()
                    if not raw_name:
                        raw_name = link.get_attribute("title")
                    
                    if not raw_name:
                        raw_name = url.split('/')[-1]

                    if "archiwum" in raw_name.lower(): continue

                    safe_name = sanitize_filename(raw_name)
                    download_file_citi(url, DOWNLOAD_FOLDER, safe_name)

            except Exception as e:
                print(f"   Błąd przy sekcji: {e}")

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()