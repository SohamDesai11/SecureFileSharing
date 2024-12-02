
# SEP300 Assignment Template

Prerequisites

1) Python and Django Installed 
=Ensure you have Python 3.8+ and Django Installed in your environment. If you don't know if you have python downloaded copy this code and paste onto the terminal: 
python --version

2) Django 4.0 +
- To check if Django is already installed copy this code and paste onto the terminal 
python -m django --version

- To download Django copy this code and paste onto the terminal:
pip install Django


3) Pytest Installation
- Install pytest and the required plugins: copy this code and paste onto the terminal 
pip install pytest pytest-django

4)Database Setup
- Migrate the database before running the tests: copy this code and paste onto the terminal 
python manage.py migrate

4) Test Configuration
- Update the pytest.ini file in the project root (if necessary) to match your project settings. Ensure the DJANGO_SETTINGS_MODULE environment variable is set to your Django settings module.


# Running the Tests

1. Run All Tests
- To execute all the test cases, use the following command: copy this code and paste onto the terminal
pytest


2. HTML Report
- Generate an HTML report for a comprehensive test summary:copy this code and paste onto the terminal
The generated report (report.html) will be saved in the current directory and can be opened in any web browser.

pytest --html=report.html


# Key Testing 

1) User Registration and Authentication Tests
- Validates user sign-up, login, and access permissions.

2) File Upload and Download Tests
- Ensures encrypted uploads, correct decryption, and unauthorized access prevention.

3) File Sharing Tests
- Verifies that files can only be shared and accessed by authorized users.

4) Security and Integrity Tests
- Includes tests for encryption, hashing (SHA-256), tampering detection, and protection against vulnerabilities like SQL injection and XSS.

5) Edge Case Tests
- Checks behavior for large files, unsupported file types, and invalid input scenarios.


# Troubleshooting

1) Database Issues: Ensure migrations are up to date using 
python manage.py migrate.

2) Modules: Install required dependencies with pip install -r requirements.txt.

3) Test Failures: Review the test output for details on failures and re-run with -v for more information.
