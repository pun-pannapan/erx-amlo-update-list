FROM python:3.8-slim-buster

# Install gpg
RUN apt-get update
RUN apt-get install -y gnupg
RUN apt-get install -y ca-certificates
RUN apt-get install -y wget

WORKDIR /usr/src/app

COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

COPY . .

CMD [ "python3", "main.py" ]
