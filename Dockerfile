FROM python:latest
LABEL authors="obedliu"

WORKDIR /app
COPY . /app

RUN rm -rf .venv
RUN rm -rf .idea
RUN rm -f Dockerfile

RUN pip install requests
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

ENTRYPOINT ["python", "manage.py", "runserver", "0.0.0.0:8000"]