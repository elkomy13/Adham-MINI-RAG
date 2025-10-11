# mini-rag

This is a minimal implementation of the RAG model for question answering.

## Requirements

- Python 3.8 or later

#### use  by WSL
- first open the vs on your folder then open wsl ubuntu(if you don't have ubuntu on your device download it from here : https://learn.microsoft.com/en-us/windows/wsl/install this will download wsl that will make you have linux on your windows) terminal not powershell then==>
- update
```bash
$ sudo apt update
```

#### Install Python using MiniConda

1) Download and install MiniConda from [here](https://docs.anaconda.com/free/miniconda/#quick-command-line-install)
2) Create a new environment using the following command:
```bash
$ conda create -n mini-rag python=3.8
```
3) Activate the environment:
```bash
$ conda activate mini-rag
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