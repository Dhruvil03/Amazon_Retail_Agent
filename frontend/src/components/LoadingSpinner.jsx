import React from 'react'
import { Bot, Search, Star, ShoppingCart } from 'lucide-react'

const LoadingSpinner = () => {
  return (
    <div className="mt-8 card">
      <div className="text-center py-12">
        {/* Main Spinner */}
        <div className="relative mx-auto w-16 h-16 mb-6">
          <div className="absolute inset-0 border-4 border-amazon-200 rounded-full"></div>
          <div className="absolute inset-0 border-4 border-amazon-600 rounded-full border-t-transparent animate-spin"></div>
          <Bot className="absolute inset-0 m-auto h-6 w-6 text-amazon-600" />
        </div>

        {/* Loading Text */}
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          AI Agent is Working...
        </h3>
        <p className="text-gray-600 mb-6">
          Analyzing products for the best deals based on reviews and price
        </p>

        {/* Loading Steps */}
        <div className="space-y-3 max-w-md mx-auto">
          <LoadingStep 
            icon={<Search className="h-4 w-4" />}
            text="Searching Amazon products..."
            delay="0s"
          />
          <LoadingStep 
            icon={<Star className="h-4 w-4" />}
            text="Analyzing reviews and ratings..."
            delay="1s"
          />
          <LoadingStep 
            icon={<Bot className="h-4 w-4" />}
            text="AI ranking with Llama 3..."
            delay="2s"
          />
          <LoadingStep 
            icon={<ShoppingCart className="h-4 w-4" />}
            text="Preparing top 3 choices..."
            delay="3s"
          />
        </div>

        {/* Progress Bar */}
        <div className="mt-8 w-full bg-gray-200 rounded-full h-2">
          <div className="bg-amazon-600 h-2 rounded-full animate-pulse" style={{
            width: '100%',
            animation: 'loading-progress 4s ease-in-out infinite'
          }}></div>
        </div>
      </div>

      <style>{`
        @keyframes loading-progress {
          0% { width: 0%; }
          25% { width: 25%; }
          50% { width: 50%; }
          75% { width: 75%; }
          100% { width: 100%; }
        }
      `}</style>
    </div>
  )
}

const LoadingStep = ({ icon, text, delay }) => {
  return (
    <div 
      className="flex items-center space-x-3 text-sm text-gray-600 animate-pulse"
      style={{ animationDelay: delay }}
    >
      <div className="flex-shrink-0 w-8 h-8 bg-amazon-100 rounded-full flex items-center justify-center">
        {icon}
      </div>
      <span>{text}</span>
    </div>
  )
}

export default LoadingSpinner