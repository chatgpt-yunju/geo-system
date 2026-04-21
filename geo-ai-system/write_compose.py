content = """version: '3.8'

services:
  mysql:
    image: mysql:8.0
    container_name: geo_mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: root_password
      MYSQL_DATABASE: geo_system
      MYSQL_USER: geo_user
      MYSQL_PASSWORD: geo_pass
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    networks:
      - geo_network
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: geo_redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - geo_network
    command: redis-server --appendonly yes

volumes:
  mysql_data:
  redis_data:

networks:
  geo_network:
    driver: bridge
"""

with open("docker-compose.yml", "w", encoding="utf-8", newline="\n") as f:
    f.write(content)
print("docker-compose.yml written successfully")
