#!/bin/sh

while true
do
  if [ -f /data/seed.txt ]; then
    curl -s http://localhost:8080/generate-2fa > /cron/last_code.txt
  fi
  sleep 30
done
