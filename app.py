from flask import Flask, jsonify, request, send_from_directory
from recommender import HybridRecommender
import os

app = Flask(__name__, static_folder='templates')
recommender = HybridRecommender()

@app.route('/')
def index():
    return send_from_directory('templates', 'index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user_id = data.get('username')
    # Simple mock login
    return jsonify({'status': 'success', 'user_id': user_id})

@app.route('/api/demo_users', methods=['GET'])
def get_demo_users():
    return jsonify([
        {'id': 'Alice', 'description': 'Loves Electronics'},
        {'id': 'Bob', 'description': 'Fitness Enthusiast'},
        {'id': 'Charlie', 'description': 'New User (Cold Start)'}
    ])

@app.route('/api/products', methods=['GET'])
def get_products():
    return jsonify(recommender.products)

@app.route('/api/track', methods=['POST'])
def track_event():
    data = request.json
    user_id = data.get('user_id')
    event_type = data.get('event_type') # view, wishlist, interest
    product_id = data.get('product_id')
    interest = data.get('interest')
    
    recommender.track_event(user_id, event_type, product_id, interest)
    return jsonify({'status': 'tracked'})

@app.route('/api/recommend', methods=['POST'])
def get_recommendations():
    data = request.json
    user_id = data.get('user_id')
    limit = data.get('limit', 5)
    
    recs = recommender.recommend(user_id, limit)
    return jsonify(recs)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
