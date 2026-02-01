import json
import os
import time
import uuid
from typing import Any, Dict
import pika
from detector_yolo import detect_people

# config
RABBIT_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBIT_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBIT_USER = os.getenv("RABBITMQ_USER", "admin")
RABBIT_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "1234")
TASK_QUEUE = os.getenv("TASK_QUEUE", "tasks")
RESULT_QUEUE = os.getenv("RESULT_QUEUE", "results")
SERVICE_A_URL = os.getenv("SERVICE_A_URL", "http://localhost:6767")
SAVE_IMG_PATH = os.getenv("SAVE_IMG_PATH", "")


def publish_result(channel, message: Dict[str, Any]) -> None:
    channel.basic_publish(
        exchange="",
        routing_key=RESULT_QUEUE,
        body=json.dumps(message),
        properties=pika.BasicProperties(
            delivery_mode=2,  # persistent
            content_type="application/json",
            correlation_id=str(uuid.uuid4()),
        ),
    )


def process_message(channel, method, properties, body):
    try:
        payload = json.loads(body.decode("utf-8"))
        task_id = payload["task_id"]
        source = payload["source"]
        save_img = bool(payload.get("save_img", False))
        save_path = payload.get("save_path", SAVE_IMG_PATH)

        # actual detection
        result = detect_people(source, save_img, save_path)

        publish_result(channel, {"task_id": task_id, "result": result, "status": "done"})
        channel.basic_ack(delivery_tag=method.delivery_tag)
    except Exception:
        # requeue so another worker can retry - dont lose results
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


def run_consumer():
    credentials = pika.PlainCredentials(RABBIT_USER, RABBIT_PASSWORD)
    params = pika.ConnectionParameters(host=RABBIT_HOST, port=RABBIT_PORT, credentials=credentials)

    # connect until rabbit is reachable
    while True:
        try:
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue=TASK_QUEUE, durable=True) # change to false if u want to clear queue on restart (for tests :P)
            channel.queue_declare(queue=RESULT_QUEUE, durable=True) # same here
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=TASK_QUEUE, on_message_callback=process_message)
            channel.start_consuming()
        except Exception:
            time.sleep(2)
            continue


if __name__ == "__main__":
    run_consumer()
