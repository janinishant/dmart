# DMART Production Deployment Guide

## Prerequisites

- AWS EC2 instance (minimum t3.medium recommended)
- Docker and Docker Compose installed
- Security groups configured for ports 80, 443
- Domain name (optional, for SSL)

## Quick Deployment

1. **Clone and Setup**
   ```bash
   git clone <your-repo>
   cd dmart
   cp .env.production .env
   ```

2. **Configure Environment**
   Edit `.env` file with secure passwords:
   ```bash
   # Generate secure passwords
   openssl rand -base64 32  # For POSTGRES_PASSWORD
   openssl rand -base64 32  # For REDIS_PASSWORD
   ```

3. **Deploy**
   ```bash
   docker-compose up -d
   ```

4. **Verify Deployment**
   ```bash
   curl http://your-server/health
   curl http://your-server/api/products
   ```

## Production Checklist

### Security
- [ ] Change default passwords in `.env`
- [ ] Configure SSL certificates in `nginx/ssl/`
- [ ] Enable HTTPS in `nginx/nginx.conf`
- [ ] Set up AWS Security Groups (ports 22, 80, 443 only)
- [ ] Configure AWS IAM roles with minimal permissions

### Monitoring
- [ ] Set up log rotation for `./logs/`
- [ ] Configure CloudWatch or external monitoring
- [ ] Set up database backups
- [ ] Configure alerting for service failures

### Performance
- [ ] Tune PostgreSQL settings for your workload
- [ ] Adjust Redis memory limits
- [ ] Configure Nginx worker processes based on CPU cores
- [ ] Set up AWS Application Load Balancer for multiple instances

## Service Endpoints

- **Health Check**: `http://your-server/health`
- **Products API**: `http://your-server/api/products`
- **Checkout API**: `http://your-server/api/checkout`
- **Orders API**: `http://your-server/api/orders/{id}`

## Scaling

### Horizontal Scaling
```bash
# Scale gateway service
docker-compose up -d --scale gateway=3

# Use external managed services
# - AWS RDS for PostgreSQL
# - AWS ElastiCache for Redis
# - AWS ALB for load balancing
```

### Resource Limits
```yaml
# Add to docker-compose.yml services
deploy:
  resources:
    limits:
      cpus: '0.5'
      memory: 512M
    reservations:
      cpus: '0.25'
      memory: 256M
```

## Troubleshooting

### Check Service Status
```bash
docker-compose ps
docker-compose logs gateway
docker-compose logs postgres
```

### Database Issues
```bash
# Connect to database
docker-compose exec postgres psql -U postgres -d dmart

# Check tables
\dt
SELECT COUNT(*) FROM products;
```

### Performance Issues
```bash
# Check resource usage
docker stats

# Check nginx logs
tail -f logs/access.log
tail -f logs/error.log
```

## Backup and Recovery

### Database Backup
```bash
docker-compose exec postgres pg_dump -U postgres dmart > backup.sql
```

### Volume Backup
```bash
docker run --rm -v dmart_postgres_data:/data -v $(pwd):/backup ubuntu tar czf /backup/postgres_backup.tar.gz /data
```

## SSL Certificate Setup

1. **Obtain SSL Certificate**
   ```bash
   # Using Let's Encrypt (recommended)
   sudo apt install certbot
   sudo certbot certonly --standalone -d your-domain.com
   ```

2. **Copy Certificates**
   ```bash
   mkdir -p nginx/ssl
   sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem nginx/ssl/cert.pem
   sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem nginx/ssl/key.pem
   ```

3. **Enable HTTPS**
   Uncomment HTTPS server block in `nginx/nginx.conf` and restart:
   ```bash
   docker-compose restart nginx
   ```

## Auto-renewal Setup
```bash
# Add to crontab
0 12 * * * /usr/bin/certbot renew --quiet && docker-compose restart nginx
```