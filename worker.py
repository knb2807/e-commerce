import os
import time
import json
import redis
import boto3
from botocore.exceptions import NoCredentialsError

REDIS_HOST = os.getenv('REDIS_HOST', 'redis-service.ecommerce-prod.svc.cluster.local')
S3_BUCKET = os.getenv('AWS_S3_BUCKET', 'my-company-ecommerce-lake')
redis_client = redis.Redis(host=REDIS_HOST, port=6379, db=0)

# The S3 client automatically picks up IAM Role or Secret environment injections
s3_client = boto3.client('s3')

print("Cloud-integrated inventory worker daemon running...", flush=True)

while True:
    try:
        # Block until an order arrives
        _, raw_message = redis_client.blpop('order_queue', timeout=5)
        if raw_message:
            order = json.loads(raw_message.decode('utf-8'))
            
            # Transaction calculations
            order['status'] = 'PROCESSED_SUCCESS'
            order['revenue'] = order['quantity'] * order['price']
            
            # Format object tracking details
            s3_key = f"orders/year=2026/month=08/{order['order_id']}.json"
            
            try:
                s3_client.put_object(
                    Bucket=S3_BUCKET,
                    Key=s3_key,
                    Body=json.dumps(order),
                    ContentType='application/json'
                )
                print(f"Successfully archived transaction {order['order_id']} to S3 Lake.", flush=True)
            except NoCredentialsError:
                print("CRITICAL: AWS cloud credentials missing or rejected.", flush=True)
            except Exception as s3_err:
                print(f"S3 Storage Failure: {str(s3_err)}", flush=True)
                
    except TypeError:
        continue
    except Exception as e:
        print(f"Worker Runtime Exception: {str(e)}", flush=True)
        time.sleep(2)
