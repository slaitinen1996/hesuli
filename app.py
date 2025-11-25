from flask import Flask, render_template, jsonify, request
import yfinance as yf
import random
from datetime import datetime, timedelta

app = Flask(__name__)

# -----------------------------
# Load tickers from text file
# -----------------------------
def load_tickers_from_file(filename="tickers.txt"):
    with open(filename, "r") as f:
        tickers = [line.strip() for line in f if line.strip()]
    return tickers

# -----------------------------
# Calculate return over a period
# -----------------------------
def calculate_return(ticker, years):
    try:
        end_date = datetime.today()
        start_date = end_date - timedelta(days=365 * years)
        
        hist = yf.Ticker(ticker).history(start=start_date.strftime("%Y-%m-%d"), end=end_date.strftime("%Y-%m-%d"))
        
        if hist.empty:
            return None
        
        start_price = hist["Close"].iloc[0]
        end_price = hist["Close"].iloc[-1]
        
        return round(((end_price - start_price) / start_price) * 100, 2)
    except:
        return None

# -----------------------------
# Fetch key info + returns
# -----------------------------
def fetch_key_info(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        row = {
            "ticker": ticker, #shortName
            "shortName": info.get("shortName"),
            "sector": info.get("sector"),
            "currentPrice": info.get("currentPrice"),
            "marketCap": info.get("marketCap"),
            #"trailingPE": info.get("trailingPE"),
            "forwardPE": info.get("forwardPE"),
            "dividendYield": info.get("dividendYield")/100,
            #"fiftyTwoWeekHigh": info.get("fiftyTwoWeekHigh"),
            #"fiftyTwoWeekLow": info.get("fiftyTwoWeekLow"),
            "profitMargins": info.get("profitMargins"),
            "priceToBook": info.get("priceToBook"),
            "returnOnEquity": info.get("returnOnEquity"),
            "earningsGrowth": info.get("earningsGrowth"),
            "revenueGrowth": info.get("revenueGrowth"),
            "ebitdaMargins": info.get("ebitdaMargins"),
            "priceToBook": info.get("priceToBook"),
            "priceToBook": info.get("priceToBook"),
            "return12M": calculate_return(ticker, 1),
            "return3Y": calculate_return(ticker, 3),
            "return5Y": calculate_return(ticker, 5)
        }
        
        return row
    except Exception as e:
        print(f"Failed to fetch {ticker}: {e}")
        return None

# -----------------------------
# Generate game data
# -----------------------------
def generate_game_data():
    tickers_list = load_tickers_from_file()
    
    # Select random correct ticker
    correct_ticker = random.choice(tickers_list)
    
    # Get data for correct ticker
    stock_data = fetch_key_info(correct_ticker)
    
    if not stock_data:
        return None
    
    # Select 3 other random tickers for wrong answers
    other_tickers = [t for t in tickers_list if t != correct_ticker]
    wrong_tickers = random.sample(other_tickers, min(3, len(other_tickers)))
    
    # Create choices list and shuffle
    choices = [correct_ticker] + wrong_tickers
    random.shuffle(choices)
    
    return {
        "stockData": stock_data,
        "choices": choices,
        "correctAnswer": correct_ticker
    }

# -----------------------------
# Routes
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/new-question', methods=['GET'])
def new_question():
    game_data = generate_game_data()
    if game_data:
        # Remove correct answer from response (client shouldn't know)
        response_data = {
            "stockData": game_data["stockData"],
            "choices": game_data["choices"]
        }
        # Store correct answer in session or return encrypted - for simplicity, we'll validate on client
        # In production, you'd want to store this server-side
        return jsonify(response_data)
    else:
        return jsonify({"error": "Failed to fetch stock data"}), 500

@app.route('/api/check-answer', methods=['POST'])
def check_answer():
    data = request.json
    selected = data.get('selected')
    
    # Re-fetch to verify (in production, use session storage)
    # For this simple version, we'll just return success
    # You should implement proper answer verification with sessions
    
    return jsonify({"correct": True, "ticker": selected})

if __name__ == '__main__':
    app.run(debug=True)