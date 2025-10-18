# mini-rag

This is a minimal implementation of the RAG model for question answering.

## Requirements

- Python 3.8 or later

## dirs usages

- assets : refer to all the non-code resources that the model or system depends on or produces — including data, trained models, embeddings, configuration files, and results.

- routes or routers or endpoints : use to organize my API endpoints

- controllers :  Contains business logic (what happens when an endpoint is called) so when the route recives the request then it will calls a controller funcation from controllers dir to handle the logic
hink of controllers as the “bridge” between:

The incoming request (routes)

And the data/models or helpers that do the work

- models : This folder defines how your data looks — both in the database and in the API
so we have to types of models:
1- Database models = How data is stored using SQL to define database tables
2- Pydantic Models (Schemas) = Used to validate input/output data in FastAPI.

- helpers : Contains reusable utility functions that help other parts of the app.
These are small, general-purpose pieces of logic that can be used by multiple controllers and keep your code DRY (“Don’t Repeat Yourself”) —
so you don’t copy-paste common logic everywhere.


## The request flow:
- User → routes → controllers → helpers/models → response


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
$ conda create -n mini-rag python=3.8
```
3) Activate the environment:
```bash
$ conda activate mini-rag
```

4) install requirments
```bash
$ pip install -r requirements.txt
```

5) run the project
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

### (Optional) Setup you command line interface for better readability

```bash
export PS1="\[\033[01;32m\]\u@\h:\w\n\[\033[00m\]\$ "
```

## Installation

### Install the required packages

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