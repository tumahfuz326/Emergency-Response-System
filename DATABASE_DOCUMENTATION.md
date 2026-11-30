# Database and Backend Documentation

## 1. Database Technology
The project uses Supabase as its backend database
and authentication service.

## 2. Database Connection
The supabase_client.py module initializes the
Supabase client using credentials stored in
the .env file.

## 3. Authentication
The manager_login() function authenticates
managers using their email and password.

## 4. Session Management
After successful authentication, the access
token is configured for database requests.

## 5. Logout
The manager_logout() function signs out
the authenticated manager.

## 6. Security
Database credentials are stored in environment
variables and are not included in the GitHub
repository.