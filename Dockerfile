
# use python 3.12 as the base image
FROM python:3.12-slim

# set the working directory
WORKDIR /app

# install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy application files
COPY app.py lottery_data.py ./
COPY templates/ ./templates/
COPY static/ ./static/

# configure the cloud run port
ENV PORT=8080

EXPOSE 8080

# start the flask application
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT} --timeout 120 app:app"]
