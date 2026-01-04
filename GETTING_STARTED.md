# ENTRY POINTS & GETTING STARTED

## 🚀 WHERE TO START

Welcome! Here's how to get started with the Partner Content Ingestion project.

---

## 📖 Read These First

### 1. **DELIVERY_SUMMARY.md** (5 min read)
   - Overview of what was delivered
   - Key features and metrics
   - Project structure
   - **Start here for executive summary**

### 2. **QUICKSTART.md** (10 min read)
   - Quick reference guide
   - Common commands
   - Basic troubleshooting
   - **Read this next for quick commands**

### 3. **README.md** (20 min read)
   - Complete project documentation
   - Architecture diagram
   - Full setup instructions
   - API endpoints
   - Configuration guide
   - **Essential for full understanding**

---

## 🎯 QUICK SETUP (5 minutes)

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Start all services
docker-compose up --build

# 3. In another terminal, run migrations
docker-compose exec web python manage.py migrate

# 4. Test the API
curl http://localhost:8000/api/shows/
```

**That's it!** Your API is now running on port 8000.

---

## 🔍 EXPLORE THE PROJECT

### For Frontend/API Integration
→ **API_DOCUMENTATION.md**
- All endpoints
- Query parameters
- Response formats
- Curl examples
- Python code examples

### For Deployment & DevOps
→ **DEPLOYMENT.md**
- Staging setup
- Production AWS deployment
- Docker customization
- Monitoring setup
- Scaling strategies

### For Development & Maintenance
→ **USEFUL_COMMANDS.sh**
- Database commands
- Testing commands
- Debugging commands
- Performance monitoring
- Cleanup procedures

### For Architecture Understanding
→ **PROJECT_STRUCTURE.md**
- Complete file listing
- Data models
- Service descriptions
- Test coverage details
- Implementation checklist

---

## 💻 COMMON WORKFLOWS

### 🧪 Running Tests
```bash
docker-compose exec web pytest -v
```

### 📊 Manually Triggering Ingestion
```bash
docker-compose exec web python manage.py ingest_content
```

### 🔍 Checking System Health
```bash
docker-compose exec web python manage.py health_check --verbose
```

### 📝 Viewing Logs
```bash
docker-compose logs -f web  # Application logs
docker-compose logs -f celery  # Celery worker logs
```

### 🗄️ Database Access
```bash
docker-compose exec db psql -U postgres -d content_ingestion
```

### 💾 Redis Access
```bash
docker-compose exec redis redis-cli
```

---

## 📁 KEY DIRECTORIES

```
app/shows/              ← TV Shows models and API
app/ingestion/          ← Content ingestion logic
app/ingestion/services/ ← Core services (Fetcher, Validator, etc.)
app/ingestion/tests/    ← Test suite (25 tests)
docker/                 ← Docker configuration
```

---

## 🛠️ KEY FILES TO UNDERSTAND

### Configuration
- `app/settings.py` - All Django settings
- `.env.example` - Environment variables
- `docker-compose.yml` - Docker services

### Models & APIs
- `app/shows/models.py` - Show database model
- `app/shows/views.py` - API endpoints
- `app/shows/serializers.py` - Data serialization

### Ingestion Logic
- `app/ingestion/services/fetcher.py` - Fetch from TVMaze
- `app/ingestion/services/validator.py` - Validate data
- `app/ingestion/services/mapper.py` - Map to model
- `app/ingestion/services/duplicate_detector.py` - Detect duplicates
- `app/ingestion/tasks.py` - Celery tasks

### Tests
- `app/ingestion/tests/` - Complete test suite (25 tests)

---

## 🔗 QUICK API EXAMPLES

### List shows
```bash
curl http://localhost:8000/api/shows/
```

### Search
```bash
curl "http://localhost:8000/api/shows/?search=Breaking"
```

### Get details
```bash
curl http://localhost:8000/api/shows/1/
```

### Get stats
```bash
curl http://localhost:8000/api/shows/stats/
```

---

## ⚠️ TROUBLESHOOTING

### "Connection refused"
```bash
# Wait a few seconds, services might still be starting
sleep 5
curl http://localhost:8000/api/shows/
```

### "Table does not exist"
```bash
docker-compose exec web python manage.py migrate
```

### "No module named X"
```bash
docker-compose build --no-cache web
docker-compose restart web
```

### Clear everything and start fresh
```bash
docker-compose down -v
docker-compose up --build
docker-compose exec web python manage.py migrate
```

---

## 📚 DOCUMENTATION ROADMAP

```
START HERE
    ↓
DELIVERY_SUMMARY.md (Overview)
    ↓
QUICKSTART.md (Quick reference)
    ↓
README.md (Complete guide)
    ↓
For specific needs:
├─→ API_DOCUMENTATION.md (API integration)
├─→ DEPLOYMENT.md (Production setup)
├─→ PROJECT_STRUCTURE.md (Architecture)
└─→ USEFUL_COMMANDS.sh (Command reference)
```

---

## 🚀 DEPLOYMENT CHECKLIST

Before deploying to production, follow **DEPLOYMENT.md** which includes:

- [ ] Set SECRET_KEY in .env
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Setup database backups
- [ ] Enable Redis persistence
- [ ] Configure logging
- [ ] Setup health checks
- [ ] Test all endpoints
- [ ] Run full test suite
- [ ] Setup monitoring

---

## 💡 PRO TIPS

1. **Use Docker aliases** for quicker commands:
   ```bash
   alias dc='docker-compose'
   alias dce='docker-compose exec'
   ```

2. **Keep logs visible:**
   ```bash
   # In one terminal
   docker-compose logs -f
   ```

3. **Use hot reload for development:**
   Edit code → file is live in container (volumes mounted)

4. **Monitor resource usage:**
   ```bash
   docker stats
   ```

5. **Quick database access:**
   ```bash
   docker-compose exec db psql -U postgres -d content_ingestion
   ```

---

## 🎓 LEARNING THE CODEBASE

### For Newcomers (2-3 hours)

1. **Read these files in order:**
   - `README.md` - Understand the project
   - `app/shows/models.py` - See the data model
   - `app/shows/views.py` - See the API
   - `app/ingestion/services/fetcher.py` - See how data is fetched

2. **Run a test:**
   ```bash
   docker-compose exec web pytest app/ingestion/tests/test_validator.py -v
   ```

3. **Make a simple change:**
   - Edit a file in app/
   - Restart the service
   - Test via API

### For Intermediate Users (1 day)

1. **Understand the flow:**
   - API request → View → Service → Database
   - Ingestion → Fetcher → Validator → Mapper → DB

2. **Modify the ingestion:**
   - Change TVMaze endpoint
   - Add new fields
   - Modify validation

3. **Add tests:**
   - Add test in test suite
   - Run tests
   - Verify coverage

### For Advanced Users (ongoing)

1. **Optimize performance:**
   - Analyze slow queries
   - Add caching
   - Optimize database

2. **Scale the application:**
   - Run multiple workers
   - Load balancing
   - Database replication

3. **Deploy to production:**
   - Follow DEPLOYMENT.md
   - Setup monitoring
   - Configure auto-scaling

---

## 📞 GETTING HELP

### Documentation
- 📖 README.md - Complete guide
- 🚀 DEPLOYMENT.md - Production setup
- 🔗 API_DOCUMENTATION.md - API reference
- ⚡ USEFUL_COMMANDS.sh - Quick commands
- 📋 PROJECT_STRUCTURE.md - Architecture

### Commands
```bash
# View command help
docker-compose exec web python manage.py help

# Check specific command
docker-compose exec web python manage.py help ingest_content

# Run health check
docker-compose exec web python manage.py health_check --verbose
```

### Logs
```bash
docker-compose logs -f web
docker-compose logs -f celery
docker-compose logs -f db
```

---

## ✅ SUCCESS INDICATORS

You'll know everything is working when:

- ✅ `docker-compose ps` shows all 5 services as healthy
- ✅ `curl http://localhost:8000/api/shows/` returns JSON
- ✅ `docker-compose exec web pytest` shows all tests passing
- ✅ `docker-compose exec web python manage.py health_check` shows all green

---

## 🎯 NEXT STEPS

1. **Immediate:** Run `docker-compose up --build` and test the API
2. **Short-term:** Read README.md and explore the code
3. **Medium-term:** Run tests and understand the flow
4. **Long-term:** Deploy to staging/production using DEPLOYMENT.md

---

## 📝 PROJECT INFORMATION

- **Name:** Partner Content Ingestion
- **Version:** 1.0.0
- **Status:** ✅ Production Ready
- **Stack:** Python 3.11 + Django 4.2 + PostgreSQL + Redis
- **Tests:** 25 comprehensive tests
- **Documentation:** 5 detailed guides

---

**Ready to get started?**
```bash
cp .env.example .env
docker-compose up --build
docker-compose exec web python manage.py migrate
curl http://localhost:8000/api/shows/
```

Happy coding! 🚀
