# this is the base image for your docker container, 
# It’s like saying: “Start with a pre-built Python environment that has Uvicorn ready.”
FROM ghcr.io/astral-sh/uv:0.6.14-python3.10-bookworm


# Sets /app as the current directory inside the container.
# so If you COPY src/requirements.txt ., it goes to /app/requirements.txt.
WORKDIR /app

# Install additional system dependencies for lxml and other packages
RUN apt-get update && apt-get install -y \
    build-essential \
    libavif-dev pkg-config \
    libjpeg-dev \
    gcc unzip zip \
    python3-dev \
    libxml2-dev \
    libxslt1-dev \
    libffi-dev \
    curl \
    && rm -rf /var/lib/apt/lists/* 
       
#Copies requirements.txt from your host to /app/requirements.txt in the container.
COPY src/requirements.txt .

# uv pip → Using the Uvicorn wrapper from the base image to install packages.
# --system → Installs packages system-wide instead of inside a virtual environment.
# so all dependecies will be install inside the container and no need for virtual env
RUN uv pip install -r requirements.txt --system


# Copies all your app code into the container’s /app directory.
COPY src/ .

# Create directory structure for Alembic
RUN mkdir -p /app/models/db_schemes/minirag/


# Copies Alembic configuration for database migrations into the container.
COPY docker/minirag/alembic.ini /app/models/db_schemes/minirag/alembic.ini

COPY docker/minirag/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]

# Command to run the application
# the number of workers means we can have 4 users that send 4 requests in same time without any problem
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"] 



