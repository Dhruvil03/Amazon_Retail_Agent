from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

@dataclass
class Product:
    title: str
    price: float
    rating: float
    review_count: int
    url: str
    image_url: Optional[str] = None
    availability: str = "In Stock"
    prime_eligible: bool = False
    
    @property
    def score(self) -> float:
        """Calculate product score based on price, rating, and reviews"""
        if self.review_count < 10:
            return 0
        
        # Normalize rating (0-5 to 0-1)
        rating_score = self.rating / 5.0
        
        # Review count score (logarithmic scaling)
        import math
        review_score = min(math.log10(self.review_count) / 4, 1.0)
        
        # Combined score (weighted heavily on reviews and rating)
        return (rating_score * 0.7) + (review_score * 0.3)
    
    @property
    def value_score(self) -> float:
        """Calculate value score considering price vs quality"""
        if self.review_count < 10 or self.price <= 0:
            return 0
        
        # Quality score (rating + review credibility)
        quality_score = (self.rating / 5.0) * min(self.review_count / 100, 1.0)
        
        # Price efficiency (lower price = higher score, but cap at reasonable range)
        price_efficiency = max(0, 1 - (self.price / 1000))  # Assumes max reasonable price of $1000
        
        # Combined value score
        return (quality_score * 0.8) + (price_efficiency * 0.2)

@dataclass
class SearchCriteria:
    query: str
    max_price: Optional[float] = None
    min_rating: float = 4.0
    category: Optional[str] = None
    prime_only: bool = False
    
@dataclass
class CartItem:
    product: Product
    quantity: int = 1
    added_at: datetime = None
    
    def __post_init__(self):
        if self.added_at is None:
            self.added_at = datetime.now()