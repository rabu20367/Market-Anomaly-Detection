# Security Policy

**Author:** Hasibur Rashid  
**Email:** atm.hasibur.rashid20367@gmail.com

## Security Measures

### 1. Input Validation
- All user inputs are validated before processing
- Data size limits enforced (max 10MB files, 100k data points)
- Malicious file uploads prevented through file type validation
- Path traversal attacks prevented through filename sanitization

### 2. Model Security
- Input data validation before model training and prediction
- NaN and infinite value detection and handling
- Model serialization with secure file handling

### 3. Web Security
- Flask application with security headers
- Rate limiting implemented (100 requests/minute)
- Session timeout configured (1 hour)
- Debug mode disabled in production

### 4. Data Protection
- No sensitive data stored in plain text
- Logging configured for security events
- File access restricted to authorized directories

### 5. Dependencies
- Regular dependency updates checked
- Known vulnerabilities monitored
- Minimal dependency footprint

## Reporting Security Issues

If you discover a security vulnerability, please report it to:
- **Email:** atm.hasibur.rashid20367@gmail.com
- **Subject:** Security Vulnerability Report

Please include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact assessment
- Suggested fixes (if any)

## Security Updates

This project follows semantic versioning for security updates:
- **PATCH** (1.0.x): Security fixes
- **MINOR** (1.x.0): New features with security considerations
- **MAJOR** (x.0.0): Breaking changes with security implications

## Best Practices

1. **Regular Updates**: Keep dependencies updated
2. **Input Validation**: Always validate user inputs
3. **Error Handling**: Implement proper error handling
4. **Logging**: Monitor security events
5. **Testing**: Regular security testing

## Compliance

This project follows:
- OWASP Top 10 security guidelines
- Python security best practices
- Financial data handling standards
