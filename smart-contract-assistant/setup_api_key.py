import os

ENV_FILE = ".env"
PLACEHOLDER = "AIzaSy..."

def check_and_setup_key():
    
    if not os.path.exists(ENV_FILE):
        print("⚠️  .env file not found. Creating one...")
        with open(ENV_FILE, "w") as f:
            f.write(f"NVIDIA_API_KEY={PLACEHOLDER}\n")
    
    
    current_key = ""
    with open(ENV_FILE, "r") as f:
        for line in f:
            if line.startswith("GOOGLE_API_KEY="):
                current_key = line.strip().split("=", 1)[1]
                break
    
    
    if not current_key or current_key == PLACEHOLDER or current_key.startswith("nvapi-"):
        print("\n🛑 Google Gemini API Key is missing or invalid.")
        print("   The current key is set to a placeholder or an old NVIDIA key.")
        print("\n   Please enter your Google API Key (starts with 'AIzaSy').")
        print("   You can get one for free at: https://aistudio.google.com/app/apikey")
        
        new_key = input("\n👉 Enter API Key: ").strip()
        
        if new_key:
            
            with open(ENV_FILE, "w") as f:
                f.write(f"GOOGLE_API_KEY={new_key}\n")
            print("✅ API Key saved to .env")
        else:
            print("⚠️  No key entered. Application might fail.")
    else:
        print("✅ Google API Key found.")

if __name__ == "__main__":
    check_and_setup_key()
