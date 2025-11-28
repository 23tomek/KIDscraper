import os
import time
import requests
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_Credit_Agr_Dokumenty'
BASE_URL = "https://www.credit-agricole.pl/przedsiebiorstwa/dyrektywa-mifid-ii/dokumenty-zawierajace-informacje-o-produktach"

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
    replacements = {'/': '_', '\\': '_', ':': '', '*': '', '?': '', '"': '', '<': '', '>': '', '|': ''}
    for k, v in replacements.items():
        name = name.replace(k, v)
    return name[:200]

def download_file_ca(url, folder, filename):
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
            cookie_btn = driver.find_element(By.XPATH, "//a[contains(@class, 'cookie-bar__btn') or contains(text(), 'Akceptuję')]")
            force_click(driver, cookie_btn)
            time.sleep(1)
        except: pass

        accordion_boxes = driver.find_elements(By.CLASS_NAME, "accordion-box")
        print(f"Znaleziono {len(accordion_boxes)} sekcji produktów.")

        for box in accordion_boxes:
            try:
                title_el = box.find_element(By.CLASS_NAME, "ui-title")
                section_name = sanitize_filename(title_el.text)
                
                print(f"\n=== SEKCJA: {section_name} ===")
                
                section_folder = os.path.join(DOWNLOAD_FOLDER, section_name)
                if not os.path.exists(section_folder):
                    os.makedirs(section_folder)

                toggle_btn = box.find_element(By.CLASS_NAME, "accordion-toggle-js")
                
                is_expanded = toggle_btn.get_attribute("aria-expanded")
                
                if is_expanded == "false":
                    force_click(driver, toggle_btn)
                    time.sleep(1)

                links = box.find_elements(By.CSS_SELECTOR, "ul.download-pdf a")
                
                if not links:
                    print("   Brak linków w tej sekcji.")
                    continue
                    
                print(f"   Znaleziono {len(links)} plików.")

                for link in links:
                    try:
                        url = link.get_attribute('href')
                        
                        raw_name = link.text.strip()
                        if not raw_name:
                            raw_name = url.split('/')[-1]

                        safe_name = sanitize_filename(raw_name)
                        
                        download_file_ca(url, section_folder, safe_name)
                        
                    except Exception:
                        pass

            except Exception as e:
                print(f"   Problem z sekcją: {e}")

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()