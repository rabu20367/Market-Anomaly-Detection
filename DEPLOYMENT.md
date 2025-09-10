# Deployment Guide

**Author:** Hasibur Rashid  
**Email:** atm.hasibur.rashid20367@gmail.com  
**Version:** 1.0.0

## Production Deployment

### Prerequisites

1. **Python 3.10+** installed
2. **Git** for version control
3. **Virtual environment** (recommended)
4. **Web server** (for production)

### Local Development Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd Market-Anomaly-Detection
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run setup:**
   ```bash
   python setup.py
   ```

5. **Start the system:**
   ```bash
   # Run main system
   python main_sample.py
   
   # Start dashboard (in another terminal)
   python simple_dashboard.py
   ```

### Production Deployment

#### Using Gunicorn (Recommended)

1. **Install Gunicorn:**
   ```bash
   pip install gunicorn
   ```

2. **Create WSGI file:**
   ```python
   # wsgi.py
   from simple_dashboard import app
   
   if __name__ == "__main__":
       app.run()
   ```

3. **Run with Gunicorn:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
   ```

#### Using Docker

1. **Create Dockerfile:**
   ```dockerfile
   FROM python:3.10-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   EXPOSE 5000
   
   CMD ["python", "simple_dashboard.py"]
   ```

2. **Build and run:**
   ```bash
   docker build -t market-anomaly-detection .
   docker run -p 5000:5000 market-anomaly-detection
   ```

#### Using Nginx (Reverse Proxy)

1. **Install Nginx:**
   ```bash
   sudo apt update
   sudo apt install nginx
   ```

2. **Configure Nginx:**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Environment Configuration

1. **Create .env file:**
   ```env
   FLASK_ENV=production
   FLASK_DEBUG=False
   SECRET_KEY=your-secret-key
   DATABASE_URL=your-database-url
   ```

2. **Set environment variables:**
   ```bash
   export FLASK_ENV=production
   export FLASK_DEBUG=False
   ```

### Security Configuration

1. **Enable HTTPS:**
   - Obtain SSL certificate (Let's Encrypt recommended)
   - Configure Nginx for HTTPS
   - Redirect HTTP to HTTPS

2. **Firewall configuration:**
   ```bash
   sudo ufw allow 22
   sudo ufw allow 80
   sudo ufw allow 443
   sudo ufw enable
   ```

3. **Update system:**
   ```bash
   sudo apt update
   sudo apt upgrade
   ```

### Monitoring and Logging

1. **Set up log rotation:**
   ```bash
   sudo nano /etc/logrotate.d/market-anomaly-detection
   ```

2. **Monitor system resources:**
   ```bash
   htop
   df -h
   free -h
   ```

3. **Set up monitoring alerts:**
   - CPU usage > 80%
   - Memory usage > 90%
   - Disk space < 10%

### Backup Strategy

1. **Code backup:**
   ```bash
   git push origin main
   ```

2. **Data backup:**
   ```bash
   tar -czf backup-$(date +%Y%m%d).tar.gz data/ models/ logs/
   ```

3. **Database backup (if applicable):**
   ```bash
   pg_dump your_database > backup.sql
   ```

### Performance Optimization

1. **Enable caching:**
   - Redis for session storage
   - Memcached for data caching

2. **Database optimization:**
   - Index frequently queried columns
   - Regular VACUUM and ANALYZE

3. **CDN setup:**
   - CloudFlare for static assets
   - AWS CloudFront for global distribution

### Troubleshooting

#### Common Issues

1. **Port already in use:**
   ```bash
   sudo lsof -i :5000
   sudo kill -9 <PID>
   ```

2. **Permission denied:**
   ```bash
   sudo chown -R $USER:$USER /path/to/project
   chmod +x scripts/*
   ```

3. **Memory issues:**
   - Increase swap space
   - Optimize model parameters
   - Use model quantization

#### Log Analysis

1. **Application logs:**
   ```bash
   tail -f logs/system.log
   tail -f logs/security.log
   ```

2. **System logs:**
   ```bash
   journalctl -u your-service
   ```

### Scaling

#### Horizontal Scaling

1. **Load balancer:**
   - Nginx with upstream servers
   - HAProxy for high availability

2. **Multiple instances:**
   ```bash
   # Start multiple instances on different ports
   gunicorn -w 4 -b 0.0.0.0:5001 wsgi:app &
   gunicorn -w 4 -b 0.0.0.0:5002 wsgi:app &
   ```

#### Vertical Scaling

1. **Increase server resources:**
   - More CPU cores
   - More RAM
   - Faster storage (SSD)

2. **Optimize application:**
   - Profile code for bottlenecks
   - Use async processing
   - Implement caching

### Maintenance

#### Regular Tasks

1. **Daily:**
   - Check system logs
   - Monitor resource usage
   - Verify backups

2. **Weekly:**
   - Update dependencies
   - Review security logs
   - Test disaster recovery

3. **Monthly:**
   - Security updates
   - Performance review
   - Capacity planning

#### Updates

1. **Code updates:**
   ```bash
   git pull origin main
   pip install -r requirements.txt
   systemctl restart your-service
   ```

2. **Dependency updates:**
   ```bash
   pip list --outdated
   pip install --upgrade package-name
   ```

### Support

For deployment issues or questions:
- **Email:** atm.hasibur.rashid20367@gmail.com
- **Documentation:** See README.md and API_DOCUMENTATION.md
- **Issues:** Create GitHub issue with detailed description
