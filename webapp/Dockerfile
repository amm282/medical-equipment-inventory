# Use Python 3.12 as our base image
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Copy our Python dependencies
COPY requirements.txt .

# Install Flask and PostgreSQL dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy our application files
COPY . .

# Document the port our application uses
EXPOSE 5000

# Start the Flask application
CMD ["python", "app.py"]