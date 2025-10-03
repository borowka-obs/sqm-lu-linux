import requests
import os
import sys

try:
    INFLUX_TOKEN=os.environ["INFLUX_TOKEN"]
except KeyError:
    print("INFLUX_TOKEN is not set. Please set it to point out to your InfluxDB secret token.")
    sys.exit(1)

INFLUX_ORG = os.environ.get("INFLUX_ORG", "borowka")
INFLUX_BUCKET = os.environ.get("INFLUX_BUCKET", "borowka")
INFLUX_URL = os.environ.get("INFLUX_URL", "https://eu-central-1-1.aws.cloud2.influxdata.com/api/v2/write")

# url = "https://eu-central-1-1.aws.cloud2.influxdata.com/api/v2/write?org=borowka&bucket=borowka&precision=ns"
url = f"{INFLUX_URL}?org={INFLUX_ORG}&bucket={INFLUX_BUCKET}&precision=ns"

headers = {
    "Authorization": "Token " + INFLUX_TOKEN,
    "Content-Type": "text/plain; charset=utf-8",
    "Accept": "application/json"
}

# Expected data format: Influx line protocol. For example:
# sqm temperature=21.5,magnitude=16.54

data = ""
for line in sys.stdin:
    data = data + line

response = requests.post(url, headers=headers, data=data)

print(response)
