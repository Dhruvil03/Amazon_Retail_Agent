#!/usr/bin/env python3

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import asyncio
import traceback
import json
from datetime import datetime

from retail_agent import RetailAgent
from models import SearchCriteria

# Initialize FastAPI app
app = FastAPI(
    title="Amazon Retail AI Agent API",
    description="AI-powered shopping assistant using Llama 3 for intelligent product analysis",
    version="2.0.0",
    docs_url="/docs",  # Swagger UI at /docs
    redoc_url="/redoc"  # ReDoc at /redoc
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the retail agent
agent = RetailAgent()

# Pydantic models for request/response validation
class SearchRequest(BaseModel):
    query: str
    max_price: Optional[float] = None
    prime_only: Optional[bool] = False

class ProductResponse(BaseModel):
    title: str
    price: float
    rating: float
    review_count: int
    url: str
    image_url: Optional[str] = None
    prime_eligible: bool
    value_score: float
    rank: int
    availability: str = "In Stock"

class SearchResponse(BaseModel):
    success: bool
    products: List[ProductResponse]
    count: int
    query: str
    max_price: Optional[float] = None
    processing_time: Optional[float] = None

class CartItem(BaseModel):
    title: str
    price: float
    quantity: int
    subtotal: float
    url: str

class CartResponse(BaseModel):
    items: List[CartItem]
    total_price: float
    total_items: int
    item_count: int

class AddToCartRequest(BaseModel):
    product_url: str
    quantity: int = 1

class RemoveFromCartRequest(BaseModel):
    product_url: str

class SaveCartRequest(BaseModel):
    filename: str = "cart.json"

class LoadCartRequest(BaseModel):
    filename: str = "cart.json"

class RecommendationRequest(BaseModel):
    product_url: str
    query: str = ""

# API Endpoints

@app.get("/", summary="API Root")
async def root():
    """Welcome message and API information"""
    return {
        "message": "Amazon Retail AI Agent API",
        "version": "2.0.0",
        "powered_by": "FastAPI + Llama 3",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health", summary="Health Check")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Amazon Retail AI Agent API is running",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/search", response_model=SearchResponse, summary="Search Products")
async def search_products(request: SearchRequest):
    """
    Search for products on Amazon and return top 3 AI-ranked results
    
    - **query**: Product search term (e.g., "laptop", "wireless headphones")
    - **max_price**: Optional maximum price filter
    - **prime_only**: Filter for Prime-eligible products only
    """
    start_time = asyncio.get_event_loop().time()
    
    try:
        print(f"🔍 API: Searching for '{request.query}' with max price: {request.max_price}")
        
        # Run the search in a thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        products = await loop.run_in_executor(
            None,
            lambda: agent.search_and_add_to_cart(
                query=request.query,
                max_price=request.max_price,
                auto_add=False
            )
        )
        
        # Convert products to response format
        products_data = []
        for i, product in enumerate(products, 1):
            products_data.append(ProductResponse(
                title=product.title,
                price=float(product.price),
                rating=float(product.rating),
                review_count=int(product.review_count),
                url=product.url,
                image_url=product.image_url,
                prime_eligible=bool(product.prime_eligible),
                value_score=float(product.value_score),
                rank=i,
                availability=getattr(product, 'availability', 'In Stock')
            ))
        
        processing_time = asyncio.get_event_loop().time() - start_time
        
        print(f"✅ API: Returning {len(products_data)} products (took {processing_time:.2f}s)")
        
        return SearchResponse(
            success=True,
            products=products_data,
            count=len(products_data),
            query=request.query,
            max_price=request.max_price,
            processing_time=processing_time
        )
        
    except Exception as e:
        print(f"❌ Search error: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )

@app.get("/cart", response_model=CartResponse, summary="Get Cart Contents")
async def get_cart():
    """Get current shopping cart contents"""
    try:
        cart_summary = agent.get_cart_summary()
        
        cart_items = []
        for item in cart_summary.get('items', []):
            cart_items.append(CartItem(
                title=item['title'],
                price=item['price'],
                quantity=item['quantity'],
                subtotal=item['subtotal'],
                url=item.get('url', '')
            ))
        
        return CartResponse(
            items=cart_items,
            total_price=cart_summary.get('total_price', 0),
            total_items=cart_summary.get('total_items', 0),
            item_count=cart_summary.get('item_count', 0)
        )
        
    except Exception as e:
        print(f"❌ Get cart error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/cart/add", summary="Add Product to Cart")
async def add_to_cart(request: AddToCartRequest):
    """Add a product to the shopping cart"""
    try:
        # Create a minimal product for cart (simplified approach)
        from models import Product
        
        dummy_product = Product(
            title="Product from search",
            price=0.0,
            rating=0.0,
            review_count=0,
            url=request.product_url
        )
        
        success = agent.add_to_cart(dummy_product, request.quantity)
        
        return {
            "success": success,
            "message": f"Added {request.quantity} item(s) to cart"
        }
        
    except Exception as e:
        print(f"❌ Add to cart error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/cart/remove", summary="Remove Product from Cart")
async def remove_from_cart(request: RemoveFromCartRequest):
    """Remove a product from the shopping cart"""
    try:
        success = agent.remove_from_cart(request.product_url)
        
        return {
            "success": success,
            "message": "Product removed from cart" if success else "Product not found in cart"
        }
        
    except Exception as e:
        print(f"❌ Remove from cart error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/cart/save", summary="Save Cart to File")
async def save_cart(request: SaveCartRequest):
    """Save the current cart to a JSON file"""
    try:
        agent.save_cart(request.filename)
        
        return {
            "success": True,
            "message": f"Cart saved to {request.filename}"
        }
        
    except Exception as e:
        print(f"❌ Save cart error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/cart/load", summary="Load Cart from File")
async def load_cart(request: LoadCartRequest):
    """Load cart from a JSON file"""
    try:
        agent.load_cart(request.filename)
        
        return {
            "success": True,
            "message": f"Cart loaded from {request.filename}"
        }
        
    except Exception as e:
        print(f"❌ Load cart error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recommend", summary="Get AI Product Recommendation")
async def get_recommendation(request: RecommendationRequest):
    """Get AI-powered recommendation for a specific product"""
    try:
        # This would need to be implemented with actual product data
        recommendation = "AI recommendation feature - coming soon with FastAPI!"
        
        return {
            "success": True,
            "recommendation": recommendation,
            "product_url": request.product_url,
            "query": request.query
        }
        
    except Exception as e:
        print(f"❌ Recommendation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats", summary="API Statistics")
async def get_stats():
    """Get API usage statistics"""
    return {
        "api_version": "2.0.0",
        "framework": "FastAPI",
        "ai_model": "Llama 3 via Ollama",
        "features": [
            "Async product search",
            "AI-powered ranking",
            "Shopping cart management",
            "Automatic API documentation",
            "Request validation",
            "Error handling"
        ],
        "endpoints": {
            "search": "/search",
            "cart": "/cart",
            "docs": "/docs",
            "health": "/health"
        }
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "error": "Endpoint not found",
            "message": "Check /docs for available endpoints",
            "available_endpoints": ["/search", "/cart", "/health", "/docs"]
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "Something went wrong processing your request"
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Amazon Retail AI Agent FastAPI Server...")
    print("📡 Frontend will be available at: http://localhost:3000")
    print("🔧 API server running at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("📖 Alternative docs: http://localhost:8000/redoc")
    print("🤖 Make sure Ollama is running with Llama 3 model")
    
    uvicorn.run(
        "fastapi_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )