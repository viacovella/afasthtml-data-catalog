FROM python:3.11-slim

# Working directory
WORKDIR /app

# Set up the environment
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App file
COPY app.py .

# Expose fastHTML default port
EXPOSE 5001

# run the application
CMD ["python", "app.py"]