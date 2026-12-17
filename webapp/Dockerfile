# Changes to install python using Ubuntu package manager
FROM ubuntu:24.04

# Install Python and the tools needed to run the application
RUN apt-get update && \
    apt-get install -y --no-install-recommends python3 python3-venv && \
    rm -rf /var/lib/apt/lists/*

# Create a virtual environment for Python packages
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Set the working directory inside the container
WORKDIR /app

# Copy and install the required Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Flask application
COPY app.py .
COPY templates/ ./templates/

# Document the port used by Flask
EXPOSE 5000

# Start the Flask application
CMD ["python", "app.py"]