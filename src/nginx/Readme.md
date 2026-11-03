# NGINX Reverse Proxy for MyIoT

## Overview
Nginx is a reverse proxy that acts as a gateway to route requests between the clients and backend. 
./nginx.conf sets the bridge between the gateway and the backend, and is read by docker-compose.yml in the root directory to create the container. 
For more information:
*   https://www.docker.com/blog/how-to-use-the-official-nginx-docker-image/
*   https://github.com/docker/awesome-compose/tree/master/nginx-flask-mongo