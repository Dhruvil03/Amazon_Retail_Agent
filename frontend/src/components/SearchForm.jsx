import React, { useState } from 'react'
import { Search, DollarSign, Filter } from 'lucide-react'

const SearchForm = ({ onSearch, loading }) => {
  const [query, setQuery] = useState('')
  const [maxPrice, setMaxPrice] = useState('')
  const [showFilters, setShowFilters] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (query.trim()) {
      onSearch(query.trim(), maxPrice ? parseFloat(maxPrice) : null)
    }
  }

  const quickSearches = [
    { label: 'Laptops', query: 'laptop', price: 1000 },
    { label: 'Headphones', query: 'wireless headphones', price: 200 },
    { label: 'Smartphones', query: 'smartphone', price: 800 },
    { label: 'Tablets', query: 'tablet', price: 500 }
  ]

  return (
    <div className="card">
      <div className="flex items-center space-x-2 mb-4">
        <Search className="h-5 w-5 text-amazon-600" />
        <h2 className="text-xl font-semibold text-gray-900">
          Search Products
        </h2>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="query" className="block text-sm font-medium text-gray-700 mb-2">
            What are you looking for?
          </label>
          <input
            type="text"
            id="query"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., wireless headphones, laptop, smartphone..."
            className="input-field"
            required
          />
        </div>

        <div className="flex items-center space-x-2">
          <button
            type="button"
            onClick={() => setShowFilters(!showFilters)}
            className="btn-secondary flex items-center space-x-1"
          >
            <Filter className="h-4 w-4" />
            <span>Filters</span>
          </button>
        </div>

        {showFilters && (
          <div className="bg-gray-50 p-4 rounded-lg space-y-3">
            <div>
              <label htmlFor="maxPrice" className="block text-sm font-medium text-gray-700 mb-1">
                Maximum Price
              </label>
              <div className="relative">
                <DollarSign className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="number"
                  id="maxPrice"
                  value={maxPrice}
                  onChange={(e) => setMaxPrice(e.target.value)}
                  placeholder="500"
                  className="input-field pl-10"
                  min="1"
                  step="0.01"
                />
              </div>
            </div>
          </div>
        )}

        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="btn-primary w-full flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              <span>Searching...</span>
            </>
          ) : (
            <>
              <Search className="h-4 w-4" />
              <span>Find Top 3 Products</span>
            </>
          )}
        </button>
      </form>

      {/* Quick Search Buttons */}
      <div className="mt-6">
        <p className="text-sm font-medium text-gray-700 mb-3">Quick Searches:</p>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          {quickSearches.map((item) => (
            <button
              key={item.label}
              onClick={() => {
                setQuery(item.query)
                setMaxPrice(item.price.toString())
                onSearch(item.query, item.price)
              }}
              disabled={loading}
              className="btn-secondary text-xs py-2 px-3 disabled:opacity-50"
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

export default SearchForm