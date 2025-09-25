# Ibni Wali ISP Management System

A comprehensive, production-ready ISP management web application designed for small to medium-sized ISPs. Built with modern technologies and best practices, this system provides complete customer management, billing, provisioning, and network device integration capabilities.

## 🌟 Features

### Core Functionality
- **Customer Management**: Complete customer lifecycle management with profiles, documents, and status tracking
- **Service Packages**: Define and manage internet service packages with speed, quota, and pricing
- **Subscription Management**: Handle customer subscriptions with automatic provisioning
- **Billing & Invoicing**: Automated invoice generation, payment tracking, and late fee management
- **Network Integration**: MikroTik RouterOS and pfSense integration for customer provisioning
- **Usage Monitoring**: Track customer bandwidth usage and online status
- **Support Tickets**: Built-in ticketing system for customer support
- **Reporting & Analytics**: Comprehensive reports for business insights

### Technical Features
- **JWT Authentication**: Secure token-based authentication with refresh tokens
- **Role-Based Access Control**: Multiple user roles (admin, billing, technician, support)
- **Audit Logging**: Complete audit trail for all system activities
- **API-First Design**: RESTful API with OpenAPI documentation
- **Background Jobs**: Celery-based background processing for billing and notifications
- **Multi-tenant Ready**: Architecture supports multi-tenant deployments
- **Docker Support**: Complete containerization for easy deployment

## 🏗️ Architecture

### Tech Stack

#### Backend
- **Framework**: FastAPI (Python) - Modern, fast web framework
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Cache**: Redis for session management and caching
- **Queue**: Celery with Redis for background tasks
- **Authentication**: JWT tokens with refresh mechanism

#### Frontend
- **Framework**: React 18 with Vite
- **Styling**: Tailwind CSS for responsive design
- **State Management**: React Query for server state
- **Routing**: React Router v6
- **HTTP Client**: Axios with interceptors

#### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Web Server**: Nginx (production)

### System Architecture
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │    │   Backend   │    │  Database   │
│   (React)   │◄──►│  (FastAPI)  │◄──►│ (PostgreSQL)│
└─────────────┘    └─────────────┘    └─────────────┘
                            │
                            ▼
                   ┌─────────────┐
                   │   Network   │
                   │   Devices   │
                   │(MikroTik/   │
                   │ pfSense)    │
                   └─────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 18+ (for frontend development)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ibni-wali-isp.git
   cd ibni-wali-isp
   ```

2. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Docker Deployment (Recommended)**
   ```bash
   docker-compose up -d
   ```

4. **Access the Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Local Development

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 📖 Usage Guide

### Default Credentials
- **Username**: admin
- **Password**: admin123

### Getting Started

1. **Configure Service Packages**
   - Navigate to Service Packages
   - Create or modify internet packages
   - Define speeds, quotas, and pricing

2. **Add Customers**
   - Go to Customers section
   - Add new customer profiles
   - Upload documents if needed

3. **Create Subscriptions**
   - Assign service packages to customers
   - Configure billing cycles
   - Activate subscriptions for provisioning

4. **Monitor & Manage**
   - View dashboard for system overview
   - Generate invoices automatically or manually
   - Monitor customer usage and status

### Key Workflows

#### Customer Onboarding
1. Create customer profile
2. Select service package
3. Create subscription
4. Activate for network provisioning
5. Generate first invoice

#### Billing Cycle
1. Automated invoice generation (monthly)
2. Payment recording
3. Late fee application for overdue accounts
4. Account suspension for non-payment

#### Network Provisioning
1. Subscription activation triggers provisioning
2. PPP user creation on MikroTik router
3. Bandwidth queue configuration
4. Usage monitoring begins

## 🔧 Configuration

### Environment Variables

#### Backend Configuration
```env
# Database
DATABASE_URL=postgresql://isp_user:isp_password@localhost/isp_db

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=10080

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Billing
BILLING_CURRENCY=USD
LATE_FEE_PERCENTAGE=5.0
GRACE_PERIOD_DAYS=7
```

### Router Configuration

#### MikroTik Integration
- Enable API service on MikroTik router
- Configure API user with appropriate permissions
- Add router device in system settings
- Test connection before provisioning

## 📡 API Documentation

The API documentation is automatically generated using FastAPI's built-in OpenAPI support:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Key API Endpoints

#### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Token refresh
- `GET /api/v1/auth/me` - Get current user

#### Customers
- `GET /api/v1/customers` - List customers
- `POST /api/v1/customers` - Create customer
- `GET /api/v1/customers/{id}` - Get customer details
- `PUT /api/v1/customers/{id}` - Update customer

#### Subscriptions
- `POST /api/v1/subscriptions/{id}/activate` - Activate subscription
- `POST /api/v1/subscriptions/{id}/suspend` - Suspend subscription
- `POST /api/v1/subscriptions/{id}/reactivate` - Reactivate subscription

#### Billing
- `POST /api/v1/invoices/generate` - Generate all invoices
- `POST /api/v1/invoices/{id}/record-payment` - Record payment

## 🧪 Testing

### Running Tests
```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests (if implemented)
cd frontend
npm test
```

### Test Coverage
- Unit tests for core business logic
- Integration tests for API endpoints
- Database migration tests
- Authentication flow tests

## 🔒 Security

### Security Features
- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt for password storage
- **Input Validation**: Pydantic models for request validation
- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
- **CORS Configuration**: Cross-origin request protection
- **Rate Limiting**: API rate limiting (configurable)
- **Audit Logging**: Complete activity tracking

### Security Best Practices
- Regular security updates
- Secure environment variable management
- HTTPS in production
- Database encryption at rest
- Regular backups

## 📊 Monitoring & Logging

### Logging
- Structured logging with JSON format
- Configurable log levels
- Separate logs for different components
- Log rotation and retention policies

### Monitoring
- Health check endpoints
- Database connection monitoring
- Redis connection monitoring
- Application metrics collection
- Error tracking and alerting

## 🚀 Deployment

### Production Deployment

1. **Prepare Environment**
   ```bash
   # Set production environment variables
   export ENVIRONMENT=production
   export DEBUG=false
   export SECRET_KEY=your-production-secret-key
   ```

2. **Build and Deploy**
   ```bash
   # Build production images
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

   # Deploy
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

3. **Post-Deployment**
   - Configure SSL certificates
   - Set up monitoring
   - Configure backup schedules
   - Test all functionality

### Scaling Considerations
- Horizontal scaling with load balancers
- Database read replicas
- Redis clustering
- Microservices architecture
- CDN for static assets

## 🤝 Contributing

### Development Guidelines
1. Follow PEP 8 for Python code
2. Use TypeScript for React components
3. Write comprehensive tests
4. Update documentation
5. Follow Git workflow

### Code Style
- Python: Black formatter
- JavaScript/TypeScript: ESLint + Prettier
- Commit messages: Conventional Commits

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Documentation
- API Documentation: `/docs` endpoint
- User Guide: Available in `/docs` folder
- Developer Guide: `/docs/developer.md`

### Getting Help
- Check the troubleshooting guide
- Review logs for error details
- Consult API documentation
- Open GitHub issues for bugs

### Common Issues
1. **Database Connection**: Check PostgreSQL service status
2. **Redis Connection**: Verify Redis is running and accessible
3. **Authentication**: Ensure JWT secret is properly configured
4. **Router Integration**: Verify API access on network devices

## 🗺️ Roadmap

### Version 1.1 (Upcoming)
- [ ] Multi-language support (i18n)
- [ ] Advanced reporting and analytics
- [ ] Mobile application
- [ ] Advanced network monitoring
- [ ] Automated backup system

### Version 1.2 (Future)
- [ ] Kubernetes deployment
- [ ] Microservices architecture
- [ ] Advanced CRM integration
- [ ] AI-powered analytics
- [ ] White-label customization

---

## 📞 Contact

For questions, support, or contributions:
- Email: support@ibniwali.com
- GitHub Issues: https://github.com/yourusername/ibni-wali-isp/issues
- Documentation: https://docs.ibniwali.com

**Built with ❤️ for ISPs worldwide**