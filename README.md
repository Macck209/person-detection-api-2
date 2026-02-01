## Setup

- Install dependencies: `pip install -r requirements.txt --upgrade`
- Download YOLOv3-608 cfg and weights from https://pjreddie.com/darknet/yolo/ (put them in root)

## Docker

`docker-compose.yml` starts:

- RabbitMQ
- Service A API + result consumer
- Service B API
- 3 service B consumers

Launch everything:

```
docker compose up --build
```

## Endpoints

- Service B `/detect` POST -> enqueues work, returns `task_id`
- Service A `/tasks/<task_id>` GET -> status/result
- and some more

## Useful stuff

Photo URL for tests (expected result: 4):
https://img.freepik.com/darmowe-psd/izolowani-dorosli-dobrze-sie-bawia_23-2150755660.jpg?semt=ais_hybrid&w=740&q=80

RabbitMQ: http://localhost:15672/

Demo: http://localhost:6969/

Image outputs by default are saved to /app dir in docker workers of service_b.