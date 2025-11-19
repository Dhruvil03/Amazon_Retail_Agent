import React, { useState } from 'react'
import SearchForm from './components/SearchForm'
import ProductResults from './components/ProductResults'
import Cart from './components/Cart'
import Header from './components/Header'
import LoadingSpinner from './components/LoadingSpinner'
import { searchProducts, getCart } from './services/api'

function App() {
  const [products, setProducts] = useState([])
  const [cart, setCart] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')

  const handleSearch = async (query, maxPrice) => {
    console.log('🚀 Starting search:', { query, maxPrice })
    setLoading(true)
    setError(null)
    setSearchQuery(query)
    
    try {
      const results = await searchProducts(query, maxPrice)
      console.log('📦 Search results received:', results)
      setProducts(results)
      
      // Refresh cart after search (in case items were auto-added)
      const updatedCart = await getCart()
      setCart(updatedCart)
    } catch (err) {
      console.error('❌ Search error:', err)
      setError(err.message || 'Failed to search products')
    } finally {
      setLoading(false)
    }
  }

  const refreshCart = async () => {
    try {
      const updatedCart = await getCart()
      setCart(updatedCart)
    } catch (err) {
      console.error('Failed to refresh cart:', err)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Search Section */}
          <div className="lg:col-span-2">
            <SearchForm onSearch={handleSearch} loading={loading} />
            
            {error && (
              <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-red-800">❌ {error}</p>
              </div>
            )}
            
            {loading && <LoadingSpinner />}
            
            {products.length > 0 && !loading && (
              <ProductResults 
                products={products} 
                searchQuery={searchQuery}
                onCartUpdate={refreshCart}
              />
            )}
          </div>
          
          {/* Cart Section */}
          <div className="lg:col-span-1">
            <Cart cart={cart} onCartUpdate={refreshCart} />
          </div>
        </div>
      </main>
    </div>
  )
}

export default App