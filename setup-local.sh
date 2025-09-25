#!/bin/bash

# Ibni Wali ISP Management System - Local Setup Script

echo "🚀 Setting up Ibni Wali ISP Management System..."
echo "================================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p backend/logs
mkdir -p backend/backups
mkdir -p frontend/dist
mkdir -p docker/ssl

# Copy environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "📋 Creating environment configuration file..."
    cp .env.example .env
    echo "✅ Environment file created. Please edit .env with your configuration."
else
    echo "✅ Environment file already exists."
fi

# Set proper permissions
echo "🔒 Setting proper permissions..."
chmod +x setup-local.sh
chmod +x backend/scripts/*.sh

# Pull Docker images
echo "🐳 Pulling Docker images..."
docker-compose pull

# Build Docker images
echo "🏗️ Building Docker images..."
docker-compose build

# Start services
echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to start
echo "⏳ Waiting for services to start..."
sleep 30

# Check if services are running
echo "🔍 Checking service status..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running successfully!"
else
    echo "❌ Some services failed to start. Check logs with: docker-compose logs"
    exit 1
fi

# Initialize database
echo "🗄️ Initializing database..."
docker-compose exec backend alembic upgrade head

# Create default admin user
echo "👤 Creating default admin user..."
docker-compose exec backend python -c "
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash
from app.models.user import UserRole

db = SessionLocal()
admin = db.query(User).filter(User.username == 'admin').first()
if not admin:
    admin = User(
        email='admin@ibniwali.com',
        username='admin',
        full_name='System Administrator',
        hashed_password=get_password_hash('admin123'),
        role=UserRole.ADMIN,
        is_active=True,
        is_superuser=True
    )
    db.add(admin)
    db.commit()
    print('✅ Default admin user created (username: admin, password: admin123)')
else:
    print('✅ Admin user already exists')
db.close()
"

# Create demo data
echo "📊 Creating demo data..."
docker-compose exec backend python -c "
from app.core.database import SessionLocal
from app.models.customer import Customer, CustomerStatus, BillingCycle
from app.models.service_package import ServicePackage, BillingPeriod
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.router_device import RouterDevice, RouterType
from sqlalchemy.orm import Session
import datetime

db: Session = SessionLocal()

# Create demo service packages if they don't exist
packages = db.query(ServicePackage).count()
if packages == 0:
    # Basic Plan
    basic = ServicePackage(
        name='Basic Plan',
        description='Basic internet package for home users',
        download_kbps=10240,
        upload_kbps=5120,
        quota_gb=100,
        price=29.99,
        currency='USD',
        billing_period=BillingPeriod.MONTHLY,
        is_active=True
    )
    db.add(basic)
    
    # Standard Plan
    standard = ServicePackage(
        name='Standard Plan',
        description='Standard internet package for small businesses',
        download_kbps=25600,
        upload_kbps=10240,
        quota_gb=500,
        price=49.99,
        currency='USD',
        billing_period=BillingPeriod.MONTHLY,
        is_active=True
    )
    db.add(standard)
    
    # Premium Plan
    premium = ServicePackage(
        name='Premium Plan',
        description='Premium internet package for heavy users',
        download_kbps=51200,
        upload_kbps=25600,
        quota_gb=None,
        price=79.99,
        currency='USD',
        billing_period=BillingPeriod.MONTHLY,
        is_active=True
    )
    db.add(premium)
    
    db.commit()
    print('✅ Demo service packages created')
else:
    print('✅ Service packages already exist')

# Create demo router device
routers = db.query(RouterDevice).count()
if routers == 0:
    router = RouterDevice(
        name='MikroTik Router 1',
        alias='Main Router',
        host='192.168.1.1',
        port=8728,
        username='admin',
        password_encrypted='encrypted_password_here',
        device_type=RouterType.MIKROTIK,
        is_active=True,
        description='Primary router for customer connections'
    )
    db.add(router)
    db.commit()
    print('✅ Demo router device created')
else:
    print('✅ Router device already exists')

db.close()
"

echo ""
echo "🎉 Setup completed successfully!"
echo "================================"
echo ""
echo "🌐 Application URLs:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo ""
echo "👤 Default Login Credentials:"
echo "   Username: admin"
echo "   Password: admin123"
echo ""
echo "📚 Next Steps:"
echo "   1. Configure your router devices in Settings"
echo "   2. Set up email configuration for notifications"
echo "   3. Customize service packages as needed"
echo "   4. Add customers and start provisioning!"
echo ""
echo "🔧 Useful Commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Restart services: docker-compose restart"
echo "   Update: docker-compose pull && docker-compose up -d"
echo ""
echo "📖 Documentation:"
echo "   Full documentation: https://docs.ibniwali.com"
echo "   GitHub: https://github.com/yourusername/ibni-wali-isp"
echo ""
echo "✨ Enjoy managing your ISP with Ibni Wali!"