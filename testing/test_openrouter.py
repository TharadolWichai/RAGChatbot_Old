import os
from dotenv import load_dotenv
import requests

load_dotenv()

def test_openrouter_api():
    """ทดสอบ OpenRouter API key"""
    
    api_key = os.getenv("OPENROUTER_API_KEY")
    
    if not api_key:
        print("❌ ไม่พบ OPENROUTER_API_KEY ในไฟล์ .env")
        return False
    
    print(f"🔑 API Key: {api_key[:20]}...")
    
    # Test API call
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/your-repo",
        "X-Title": "Faculty RAG Chatbot"
    }
    
    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "user", "content": "Hello, this is a test message."}
        ],
        "max_tokens": 50
    }
    
    try:
        print("🧪 Testing OpenRouter API...")
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API Test Successful!")
            print(f"💬 Response: {result['choices'][0]['message']['content']}")
            return True
        else:
            print(f"❌ API Test Failed!")
            print(f"📄 Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_available_models():
    """ตรวจสอบ models ที่ใช้งานได้"""
    
    api_key = os.getenv("OPENROUTER_API_KEY")
    
    if not api_key:
        return
    
    url = "https://openrouter.ai/api/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        print("\n🔍 Checking available models...")
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            models = response.json()
            print("✅ Available models:")
            
            # Show first 10 models
            for i, model in enumerate(models.get('data', [])[:10]):
                print(f"  - {model['id']}")
                
        else:
            print(f"❌ Failed to get models: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error getting models: {e}")

if __name__ == "__main__":
    print("🚀 OpenRouter API Test")
    print("=" * 40)
    
    success = test_openrouter_api()
    
    if success:
        check_available_models()
    else:
        print("\n💡 Troubleshooting tips:")
        print("1. Check if your API key is correct")
        print("2. Make sure you have credits in your OpenRouter account")
        print("3. Verify the API key has the right permissions")
        print("4. Try using a different model (e.g., gpt-3.5-turbo)")
