# mini-rag

This is a minimal implementation of the RAG model for question answering.

## Requirements

- Python 3.8 or later

## dirs usages

- assets : refer to all the non-code resources that the model or system depends on or produces — including data, trained models, embeddings, configuration files, and results.

- routes or routers or endpoints : use to organize my API endpoints

- controllers :  Contains business logic (what happens when an endpoint is called) so when the route recives the request then it will calls a controller funcation from controllers dir to handle the logic
think of controllers as the “bridge” between:

The incoming request (routes)

And the data/models or helpers that do the work

- models : This folder defines how your data looks — both in the database and in the API
so we have to types of models:
1- Database models = How data is stored using SQL to define database tables
2- Pydantic Models (Schemas) = Used to validate input/output data in FastAPI.

- helpers : Contains reusable utility functions that help other parts of the app.
These are small, general-purpose pieces of logic that can be used by multiple controllers and keep your code DRY (“Don’t Repeat Yourself”) —
so you don’t copy-paste common logic everywhere.


- docker : we have a docker-compose file that act as a blueprint for defining and running multi-container Docker applications. It allows you to configure your application's services, networks, and volumes in a single YAML file, making it easier to manage and deploy complex applications. and we use docker to run a mongodb container to store the embeddings.

- motor : is an asynchronous Python driver for MongoDB. It allows you to interact with MongoDB databases in an asynchronous manner, making it suitable for use in asynchronous web frameworks like FastAPI. In this project, we use Motor to handle database operations related to storing and retrieving document embeddings for the RAG model, so we use motor because FastAPI is an asynchronous framework and motor is built for async operations.


- assets: assets acts as a storage directory for various files that the application uses or generates. This can include uploaded documents, processed data files, logs, or any other resources that need to be stored persistently outside of the main application codebase.
Project A (id=1)
 ├── Asset 1: pdf_1.pdf
 │     ├── chunk_1
 │     ├── chunk_2
 │     └── chunk_3
 └── Asset 2: pdf_2.pdf
       ├── chunk_a
       ├── chunk_b
       └── chunk_c

so while we open a postman and upload files to the project with id = 1 (http://0.0.0.0:5000/api/v1/data/upload/1)
so any file that we upload to this project will be stored in assets/project_1 so if we upload pdf_1.pdf and pdf_2.pdf they will be stored in assets/project_1/pdf_1.pdf and assets/project_1/pdf_2.pdf respectively.

and if you want to make another project with id = 2 and upload files to it they will be stored in assets/project_2/...
just in the upload endpoint we pass the project id as a path parameter to know in which folder we will store the uploaded files.

## The request flow:
- User → routes → controllers → helpers/models → response



## RAG setup

1. Any vector database must have a connect and disconnect method to handle the connection to the database, so in VectorDB interface we will define these methods that any vector database should implement.

2. Start impelemneting the abstract methods in VectorDB interface in QdrantDB class depending on Qdrant documentation "https://qdrant.tech/documentation/concepts/collections/"

3. 




## LLMS setup
![alt text](image.png)

- here we want to build a longlife system that can handle any LLM model so we will have a LLM interface that will define the methods that any LLM model should implement then we will have a class for each LLM model that will implement the interface methods but we will face a problem when we want to call a specific model or switch between models so to solve this problem we will use the factory design pattern that will allow us to create objects without exposing the instantiation logic to the client and refer to the newly created object using a common interface so we will have a LLM factory that will create the LLM model object based on the model name that we pass to it.

## use  by WSL
- first open the vs on your folder then open wsl ubuntu(if you don't have ubuntu on your device download it from here : https://learn.microsoft.com/en-us/windows/wsl/install this will download wsl that will make you have linux on your windows) terminal not powershell then==>
- update
```bash
$ sudo apt update
```

## Install Python using MiniConda and how to run the applications steps:

1) Download and install MiniConda from [here](https://docs.anaconda.com/free/miniconda/#quick-command-line-install)
2) Create a new environment using the following command:
```bash
$ conda create -n mini-rag python=3.10
```
3) Activate the environment:
--> open the wsl terminal and run:
```bash     
$ conda activate adham-mini-rag
```

4) install requirments
```bash
$ pip install -r requirements.txt 
```


5) run Docker
- there is a dockerfile and docker-compose the difference between them is that the dockerfile is used to build an image for the application while the docker-compose is used to run multiple containers at once so in our case we have only one container so we can use either of them but using docker-compose is better because in the future if we want to add more containers like a database or a cache we can do that easily using docker-compose without having to create new dockerfiles for each container.

===> Run Docker Compose (handles database migrations automatically):
- Right click on the compose.yml file in the docker folder and select "Compose Up", or run:
```bash
cd docker
docker compose up -d --build
```

The migrations are automatically applied during the Docker container initialization via the entrypoint.sh script.

If you need to manage migrations manually from your local environment:
```bash
cd src/models/db_schemes/minirag
# Generate a new migration (requires psycopg2 installed locally):
alembic revision --autogenerate -m "description of changes"
# Apply migrations to database (when running locally):
alembic upgrade head
```

Note: When using Docker, alembic commands are executed automatically in the container. Manual migration commands are only needed for local development.

docker commands:


1- see running containers:
```bash 
docker ps
```
2- see all containers running or stop:
```bash
docker ps -a
```
3- stop the container:
```bash
docker stop <container_id>
```

6) run the project
```bash
$ uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

---
--> open mongodb using studio3t





## Commands for Ollama:

1) list models
```bash
$ ollama list
```
2) pull a model
```bash
$ ollama pull <model_name>
```
3) run a model
```bash
$ ollama run <model_name>
```
4) chat with a model
```bash
$ ollama chat <model_name>
```
5) stop a model
```bash
$ ollama stop <model_name>
```
6) remove a model
```bash
$ ollama remove <model_name>
```

### (Optional) Setup you command line interface for better readability

```bash
export PS1="\[\033[01;32m\]\u@\h:\w\n\[\033[00m\]\$ "
```

## Installation

### Install the required packages

```bash
sudo apt update
sudo apt install gcc python3-dev libpq-dev
```

Then install the Python packages:

```bash
$ pip install -r requirements.txt
```

### Setup the environment variables

```bash
$ cp .env.example .env
```

Set your environment variables in the `.env` file. Like `OPENAI_API_KEY` value.


## Run the FastAPI server

```bash
$ $ uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

## POSTMAN collection

Download the POSTMAN collection from /assets/mini-rag-app.postman_collection.json