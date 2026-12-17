FROM python:3.13-slim
WORKDIR /app
COPY booking.py server.py ./
USER 65534:65534
ENV HOST=0.0.0.0
EXPOSE 8080
CMD ["python", "-B", "server.py"]
