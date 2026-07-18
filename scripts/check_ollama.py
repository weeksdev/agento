"""Check if Ollama is running and list available models."""
import requests
import sys


def check_ollama():
    """Check Ollama status and available models."""
    print("Checking Ollama...")
    
    try:
        # Check if Ollama is running
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        
        if response.status_code == 200:
            print("✅ Ollama is running!")
            
            data = response.json()
            models = data.get("models", [])
            
            if models:
                print(f"\n📦 Found {len(models)} model(s):")
                for model in models:
                    name = model.get("name", "unknown")
                    size = model.get("size", 0)
                    size_gb = size / (1024**3)
                    print(f"   • {name} ({size_gb:.2f} GB)")
            else:
                print("\n⚠️  No models found!")
                print("\nTo install models, run:")
                print("   ollama pull llama2")
                print("   ollama pull mistral")
                print("   ollama pull codellama")
            
            return True
            
    except requests.exceptions.ConnectionError:
        print("❌ Ollama is not running!")
        print("\nTo start Ollama:")
        print("   ollama serve")
        print("\nOr install it:")
        print("   brew install ollama")
        return False
        
    except Exception as e:
        print(f"❌ Error checking Ollama: {e}")
        return False


def recommend_models():
    """Recommend models to install."""
    print("\n📚 Recommended models for this platform:")
    print("   • llama2       - General purpose (3.8 GB)")
    print("   • mistral      - Fast and capable (4.1 GB)")
    print("   • codellama    - Code-focused (3.8 GB)")
    print("   • neural-chat  - Conversational (4.1 GB)")
    print("\nTo install:")
    print("   ollama pull <model-name>")


if __name__ == "__main__":
    if check_ollama():
        print("\n✅ Ollama is ready to use!")
        sys.exit(0)
    else:
        recommend_models()
        sys.exit(1)



