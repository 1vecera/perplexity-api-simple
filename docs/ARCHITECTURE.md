# Architecture & Deployment Guide

## Development vs Production

This repository is the **development** directory. If you have deployed to production using the install script, your production copy lives separately.

### Development Directory (this repo)

This is where you:
- Make code changes
- Test new features
- Update documentation
- Commit to git

### Production Directory (after install)

Production is managed separately. Do not run `docker-compose up` or `./START.sh` directly from this development directory if you have a production install.

## Starting the Service

### Using systemd (recommended):
```bash
sudo systemctl start perplexity-api
sudo systemctl stop perplexity-api
sudo systemctl restart perplexity-api
```

### Using the production directory:
```bash
cd ~/Projects/Programs/perplexity-api-simple
./START.sh
```

### Recovery if broken:
```bash
cd ~/Projects/Programs/perplexity-api-simple
./RECOVER.sh
```

## Deploying Changes

When ready to deploy your changes to production:
```bash
./scripts/deploy-to-production.sh
```

This will:
1. Stop production
2. Backup your settings
3. Copy new code to production
4. Restore settings
5. Rebuild and restart

---

**Remember:** Production = your install location, Development = this git clone!
