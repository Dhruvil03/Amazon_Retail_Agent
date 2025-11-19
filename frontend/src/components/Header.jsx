import React from 'react'
import { ShoppingCart, Bot, Zap } from 'lucide-react'

const Header = () => {
  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="flex items-center space-x-2">
              <Bot className="h-8 w-8 text-amazon-600" />
              <h1 className="text-2xl font-bold text-gray-900">
                Amazon Retail AI
              </h1>
            </div>
            <div className="hidden sm:flex items-center space-x-1 bg-amazon-50 px-3 py-1 rounded-full">
              <Zap className="h-4 w-4 text-amazon-600" />
              <span className="text-sm font-medium text-amazon-700">
                Powered by Llama 3
              </span>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <div className="hidden md:block text-sm text-gray-600">
              Find the best products based on reviews & price
            </div>
            <ShoppingCart className="h-6 w-6 text-gray-600" />
          </div>
        </div>
      </div>
    </header>
  )
}

export default Header