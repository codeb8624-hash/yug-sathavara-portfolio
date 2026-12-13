# Yug Sathavara — Developer Portfolio

A personal developer portfolio showcasing projects, technical skills, experience, and development journey.

## About

This portfolio represents **Yug Sathavara**, an aspiring Software Developer focused on Python Backend Development and AI-powered applications.

The website highlights practical projects, technical knowledge, and experience in building web applications, APIs, and Android applications.

## Tech Stack

### Frontend
- HTML5
- Tailwind CSS
- JavaScript

### Backend
- Python
- FastAPI
- SQLAlchemy
- REST APIs

### Database
- MySQL

### Tools & Technologies
- Git & GitHub
- XAMPP
- JWT Authentication

## Features

- Responsive portfolio website
- Personal introduction and about section
- Featured development projects
- Technical skills showcase
- Education and experience sections
- Contact form with backend integration
- Admin interface for managing inquiries
- API-based backend architecture
- Authentication and security features

## Project Structure

```text
yug-sathavara-portfolio/
│
├── assets/
│   └── resume/
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
│
├── index.html
├── resume.html
├── README.md
└── .gitignore
```

*The structure above is illustrative; update it to match the actual repository.*

## Getting Started

### Prerequisites

- Python 3.10 or later
- MySQL
- XAMPP or another MySQL server
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/codeb8624-hash/yug-sathavara-portfolio.git
cd yug-sathavara-portfolio
```

### 2. Configure the Backend

Navigate to the backend directory:

```bash
cd backend
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your local environment file using `.env.example` as a reference.

Configure the required database connection and application settings in your local `.env` file. Never commit this file.

### 3. Start the Backend

Use the project's configured FastAPI entry point. For example:

```bash
uvicorn app.main:app --reload
```

The exact module path may differ depending on the project configuration.

### 4. Run the Frontend

Open `index.html` in a browser or use a local development server.

## Security Notes

- Keep environment variables and credentials private.
- Never commit `.env` files.
- Do not upload database backups or files containing personal information.
- Use `.env.example` for documenting required configuration variables.
- Keep production secrets outside the repository.

## Developer

**Yug Sathavara**

Aspiring Software Developer  
Python Backend Developer | AI Application Developer

Anand, Gujarat, India

## Connect

- GitHub: [@codeb8624-hash](https://github.com/codeb8624-hash)

---

*Built with curiosity, consistency, and a passion for software development.*
