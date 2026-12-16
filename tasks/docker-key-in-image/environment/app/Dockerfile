FROM python:3.12-alpine
WORKDIR /srv
COPY . .
RUN python decode.py tariffs.enc tariffs.csv
USER nobody
CMD ["python", "report.py"]
