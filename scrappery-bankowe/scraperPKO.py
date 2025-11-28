import os
import requests
import zipfile
import io

URL = "https://www.pkobp.pl/firmy/produkty-skarbowe/kid/?get_all_kid_files=True"
OUTPUT_FOLDER = "KID_PKO_Dokumenty"

def main():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"Utworzono folder: {OUTPUT_FOLDER}")

    print("Pobieranie pliku ZIP z serwera...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(URL, headers=headers, stream=True)
        
        if response.status_code == 200:
            print("Pobrano pomyślnie! Rozpakowywanie...")
            
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                z.extractall(OUTPUT_FOLDER)
                
            print(f"Sukces! Wszystkie pliki znajdują się w folderze '{OUTPUT_FOLDER}'.")
            
        else:
            print(f"Błąd serwera: {response.status_code}")
            
    except Exception as e:
        print(f"Wystąpił błąd: {e}")

if __name__ == "__main__":
    main()