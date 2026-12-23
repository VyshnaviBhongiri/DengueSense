docker run --rm -it --user root --network denguesense_denguesense-net -v "${PSScriptRoot}:/app" -w /app `
  -e KAFKA_BOOTSTRAP_SERVERS=kafka:29092 -e POSTGRES_HOST=postgres apache/spark:3.5.1 `
  bash -c "pip install psycopg2-binary==2.9.9 && /opt/spark/bin/spark-submit --conf spark.jars.ivy=/tmp/.ivy --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1 streaming/src/stream_job.py"
