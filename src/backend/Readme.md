# Python FAST-API Backend for MyIoT

## Overview
A python backend using the FastAPI framework, hosted in a docker container. 
For more information:
*   FastAPI: https://fastapi.tiangolo.com/
*   FastAPI + docker: https://fastapi.tiangolo.com/deployment/docker/
*   FastAPI + Docker minimal example: https://github.com/docker/awesome-compose/tree/master/fastapi


## Architecture
The backend uses an EventBus architecture which acts as the middleman between publishers and subscribers. It allows services to be decoupled from each other to make adding new services easier. 
