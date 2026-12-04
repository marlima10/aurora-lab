FROM nginx:1.30.8-alpine@sha256:8eb04fe3b385090e9aa02961f77398ad09b6bf33ab07f6669a5bb7acce22c0d3
RUN addgroup -g 64024 aurora-sso \
 && sed -i 's/^user .*/user nginx aurora-sso;/' /etc/nginx/nginx.conf \
 && sed -i 's/worker_processes .*/worker_processes 2;/' /etc/nginx/nginx.conf
