from typing import List, Optional
from models import Product, SearchCriteria, CartItem
from scraper import AmazonScraper
from ai_agent import AIDecisionAgent
from config import Config
import json
from datetime import datetime

class RetailAgent:
    def __init__(self):
        self.config = Config()
        self.scraper = AmazonScraper()
        self.ai_agent = AIDecisionAgent()
        self.cart: List[CartItem] = []
        
    def search_and_add_to_cart(self, query: str, max_price: Optional[float] = None, 
                              auto_add: bool = True) -> List[Product]:
        """Search for products and return top 3 choices based on reviews and price"""
        
        # Create search criteria
        criteria = SearchCriteria(
            query=query,
            max_price=max_price,
            min_rating=self.config.MIN_RATING
        )
        
        print(f"Searching for: {query}")
        print("Focusing on top 3 choices based on reviews and price...")
        
        # Scrape products from Amazon (reduce count for faster response)
        max_products = min(10, self.config.MAX_RESULTS_PER_SEARCH)  # Limit to 10 for faster response
        products = self.scraper.search_products(query, max_products)
        
        if not products:
            print("No products found")
            return []
            
        print(f"Found {len(products)} products")
        
        # Filter products by criteria
        filtered_products = self._filter_products(products, criteria)
        print(f"Filtered to {len(filtered_products)} products")
        
        if not filtered_products:
            print("⚠️  No products meet strict criteria. Showing best available products...")
            # Fallback: show best products regardless of price
            fallback_products = []
            for product in products:
                if product.price >= 1 and product.rating >= 2.0:  # Very basic filters
                    fallback_products.append(product)
            
            if fallback_products:
                # Sort by value score and take top 3
                fallback_products.sort(key=lambda p: p.value_score, reverse=True)
                filtered_products = fallback_products[:3]
                print(f"Found {len(filtered_products)} fallback products")
            else:
                print("❌ No valid products found at all")
                return []
        
        # Sort by value score (reviews + price efficiency)
        top_products = self._get_top_3_by_value(filtered_products)
        
        # Use AI to analyze and rank the top products
        if len(top_products) > 1:
            ranked_products = self.ai_agent.analyze_products(top_products, criteria)
        else:
            ranked_products = top_products
        
        # Limit to top 3
        final_top_3 = ranked_products[:3]
        
        print(f"\n=== TOP 3 CHOICES ===")
        for i, product in enumerate(final_top_3, 1):
            print(f"{i}. {product.title}")
            print(f"   💰 Price: ${product.price:.2f}")
            
            # Show budget status
            if criteria.max_price:
                if product.price <= criteria.max_price:
                    print(f"   💚 Within budget (${criteria.max_price})")
                else:
                    over_amount = product.price - criteria.max_price
                    over_percent = (over_amount / criteria.max_price) * 100
                    print(f"   🟡 Over budget by ${over_amount:.2f} ({over_percent:.1f}%) - Great reviews justify the price")
            
            print(f"   ⭐ Rating: {product.rating}/5 ({product.review_count:,} reviews)")
            print(f"   📊 Value Score: {product.value_score:.3f}")
            print(f"   🚚 Prime: {'Yes' if product.prime_eligible else 'No'}")
            print(f"   🔗 Amazon Link: {product.url}")
            # Also show a clean version of the link
            if product.url and 'amazon.com' in product.url:
                clean_url = product.url.split('?')[0]  # Remove tracking parameters
                print(f"   📱 Direct Link: {clean_url}")
            print()
        
        # Auto-add the best choice if enabled
        if auto_add and final_top_3:
            best_choice = final_top_3[0]
            if self.ai_agent.should_add_to_cart(best_choice, criteria):
                self.add_to_cart(best_choice)
                print(f"🛒 Auto-added best choice to cart: {best_choice.title}")
        
        # Show quick links summary
        self._show_quick_links(final_top_3)
        
        return final_top_3
    
    def _show_quick_links(self, products: List[Product]):
        """Show a summary of all product links for easy access"""
        if not products:
            return
            
        print(f"\n📋 QUICK LINKS SUMMARY:")
        print("-" * 50)
        for i, product in enumerate(products, 1):
            short_title = product.title[:40] + "..." if len(product.title) > 40 else product.title
            print(f"{i}. {short_title}")
            print(f"   🔗 {product.url}")
            print()
    
    def _get_top_3_by_value(self, products: List[Product]) -> List[Product]:
        """Get top 3 products based on value score (reviews + price)"""
        # Sort by value score (descending)
        sorted_products = sorted(products, key=lambda p: p.value_score, reverse=True)
        
        # Return top 3
        return sorted_products[:3]
    
    def _filter_products(self, products: List[Product], criteria: SearchCriteria) -> List[Product]:
        """Filter products based on criteria with focus on review quality"""
        filtered = []
        
        print(f"\n🔍 FILTERING DEBUG:")
        print(f"   Max price: ${criteria.max_price if criteria.max_price else 'No limit'}")
        print(f"   Min rating: {criteria.min_rating}")
        print(f"   Min reviews: {max(5, self.config.MIN_REVIEW_COUNT // 2)}")
        
        for i, product in enumerate(products, 1):
            print(f"\n   Product {i}: {product.title[:50]}...")
            print(f"   Price: ${product.price} | Rating: {product.rating} | Reviews: {product.review_count}")
            
            # Price filter - be more flexible
            if criteria.max_price and product.price > criteria.max_price:
                # Allow products up to 50% over budget if they have great reviews
                price_tolerance = criteria.max_price * 1.5
                if product.price > price_tolerance:
                    print(f"   ❌ Filtered: Price ${product.price} > ${price_tolerance} (50% over budget)")
                    continue
                elif product.rating < 4.0 or product.review_count < 50:
                    print(f"   ❌ Filtered: Over budget ${product.price} > ${criteria.max_price} and not exceptional")
                    continue
                else:
                    print(f"   ⚠️  Over budget but exceptional: ${product.price} > ${criteria.max_price} (Rating: {product.rating}, Reviews: {product.review_count})")
                
            # Rating filter (very lenient)
            min_rating_threshold = 3.0  # Accept anything 3.0 and above
            if product.rating < min_rating_threshold:
                print(f"   ❌ Filtered: Rating {product.rating} < {min_rating_threshold}")
                continue
                
            # Review count filter (very lenient - accept products with any reviews)
            # Only filter out products with 0 reviews AND low rating
            if product.review_count == 0 and product.rating < 4.5:
                print(f"   ❌ Filtered: No reviews and rating {product.rating} < 4.5")
                continue
                
            # Price reasonability check (avoid suspiciously cheap items)
            if product.price < 1:
                print(f"   ❌ Filtered: Price too low ${product.price}")
                continue
                
            # Prime filter
            if criteria.prime_only and not product.prime_eligible:
                print(f"   ❌ Filtered: Prime required but not available")
                continue
                
            print(f"   ✅ Passed all filters")
            filtered.append(product)
            
        return filtered
    
    def add_to_cart(self, product: Product, quantity: int = 1) -> bool:
        """Add product to cart"""
        # Check if product already in cart
        for item in self.cart:
            if item.product.url == product.url:
                item.quantity += quantity
                return True
                
        # Add new item
        cart_item = CartItem(product=product, quantity=quantity)
        self.cart.append(cart_item)
        return True
    
    def remove_from_cart(self, product_url: str) -> bool:
        """Remove product from cart"""
        for i, item in enumerate(self.cart):
            if item.product.url == product_url:
                del self.cart[i]
                return True
        return False
    
    def get_cart_summary(self) -> dict:
        """Get cart summary with total price and item count"""
        total_price = sum(item.product.price * item.quantity for item in self.cart)
        total_items = sum(item.quantity for item in self.cart)
        
        return {
            'total_price': total_price,
            'total_items': total_items,
            'item_count': len(self.cart),
            'items': [
                {
                    'title': item.product.title,
                    'price': item.product.price,
                    'quantity': item.quantity,
                    'subtotal': item.product.price * item.quantity
                }
                for item in self.cart
            ]
        }
    
    def find_best_deals(self, categories: List[str]) -> List[Product]:
        """Find best deals across multiple categories"""
        all_products = []
        
        for category in categories:
            products = self.search_and_add_to_cart(category, auto_add=False)
            all_products.extend(products[:5])  # Top 5 from each category
            
        # Sort by score and return top deals
        return sorted(all_products, key=lambda p: p.score, reverse=True)[:10]
    
    def compare_products(self, product_urls: List[str]) -> List[Product]:
        """Compare specific products by their URLs"""
        # This would require individual product page scraping
        # For now, return empty list as placeholder
        return []
    
    def save_cart(self, filename: str = "cart.json"):
        """Save cart to file"""
        cart_data = {
            'saved_at': datetime.now().isoformat(),
            'items': [
                {
                    'product': {
                        'title': item.product.title,
                        'price': item.product.price,
                        'rating': item.product.rating,
                        'review_count': item.product.review_count,
                        'url': item.product.url,
                        'prime_eligible': item.product.prime_eligible
                    },
                    'quantity': item.quantity,
                    'added_at': item.added_at.isoformat()
                }
                for item in self.cart
            ]
        }
        
        with open(filename, 'w') as f:
            json.dump(cart_data, f, indent=2)
    
    def load_cart(self, filename: str = "cart.json"):
        """Load cart from file"""
        try:
            with open(filename, 'r') as f:
                cart_data = json.load(f)
                
            self.cart = []
            for item_data in cart_data['items']:
                product = Product(**item_data['product'])
                cart_item = CartItem(
                    product=product,
                    quantity=item_data['quantity'],
                    added_at=datetime.fromisoformat(item_data['added_at'])
                )
                self.cart.append(cart_item)
                
        except FileNotFoundError:
            print(f"Cart file {filename} not found")