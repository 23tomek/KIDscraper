import subprocess
import time
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

MAX_WORKERS = 4

SCRIPTS = [
    "scrappery-bankowe/scraperAlior.py",
    "scrappery-bankowe/scraperSAN.py",
    "scrappery-bankowe/scraperMBK.py",
    "scrappery-bankowe/scraperPEKAO.py",
    "scrappery-bankowe/scraperING.py",
    "scrappery-bankowe/scraperMilenium.py",
    "scrappery-bankowe/scraperBOS.py",
    "scrappery-bankowe/scraperPKO.py",
    "scrappery-bankowe/scraperCITI.py",
    "scrappery-bankowe/scraperCreditAgr.py",
    "scrappery-bankowe/scraperBGK.py",
    "scrappery-bankowe/scraperBNP.py"
]

def run_scraper_safe(script_name):
    start_time = time.time()
    
    if not os.path.exists(script_name):
        return script_name, False, "PLIK NIE ISTNIEJE"

    try:
        process = subprocess.run(
            [sys.executable, script_name],
            capture_output=True,
            text=True,
            check=True 
        )
        
        duration = time.time() - start_time
        log_output = process.stdout[-500:]
        return script_name, True, f"Czas: {duration:.1f}s"

    except subprocess.CalledProcessError as e:
        error_log = e.stderr if e.stderr else e.stdout
        return script_name, False, f"BŁĄD KODU (Exit {e.returncode}):\n{error_log[-300:]}"
        
    except Exception as e:
        return script_name, False, f"BŁĄD SYSTEMOWY: {str(e)}"

def main():
    print(f"🚀 ROZPOCZYNAM RÓWNOLEGŁE POBIERANIE ({MAX_WORKERS} na raz)...")
    print(f"   W kolejce: {len(SCRIPTS)} banków.\n")
    
    results = []
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_script = {executor.submit(run_scraper_safe, script): script for script in SCRIPTS}
        
        for future in as_completed(future_to_script):
            script_name = future_to_script[future]
            try:
                name, success, message = future.result()
                results.append((name, success, message))
                
                status_icon = "" if success else "❌"
                print(f"{status_icon} Zakończono: {name:<25} | {message.splitlines()[0]}")
                
            except Exception as exc:
                print(f" KRYTYCZNY BŁĄD GŁÓWNY przy {script_name}: {exc}")

    print(f"\n{'='*60}")
    print("RAPORT KOŃCOWY")
    print(f"{'='*60}")
    
    success_count = sum(1 for r in results if r[1])
    fail_count = sum(1 for r in results if not r[1])
    
    print(f"Udane: {success_count}")
    print(f"Błędy: {fail_count}")
    
    if fail_count > 0:
        print("\n SZCZEGÓŁY BŁĘDÓW:")
        for name, success, msg in results:
            if not success:
                print(f"\n--- {name} ---")
                print(msg)
                print("-" * 30)

    print("\nKoniec pracy.")

if __name__ == "__main__":
    main()