import axios from 'axios'

const API_BASE_URL = '/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 1800000, // 30 minutes for search operations (Amazon scraping can be very slow)
})

// Search for products
export const searchProducts = async (query, maxPrice = null) => {
  try {
    const params = { query }
    if (maxPrice) {
      params.max_price = maxPrice
    }
    
    console.log('🔍 Sending search request:', params)
    const response = await api.post('/search', params)
    console.log('✅ Search response:', response.data)
    
    const products = response.data.products || []
    console.log(`📦 Received ${products.length} products`)
    
    return products
  } catch (error) {
    console.error('❌ Search API error:', error)
    console.error('Error details:', error.response?.data)
    throw new Error(error.response?.data?.error || 'Failed to search products')
  }
}

// Get cart contents
export const getCart = async () => {
  try {
    const response = await api.get('/cart')
    return response.data || { items: [], total_price: 0, total_items: 0 }
  } catch (error) {
    console.error('Get cart API error:', error)
    return { items: [], total_price: 0, total_items: 0 }
  }
}

// Add product to cart
export const addToCart = async (productUrl, quantity = 1) => {
  try {
    const response = await api.post('/cart/add', {
      product_url: productUrl,
      quantity
    })
    return response.data
  } catch (error) {
    console.error('Add to cart API error:', error)
    throw new Error(error.response?.data?.error || 'Failed to add to cart')
  }
}

// Remove product from cart
export const removeFromCart = async (productUrl) => {
  try {
    const response = await api.delete('/cart/remove', {
      data: { product_url: productUrl }
    })
    return response.data
  } catch (error) {
    console.error('Remove from cart API error:', error)
    throw new Error(error.response?.data?.error || 'Failed to remove from cart')
  }
}

// Save cart to file
export const saveCart = async (filename = 'cart.json') => {
  try {
    const response = await api.post('/cart/save', { filename })
    return response.data
  } catch (error) {
    console.error('Save cart API error:', error)
    throw new Error(error.response?.data?.error || 'Failed to save cart')
  }
}

// Load cart from file
export const loadCart = async (filename = 'cart.json') => {
  try {
    const response = await api.post('/cart/load', { filename })
    return response.data
  } catch (error) {
    console.error('Load cart API error:', error)
    throw new Error(error.response?.data?.error || 'Failed to load cart')
  }
}

// Get product recommendation
export const getRecommendation = async (productUrl, query) => {
  try {
    const response = await api.post('/recommend', {
      product_url: productUrl,
      query
    })
    return response.data.recommendation
  } catch (error) {
    console.error('Recommendation API error:', error)
    throw new Error(error.response?.data?.error || 'Failed to get recommendation')
  }
}

export default api