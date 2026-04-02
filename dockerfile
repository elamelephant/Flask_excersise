FROM python:3.11-alpine
RUN mkdir /home/flaskapp
WORKDIR /home/flaskapp
COPY ./code/ /home/flaskapp/
RUN apk update
#RUN apk add python3 py3-pip --no-cache
RUN pip3 install --upgrade pip
RUN pip3 --no-cache-dir install -r requirements.txt
CMD ["python3", "app.py"]
EXPOSE 8000
