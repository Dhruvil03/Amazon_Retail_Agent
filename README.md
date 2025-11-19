# Amazon Retail AI Agent

An intelligent shopping assistant powered by **Llama 3** via **Ollama** that finds the **top 3 products** based on customer reviews and price analysis. Features both a **React web interface** and **Python CLI**.

## 🎯 Features

- **🤖 AI-Powered Analysis** - Uses Llama 3 for intelligent product ranking
- **🏆 Top 3 Results** - Shows best choices based on reviews and price value
- **⚛️ Modern Web UI** - React + Vite frontend with responsive design
- **🔍 Smart Search** - Scrapes Amazon with advanced product extraction
- **🛒 Cart Management** - Add, remove, save and load shopping cart
- **💰 Price Intelligence** - Shows products even if slightly over budget when they have great reviews
- **🚚 Prime Detection** - Identifies Prime-eligible products
- **📱 Mobile Friendly** - Works on desktop, tablet, and mobile devices

## 🚀 Quick Start

### Prerequisites
1. **Python 3.8+** with pip
2. **Node.js 18+** with npm
3. **Ollama** with Llama 3 model
4. **Google Chrome** browser

### Installation

```bash
# 1. Install Python dependencies
pip install -r requirements.txt
pip install flask flask-cors

# 2. Install frontend dependencies
cd frontend
npm install
cd ..

# 3. Setup Ollama (if not already done)
ollama serve
ollama pull llama3
```

### Running the Application

**Terminal 1 - Start Backend API:**
```bash
python api_server.py
```

**Terminal 2 - Start Frontend:**
```bash
cd frontend
npm run dev
```

**Access the Application:**
- 🌐 **Web Interface**: http://localhost:3000
- 🔧 **API Server**: http://localhost:8000

## 💻 Usage

### Web Interface
1. Open http://localhost:3000
2. Enter search query (e.g., "laptop", "wireless headphones")
3. Set maximum price (optional)
4. Click "Find Top 3 Products"
5. View AI-ranked results with detailed metrics
6. Add products to cart or view on Amazon

### Command Line Interface
```bash
# Search for products
python main.py --search "laptop" --max-price 1000

# Interactive mode
python main.py

# Show cart contents
python main.py --show-cart
```

### Python API
```python
from retail_agent import RetailAgent

agent = RetailAgent()
products = agent.search_and_add_to_cart("wireless headphones", max_price=150)

# View results
for i, product in enumerate(products, 1):
    print(f"{i}. {product.title} - ${product.price}")
```

## 🏗️ Project Structure

```
├── 🐍 Backend (Python)
│   ├── api_server.py          # Flask API server
│   ├── retail_agent.py        # Main agent logic
│   ├── scraper.py            # Amazon scraping
│   ├── ai_agent.py           # Ollama/Llama 3 integration
│   ├── models.py             # Data models
│   └── config.py             # Configuration
│
├── ⚛️ Frontend (React + Vite)
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── services/         # API client
│   │   └── App.jsx          # Main app
│   ├── package.json
│   └── vite.config.js
│
└── 📋 Configuration
    ├── requirements.txt      # Python dependencies
    └── .env.example         # Environment template
```

## 🎨 Web Interface Features

### Search Form
- Product query input with suggestions
- Price filtering with budget flexibility
- Quick search buttons for common categories
- Real-time loading animations

### Top 3 Results Display
- 🥇🥈🥉 Ranking badges with visual hierarchy
- Detailed product cards with images
- Star ratings and review counts
- Value scores and Prime eligibility
- Direct Amazon links

### Shopping Cart
- Add/remove products
- Save cart to file / Load previous cart
- Total price calculation
- Quick access to Amazon product pages

## 🔧 API Endpoints

```
POST /search              # Search for products
GET  /cart               # Get cart contents
POST /cart/add           # Add product to cart
DELETE /cart/remove      # Remove from cart
POST /cart/save          # Save cart to file
POST /cart/load          # Load cart from file
GET  /health             # Health check
```

## ⚙️ Configuration

### Environment Variables (.env)
```bash
# Ollama settings
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3

# Optional: Custom user agent
USER_AGENT=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36
```

### Search Settings (config.py)
- `MAX_RESULTS_PER_SEARCH` - Products to scrape (default: 20)
- `MIN_REVIEW_COUNT` - Minimum reviews required (default: 10)
- `MIN_RATING` - Minimum star rating (default: 4.0)

## 🛠️ Development

### Frontend Development
```bash
cd frontend
npm run dev        # Start dev server with hot reload
npm run build      # Build for production
npm run preview    # Preview production build
npm run lint       # Code linting
```

### Backend Development
```bash
python api_server.py    # Start API with debug mode
python main.py          # CLI interface for testing
```

## 🔍 Troubleshooting

### Common Issues

**Ollama Connection:**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama if needed
ollama serve
ollama pull llama3
```

**ChromeDriver Issues:**
- Automatically handled by `webdriver-manager`
- No manual installation needed
- Updates automatically with Chrome

**Port Conflicts:**
- Backend: Change port in `api_server.py` (default: 8000)
- Frontend: Change port in `vite.config.js` (default: 3000)

**Search Not Working:**
- Check Ollama is running with Llama 3
- Verify Chrome browser is installed
- Check internet connection for Amazon access

### Debug Mode
Enable detailed logging by setting debug flags in the code or checking browser console for frontend issues.

## 📊 How It Works

1. **Search**: User enters product query and optional price limit
2. **Scraping**: Selenium scrapes Amazon search results
3. **Extraction**: Parses product data (title, price, rating, reviews)
4. **Filtering**: Applies criteria with budget flexibility for great products
5. **AI Analysis**: Llama 3 analyzes and ranks products by value
6. **Results**: Displays top 3 choices with detailed metrics
7. **Action**: User can add to cart or view on Amazon

## 🎯 Key Benefits

- **🚀 Fast**: Vite for instant frontend updates
- **🎨 Beautiful**: Modern UI with Amazon-inspired design
- **📱 Responsive**: Works on all device sizes
- **🤖 Smart**: AI-powered product analysis
- **💰 Value-Focused**: Finds best price-to-quality ratio
- **🔒 Private**: All AI processing happens locally
- **⚡ Real-time**: Live search and cart updates

## 📄 License

This project is for educational purposes. Respect Amazon's robots.txt and terms of service when scraping.