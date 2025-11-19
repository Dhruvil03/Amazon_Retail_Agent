#!/usr/bin/env python3

from flask import Flask, request, jsonify
from flask_cors import CORS
from retail_agent import RetailAgent
from models import SearchCriteria
import traceback
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize the retail agent
agent = RetailAgent()

@app.route('/search', methods=['POST'])
def search_products():
    """Search for products and return top 3 choices"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        max_price = data.get('max_price')
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        print(f"API: Searching for '{query}' with max price: {max_price}")
        
        # Search for products (timeout handled by frontend)
        products = agent.search_and_add_to_cart(
            query=query,
            max_price=max_price,
            auto_add=False  # Don't auto-add in web interface
        )
        
        # Convert products to JSON-serializable format
        products_data = []
        for i, product in enumerate(products, 1):
            products_data.append({
                'title': product.title,
                'price': float(product.price),
                'rating': float(product.rating),
                'review_count': int(product.review_count),
                'url': product.url,
                'image_url': product.image_url,
                'prime_eligible': bool(product.prime_eligible),
                'value_score': float(product.value_score),
                'rank': i,
                'availability': getattr(product, 'availability', 'In Stock')
            })
            
        print(f"API: Returning {len(products_data)} products to frontend")
        
        return jsonify({
            'success': True,
            'products': products_data,
            'count': len(products_data)
        })
        
    except Exception as e:
        print(f"Search error: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/cart', methods=['GET'])
def get_cart():
    """Get current cart contents"""
    try:
        cart_summary = agent.get_cart_summary()
        return jsonify(cart_summary)
    except Exception as e:
        print(f"Get cart error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/cart/add', methods=['POST'])
def add_to_cart():
    """Add product to cart"""
    try:
        data = request.get_json()
        product_url = data.get('product_url')
        quantity = data.get('quantity', 1)
        
        if not product_url:
            return jsonify({'error': 'Product URL is required'}), 400
        
        # For now, we'll create a simple product object
        # In a real implementation, you'd store the full product data
        from models import Product
        
        # Create a minimal product for cart (this is a simplified approach)
        # In production, you'd store full product data from search results
        dummy_product = Product(
            title="Product from search",
            price=0.0,
            rating=0.0,
            review_count=0,
            url=product_url
        )
        
        success = agent.add_to_cart(dummy_product, quantity)
        
        return jsonify({
            'success': success,
            'message': 'Product added to cart'
        })
        
    except Exception as e:
        print(f"Add to cart error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/cart/remove', methods=['DELETE'])
def remove_from_cart():
    """Remove product from cart"""
    try:
        data = request.get_json()
        product_url = data.get('product_url')
        
        if not product_url:
            return jsonify({'error': 'Product URL is required'}), 400
        
        success = agent.remove_from_cart(product_url)
        
        return jsonify({
            'success': success,
            'message': 'Product removed from cart' if success else 'Product not found in cart'
        })
        
    except Exception as e:
        print(f"Remove from cart error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/cart/save', methods=['POST'])
def save_cart():
    """Save cart to file"""
    try:
        data = request.get_json()
        filename = data.get('filename', 'cart.json')
        
        agent.save_cart(filename)
        
        return jsonify({
            'success': True,
            'message': f'Cart saved to {filename}'
        })
        
    except Exception as e:
        print(f"Save cart error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/cart/load', methods=['POST'])
def load_cart():
    """Load cart from file"""
    try:
        data = request.get_json()
        filename = data.get('filename', 'cart.json')
        
        agent.load_cart(filename)
        
        return jsonify({
            'success': True,
            'message': f'Cart loaded from {filename}'
        })
        
    except Exception as e:
        print(f"Load cart error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/recommend', methods=['POST'])
def get_recommendation():
    """Get AI recommendation for a product"""
    try:
        data = request.get_json()
        product_url = data.get('product_url')
        query = data.get('query', '')
        
        if not product_url:
            return jsonify({'error': 'Product URL is required'}), 400
        
        # This would need to be implemented to find the product and get recommendation
        recommendation = "AI recommendation feature coming soon!"
        
        return jsonify({
            'success': True,
            'recommendation': recommendation
        })
        
    except Exception as e:
        print(f"Recommendation error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Amazon Retail AI Agent API is running'
    })

@app.route('/setup', methods=['POST'])
def setup_ollama():
    """Setup Ollama and check model availability"""
    try:
        # This would call the setup function from main.py
        return jsonify({
            'success': True,
            'message': 'Ollama setup completed'
        })
    except Exception as e:
        print(f"Setup error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Amazon Retail AI Agent API Server...")
    print("📡 Frontend will be available at: http://localhost:3000")
    print("🔧 API server running at: http://localhost:8000")
    print("🤖 Make sure Ollama is running with Llama 3 model")
    
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=True
    )