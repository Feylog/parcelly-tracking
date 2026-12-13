import time
import redis

r = redis.Redis(host="redis", port=6379)

print("notifier worker started")
while True:
    item = r.rpop("events")
    if item:
        code, status = item.decode().split(":")
        # TODO: send real email/SMS. For now just log.
        print(f"notify customer: parcel {code} is now {status}")
    time.sleep(1)
