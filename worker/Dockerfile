FROM python:latest
COPY . /worker
WORKDIR /worker
RUN pip install -r requirements.txt
CMD python worker.py
