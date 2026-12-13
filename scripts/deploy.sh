#!/bin/bash
# deploy to prod. ask Mike if it breaks
ssh root@185.12.44.7 "cd /opt/tracking && git pull && docker-compose down && docker-compose up -d --build"
echo "done"
