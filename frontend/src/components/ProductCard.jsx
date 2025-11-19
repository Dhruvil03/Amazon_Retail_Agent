import React, { useState } from 'react'
import { Star, ShoppingCart, ExternalLink, Award, Users, Truck } from 'lucide-react'
import { addToCart } from '../services/api'

const ProductCard = ({ product, rank, onCartUpdate }) => {
  const [adding, setAdding] = useState(false)

  const handleAddToCart = async () => {
    setAdding(true)
    try {
      await addToCart(product.url)
      onCartUpdate()
    } catch (error) {
      console.error('Failed to add to cart:', error)
    } finally {
      setAdding(false)
    }
  }

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(price)
  }

  const formatReviews = (count) => {
    if (count >= 1000) {
      return `${(count / 1000).toFixed(1)}k`
    }
    return count.toLocaleString()
  }

  const getValueScoreColor = (score) => {
    if (score >= 0.8) return 'text-green-600 bg-green-100'
    if (score >= 0.6) return 'text-yellow-600 bg-yellow-100'
    return 'text-red-600 bg-red-100'
  }

  const getRatingStars = (rating) => {
    const stars = []
    const fullStars = Math.floor(rating)
    const hasHalfStar = rating % 1 >= 0.5

    for (let i = 0; i < fullStars; i++) {
      stars.push(<Star key={i} className="h-4 w-4 fill-yellow-400 text-yellow-400" />)
    }
    
    if (hasHalfStar) {
      stars.push(<Star key="half" className="h-4 w-4 fill-yellow-200 text-yellow-400" />)
    }
    
    const emptyStars = 5 - Math.ceil(rating)
    for (let i = 0; i < emptyStars; i++) {
      stars.push(<Star key={`empty-${i}`} className="h-4 w-4 text-gray-300" />)
    }
    
    return stars
  }

  return (
    <div className="bg-white rounded-lg p-6 shadow-sm">
      <div className="flex flex-col lg:flex-row lg:space-x-6">
        {/* Product Image */}
        <div className="flex-shrink-0 mb-4 lg:mb-0">
          {product.image_url ? (
            <div className="relative">
              <img
                src={product.image_url}
                alt={product.title}
                className="w-full lg:w-48 h-48 object-contain rounded-lg bg-gray-50 border border-gray-200"
                onError={(e) => {
                  e.target.src = 'https://via.placeholder.com/200x200/f3f4f6/9ca3af?text=No+Image'
                }}
              />
              {/* Rank Badge on Image */}
              <div className="absolute -top-2 -right-2 bg-amazon-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold text-sm shadow-lg">
                #{rank}
              </div>
            </div>
          ) : (
            <div className="w-full lg:w-48 h-48 bg-gradient-to-br from-gray-100 to-gray-200 rounded-lg flex flex-col items-center justify-center border border-gray-200">
              <div className="text-4xl mb-2">📦</div>
              <span className="text-gray-500 text-sm">Product Image</span>
              <div className="absolute -top-2 -right-2 bg-amazon-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold text-sm shadow-lg">
                #{rank}
              </div>
            </div>
          )}
        </div>

        {/* Product Details */}
        <div className="flex-1">
          <div className="mb-3">
            <h3 className="text-lg font-semibold text-gray-900 mb-1 leading-tight">
              {product.title}
            </h3>
            <div className="flex items-center space-x-2 text-sm text-gray-500">
              <span className="bg-gray-100 px-2 py-1 rounded">
                Rank #{rank}
              </span>
              {product.availability && (
                <span className="text-green-600 font-medium">
                  {product.availability}
                </span>
              )}
            </div>
          </div>

          {/* Price and Rating Row */}
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-4">
            <div className="mb-2 sm:mb-0">
              <div className="flex items-baseline space-x-2">
                <span className="text-3xl font-bold text-amazon-600">
                  {formatPrice(product.price)}
                </span>
                <span className="text-sm text-gray-500 bg-green-50 px-2 py-1 rounded">
                  Great Value
                </span>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <div className="flex items-center space-x-1">
                {getRatingStars(product.rating)}
              </div>
              <span className="font-medium text-gray-900">
                {product.rating.toFixed(1)}
              </span>
              <span className="text-gray-500">
                ({formatReviews(product.review_count)} reviews)
              </span>
            </div>
          </div>

          {/* Metrics Row */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4">
            <div className="flex items-center space-x-2">
              <Award className="h-4 w-4 text-purple-600" />
              <div>
                <p className="text-xs text-gray-500">Value Score</p>
                <p className={`text-sm font-medium px-2 py-1 rounded ${getValueScoreColor(product.value_score || 0)}`}>
                  {(product.value_score || 0).toFixed(3)}
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Users className="h-4 w-4 text-blue-600" />
              <div>
                <p className="text-xs text-gray-500">Reviews</p>
                <p className="text-sm font-medium">{formatReviews(product.review_count)}</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Truck className="h-4 w-4 text-green-600" />
              <div>
                <p className="text-xs text-gray-500">Prime</p>
                <p className="text-sm font-medium">
                  {product.prime_eligible ? '✅ Yes' : '❌ No'}
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <span className="text-2xl">{rank === 1 ? '🏆' : rank === 2 ? '🥈' : '🥉'}</span>
              <div>
                <p className="text-xs text-gray-500">Rank</p>
                <p className="text-sm font-medium">#{rank}</p>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col sm:flex-row space-y-2 sm:space-y-0 sm:space-x-3">
            <button
              onClick={handleAddToCart}
              disabled={adding}
              className="btn-primary flex items-center justify-center space-x-2 flex-1 disabled:opacity-50"
            >
              {adding ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Adding...</span>
                </>
              ) : (
                <>
                  <ShoppingCart className="h-4 w-4" />
                  <span>Add to Cart</span>
                </>
              )}
            </button>
            
            <a
              href={product.url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn-secondary flex items-center justify-center space-x-2 flex-1"
            >
              <ExternalLink className="h-4 w-4" />
              <span>View on Amazon</span>
            </a>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ProductCard