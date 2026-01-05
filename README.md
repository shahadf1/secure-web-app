# secure-web-app
security project

Overview:
In this project, we created a web app using the Flask framework. We also attempted to secure it against various vulnerabilities such as SQL Injections, Insecure Password Storage, Cross-site Scripting (XSS), and unauthorized usage. Our application features rudimentary user registration, login, and dashboard functions while observing necessary security protocols.

How to Run the Application: 

1/ Install Requirements: 
 Python 3.8+ 
Flask 
Flask-Bcrypt 
SQLite (built-in) 
OpenSSL (for HTTPS) 

2/ Run the App: 
bash 
Copy code 
python app_final.py 

 
3/ Access the App: 
Open http://127.0.0.1:5000 in a browser. 



How to Test Security Features ?
To ensure the application is secure against common vulnerabilities, the following tests can be performed: 

SQL Injection: 

  Attempt to log in using the following input as the username or password: 
  ' OR '1'='1 
  Expected Result:The login attempt should fail. This confirms that parameterized queries or prepared statements are used to prevent SQL injection. 

Cross-Site Scripting (XSS): 

  Try submitting the following input in a comment field or any user-generated content area: 
  <script>alert("XSS")</script> 

  Expected Result: The input should be properly escaped, and no alert box should appear. This demonstrates that the application neutralizes potentially dangerous scripts to prevent XSS attacks. 

Password Security: 

  Inspect the user records in the database to ensure passwords are not stored in plain text. 
  Expected Result: Passwords should be stored as cryptographic hashes (using bcrypt). This prevents password disclosure even if the database is compromised. 
  
Access Control: 

  While logged in as a non-admin user, try to directly access restricted endpoints such as: /admin 
  Expected Result:The system should prevent access by either redirecting to a login page or showing an access denied message. This confirms that role-based access control is correctly implemented. 



  
