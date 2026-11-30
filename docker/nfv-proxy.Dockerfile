FROM python:3.13-alpine

RUN apk add --no-cache tcpdump
COPY network/nfv_proxy.py /app/nfv_proxy.py
WORKDIR /app
CMD ["python", "nfv_proxy.py"]
