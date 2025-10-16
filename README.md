# 🔗 URL Shortener with Analytics

A modern, containerized URL shortener service built with FastAPI, Django, and Telegram integration. Features high-performance URL shortening, comprehensive analytics dashboard, and a Telegram bot for easy access.

## 🚀 Features

- **URL Shortening**: Create short URLs with custom codes and expiration dates
- **Analytics Dashboard**: Track clicks, geographic data, referrers, and user agents
- **Telegram Bot**: Shorten URLs and check stats directly via Telegram
- **RESTful API**: FastAPI-powered API with automatic documentation
- **Admin Interface**: Django admin for data management and analytics
- **Dockerized**: Complete containerization with Docker Compose
- **Modern Stack**: FastAPI, Django, SQLAlchemy 2.0, Pydantic 2.0, PostgreSQL

## 🏗️ Architecture

![Architecture Diagram](architecture.png)

## 🛠️ Quick Start

### 1. Clone and Setup

```
git clone <repository-url>
cd url-shortener
```

### 2. Environment Configuration
```cp .env.example .env```

Update .env file:

### 3. Start Services
```docker compose up --build```