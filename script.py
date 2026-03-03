import requests
import json
import csv
from datetime import datetime
import os

API_KEY = "YOUR_API_KEY_HERE"
DOMAIN = "example.com"

def fetch_subdomains():
    headers = {
        'APIKEY': API_KEY,
        'Content-Type': 'application/json'
    }
    
    url = f"https://api.securitytrails.com/v1/domain/{DOMAIN}/subdomains"
    
    print("=" * 60)
    print("SUBDOMAIN GRABBER - SecurityTrails")
    print("=" * 60)
    print(f"Target: {DOMAIN}")
    print("Fetching subdomains...")
    print("-" * 60)
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'subdomains' in data and data['subdomains']:
                subdomains = data['subdomains']
                
                full_domains = []
                for sub in subdomains:
                    if sub.endswith(f".{DOMAIN}"):
                        full_domains.append(sub)
                    else:
                        full_domains.append(f"{sub}.{DOMAIN}")
                
                full_domains.sort()
                
                print(f"\n✅ Found {len(full_domains)} subdomains")
                print(f"📊 API calls remaining: {response.headers.get('x-ratelimit-remaining', 'Unknown')}")
                
                print("\n" + "=" * 60)
                print("FIRST 20 SUBDOMAINS:")
                print("=" * 60)
                
                for i, domain in enumerate(full_domains[:20], 1):
                    print(f"{i:4}. {domain}")
                
                if len(full_domains) > 20:
                    print(f"\n... and {len(full_domains) - 20} more")
                
                save_results(full_domains)
                return full_domains
            else:
                print("❌ No subdomains found")
                return []
                
        elif response.status_code == 401:
            print("❌ Invalid API key. Please check your key.")
        elif response.status_code == 403:
            print("❌ Access forbidden. Check your API permissions.")
        elif response.status_code == 404:
            print("❌ Domain not found in SecurityTrails database.")
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Check your internet.")
    except Exception as e:
        print(f"❌ Something went wrong: {str(e)}")
    
    return []

def save_results(subdomains):
    if not subdomains:
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = f"subdomains_{DOMAIN}_{timestamp}"
    
    folder = os.path.dirname(os.path.abspath(__file__))
    
    txt_file = os.path.join(folder, f"{base_filename}.txt")
    with open(txt_file, 'w') as f:
        f.write("\n".join(subdomains))
    print(f"\n✅ Saved: {base_filename}.txt (one per line)")
    
    csv_file = os.path.join(folder, f"{base_filename}.csv")
    with open(csv_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Subdomain'])
        for domain in subdomains:
            writer.writerow([domain])
    print(f"✅ Saved: {base_filename}.csv (Excel format)")
    
    json_file = os.path.join(folder, f"{base_filename}.json")
    with open(json_file, 'w') as f:
        json.dump({
            'domain': DOMAIN,
            'timestamp': timestamp,
            'count': len(subdomains),
            'subdomains': subdomains
        }, f, indent=2)
    print(f"✅ Saved: {base_filename}.json")
    
    copy_file = os.path.join(folder, f"{base_filename}_copy_ready.txt")
    with open(copy_file, 'w') as f:
        f.write(", ".join(subdomains))
    print(f"✅ Saved: {base_filename}_copy_ready.txt (comma separated)")

def main():
    if API_KEY == "YOUR_API_KEY_HERE":
        print("\n⚠️  Please add your API key to the script first!")
        print("Open subdomain_grabber.py and replace YOUR_API_KEY_HERE with your key")
        print("\nPress Enter to exit...")
        input()
        return
    
    subdomains = fetch_subdomains()
    
    if subdomains:
        print("\n" + "=" * 60)
        print("✨ ALL DONE!")
        print(f"📁 Files saved in: {os.path.dirname(os.path.abspath(__file__))}")
        print("=" * 60)
    
    print("\nPress Enter to exit...")
    input()

if __name__ == "__main__":
    main()
