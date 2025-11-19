#!/usr/bin/env python3

from retail_agent import RetailAgent
from config import Config
import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description='Amazon Retail AI Agent with Ollama/Llama 3')
    parser.add_argument('--search', type=str, help='Search for products')
    parser.add_argument('--max-price', type=float, help='Maximum price filter')
    parser.add_argument('--no-auto-add', action='store_true', help='Disable auto-add to cart')
    parser.add_argument('--show-cart', action='store_true', help='Show cart summary')
    parser.add_argument('--save-cart', type=str, help='Save cart to file')
    parser.add_argument('--load-cart', type=str, help='Load cart from file')
    parser.add_argument('--setup-ollama', action='store_true', help='Setup Ollama and check Llama 3 model')
    parser.add_argument('--recommend', type=str, help='Get AI recommendation for a product URL')
    
    args = parser.parse_args()
    
    if args.setup_ollama:
        setup_ollama()
        return
    
    # Initialize the retail agent
    agent = RetailAgent()
    
    if args.load_cart:
        agent.load_cart(args.load_cart)
        print(f"Loaded cart from {args.load_cart}")
    
    if args.search:
        auto_add = not args.no_auto_add
        products = agent.search_and_add_to_cart(
            args.search, 
            max_price=args.max_price,
            auto_add=auto_add
        )
        
        print(f"\n🏆 TOP 3 CHOICES for '{args.search}' (Based on Reviews & Price):")
        print("=" * 80)
        
        for i, product in enumerate(products, 1):
            print(f"\n{i}. {product.title}")
            print(f"   💰 Price: ${product.price:.2f}")
            print(f"   ⭐ Rating: {product.rating}/5 ({product.review_count:,} reviews)")
            print(f"   📊 Value Score: {product.value_score:.3f}")
            print(f"   🚚 Prime: {'✅ Yes' if product.prime_eligible else '❌ No'}")
            print(f"   🔗 Link: {product.url}")
            print(f"   📱 Quick Link: https://amazon.com{product.url.split('amazon.com')[-1] if 'amazon.com' in product.url else product.url}")
            
        if not products:
            print("❌ No products found matching your criteria")
        elif len(products) < 3:
            print(f"\n⚠️  Only found {len(products)} products matching criteria")
    
    if args.show_cart:
        summary = agent.get_cart_summary()
        print("\nCart Summary:")
        print("-" * 40)
        print(f"Total Items: {summary['total_items']}")
        print(f"Total Price: ${summary['total_price']:.2f}")
        print("\nItems:")
        for item in summary['items']:
            print(f"- {item['title']}")
            print(f"  ${item['price']:.2f} x {item['quantity']} = ${item['subtotal']:.2f}")
    
    if args.save_cart:
        agent.save_cart(args.save_cart)
        print(f"Cart saved to {args.save_cart}")

def setup_ollama():
    """Setup Ollama and check Llama 3 model"""
    import ollama
    from config import Config
    
    config = Config()
    
    try:
        print("Setting up Ollama with Llama 3...")
        client = ollama.Client(host=config.OLLAMA_HOST)
        
        # Check if Ollama is running
        print("Checking Ollama connection...")
        models = client.list()
        print("✓ Connected to Ollama")
        
        # Check if model exists
        model_names = [model['name'] for model in models['models']]
        if not any(config.OLLAMA_MODEL in name for name in model_names):
            print(f"❌ Model {config.OLLAMA_MODEL} not found")
            print(f"Available models: {[model['name'] for model in models['models']]}")
            print(f"Please make sure {config.OLLAMA_MODEL} is available or update OLLAMA_MODEL in config")
            return
        else:
            print(f"✓ {config.OLLAMA_MODEL} model already available")
            
        # Test the model
        print("Testing model...")
        response = client.chat(
            model=config.OLLAMA_MODEL,
            messages=[{'role': 'user', 'content': 'Hello! Can you help me with shopping?'}]
        )
        print(f"✓ Model test successful: {response['message']['content'][:50]}...")
        print("\nOllama setup complete! You can now use the retail agent.")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Ollama is installed: https://ollama.ai/")
        print("2. Start Ollama: 'ollama serve'")
        print("3. Check if Ollama is running on http://localhost:11434")

def interactive_mode():
    """Interactive mode for the retail agent"""
    agent = RetailAgent()
    
    print("Amazon Retail AI Agent - Interactive Mode (Powered by Llama 3)")
    print("Commands: search, cart, save, load, recommend, quit")
    print("-" * 60)
    
    while True:
        try:
            command = input("\n> ").strip().lower()
            
            if command == 'quit' or command == 'exit':
                break
                
            elif command.startswith('search '):
                query = command[7:]
                max_price = None
                
                # Ask for max price
                price_input = input("Max price (press Enter for no limit): ").strip()
                if price_input:
                    try:
                        max_price = float(price_input)
                    except ValueError:
                        print("Invalid price, ignoring limit")
                
                products = agent.search_and_add_to_cart(query, max_price=max_price)
                
                if products:
                    print(f"\n🏆 TOP {len(products)} CHOICES:")
                    for i, product in enumerate(products, 1):
                        print(f"\n{i}. {product.title[:60]}...")
                        print(f"   💰 ${product.price:.2f} | ⭐ {product.rating}/5 | 👥 {product.review_count:,} reviews")
                        print(f"   📊 Value Score: {product.value_score:.3f} | 🚚 Prime: {'✅' if product.prime_eligible else '❌'}")
                        print(f"   🔗 Link: {product.url}")
                        
            elif command == 'cart':
                summary = agent.get_cart_summary()
                if summary['item_count'] == 0:
                    print("Cart is empty")
                else:
                    print(f"\nCart ({summary['item_count']} items, ${summary['total_price']:.2f}):")
                    for item in summary['items']:
                        print(f"- {item['title'][:50]}... x{item['quantity']} = ${item['subtotal']:.2f}")
                        
            elif command.startswith('save '):
                filename = command[5:] or 'cart.json'
                agent.save_cart(filename)
                print(f"Cart saved to {filename}")
                
            elif command.startswith('load '):
                filename = command[5:] or 'cart.json'
                agent.load_cart(filename)
                print(f"Cart loaded from {filename}")
                
            elif command.startswith('recommend '):
                query = command[10:]
                if agent.cart:
                    product = agent.cart[0].product  # Get first product as example
                    recommendation = agent.ai_agent.get_product_recommendation(product, query)
                    print(f"\nAI Recommendation:\n{recommendation}")
                else:
                    print("No products in cart to recommend")
                    
            else:
                print("Unknown command. Available: search <query>, cart, save <file>, load <file>, recommend <query>, quit")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        interactive_mode()
    else:
        main()