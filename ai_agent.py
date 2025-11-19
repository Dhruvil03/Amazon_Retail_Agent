import ollama
from typing import List, Dict, Any
from models import Product, SearchCriteria
from config import Config
import json
import requests

class AIDecisionAgent:
    def __init__(self):
        self.config = Config()
        self.client = ollama.Client(host=self.config.OLLAMA_HOST)
        
    def analyze_products(self, products: List[Product], criteria: SearchCriteria) -> List[Product]:
        """Use AI to analyze and rank products based on criteria"""
        if not products:
            return []
            
        # Prepare product data for AI analysis
        product_data = []
        for product in products:
            product_data.append({
                'title': product.title,
                'price': product.price,
                'rating': product.rating,
                'review_count': product.review_count,
                'score': product.score,
                'prime_eligible': product.prime_eligible
            })
        
        prompt = self._create_analysis_prompt(product_data, criteria)
        
        try:
            # Check if Ollama is running and model is available
            self._ensure_model_available()
            
            response = self.client.chat(
                model=self.config.OLLAMA_MODEL,
                messages=[
                    {
                        'role': 'system', 
                        'content': 'You are an expert shopping assistant that helps users find the best products based on their criteria. Always respond with clear, concise product rankings.'
                    },
                    {
                        'role': 'user', 
                        'content': prompt
                    }
                ],
                options={
                    'temperature': 0.3,
                    'top_p': 0.9
                }
            )
            
            # Parse AI response to get ranked product indices
            ai_analysis = response['message']['content']
            ranked_indices = self._parse_ai_ranking(ai_analysis, len(products))
            
            # Return products in AI-recommended order
            return [products[i] for i in ranked_indices if i < len(products)]
            
        except Exception as e:
            print(f"AI analysis failed: {e}")
            print("Falling back to score-based ranking")
            # Fallback to score-based ranking
            return sorted(products, key=lambda p: p.score, reverse=True)
    
    def _create_analysis_prompt(self, products: List[Dict], criteria: SearchCriteria) -> str:
        """Create prompt for AI product analysis focused on reviews and price"""
        prompt = f"""
        You are an expert shopping assistant. Analyze these TOP products for: "{criteria.query}"
        
        RANKING CRITERIA (in order of importance):
        1. REVIEW QUALITY: Higher ratings + more reviews = more reliable
        2. PRICE VALUE: Best price for the quality offered
        3. Overall customer satisfaction
        
        Search Criteria:
        - Max price: ${criteria.max_price if criteria.max_price else 'No limit'}
        - Min rating: {criteria.min_rating}
        
        PRODUCTS TO ANALYZE:
        """
        
        for i, product in enumerate(products):
            value_score = (product['rating'] / 5.0) * min(product['review_count'] / 100, 1.0)
            prompt += f"""
        {i+1}. {product['title'][:60]}...
           💰 Price: ${product['price']}
           ⭐ Rating: {product['rating']}/5 ({product['review_count']:,} reviews)
           📦 Prime: {product['prime_eligible']}
           📊 Value Score: {value_score:.3f}
        """
        
        prompt += """
        
        INSTRUCTIONS:
        - Focus on products with MOST REVIEWS and BEST RATINGS
        - Consider PRICE vs QUALITY ratio
        - Prioritize products with 100+ reviews when possible
        - Avoid products with suspiciously few reviews
        
        Return ONLY the ranking numbers (e.g., "2,1,3" for products in that preference order).
        """
        
        return prompt
    
    def _parse_ai_ranking(self, ai_response: str, product_count: int) -> List[int]:
        """Parse AI ranking response into list of indices"""
        try:
            # Extract numbers from response
            import re
            numbers = re.findall(r'\d+', ai_response)
            indices = [int(n) - 1 for n in numbers if int(n) <= product_count]
            
            # Ensure all products are included
            missing = [i for i in range(product_count) if i not in indices]
            indices.extend(missing)
            
            return indices[:product_count]
            
        except:
            # Fallback to original order
            return list(range(product_count))
    
    def should_add_to_cart(self, product: Product, criteria: SearchCriteria) -> bool:
        """Determine if a product should be automatically added to cart based on reviews and price"""
        # Basic criteria check
        if criteria.max_price and product.price > criteria.max_price:
            return False
            
        if product.rating < criteria.min_rating:
            return False
            
        if criteria.prime_only and not product.prime_eligible:
            return False
            
        # High-confidence auto-add criteria (focused on reviews and value)
        if (product.rating >= 4.3 and 
            product.review_count >= 50 and 
            product.value_score >= 0.6):
            return True
            
        # Also add if it's the clear winner (great reviews, reasonable price)
        if (product.rating >= 4.0 and 
            product.review_count >= 100 and
            product.price <= (criteria.max_price * 0.8 if criteria.max_price else 500)):
            return True
            
        return False
    
    def _ensure_model_available(self):
        """Ensure Ollama is running and the model is available"""
        try:
            # Check if Ollama is running
            response = requests.get(f"{self.config.OLLAMA_HOST}/api/tags", timeout=5)
            if response.status_code != 200:
                raise Exception("Ollama server not responding")
            
            # Check if model is available
            models = response.json().get('models', [])
            model_names = [model['name'] for model in models]
            
            if not any(self.config.OLLAMA_MODEL in name for name in model_names):
                print(f"Model {self.config.OLLAMA_MODEL} not found. Available models: {model_names}")
                print("Please make sure the model is available or update OLLAMA_MODEL in your config")
                raise Exception(f"Model {self.config.OLLAMA_MODEL} not available")
                
        except requests.exceptions.RequestException:
            raise Exception(f"Cannot connect to Ollama at {self.config.OLLAMA_HOST}. Make sure Ollama is running.")
        except Exception as e:
            if "pulling" not in str(e):
                raise Exception(f"Error with Ollama setup: {e}")
    
    def get_product_recommendation(self, product: Product, user_query: str) -> str:
        """Get AI recommendation for a specific product"""
        try:
            self._ensure_model_available()
            
            prompt = f"""
            Analyze this product for the search query: "{user_query}"
            
            Product: {product.title}
            Price: ${product.price}
            Rating: {product.rating}/5 ({product.review_count} reviews)
            Prime: {product.prime_eligible}
            
            Provide a brief recommendation (2-3 sentences) about whether this product is a good choice and why.
            """
            
            response = self.client.chat(
                model=self.config.OLLAMA_MODEL,
                messages=[
                    {
                        'role': 'system',
                        'content': 'You are a helpful shopping assistant. Provide concise, practical product recommendations.'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                options={'temperature': 0.3}
            )
            
            return response['message']['content'].strip()
            
        except Exception as e:
            return f"Unable to get AI recommendation: {e}"