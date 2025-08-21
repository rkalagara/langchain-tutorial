FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY deployment/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and configuration
COPY src/ ./src/
COPY config/ ./config/

# Copy environment file (for development/testing)
# In production, use environment variables instead
COPY .env .env

# Expose port
EXPOSE 8080

# Set environment variables for Streamlit
ENV STREAMLIT_SERVER_PORT=8080
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV ENVIRONMENT=production
ENV DEBUG=false

# Run the application
CMD ["streamlit", "run", "src/chat_mode_conversation.py", "--server.port=8080", "--server.address=0.0.0.0"]
