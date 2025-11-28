import os
import time
import requests
import re
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_BGK_Dokumenty'
BASE_URL = "https://www.bgk.pl/informacje-prawne/mifid/#c8491"
DOMAIN = "https://www.bgk.pl"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--window-size=1920,1080")
    
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    chrome_options.add_argument(f"user-agent={user_agent}")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def force_click(driver, element):
    driver.execute_script("arguments[0].click();", element)

def sanitize_filename(name):
    name = name.strip()
    if " / " in name:
        name = name.split(' / ')[0]
    
    replacements = {'/': '_', '\\': '_', ':': '', '*': '', '?': '', '"': '', '<': '', '>': '', '|': ''}
    for k, v in replacements.items():
        name = name.replace(k, v)
    
    name = re.sub(' +', ' ', name)
    name = re.sub('_+', '_', name)
    return name[:200]

def prepare_session(driver):
    session = requests.Session()
    
    selenium_user_agent = driver.execute_script("return navigator.userAgent;")
    session.headers.update({"User-Agent": selenium_user_agent})
    
    cookies = driver.get_cookies()
    for cookie in cookies:
        session.cookies.set(cookie['name'], cookie['value'])
        
    return session

def download_file_bgk(session, url, folder, filename):
    try:
        if url.startswith("/"):
            url = DOMAIN + url
            
        if not filename.lower().endswith('.pdf'):
            filename += ".pdf"
            
        path = os.path.join(folder, filename)
        if os.path.exists(path):
            return

        print(f"      [POBIERANIE] {filename}")
        
        for attempt in range(3):
            try:
                response = session.get(url, stream=True, timeout=30)
                
                if response.status_code == 200:
                    with open(path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    sleep_time = random.uniform(2.0, 5.0)
                    time.sleep(sleep_time)
                    return
                
                elif response.status_code == 403:
                    print(f"      [BŁĄD 403] Blokada serwera. Czekam 10s...")
                    time.sleep(10)
                else:
                    print(f"      [BŁĄD HTTP] {response.status_code}")
                    break
                    
            except Exception as e:
                print(f"      [BŁĄD SIECI] Próba {attempt+1}/3: {e}")
                time.sleep(5)
                
    except Exception as e:
        print(f"      [BŁĄD KRYTYCZNY PLIKU] {e}")

def main():
    driver = setup_driver()
    
    try:
        print(f"Start: {BASE_URL}")
        driver.get(BASE_URL)
        time.sleep(5)

        try:
            cookie_btn = driver.find_element(By.ID, "cookie-bar-btn")
            force_click(driver, cookie_btn)
            time.sleep(1)
        except: pass

        print("Otwieram sekcję KID...")
        try:
            header = driver.find_element(By.XPATH, "//h3[contains(text(), 'Dokumenty zawierające kluczowe informacje')]")
            accordion_link = header.find_element(By.XPATH, "./..") 
            
            is_expanded = accordion_link.get_attribute("aria-expanded")
            if is_expanded != "true":
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", accordion_link)
                force_click(driver, accordion_link)
                time.sleep(3)
        except Exception as e:
            print(f"   Info: {e}")

        print("Konfiguracja sesji pobierania...")
        session = prepare_session(driver)

        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        print(f"Znaleziono {len(rows)} wierszy w tabeli. Start...")

        for i, row in enumerate(rows):
            try:
                cols = row.find_elements(By.TAG_NAME, "td")
                if len(cols) < 5: continue 
                
                p_product = sanitize_filename(cols[0].text)
                if not p_product: continue

                p_currency = sanitize_filename(cols[1].text)
                p_side = sanitize_filename(cols[2].text)
                p_term = sanitize_filename(cols[3].text)
                
                final_name = f"{p_product}_{p_currency}_{p_side}_{p_term}"
                
                links = cols[4].find_elements(By.TAG_NAME, "a")
                
                if links:
                    target_url = None
                    for link in links:
                        if "PL" in link.text:
                            target_url = link.get_attribute('href')
                            break
                    if not target_url:
                        target_url = links[0].get_attribute('href')

                    if target_url:
                        download_file_bgk(session, target_url, DOWNLOAD_FOLDER, final_name)
                
                if (i + 1) % 20 == 0:
                    print("   --- Dłuższa przerwa na kawę (10s) ---")
                    time.sleep(10)

            except Exception as e:
                print(f"Błąd przy wierszu {i}: {e}")

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()