import requests
from flask import Flask, jsonify, request
from datetime import datetime
import pytz

app = Flask(__name__)

# Alpha Vantage API key (replace with your actual key)
ALPHA_VANTAGE_API_KEY = 'API KEY'


# Function to convert UTC datetime to Ireland Time (IST/GMT)
def convert_utc_to_ireland(utc_time_str):
    # Parse the string to a datetime object in UTC
    utc_time = datetime.strptime(utc_time_str, "%Y-%m-%d %H:%M:%S")
    utc_time = pytz.utc.localize(utc_time)

    # Convert to Ireland Time (IST/GMT)
    ireland = pytz.timezone('Europe/Dublin')
    ireland_time = utc_time.astimezone(ireland)

    # Return the time as a string in the format you want
    return ireland_time.strftime("%Y-%m-%d %H:%M:%S")


# Endpoint to get intraday data for a stock
@app.route('/intraday', methods=['GET'])
def get_intraday_data():
    # Get the stock symbol from query parameters
    symbol = request.args.get('symbol')

    if not symbol:
        return jsonify({"error": "Missing 'symbol' query parameter"}), 400

    # Alpha Vantage URL
    url = f"https://www.alphavantage.co/query"

    # Request parameters
    params = {
        'function': 'TIME_SERIES_INTRADAY',
        'symbol': symbol,
        'interval': '5min',
        'apikey': ALPHA_VANTAGE_API_KEY
    }

    # Make a request to Alpha Vantage
    response = requests.get(url, params=params)

    if response.status_code != 200:
        return jsonify({"error": "Error fetching data from Alpha Vantage"}), 500

    # Return the response data
    data = response.json()

    # Check if the API returned an error message
    if "Error Message" in data:
        return jsonify({"error": data["Error Message"]}), 400

    # Extract the time series (5min interval data)
    time_series = data.get("Time Series (5min)", {})
    if not time_series:
        return jsonify({"error": "No data found for symbol"}), 404

    # Transform the data into a key-value pair with datetime (converted to Ireland time) and close price
    transformed_data = {
        convert_utc_to_ireland(datetime): float(info["4. close"])
        for datetime, info in time_series.items()
    }

    return jsonify(transformed_data)


# Run the Flask app
if __name__ == '__main__':
    app.run(debug=True)
