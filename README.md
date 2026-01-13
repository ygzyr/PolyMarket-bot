# 🦅 Polymarket Trading Bot

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.0+-green.svg)
![React](https://img.shields.io/badge/react-18+-61dafb.svg)

**Polymarket Trading Bot** is an automated trading bot featuring a modern web interface, utilizing a "Mean Reversion" strategy for the Polymarket prediction platform.

This project provides a sleek React-based dashboard to manage the bot, monitor profit/loss in real-time, and adjust strategy parameters on the fly.

![Polymarket Bot UI](demo_dashboard.png)

## 🚀 Features

- **Modern Dashboard**: Clean, responsive UI built with React & TailwindCSS (fully localized in Turkish, easily adaptable).
- **Automated Trading**: Executes buy/sell orders based on configurable entry/exit prices.
- **Risk Management**:
  - Stop Loss Protection
  - Daily Max Loss Limit
  - Max Bet Amount Limit
- **Real-time Monitoring**: Live updates for balance, active positions, and market price.
- **Kill Switch**: Emergency stop button to immediately cease all operations and close positions.
- **Demo Mode**: Built-in demonstration mode with realistic mock data generation (Price, Trades, Logs) to test the UI capabilities without risking funds.
- **Easy Setup**: Single command deployment for both Python backend and React frontend.

## 🛠 Tech Stack

- **Backend**: Python 3.9+, Flask
- **Frontend**: React, Vite, TailwindCSS
- **Bot Logic**: Thread-safe architecture with WebSocket/Polling integration
- **API**: Polymarket CLOB Client

## ⚙️ Installation

### Prerequisites
- Python 3.9 or higher
- Node.js (Optional, only if you want to rebuild the frontend)

### Steps

1. **Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/polymarket-bot.git
   cd polymarket-bot
   ```

2. **Create a Virtual Environment (Recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Mac/Linux
   # venv\Scripts\activate  # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Build Frontend** (Required for UI)
   ```bash
   cd frontend
   npm install
   npm run build
   cd ..
   ```

5. **Configuration**
   Copy the example environment file and fill in your details:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your Polymarket credentials:
   ```env
   POLYMARKET_PRIVATE_KEY=your_private_key_here
   MARKET_ID=your_market_id_here
   FLASK_PORT=5000
   ```

## ▶️ Usage

You can start both the bot and the dashboard with a single command:

```bash
python run.py
```

Open your browser and navigate to **http://localhost:5000** to access the control panel.

### 🎮 Demo Mode
To test the dashboard with simulated data:
1. Start the bot normally.
2. Send a POST request to trigger demo data:
   ```bash
   curl -X POST http://localhost:5000/api/demo
   ```
3. The dashboard will populate with sample price history, trades, and logs.

## 📁 Project Structure

```
polymarket-bot/
├── bot/                # Python trading bot source code
│   ├── engine.py       # Core bot logic
│   ├── config.py       # Configuration management
│   └── ...
├── frontend/           # React frontend code (Vite)
│   ├── src/            # Source files
│   └── dist/           # Compiled production build
├── ui/                 # Flask web server
│   └── app.py          # API and static file server
├── run.py              # Entry point script
└── requirements.txt    # Python dependencies
```

## ⚠️ Disclaimer

This software trades with **REAL MONEY**. It is provided "AS IS", without warranty of any kind. The developer is not responsible for any financial losses incurred. It is strongly recommended to test with small amounts or in a simulated environment before deploying with significant capital.

---

## 👤 Author

**Yusuf Yağız**
- GitHub: [@yusufyagiz](https://github.com/yusufyagiz)

---
**License**: MIT