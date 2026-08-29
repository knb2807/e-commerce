import os
import json
import uuid
import random
from flask import Flask, request, jsonify
import redis

app = Flask(__name__)

# Dynamically resolve infrastructure network links via CoreDNS
REDIS_HOST = os.getenv('REDIS_HOST', 'redis-service.ecommerce-prod.svc.cluster.local')
redis_client = redis.Redis(host=REDIS_HOST, port=6379, db=0)

PRODUCTS = ["CloudLaptop-X1", "DevOps-Keychron-K2", "UltraWide-Monitor-34", "Docker-Coffee-Mug"]

@app.route('/checkout', methods=['POST'])
def checkout():
    try:
        user_input = request.get_json() or {}
        order_id = str(uuid.uuid4())
        
        payload = {
            "order_id": order_id,
            "item_name": user_input.get("item_name", random.choice(PRODUCTS)),
            "quantity": int(user_input.get("quantity", random.randint(1, 3))),
            "price": float(user_input.get("price", random.choice([25.0, 99.0, 349.0, 1299.0]))),
            "status": "ORDER_PLACED"
        }
        
        # Enqueue order asynchronously
        redis_client.rpush('order_queue', json.dumps(payload))
        return jsonify({"status": "Success", "order_id": order_id}), 202
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
