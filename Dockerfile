FROM: python:3.13-slim
WORKDIR /service
COPY pyproject.toml .
COPY app ./app
RUN pip install --no-cashe-dir .
ARG APP_VERSION = dev
ENV APP_VERSION=$APP_VERSION
RUN user_add --create-home appuser
USER appuser
EXPOSE 8080
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app.main:app"]
