import React from 'react'
import { ShoppingCart, Trash2, ExternalLink, Package } from 'lucide-react'
import { removeFromCart, saveCart, loadCart } from '../services/api'

const Cart = ({ cart, onCartUpdate }) => {
  const handleRemoveItem = async (productUrl) => {
    try {
      await removeFromCart(productUrl)
      onCartUpdate()
    } catch (error) {
      console.error('Failed to remove item:', error)
    }
  }

  const handleSaveCart = async () => {
    try {
      await saveCart()
      alert('Cart saved successfully!')
    } catch (error) {
      console.error('Failed to save cart:', error)
      alert('Failed to save cart')
    }
  }

  const handleLoadCart = async () => {
    try {
      await loadCart()
      onCartUpdate()
      alert('Cart loaded successfully!')
    } catch (error) {
      console.error('Failed to load cart:', error)
      alert('Failed to load cart')
    }
  }

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(price)
  }

  const totalPrice = cart.items?.reduce((sum, item) => sum + item.subtotal, 0) || 0
  const totalItems = cart.total_items || 0

  return (
    <div className="card sticky top-8">
      <div className="flex items-center space-x-2 mb-4">
        <ShoppingCart className="h-5 w-5 text-amazon-600" />
        <h2 className="text-xl font-semibold text-gray-900">
          Shopping Cart
        </h2>
        {totalItems > 0 && (
          <span className="bg-amazon-600 text-white text-xs px-2 py-1 rounded-full">
            {totalItems}
          </span>
        )}
      </div>

      {!cart.items || cart.items.length === 0 ? (
        <div className="text-center py-8">
          <Package className="h-12 w-12 text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500">Your cart is empty</p>
          <p className="text-sm text-gray-400 mt-1">
            Search for products to get started
          </p>
        </div>
      ) : (
        <>
          {/* Cart Items */}
          <div className="space-y-4 mb-6">
            {cart.items.map((item, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4">
                <h4 className="font-medium text-gray-900 text-sm mb-2 line-clamp-2">
                  {item.title}
                </h4>
                
                <div className="flex items-center justify-between mb-3">
                  <div className="text-sm text-gray-600">
                    {formatPrice(item.price)} × {item.quantity}
                  </div>
                  <div className="font-semibold text-amazon-600">
                    {formatPrice(item.subtotal)}
                  </div>
                </div>
                
                <div className="flex space-x-2">
                  <button
                    onClick={() => handleRemoveItem(item.url)}
                    className="flex items-center space-x-1 text-red-600 hover:text-red-700 text-sm"
                  >
                    <Trash2 className="h-3 w-3" />
                    <span>Remove</span>
                  </button>
                  
                  <a
                    href={item.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center space-x-1 text-blue-600 hover:text-blue-700 text-sm"
                  >
                    <ExternalLink className="h-3 w-3" />
                    <span>View</span>
                  </a>
                </div>
              </div>
            ))}
          </div>

          {/* Cart Summary */}
          <div className="border-t border-gray-200 pt-4">
            <div className="flex justify-between items-center mb-4">
              <span className="text-lg font-semibold text-gray-900">Total:</span>
              <span className="text-2xl font-bold text-amazon-600">
                {formatPrice(totalPrice)}
              </span>
            </div>
            
            <div className="text-sm text-gray-600 mb-4">
              {totalItems} item{totalItems !== 1 ? 's' : ''} in cart
            </div>
          </div>
        </>
      )}

      {/* Cart Actions */}
      <div className="space-y-2 pt-4 border-t border-gray-200">
        <button
          onClick={handleSaveCart}
          className="btn-secondary w-full text-sm"
          disabled={!cart.items || cart.items.length === 0}
        >
          Save Cart
        </button>
        
        <button
          onClick={handleLoadCart}
          className="btn-secondary w-full text-sm"
        >
          Load Cart
        </button>
        
        {cart.items && cart.items.length > 0 && (
          <div className="mt-4">
            <button className="btn-primary w-full">
              Proceed to Amazon
            </button>
            <p className="text-xs text-gray-500 mt-2 text-center">
              You'll be redirected to Amazon to complete your purchase
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

export default Cart