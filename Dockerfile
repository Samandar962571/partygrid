FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "aiohttp>=3.10,<4"
COPY online_server.py server.py platformer.py qrencoder.py extra_drive.py extra_party.py extra_table.py v7_room.py v7_party.py v7_table.py v7_sports.py v8_table.py v8_stack.py v8_bump.py ./
COPY web ./web
ENV PORT=8765
EXPOSE 8765
CMD ["python","online_server.py"]
