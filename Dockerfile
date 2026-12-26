# Build immutable browser assets using the same pure Python source as the server.
FROM python:3.12-slim AS build
WORKDIR /app
RUN pip install --no-cache-dir "Pillow>=10,<13"
COPY src ./src
COPY web ./web
COPY scripts ./scripts
COPY build_browser_engine.py ./
RUN python build_browser_engine.py && python scripts/build_assets.py

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY --from=build /app/web ./web
ENV PYTHONPATH=/app/src PARTYGRID_WEB_ROOT=/app/web PORT=8765
EXPOSE 8765
CMD ["python","-m","partygrid.online_server"]
