# Doctor Appointment System

A FastAPI-based doctor appointment management system with role-based access control (RBAC) for doctors and patients.

## Features

- User authentication with JWT tokens
- Role-based access control (Doctor/Patient)
- Doctor availability management
- Appointment booking and cancellation
- Password reset functionality

## Tech Stack

- **Backend**: FastAPI (Python 3.13)
- **Database**: MySQL 8.4
- **ORM**: SQLAlchemy
- **Authentication**: OAuth2 with JWT
- **Containerization**: Docker & Docker Compose

---

## Setup Instructions

### Prerequisites

- Docker and Docker Compose installed
- Python 3.13+ (for local development)
- MySQL 8.4+ (for local development)

### Option 1: Run with Docker Compose (Recommended)

1. **Clone the repository**

```bash
git clone <repository-url>
cd <project-directory>
```

2. **Start the application**

```bash
# Make sure MySQL (3306) and FastAPI (8000) ports are free
docker-compose up
```

This will:

- Build the FastAPI application container
- Pull and start MySQL 8.4 container
- Create the `Users` database
- Start the application on `http://localhost:8000`

3. **Access the application**

- API: `http://localhost:8000`
- Interactive API docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

4. **Stop the application**

```bash
docker-compose down
```

5. **Stop and remove volumes (clean slate)**

```bash
docker-compose down -v
```

### Option 2: Run Locally

1. **Update database.py file**

```bash
update DB_HOST = localhost
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Start MySQL**
   Ensure MySQL is running on `localhost:3306` with:

- Root password: `paw4819`
- Database: `Users`

4. **Set environment variables**

```bash
export DATABASE_URL="mysql+mysqlconnector://root:paw4819@localhost/Users"
```

5. **Run the application**

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

6. **Access the application**

- API: `http://localhost:8000`
- Interactive API docs: `http://localhost:8000/docs`

---

## Authentication Flow

### 1. User Registration

- **Endpoint**: `POST /auth/register`
- Users register with email, password, name, role (doctor/patient), and optional speciality (for doctors)
- Passwords are hashed using bcrypt before storage
- Email uniqueness is enforced

### 2. User Login

- **Endpoint**: `POST /auth/login`
- Users authenticate with email (as username) and password
- System validates credentials against hashed password in database
- Upon success, generates JWT access token with user email as subject
- Token is returned to client for subsequent authenticated requests

### 3. Token-Based Authentication

- All protected endpoints require JWT token in Authorization header
- Format: `Authorization: Bearer <token>`
- Token contains user email, which is used to fetch user details
- `get_current_user` dependency extracts and validates token on each request

### 4. Password Reset Flow

- **Request Reset**: `POST /auth/forgot-password`
    - User provides email
    - System generates UUID reset token (valid for 15 minutes)
    - Token stored in mock store with expiry
    - In production, token would be sent via email

- **Confirm Reset**: `POST /auth/reset-password`
    - User provides reset token and new password
    - System validates token and expiry
    - Password is hashed and updated
    - Token is invalidated after use

---

## RBAC Design (Role-Based Access Control)

### Roles

1. **Doctor**
    - Can set their availability schedules
    - Can view their appointments
    - Cannot book appointments or view other doctors

2. **Patient**
    - Can view all doctors
    - Can view doctor availability
    - Can book appointments
    - Can cancel their own appointments
    - Cannot set availability

### Authorization Mechanism

1. **Token Extraction**: `get_current_user` dependency extracts JWT token from request
2. **User Identification**: Token payload contains user email, used to fetch User object from database
3. **Role Verification**: Each repository function checks `current_user.role` against allowed roles
4. **Access Control**:
    - Doctor endpoints (`/doctor/*`) verify `role == "doctor"`
    - Patient endpoints (`/patient/*`) verify `role == "patient"`
    - Unauthorized access raises HTTP 403 Forbidden

### Protected Endpoints

**Doctor APIs** (Requires `role: doctor`)

- `POST /doctor/set-availability` - Set available time slots
- `GET /doctor/appointments` - View upcoming appointments

**Patient APIs** (Requires `role: patient`)

- `GET /patient/doctors` - List all doctors
- `GET /patient/doctors/{doctor_id}/availability` - View doctor's available slots
- `POST /patient/appointments` - Book appointment (handled prevention of double booking)
- `PUT /patient/appointment/cancel` - Cancel appointment

### Security Features

- **Password Hashing**: bcrypt with automatic salt generation
- **JWT Tokens**: Stateless authentication with expiration
- **Role Enforcement**: Every protected endpoint validates user role
- **Ownership Validation**: Users can only modify their own resources (e.g., cancel own appointments)
- **SQL Injection Protection**: SQLAlchemy ORM with parameterized queries
- **Request Validation**: Strict data validation and sanitization using Pydantic Schemas, ensuring only correctly formatted data (dates, times, and roles) enters the system.

---

## API Documentation

Once the application is running, visit:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Environment Variables

| Variable              | Default                                           | Description                |
|-----------------------|---------------------------------------------------|----------------------------|
| `DATABASE_URL`        | `mysql+mysqlconnector://root:paw4819@mysql/Users` | Database connection string |
| `MYSQL_ROOT_PASSWORD` | `your MySQL DB password`                          | MySQL root password        |
| `MYSQL_DATABASE`      | `Users`                                           | MySQL database name        |

---

## Database Schema

The system uses the following main tables:

- **Users**: Stores user credentials, roles, and profile information
- **DoctorAvailability**: Stores doctor schedule and available time slots
- **Appointments**: Stores appointment bookings with doctor-patient relationships

---

## Development

### Running in Development Mode

The application runs with `--reload` flag by default, which auto-restarts on code changes.

### Database Migrations

Ensure database tables are created before first use. You may need to run migrations or table creation scripts (add as
needed in your project).

---

## Troubleshooting

**Database connection fails**:

- Ensure MySQL container is fully started before the app container
- Check credentials match in both `docker-compose.yml` and application config

**Port already in use**:

- Change port mappings in `docker-compose.yml` if 8000 or 3306 are occupied

**Permission denied errors**:

- On Linux, you may need to run Docker commands with `sudo`
- Or add your user to the docker group: `sudo usermod -aG docker $USER`
