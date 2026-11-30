FROM python:3.13-alpine

RUN apk add --no-cache tcpdump
COPY network/sdn_controller.py /app/sdn_controller.py
WORKDIR /app
CMD ["python", "sdn_controller.py"]
