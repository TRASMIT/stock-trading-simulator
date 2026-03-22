import streamlit as st
import yfinance as yf
import json
import os
from datetime import datetime

DATA_FILE = "portfolio.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {
        "balance": 100000,
        "portfolio": {},
        "transactions": []
    }

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_price(ticker):
    try:
        stock = yf.Ticker(ticker + ".NS")
        price = stock.fast_info['last_price']
        return round(price, 2)
    except:
        return None
data = load_data()

st.title("📈 Paper Trading Simulator")
st.caption("Prices delayed 15-20 minutes (Yahoo Finance)")
st.subheader(f"💰 Balance: ₹{data['balance']:,.2f}")

st.divider()
st.subheader("🔍 Buy Stock")
ticker = st.text_input("Enter stock ticker (e.g. TCS, INFY, RELIANCE)")
if ticker:
    price = get_price(ticker.upper())
    if price:
        st.write(f"current price of {ticker.upper()}: ₹{price:,.2f}")
        quantity = st.number_input("Quantity", min_value=1, step=1)
        total_cost = round(price*quantity, 2)
        st.write(f"Total cost: ₹{total_cost:,.2f}")

        if st.button("Buy"):
            if total_cost > data['balance']:
                st.error("Insufficient balance!")
            else:
                data['balance'] = round(data['balance'] - total_cost, 2)
                if ticker.upper() in data['portfolio']:
                    data['portfolio'][ticker.upper()]['quantity'] += quantity
                else:
                    data['portfolio'][ticker.upper()] = {
                        'quantity' : quantity,
                        'avg_price': price
                    }
                data['transactions'].append({
                    'type': 'BUY',
                    'ticker': ticker.upper(),
                    'price': price,
                    'quantity': quantity,
                    'total': total_cost,
                    'data': datetime.now().strftime("%Y-%m-%d %H:%M")
                })    
                save_data(data)
                st.success(f"Bought {quantity} shares of {ticker.upper()} at ₹{price}")
                st.rerun()
    else:
        st.error("Stock not found. Try adding .NS suffix or check ticker symbol.")        

st.divider()
st.subheader("📊 My Portfolio")
if data['portfolio']:
    total_invested = 0
    current_value = 0

    for ticker, info in data['portfolio'].items():
        current_price = get_price(ticker)
        if current_price:
            invested = round(info['avg_price'] * info['quantity'], 2)
            value = round(current_price *info['quantity'], 2)
            pnl = round(value - invested, 2)
            pnl_pct = round((pnl/invested)*100, 2)
            total_invested += invested
            current_value += value

            color = 'green' if pnl >= 0 else "red"
            st.write(f"**{ticker}** | Qty: {info['quantity']} | " f"Avg: ₹{current_price:,.2f} | " f"P&L: :{color}[₹{pnl:,.2f} ({pnl_pct}%)]")
            st.divider()
            total_pnl = round(current_value - total_invested, 2)
            st.write(f"**Total Invested: ₹{total_invested:,.2f}**")
            st.write(f"**Current Value: ₹{total_pnl:,.2f}**")
        else:
            st.write("No stocks in portfolio yet.")
    
st.divider()
st.subheader("💸 Sell Stock")
if data['portfolio']:
    sell_ticker = st.selectbox("Select stock to sell", list(data['portfolio'].keys()))
    owned_qty = data['portfolio'][sell_ticker]['quantity']
    st.write(f"you own {owned_qty} shares")

    sell_qty = st.number_input("Quantity to sell", min_value=1, max_value=owned_qty, step=1)
    current_price = get_price(sell_ticker)
    if current_price:
        sell_total = round(current_price*sell_qty, 2)
        st.write(f"You will receive: ₹{sell_total:,.2f}")
        if st.button("Sell"):
            data['balance'] = round(data['balance'] + sell_total, 2)
            if sell_qty == owned_qty:
                del data['portfolio'][sell_ticker]
            else:
                data['portfolio'][sell_ticker]['quantity'] -= sell_qty
            data['transactions'].append({
                'type': 'SELL',
                'ticker': sell_ticker,
                'price': current_price,
                "quantity": sell_qty,
                'total': sell_total,
                'data': datetime.now().strftime("%Y-%m-%H:%M")
            })
            save_data(data)
            st.success(f"Sold {sell_qty} shares of {sell_ticker} at ₹{current_price}")
            st.rerun()
else:
    st.write('No stocks to sell.') 

st.divider()
st.subheader("📋 Transaction History")
if data['transactions']:
    for t in reversed(data['transactions']):
        color = 'green' if t['type'] == "BUY" else "red"
        st.write(f":{color}[**{t['type']}**]{t['ticker']} | " f"Qty: {t['quantity']} | " f"price: ₹{t['price']:,.2f} | " f"Total: ₹{t['total']:,.2f} | " f"{t['data']}")
else:
    st.write("No transactions yet.")        