import requests
from datetime import datetime
import urllib3
import os
import time

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

SWITCH_IP = "192.168.xxxx.xxxx"
USERNAME = "put_username_here"           # Your username
PASSWORD = "put_password_here"     # Your password
BACKUP_FOLDER = r"C:\backup_folder"  # Where to save backups

BASE_URL = f"http://{SWITCH_IP}"
os.makedirs(BACKUP_FOLDER, exist_ok=True)

def backup_switch_config():
    """
    Automated login and backup for TP-Link SG-1016DE
    """
    timestamp = datetime.now().strftime("%d_%m_%Y_%H") # %M%S is for minutes and seconds, but we want hourly backups, so we omit them  

    # Create a session to maintain cookies
    session = requests.Session()
    
    # Set browser-like headers
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'en-US,en;q=0.9',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    })
    
    # --- Step 1: Get the logout page first (as in your cURL) ---
    print(f"\n[1/5] Initializing connection...")
    try:
        logout_response = session.get(f"{BASE_URL}/Logout.htm", timeout=10)
        print(f"  ✓ Logout page loaded (Status: {logout_response.status_code})")
    except Exception as e:
        print(f"  ⚠ Note: {e}")
    
    time.sleep(1)
    
    # --- Step 2: Perform login with EXACT data from your cURL ---
    print(f"\n[2/5] Logging in as {USERNAME}...")
    
    login_url = f"{BASE_URL}/logon.cgi"  # Note: 'logon' not 'login'
    
    login_headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': BASE_URL,
        'Referer': f'{BASE_URL}/Logout.htm',
        'Cache-Control': 'max-age=0'
    }
    
    # EXACT form data from your cURL
    login_data = {
        'username': USERNAME,
        'password': PASSWORD,
        'cpassword': '',  # Empty but required
        'logon': 'Login'   # The button value
    }
    
    try:
        login_response = session.post(
            login_url,
            data=login_data,
            headers=login_headers,
            timeout=30,
            allow_redirects=True
        )
        
        # Check if login was successful
        if 'H_P_SSID' in session.cookies:
            print(f"  ✅ Got session cookie: {session.cookies['H_P_SSID']}")
        else:
            print(f"  ❌ No cookie received - login may have failed")
            return False
            
    except Exception as e:
        print(f"  ✗ Login failed: {e}")
        return False
    
    time.sleep(2)
    
    # --- Step 3: Navigate to main page ---
    print(f"\n[3/5] Accessing main interface...")
    try:
        main_response = session.get(
            f"{BASE_URL}/main.html",
            headers={'Referer': login_url},
            timeout=10
        )
        print(f"  ✓ Main page loaded ({len(main_response.content)} bytes)")
    except Exception as e:
        print(f"  ⚠ Warning: {e}")
    
    time.sleep(1)
    
    # --- Step 4: Go to backup configuration page ---
    print(f"\n[4/5] Navigating to backup page...")
    try:
        backup_page_response = session.get(
            f"{BASE_URL}/ConfigRpm.htm",
            headers={'Referer': f'{BASE_URL}/main.html'},
            timeout=10
        )
        print(f"  ✓ Backup page loaded ({len(backup_page_response.content)} bytes)")
    except Exception as e:
        print(f"  ⚠ Warning: {e}")
    
    time.sleep(1)
    
    # --- Step 5: Download the configuration ---
    print(f"\n[5/5] Downloading configuration backup...")
    
    backup_url = f"{BASE_URL}/config_back.cgi?btnBackup=Backup+Config"
    
    backup_headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': f'{BASE_URL}/ConfigRpm.htm',
        'DNT': '1',
        'Upgrade-Insecure-Requests': '1'
    }
    
    try:
        backup_response = session.get(
            backup_url,
            headers=backup_headers,
            timeout=30
        )
        
        # Check if we got a config file (not HTML)
        content_lower = backup_response.content.lower()
        is_html = b'<html' in content_lower or b'<!doctype' in content_lower
        
        if is_html:
            print(f"  ❌ Got HTML instead of config")
            
            # Save HTML for debugging
            html_file = os.path.join(BACKUP_FOLDER, f"error_html_{timestamp}.html")
            with open(html_file, 'wb') as f:
                f.write(backup_response.content)
            print(f"  📁 Saved HTML to: {html_file}")
            return False
        else:
            # Success! Save the config
            filename = f"tp-link-sg1016de-backup-{timestamp}.cfg"
            filepath = os.path.join(BACKUP_FOLDER, filename)
            
            with open(filepath, 'wb') as f:
                f.write(backup_response.content)
                
            # Also save as latest.cfg for easy reference
            latest_path = os.path.join(BACKUP_FOLDER, "latest.cfg")
            with open(latest_path, 'wb') as f:
                f.write(backup_response.content)
            
            # Try to preview the config
            try:
                preview = backup_response.content[:200].decode('utf-8', errors='ignore')
                print(f"\n  Config preview (first 200 chars):")
                print(f"  {preview}")
            except:
                pass
            
            return True
            
    except Exception as e:
        print(f"  ✗ Error during backup: {e}")
        return False

def setup_automation():
    """Print instructions for automating the backup"""
    print("\n" + "="*60)
    print("AUTOMATION INSTRUCTIONS")

if __name__ == "__main__":
    success = backup_switch_config()
    
    print("\n" + "="*60)
    if success:
        setup_automation()
    else:
        print("❌ BACKUP FAILED")