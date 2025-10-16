# 🚨 Vulnerable Django Application 🚨

**WARNING: This application contains intentional security vulnerabilities for educational purposes only. DO NOT use in production!**

## Overview

This is a full-stack Django application designed to demonstrate common web application security vulnerabilities. It's intended for educational purposes, security testing, and learning about web application security.

## 🎯 Vulnerabilities Included

### 1. SQL Injection
- **Location**: Login form, search functionality, raw SQL endpoint
- **Impact**: Unauthorized database access, data extraction, privilege escalation
- **Test**: Try `admin' OR '1'='1` in the login form

### 2. Cross-Site Scripting (XSS)
- **Location**: Blog posts, comments, user input fields
- **Impact**: Session hijacking, credential theft, defacement
- **Test**: Insert `<script>alert('XSS')</script>` in post content

### 3. Cross-Site Request Forgery (CSRF)
- **Location**: All forms (CSRF protection disabled)
- **Impact**: Unauthorized actions on behalf of users
- **Test**: Create malicious forms that submit to the application

### 4. XML External Entity (XXE)
- **Location**: XML processor, file upload with XML files
- **Impact**: Local file reading, SSRF attacks, information disclosure
- **Test**: Upload XML with `<!ENTITY xxe SYSTEM "file:///etc/passwd">`

### 5. Insecure Direct Object Reference (IDOR)
- **Location**: User profiles, admin logs, secret data endpoints
- **Impact**: Unauthorized access to other users' data
- **Test**: Change user ID in URL to access other profiles

### 6. Path Traversal
- **Location**: File upload functionality
- **Impact**: Unauthorized file system access
- **Test**: Upload files with names like `../../../etc/passwd`

### 7. Information Disclosure
- **Location**: Debug endpoints, error messages, admin logs
- **Impact**: Sensitive information exposure
- **Test**: Access `/debug/settings/` or `/debug/secret/`

### 8. Insecure Authentication
- **Location**: Login system, password handling
- **Impact**: Weak authentication, credential exposure
- **Test**: Use weak passwords, check password hashing

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd sybauPython
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open your browser to `http://127.0.0.1:8000/`
   - Default users: `admin/admin123`, `user1/password`, `test/test123`

## 🧪 Testing Vulnerabilities

### SQL Injection Testing
1. Go to the login page
2. Try these payloads:
   - Username: `admin' OR '1'='1`
   - Username: `' OR 1=1 --`
   - Use the raw SQL endpoint for direct database access

### XSS Testing
1. Create a new blog post
2. Insert HTML/JavaScript in the content:
   ```html
   <script>alert('XSS')</script>
   <img src=x onerror=alert('XSS')>
   ```

### XXE Testing
1. Go to XML Processor page
2. Submit this payload:
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>
   <foo>&xxe;</foo>
   ```

### IDOR Testing
1. Log in and go to dashboard
2. Try accessing other user profiles:
   - `/profile/1/`
   - `/profile/2/`
   - `/profile/999/`

### Path Traversal Testing
1. Go to File Upload page
2. Upload a file with name: `../../../etc/passwd`

## 📁 Project Structure

```
sybauPython/
├── manage.py
├── requirements.txt
├── README.md
├── vulnerable_django/
│   ├── __init__.py
│   ├── settings.py          # Vulnerable settings
│   ├── urls.py             # Vulnerable URL routing
│   └── wsgi.py
├── vulnerable_app/
│   ├── __init__.py
│   ├── models.py           # Vulnerable models
│   ├── views.py            # Vulnerable views
│   ├── forms.py            # Vulnerable forms
│   └── urls.py             # Vulnerable app URLs
└── templates/
    ├── base.html
    ├── index.html
    ├── login.html
    ├── create_post.html
    ├── post_detail.html
    ├── dashboard.html
    ├── file_upload.html
    ├── xml_processor.html
    └── raw_sql.html
```

## ⚠️ Security Warnings

- **NEVER** deploy this application to production
- **NEVER** use this code as a reference for secure applications
- This application is designed to be vulnerable for educational purposes
- Always use proper security practices in real applications

## 🛡️ Secure Alternatives

For secure Django development, consider:
- Enable CSRF protection
- Use parameterized queries
- Implement proper input validation
- Use Django's built-in security features
- Follow OWASP guidelines
- Regular security audits

## 📚 Learning Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Django Security](https://docs.djangoproject.com/en/stable/topics/security/)
- [Web Application Security Testing](https://owasp.org/www-project-web-security-testing-guide/)

## 🤝 Contributing

This is an educational project. Contributions that add more vulnerabilities (for educational purposes) or improve documentation are welcome.

## 📄 License

This project is for educational purposes only. Use at your own risk.

---

**Remember: This application is intentionally vulnerable. Use it responsibly for educational purposes only!**
