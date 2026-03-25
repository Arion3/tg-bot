FROM python:3.11-slim

WORKDIR /tg-bot

COPY . .

RUN pip install -r requarments.txt

CMD ["python3", "main.py"]