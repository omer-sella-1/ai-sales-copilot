# Deployment Guide

> Production deployment, infrastructure setup, and operational considerations

## Deployment Options

### Phase 1 (Current): Simple Server Deployment
- Single server (EC2, DigitalOcean, etc.)
- SQLite database
- Direct uvicorn process
- Suitable for 10-50 active opportunities

### Phase 2 (Future): Scalable Deployment
- Kubernetes cluster
- PostgreSQL database
- Redis queue (Celery)
- Load balancer
- Suitable for 1000+ opportunities

This guide focuses on **Phase 1 deployment**.

## Prerequisites

### Infrastructure
- **Server**: Linux server (Ubuntu 22.04 recommended)
- **RAM**: Minimum 2GB, recommended 4GB
- **Disk**: 20GB minimum
- **Network**: Public IP address, open ports 80/443

### Domain & SSL
- **Domain name**: e.g., `copilot.yourcompany.com`
- **SSL certificate**: Let's Encrypt (free) or commercial
- **DNS**: A record pointing to server IP

### Accounts & Access
- Salesforce production instance (or sandbox for testing)
- Slack workspace with bot installed
- Google Gemini API key
- Gong API credentials (optional)
- SSH access to server

## Deployment Steps

### 1. Server Setup

#### Create Server
```bash
# Option 1: AWS EC2
# - AMI: Ubuntu Server 22.04 LTS
# - Instance type: t3.medium (2 vCPU, 4GB RAM)
# - Security group: Allow 22 (SSH), 80 (HTTP), 443 (HTTPS)

# Option 2: DigitalOcean Droplet
# - Image: Ubuntu 22.04
# - Plan: Basic, 2GB RAM, 1 vCPU
# - Firewall: Allow SSH, HTTP, HTTPS

# Option 3: Google Cloud Compute Engine
# - Machine type: e2-medium
# - Boot disk: Ubuntu 22.04 LTS, 20GB
# - Firewall: Allow HTTP/HTTPS traffic
```

#### Connect to Server
```bash
# SSH into server
ssh user@your-server-ip

# Update system packages
sudo apt update && sudo apt upgrade -y
```

### 2. Install Dependencies

```bash
# Install Python 3.10+
sudo apt install python3.10 python3.10-venv python3-pip -y

# Verify installation
python3 --version  # Should be 3.10+

# Install git
sudo apt install git -y

# Install nginx (reverse proxy)
sudo apt install nginx -y

# Install supervisor (process management)
sudo apt install supervisor -y
```

### 3. Clone and Configure Application

```bash
# Create app directory
sudo mkdir -p /var/www/ai-sales-copilot
sudo chown $USER:$USER /var/www/ai-sales-copilot

# Clone repository
cd /var/www/ai-sales-copilot
git clone YOUR_REPO_URL .

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Create .env file
cp .env.example .env
nano .env  # Edit with production credentials
```

**Production `.env`**:
```bash
# Salesforce Production
SALESFORCE_USERNAME=your-production-email@company.com
SALESFORCE_PASSWORD=your-production-password
SALESFORCE_SECURITY_TOKEN=your-production-token
SALESFORCE_CONSUMER_KEY=your-production-key
SALESFORCE_CONSUMER_SECRET=your-production-secret
SALESFORCE_SANDBOX=false  # Production mode

# Slack Production
SLACK_BOT_TOKEN=xoxb-your-production-token
SLACK_APP_TOKEN=xapp-your-production-token

# Google Gemini
GOOGLE_GEMINI_API_KEY=your-api-key

# Gong (Optional)
GONG_BASE_URL=https://your-region.api.gong.io
GONG_ACCESS_KEY=your-key
GONG_ACCESS_KEY_SECRET=your-secret

# Optional Services
COGNISM_API_KEY=your-key
DNS_API_KEY=your-key
```

**Security**:
```bash
# Set proper permissions
chmod 600 .env  # Only owner can read
```

### 5. Initialize Database

```bash
# Create data directory
mkdir -p /var/www/ai-sales-copilot/data

# Initialize database
source .venv/bin/activate
python -c "from app.database import init_db; init_db()"

# Verify database created
ls -lh data/copilot.db
```

### 6. Configure Supervisor (Process Management)

**Create supervisor config**:
```bash
sudo nano /etc/supervisor/conf.d/ai-sales-copilot.conf
```

**Configuration**:
```ini
[program:ai-sales-copilot]
command=/var/www/ai-sales-copilot/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2
directory=/var/www/ai-sales-copilot
user=www-data
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/ai-sales-copilot/error.log
stdout_logfile=/var/log/ai-sales-copilot/access.log
environment=PATH="/var/www/ai-sales-copilot/.venv/bin",PYTHONPATH="/var/www/ai-sales-copilot"
```

**Create log directory**:
```bash
sudo mkdir -p /var/log/ai-sales-copilot
sudo chown www-data:www-data /var/log/ai-sales-copilot
```

**Start application**:
```bash
# Reload supervisor config
sudo supervisorctl reread
sudo supervisorctl update

# Start application
sudo supervisorctl start ai-sales-copilot

# Check status
sudo supervisorctl status ai-sales-copilot
# Expected: ai-sales-copilot RUNNING pid 12345, uptime 0:00:10

# View logs
sudo tail -f /var/log/ai-sales-copilot/access.log
```

### 7. Configure Nginx (Reverse Proxy & SSL)

**Create nginx config**:
```bash
sudo nano /etc/nginx/sites-available/ai-sales-copilot
```

**Configuration**:
```nginx
server {
    listen 80;
    server_name copilot.yourcompany.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name copilot.yourcompany.com;

    # SSL Configuration (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/copilot.yourcompany.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/copilot.yourcompany.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Logging
    access_log /var/log/nginx/copilot-access.log;
    error_log /var/log/nginx/copilot-error.log;

    # Proxy to FastAPI app
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts (for long-running webhook processing)
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Health check endpoint (public)
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
        access_log off;
    }
}
```

**Install SSL Certificate (Let's Encrypt)**:
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain certificate (interactive)
sudo certbot --nginx -d copilot.yourcompany.com

# Test auto-renewal
sudo certbot renew --dry-run
```

**Enable nginx site**:
```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/ai-sales-copilot /etc/nginx/sites-enabled/

# Test nginx config
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx

# Check status
sudo systemctl status nginx
```

### 8. Configure DNS

**Add A record**:
- **Type**: A
- **Name**: copilot (or subdomain)
- **Value**: Your server's public IP
- **TTL**: 300 (5 minutes)

**Verify DNS**:
```bash
# Wait for DNS propagation (5-30 minutes)
dig copilot.yourcompany.com

# Should show your server IP in ANSWER section
```

### 9. Configure Firewall

```bash
# Enable UFW firewall
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable

# Check status
sudo ufw status
```

### 10. Test Deployment

#### Health Check
```bash
curl https://copilot.yourcompany.com/health

# Expected response:
# {"status": "healthy", "timestamp": "2026-02-10T12:34:56Z"}
```

#### API Docs
Visit: https://copilot.yourcompany.com/docs

#### Test Webhook
```bash
curl -X POST https://copilot.yourcompany.com/webhooks/salesforce/opportunity \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "opportunity_created",
    "opportunity": {
      "Id": "006TEST001",
      "Name": "Test Production Webhook",
      "StageName": "Prospecting",
      "Amount": 50000
    }
  }'
```

### 11. Configure Salesforce Production Webhook

**In Salesforce Setup**:
1. Navigate to: Setup → Process Builder (or Flow)
2. Create new process: "Production Opportunity Webhook"
3. Object: Opportunity
4. Trigger: When created or edited
5. Add Action: Send Outbound Message
6. Endpoint URL: `https://copilot.yourcompany.com/webhooks/salesforce/opportunity`
7. Include fields: All opportunity fields (or critical subset)
8. Activate process

**Test**:
1. Create or update an opportunity in Salesforce
2. Check server logs: `sudo tail -f /var/log/ai-sales-copilot/access.log`
3. Check Slack for new channel and message
4. Verify database: `sqlite3 /var/www/ai-sales-copilot/data/copilot.db "SELECT * FROM webhook_events ORDER BY created_at DESC LIMIT 5;"`

## Monitoring & Maintenance

### Application Logs

**View logs**:
```bash
# Application logs (supervisor)
sudo tail -f /var/log/ai-sales-copilot/access.log
sudo tail -f /var/log/ai-sales-copilot/error.log

# Nginx logs
sudo tail -f /var/log/nginx/copilot-access.log
sudo tail -f /var/log/nginx/copilot-error.log
```

**Log rotation** (automatic with supervisor):
```bash
# Check logrotate config
cat /etc/logrotate.d/supervisor
```

### Health Checks

**Manual**:
```bash
# Application health
curl https://copilot.yourcompany.com/health

# Process status
sudo supervisorctl status ai-sales-copilot

# Nginx status
sudo systemctl status nginx
```

**Automated** (future):
- Set up monitoring service (UptimeRobot, Pingdom, etc.)
- Monitor `/health` endpoint every 5 minutes
- Alert on downtime or 5xx errors

### Database Maintenance

**Backup**:
```bash
# Manual backup
cp /var/www/ai-sales-copilot/data/copilot.db /var/backups/copilot-$(date +%Y%m%d).db

# Automated backup (cron)
sudo crontab -e
# Add: 0 2 * * * cp /var/www/ai-sales-copilot/data/copilot.db /var/backups/copilot-$(date +\%Y\%m\%d).db
```

**Vacuum** (optimize SQLite):
```bash
sqlite3 /var/www/ai-sales-copilot/data/copilot.db "VACUUM;"
```

### Application Updates

**Deploy new version**:
```bash
# SSH into server
ssh user@your-server-ip

# Navigate to app directory
cd /var/www/ai-sales-copilot

# Pull latest code
git pull origin main

# Activate venv
source .venv/bin/activate

# Update dependencies (if changed)
pip install -r requirements.txt

# Restart application
sudo supervisorctl restart ai-sales-copilot

# Check status
sudo supervisorctl status ai-sales-copilot

# Monitor logs for errors
sudo tail -f /var/log/ai-sales-copilot/error.log
```

**Rollback** (if update fails):
```bash
# Revert to previous version
git revert HEAD  # or git checkout <previous-commit>

# Restart
sudo supervisorctl restart ai-sales-copilot
```

## Performance Tuning

### Uvicorn Workers

**Adjust workers** based on CPU cores:
```bash
# Edit supervisor config
sudo nano /etc/supervisor/conf.d/ai-sales-copilot.conf

# Change command:
command=.../uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4

# Restart
sudo supervisorctl restart ai-sales-copilot
```

**Rule of thumb**: `workers = (2 * CPU cores) + 1`

### Database Performance

**SQLite is fine for Phase 1**, but monitor:
- Database size (should stay under 1GB)
- Query performance (use `EXPLAIN QUERY PLAN`)
- Lock contention (check error logs for "database is locked")

**Migrate to PostgreSQL** if:
- Database exceeds 1GB
- Frequent "database is locked" errors
- Need concurrent writes (>50 opportunities/hour)

## Security Hardening

### Server Security
```bash
# Keep system updated
sudo apt update && sudo apt upgrade -y

# Install fail2ban (brute force protection)
sudo apt install fail2ban -y
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

# Disable root login
sudo nano /etc/ssh/sshd_config
# Set: PermitRootLogin no
sudo systemctl restart sshd
```

### Application Security
- ✅ HTTPS only (no HTTP in production)
- ✅ Environment variables (no secrets in code)
- ✅ Restrict file permissions (`.env` = 600)
- ✅ Webhook source validation (future: IP whitelist)
- ✅ Rate limiting (future: nginx limit_req)

### Monitoring Security
- Monitor failed login attempts: `sudo journalctl -u ssh -f`
- Monitor application errors: `sudo tail -f /var/log/ai-sales-copilot/error.log`
- Set up alerts for repeated 401/403 errors

## Troubleshooting

### Application Won't Start
```bash
# Check supervisor logs
sudo tail -n 100 /var/log/ai-sales-copilot/error.log

# Common issues:
# - Import errors: Missing dependencies → pip install -r requirements.txt
# - Port already in use: Check if another process using port 8000
# - Permission errors: Check file ownership (www-data)
```

### Webhooks Not Received
```bash
# Check nginx logs
sudo tail -f /var/log/nginx/copilot-access.log

# Checklist:
# - DNS resolving correctly? dig copilot.yourcompany.com
# - SSL valid? curl -I https://copilot.yourcompany.com
# - Firewall allowing 443? sudo ufw status
# - Salesforce webhook active? Check Salesforce Setup → Monitoring
```

### High Memory Usage
```bash
# Check memory
free -h

# Check process memory
ps aux | grep uvicorn

# Solutions:
# - Reduce uvicorn workers
# - Add swap space: sudo fallocate -l 2G /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
# - Upgrade server RAM
```

### Database Locked Errors
```bash
# Check for hanging connections
lsof /var/www/ai-sales-copilot/data/copilot.db

# Solutions:
# - Increase timeout in SQLAlchemy
# - Use connection pooling
# - Migrate to PostgreSQL (Phase 2)
```

## Disaster Recovery

### Backup Strategy
- **Daily**: Automated database backup (cron)
- **Weekly**: Full server snapshot (cloud provider)
- **Monthly**: Off-site backup (S3, Google Cloud Storage)

### Restore from Backup
```bash
# Stop application
sudo supervisorctl stop ai-sales-copilot

# Restore database
cp /var/backups/copilot-20260210.db /var/www/ai-sales-copilot/data/copilot.db

# Restart application
sudo supervisorctl start ai-sales-copilot
```

## Next Steps (Phase 2)

When ready to scale:
1. **Migrate to PostgreSQL** - Better concurrency, ACID guarantees
2. **Add Redis + Celery** - Distributed task queue
3. **Implement caching** - Reduce API calls to Salesforce/Gong
4. **Use Docker** - Containerization for easier deployment
5. **Deploy to Kubernetes** - Horizontal scaling, auto-healing
6. **Add monitoring** - Prometheus, Grafana, Datadog
7. **Set up CI/CD** - Automated testing and deployment

## Related Documentation

- [getting-started.md](getting-started.md) - Local development
- [architecture.md](architecture.md) - System design
- [integrations.md](integrations.md) - API setup

---
Last updated: 2026-02-10
