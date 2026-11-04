# MyIoT Self-Hosted IoT Platform

## Overview
This project allows you to host your own IoT platform for:
*   Device registration/provisioning
*   Real time-telemitry and data storage
*   Monitoring dashboards for IoT devices
*   Events, rule-based (IFTT)
*   OTA updates

It is a docker based platform allowing you to deploy on your own network, connecting to and managing your own IoT devices without exposing them to the internet. The main components are:
*   nginx: reverse proxy, gateway between devices and backend, handles mTLS client certificate verification. 
*   backend: python fast-API based backend
*   databases: device registration and time series data
*   frontend: IoT device dasboard

## Get started
1.  Install docker and git
2.  Clone the repository
3.  Run cd '/path/to/MyIoT/src'
4.  Add the MQTT .env file nano ~/myiot/.env
4.  docker-compose up -d --build
