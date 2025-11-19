import React from 'react'
import ProductCard from './ProductCard'
import { Trophy, Star, DollarSign } from 'lucide-react'

const ProductResults = ({ products, searchQuery, onCartUpdate }) => {
  if (!products || products.length === 0) {
    return null
  }

  const getRankIcon = (index) => {
    const icons = ['🥇', '🥈', '🥉']
    return icons[index] || '🏆'
  }

  const getRankColor = (index) => {
    const colors = [
      'border-yellow-400 bg-yellow-50',
      'border-gray-400 bg-gray-50', 
      'border-amber-600 bg-amber-50'
    ]
    return colors[index] || 'border-blue-400 bg-blue-50'
  }

  return (
    <div className="mt-8">
      <div className="flex items-center space-x-2 mb-6">
        <Trophy className="h-6 w-6 text-amazon-600" />
        <h2 className="text-2xl font-bold text-gray-900">
          Top 3 Choices for "{searchQuery}"
        </h2>
      </div>
      
      <p className="text-gray-600 mb-6">
        Based on customer reviews, ratings, and price value analysis
      </p>

      <div className="space-y-6">
        {products.map((product, index) => (
          <div
            key={product.url || index}
            className={`relative border-2 rounded-xl p-1 ${getRankColor(index)} hover:shadow-lg transition-shadow duration-200`}
          >
            {/* Rank Badge */}
            <div className="absolute -top-3 -left-3 bg-white rounded-full p-2 shadow-lg border-2 border-gray-200 z-10">
              <span className="text-2xl">{getRankIcon(index)}</span>
            </div>
            
            {/* Value Score Badge */}
            <div className="absolute top-4 right-4 bg-purple-600 text-white rounded-lg px-2 py-1 text-xs font-bold z-10">
              Score: {(product.value_score || 0).toFixed(3)}
            </div>

            <ProductCard 
              product={product} 
              rank={index + 1}
              onCartUpdate={onCartUpdate}
            />
          </div>
        ))}
      </div>

      {/* Summary Stats */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <Star className="h-5 w-5 text-green-600" />
            <span className="font-medium text-green-800">Best Rating</span>
          </div>
          <p className="text-2xl font-bold text-green-900 mt-1">
            {Math.max(...products.map(p => p.rating)).toFixed(1)}/5
          </p>
        </div>
        
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <DollarSign className="h-5 w-5 text-blue-600" />
            <span className="font-medium text-blue-800">Best Price</span>
          </div>
          <p className="text-2xl font-bold text-blue-900 mt-1">
            ${Math.min(...products.map(p => p.price)).toFixed(2)}
          </p>
        </div>
        
        <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <Trophy className="h-5 w-5 text-purple-600" />
            <span className="font-medium text-purple-800">Best Value</span>
          </div>
          <p className="text-2xl font-bold text-purple-900 mt-1">
            {Math.max(...products.map(p => p.value_score || 0)).toFixed(3)}
          </p>
        </div>
      </div>
    </div>
  )
}

export default ProductResults