# Amazon Retail AI Agent - Frontend

A modern React + Vite frontend for the Amazon Retail AI Agent, powered by Llama 3 via Ollama.

## Features

🎯 **Smart Product Search** - Find top 3 products based on reviews and price
🤖 **AI-Powered Analysis** - Llama 3 analyzes and ranks products intelligently  
🛒 **Cart Management** - Add, remove, save and load shopping cart
📱 **Responsive Design** - Works on desktop, tablet, and mobile
⚡ **Fast Performance** - Built with Vite for lightning-fast development

## Quick Start

### Prerequisites
- Node.js 18+ 
- Python backend running on port 8000
- Ollama with Llama 3 model

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

### Production Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── Header.jsx       # App header with branding
│   │   ├── SearchForm.jsx   # Product search form
│   │   ├── ProductResults.jsx # Top 3 results display
│   │   ├── ProductCard.jsx  # Individual product card
│   │   ├── Cart.jsx         # Shopping cart sidebar
│   │   └── LoadingSpinner.jsx # Loading animation
│   ├── services/
│   │   └── api.js           # API client for backend
│   ├── App.jsx              # Main app component
│   ├── main.jsx             # React entry point
│   └── index.css            # Tailwind CSS styles
├── package.json
├── vite.config.js           # Vite configuration
└── tailwind.config.js       # Tailwind CSS config
```

## API Integration

The frontend communicates with the Python backend via REST API:

- `POST /api/search` - Search for products
- `GET /api/cart` - Get cart contents  
- `POST /api/cart/add` - Add product to cart
- `DELETE /api/cart/remove` - Remove from cart
- `POST /api/cart/save` - Save cart to file
- `POST /api/cart/load` - Load cart from file

## Components Overview

### SearchForm
- Product search with filters
- Quick search buttons for common categories
- Price range filtering

### ProductResults  
- Displays top 3 ranked products
- Shows ratings, reviews, prices, and value scores
- Ranking badges (🥇🥈🥉) and visual hierarchy

### ProductCard
- Detailed product information
- Star ratings and review counts
- Add to cart and view on Amazon buttons
- Value score indicators

### Cart
- Shopping cart management
- Save/load cart functionality
- Total price calculation
- Direct links to Amazon

## Styling

Built with **Tailwind CSS** for:
- Responsive design
- Amazon-inspired color scheme
- Modern UI components
- Smooth animations and transitions

## Development

```bash
# Start with hot reload
npm run dev

# Lint code
npm run lint

# Build for production
npm run build
```

## Environment Variables

Create `.env` file in frontend directory:

```env
VITE_API_URL=http://localhost:8000
```

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+