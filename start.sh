#!/bin/bash

# start docker network
docker network rm network
docker network create network

CONTAINER_NAME="skidb"
export MARIADB_USER=skis
export MARIADB_PASSWORD=type_ski
export MARIADB_ROOT_PASSWORD=my-secret-pw
export MARIADB_DATABASE=skis

docker stop ${CONTAINER_NAME}
docker rm ${CONTAINER_NAME}
docker run --name ${CONTAINER_NAME} --network network -p 3306:3306 --env MARIADB_USER --env MARIADB_PASSWORD --env MARIADB_ROOT_PASSWORD --env MARIADB_DATABASE --mount type=bind,src=./sql_projet.sql,dst=/docker-entrypoint-initdb.d/sql_projet.sql mariadb:latest