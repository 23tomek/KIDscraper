import os
import time
import requests
import py7zr
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

DOWNLOAD_FOLDER = 'KID_Alior_Dokumenty'
BASE_URL = "https://www.aliorbank.pl/przedsiebiorstwa/produkty-skarbowe/informacje.html#dodatkowe-informacje"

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

def download_and_extract_7z(url, base_folder):
    try:
        filename = url.split('/')[-1]
        
        folder_name = filename.replace('.7z', '').replace('KID-', '').capitalize()
        extract_path = os.path.join(base_folder, folder_name)
        
        if not os.path.exists(extract_path):
            os.makedirs(extract_path)

        archive_path = os.path.join(base_folder, filename)
        
        print(f"   [POBIERANIE] {filename}...")
        headers = {"User-Agent": "Mozilla/5.0"}
        
        with requests.get(url, headers=headers, stream=True) as r:
            r.raise_for_status()
            with open(archive_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        
        print(f"   [ROZPAKOWYWANIE] do folderu: {folder_name}...")
        try:
            with py7zr.SevenZipFile(archive_path, mode='r') as z:
                z.extractall(path=extract_path)
            print("   [SUKCES] Rozpakowano.")
            
            os.remove(archive_path)
            
        except Exception as e:
            print(f"   [BŁĄD ROZPAKOWYWANIA] {e}")
            print("   Zostawiam plik .7z do ręcznego rozpakowania.")

    except Exception as e:
        print(f"   [BŁĄD] {e}")

def main():
    driver = setup_driver()
    
    try:
        print(f"Start: {BASE_URL}")
        driver.get(BASE_URL)
        time.sleep(3)

        try:
            cookie_btn = driver.find_element(By.ID, "onetrust-accept-btn-handler")
            driver.execute_script("arguments[0].click();", cookie_btn)
            time.sleep(1)
        except: pass

        print("Szukam plików .7z...")
        
        links = driver.find_elements(By.CSS_SELECTOR, "a[href$='.7z']")
        
        if not links:
            print("Nie znaleziono linków .7z. Sprawdzam alternatywne selektory...")
            links = driver.find_elements(By.CLASS_NAME, "download-file")

        unique_urls = set()
        valid_links = []
        
        for link in links:
            url = link.get_attribute('href')
            if url and ".7z" in url and url not in unique_urls:
                unique_urls.add(url)
                valid_links.append(url)

        print(f"Znaleziono {len(valid_links)} paczek do pobrania.")

        for url in valid_links:
            download_and_extract_7z(url, DOWNLOAD_FOLDER)

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        driver.quit()
        print("\nZakończono.")

if __name__ == "__main__":
    main()