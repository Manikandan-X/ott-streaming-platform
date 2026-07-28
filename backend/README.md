# 🎬 OTT Streaming Platform Backend

A production-style REST API backend for an OTT (Over-The-Top) Streaming Platform built using **FastAPI**.

The application provides secure authentication, subscription management, API key protection, media streaming, profile management, favorites, watch history, and complete admin management for movies, series, and music.

The backend follows a clean layered architecture using the Repository-Service pattern to keep business logic separated from database operations.

---

# Project Overview

This project simulates a real-world OTT streaming platform similar to Netflix, Amazon Prime Video, Disney+ Hotstar, or Spotify.

Users can:

- Register and Login
- Purchase subscription plans
- Stream Movies
- Stream Series
- Stream Music
- Add favorites
- Track watch history
- Manage profile
- Generate secure API Keys

Administrators can:

- Manage Users
- Upload Movies
- Upload Series
- Upload Music
- Upload Thumbnails
- Enable / Disable Content
- Manage Subscription Plans
- Manage Categories
- View Dashboard Statistics

---

# Main Features

## Authentication

- User Registration
- User Login
- JWT Authentication
- Refresh Tokens
- Change Password
- Logout

---

## Authorization

- User Role
- Admin Role

Role-based endpoint protection using FastAPI dependencies.

---

## Subscription System

- Free Plan
- Basic Plan
- Premium Plan

Supports

- Active subscriptions
- Subscription expiry
- Auto renewal flag
- Subscription validation
- Plan-level content access

---

## API Key Management

Every authenticated user can

- Generate API Key
- Regenerate API Key
- Revoke API Key

Streaming endpoints require

- JWT Token
- API Key

which provides two layers of security.

---

## Streaming

Supports

- Movie Streaming
- Series Streaming
- Music Streaming
- Thumbnail Streaming

Streaming is protected by

- JWT Authentication
- API Key Validation
- Active Subscription
- Plan Level Validation

---

## Content Management

Admin can

- Upload Video
- Upload Music
- Upload Thumbnail
- Create Content
- Update Content
- Delete Content

Deleting content automatically removes uploaded files from storage.

---

## Categories

Supports category management.

Examples

- Action
- Comedy
- Romance
- Thriller
- Horror
- Drama
- Sci-Fi

Categories are used while uploading content.

---

## Favorites

Users can

- Add Favorite
- Remove Favorite
- View Favorites

Duplicate favorites are prevented using database constraints.

---

## Watch History

Automatically stores

- watched videos
- watched music

Supports

- history list
- clear history

---

## Profile

User can

- View Profile
- Update Name
- Upload Avatar

---

## Admin Dashboard

Provides

- Total Users
- Total Content
- Total Categories
- Total Subscription Plans

---

# Technology Stack

## Backend

- Python 3.12
- FastAPI
- SQLAlchemy ORM
- Alembic
- Pydantic v2

---

## Database

PostgreSQL

---

## Authentication

- JWT
- OAuth2 Password Flow

---

## API Documentation

Swagger UI

```
/docs
```

ReDoc

```
/redoc
```

---

## File Storage

Local Storage

```
app/uploads/

videos/
music/
thumbnails/
avatars/
```

---

# Project Architecture

This project follows a layered architecture.

```
                Client
                   │
                   │
             FastAPI Router
                   │
                   ▼
             Service Layer
                   │
                   ▼
          Repository Layer
                   │
                   ▼
             SQLAlchemy ORM
                   │
                   ▼
             PostgreSQL Database
```

Business logic never directly interacts with SQLAlchemy models.

Every request flows through

```
Router

↓

Service

↓

Repository

↓

Database
```

---

# Folder Structure

```
backend/

│
├── alembic/
│
├── app/
│
├── api/
│   └── v1/
│       └── routers/
│
├── constants/
│
├── core/
│
├── exceptions/
│
├── middleware/
│
├── models/
│
├── repositories/
│
├── schemas/
│
├── services/
│
├── uploads/
│   ├── avatars/
│   ├── music/
│   ├── thumbnails/
│   └── videos/
│
├── utils/
│
├── main.py
│
├── requirements.txt
│
└── README.md
```

---

# Design Pattern

This project uses the following patterns.

- Repository Pattern
- Service Layer Pattern
- Dependency Injection
- Layered Architecture
- RESTful API Design

---

# Database Models

The project contains the following models.

```
User

UserSubscription

SubscriptionPlan

Category

Content

Favorite

WatchHistory

ApiKey

RefreshToken
```

Each model is connected using SQLAlchemy relationships.

---

# Core Modules

Authentication

Subscription

Streaming

Content

Category

Favorites

Watch History

Profile

API Key

Admin

---

# Authentication Flow

```
Register

↓

Login

↓

Access Token

↓

Refresh Token

↓

Authenticated Requests
```

---

# Streaming Flow

```
User

↓

JWT Authentication

↓

API Key Validation

↓

Subscription Validation

↓

Plan Level Validation

↓

Return Media File
```

---

# Security Features

- JWT Authentication
- Password Hashing
- Refresh Tokens
- API Keys
- Role Based Authorization
- Protected Streaming
- Subscription Validation
- Plan Level Access
- Secure File Upload
- Input Validation
- Exception Handling
- Repository Layer Isolation

---

# Installation Guide

## Prerequisites

Before running the project, install the following software.

- Python 3.12+
- PostgreSQL
- Git
- pip
- Virtual Environment

---

# Clone Repository

```bash
git clone https://github.com/your-username/ott-streaming-platform.git

cd ott-streaming-platform/backend
```

---

# Create Virtual Environment

Windows

```bash
python -m venv venv
```

Activate

Command Prompt

```bash
venv\Scripts\activate
```

PowerShell

```powershell
.\venv\Scripts\Activate.ps1
```

Linux / macOS

```bash
source venv/bin/activate
```

---

# Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a file named

```
.env
```

inside the backend folder.

Example

```env
# ==========================
# Database
# ==========================

DATABASE_URL=postgresql://postgres:your_password@localhost:5432/ott_streaming_db

# ==========================
# JWT
# ==========================

SECRET_KEY=your-secret-key

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30

REFRESH_TOKEN_EXPIRE_DAYS=7

# ==========================
# Upload Folder
# ==========================

UPLOAD_FOLDER=app/uploads
```

Replace

```
your_password
```

with your PostgreSQL password.

---

# Database Setup

Create PostgreSQL database.

Example

```sql
CREATE DATABASE ott_streaming_db;
```

---

# Alembic Migration

Generate migration

```bash
alembic revision --autogenerate -m "initial migration"
```

Apply migration

```bash
alembic upgrade head
```

View migration history

```bash
alembic history
```

Current revision

```bash
alembic current
```

Downgrade one revision

```bash
alembic downgrade -1
```

---

# Running the Application

Start FastAPI server

```bash
uvicorn app.main:app --reload
```

Server

```
http://127.0.0.1:8000
```

Swagger

```
http://127.0.0.1:8000/docs
```

ReDoc

```
http://127.0.0.1:8000/redoc
```

---

# First Time Setup

After running migrations, insert initial subscription plans.

Example

| Plan | Level |
|------|------:|
| FREE | 1 |
| BASIC | 2 |
| PREMIUM | 3 |

Insert required categories.

Example

- Action
- Comedy
- Drama
- Horror
- Thriller
- Romance
- Adventure
- Animation
- Sci-Fi

The application is now ready.

---

# Upload Directory

Uploaded files are stored locally.

```
app/

└── uploads/

    ├── avatars/

    ├── thumbnails/

    ├── videos/

    └── music/
```

Folders are automatically created when files are uploaded.

---

# Supported Media Formats

### Video

- mp4
- webm
- mov

### Audio

- mp3
- wav

### Images

- jpg
- jpeg
- png
- webp

---

# Required Python Packages

Major packages used in this project.

| Package | Purpose |
|----------|----------|
| FastAPI | REST API Framework |
| SQLAlchemy | ORM |
| Alembic | Database Migration |
| Pydantic | Data Validation |
| psycopg2 | PostgreSQL Driver |
| python-jose | JWT Authentication |
| passlib | Password Hashing |
| bcrypt | Password Encryption |
| python-multipart | File Upload Support |
| Uvicorn | ASGI Server |

Install all packages

```bash
pip install -r requirements.txt
```

---

# Project Configuration

Application configuration is managed using environment variables.

Configuration includes

- Database Connection
- JWT Secret
- JWT Algorithm
- Token Expiry
- Upload Directory

This allows different configurations for

- Development
- Testing
- Production

without changing source code.

---

# Running in Development Mode

```bash
uvicorn app.main:app --reload
```

Advantages

- Auto reload
- Faster development
- Live code updates

---

# Running in Production

Example

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Production deployments can also use

- Gunicorn
- Nginx Reverse Proxy
- Docker
- Kubernetes

depending on deployment requirements.

---

# API Testing

The backend can be tested using

- Swagger UI
- Postman
- Insomnia
- Thunder Client (VS Code)

Swagger is available at

```
http://127.0.0.1:8000/docs
```

---

# Development Workflow

Typical workflow during development.

```
Create Feature

↓

Create SQLAlchemy Model

↓

Create Schema

↓

Create Repository

↓

Create Service

↓

Create Router

↓

Run Alembic Migration

↓

Test Using Swagger

↓

Frontend Integration
```

---

# Common Commands

Activate virtual environment

```bash
venv\Scripts\activate
```

Install packages

```bash
pip install -r requirements.txt
```

Run server

```bash
uvicorn app.main:app --reload
```

Create migration

```bash
alembic revision --autogenerate -m "migration_name"
```

Apply migration

```bash
alembic upgrade head
```

Check current revision

```bash
alembic current
```

Show migration history

```bash
alembic history
```

Deactivate virtual environment

```bash
deactivate
```

---

# Authentication Module

The authentication module is responsible for securely identifying users and protecting API endpoints.

It uses:

- JWT Authentication
- OAuth2 Password Flow
- Password Hashing
- Refresh Tokens

Every authenticated request requires a valid JWT Access Token.

---

# Registration Flow

When a new user registers, the following steps occur.

```
Client

↓

POST /auth/register

↓

Validate Request

↓

Check Email Exists

↓

Hash Password

↓

Save User

↓

Return User Details
```

### Registration Validation

The backend validates:

- Full Name
- Email Format
- Password Length
- Duplicate Email

Passwords are never stored in plain text.

---

# Password Hashing

Passwords are hashed using

```
bcrypt
```

before storing them in PostgreSQL.

Example

```
Plain Password

↓

bcrypt

↓

Hashed Password

↓

Database
```

This prevents attackers from reading passwords even if the database is compromised.

---

# Login Flow

The login endpoint uses OAuth2 Password Flow.

```
Client

↓

POST /auth/login

↓

Verify Email

↓

Verify Password

↓

Generate JWT

↓

Generate Refresh Token

↓

Return Tokens
```

Response

```json
{
    "access_token": "...",
    "refresh_token": "...",
    "token_type": "bearer"
}
```

---

# JWT Authentication

JWT (JSON Web Token) is used for stateless authentication.

Each token contains

- User ID
- Email
- Role
- Expiration Time

Protected endpoints verify the token before processing the request.

---

# JWT Flow

```
Login

↓

Access Token

↓

Client Stores Token

↓

Authorization Header

↓

FastAPI Dependency

↓

Current User

↓

Protected Endpoint
```

Authorization header

```
Authorization: Bearer <access_token>
```

---

# Access Token

The access token is short-lived.

Purpose

- Authenticate API requests
- Identify current user
- Reduce repeated database lookups

---

# Refresh Token

Refresh tokens allow users to obtain a new access token without logging in again.

Flow

```
Login

↓

Access Token

↓

Access Token Expires

↓

Refresh Token

↓

Generate New Access Token
```

This improves user experience while maintaining security.

---

# Logout

Logout invalidates the stored refresh token.

Flow

```
Logout

↓

Delete Refresh Token

↓

User Must Login Again
```

---

# Change Password

Authenticated users can update their password.

Flow

```
Current Password

↓

Verify Password

↓

Hash New Password

↓

Update Database
```

---

# Current User Endpoint

The authenticated user can retrieve profile information.

Endpoint

```
GET /auth/me
```

Returns

- User ID
- Name
- Email
- Role
- Verification Status

---

# Authentication Dependencies

FastAPI dependencies are used to protect endpoints.

Example

```
get_current_user()
```

This dependency

- Reads JWT
- Validates Token
- Decodes Payload
- Loads User
- Returns Current User

---

# Role-Based Authorization

The application supports two roles.

```
USER

ADMIN
```

Different endpoints require different roles.

Example

```
Admin Upload Content

↓

Current User

↓

Check Role

↓

ADMIN ?

↓

Allow Request

↓

Otherwise

403 Forbidden
```

---

# Authorization Flow

```
Request

↓

JWT Authentication

↓

Current User

↓

Role Validation

↓

Protected Endpoint
```

---

# API Key Module

Every authenticated user can generate an API Key.

API Keys are used to secure streaming endpoints.

---

# Why API Keys?

JWT identifies the user.

API Key identifies the application.

Streaming endpoints require both.

```
JWT

+

API Key

=

Access Media
```

This provides an additional security layer.

---

# API Key Flow

```
User Login

↓

Generate API Key

↓

Save API Key

↓

Client Stores Key

↓

Streaming Request

↓

Validate API Key

↓

Allow Access
```

---

# API Key Operations

Users can

- Generate API Key
- View API Key
- Regenerate API Key
- Revoke API Key

Only one active API Key exists per user.

---

# Protected Streaming Request

Streaming endpoints require

```
Authorization

Bearer <access_token>

+

X-API-Key

xxxxxxxxxxxxxxxx
```

Both values must be valid.

---

# Authentication Security

The backend provides the following security features.

- JWT Authentication
- Password Hashing
- Refresh Tokens
- Secure Password Verification
- API Key Validation
- OAuth2 Authentication
- Role-Based Authorization
- Dependency Injection
- Protected Streaming Endpoints

---

# Request Lifecycle

A protected request follows the sequence below.

```
Client

↓

JWT Token

↓

Decode Token

↓

Load User

↓

Validate Role

↓

Execute Service

↓

Repository

↓

Database

↓

Response
```

---

# Authentication Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login |
| POST | `/auth/refresh-token` | Generate new access token |
| GET | `/auth/me` | Current user profile |
| POST | `/auth/logout` | Logout |
| POST | `/auth/change-password` | Change password |

---

# API Key Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api-keys/generate` | Generate API key |
| GET | `/api-keys/my-key` | Get current API key |
| POST | `/api-keys/regenerate` | Generate new API key |
| DELETE | `/api-keys/revoke` | Revoke API key |

---

# Subscription Module

The subscription module controls user access to premium content.

Every user must have an active subscription before streaming any protected media.

The application currently supports three subscription plans.

| Plan | Level | Access |
|------|------:|--------|
| FREE | 1 | Free Content |
| BASIC | 2 | Free + Basic Content |
| PREMIUM | 3 | Free + Basic + Premium Content |

The subscription level determines which content a user is allowed to stream.

---

# Subscription Database Structure

Each subscription is linked to

- User
- Subscription Plan

Relationship

```
User

↓

UserSubscription

↓

SubscriptionPlan
```

Each content item is also linked to a subscription plan.

```
Content

↓

SubscriptionPlan
```

This relationship allows the backend to determine whether the user's subscription is sufficient to access a particular movie, series, or music file.

---

# Subscription Workflow

```
User Purchases Plan

↓

Create User Subscription

↓

Store Start Date

↓

Store End Date

↓

Status = ACTIVE

↓

Streaming Allowed
```

---

# Subscription Status

Subscriptions can have the following states.

- ACTIVE
- EXPIRED
- CANCELLED

Only ACTIVE subscriptions are allowed to access protected content.

---

# Plan Level System

Each subscription plan has a numeric level.

Example

| Plan | Level |
|------|------:|
| FREE | 1 |
| BASIC | 2 |
| PREMIUM | 3 |

Each content item is also assigned a required plan.

Example

| Movie | Required Plan |
|---------|--------------|
| Movie A | FREE |
| Movie B | BASIC |
| Movie C | PREMIUM |

---

# Plan Level Validation

Before streaming begins, the backend compares

```
User Plan Level

VS

Content Plan Level
```

Example

```
User

↓

BASIC

(Level 2)

↓

Premium Movie

(Level 3)

↓

Access Denied
```

Another example

```
User

↓

PREMIUM

(Level 3)

↓

Basic Movie

(Level 2)

↓

Access Granted
```

---

# Subscription Validation Flow

```
Streaming Request

↓

Read JWT

↓

Read API Key

↓

Load Current User

↓

Load Active Subscription

↓

Compare Plan Levels

↓

Access Granted

OR

Access Denied
```

---

# Plan Level Comparison

The backend performs a simple comparison.

```
User Plan Level

>=

Content Plan Level
```

If the user's level is lower than the required content level,

the request is rejected.

Example

```
2 >= 3

False

↓

403 Forbidden
```

---

# Subscription Upgrade

If a user attempts to access content that requires a higher subscription,

the backend returns an error indicating that the user must upgrade their subscription.

Example

```
Basic User

↓

Premium Movie

↓

Subscription Upgrade Required
```

This prevents unauthorized access to premium content.

---

# Streaming Module

The streaming module securely delivers

- Movies
- Series
- Music
- Thumbnails

Streaming is protected using multiple validation layers.

---

# Streaming Security Layers

Every streaming request passes through the following checks.

```
JWT Authentication

↓

API Key Validation

↓

Content Validation

↓

Active Subscription Validation

↓

Plan Level Validation

↓

File Validation

↓

Return Media File
```

If any validation fails, the request is rejected.

---

# Content Validation

Before returning any file, the backend verifies that

- Content exists
- Content is active
- File path exists
- Thumbnail exists (when required)

Inactive or deleted content cannot be streamed.

---

# File Storage

Uploaded files are stored locally.

```
app/

└── uploads/

    ├── avatars/

    ├── thumbnails/

    ├── videos/

    └── music/
```

Videos and music are stored as filesystem paths inside the database.

Example

```
app/uploads/videos/movie.mp4

app/uploads/music/song.mp3

app/uploads/thumbnails/poster.webp
```

The backend reads these paths and returns the files securely.

---

# Media Upload Workflow

```
Admin Upload

↓

Validate Files

↓

Generate Unique Filename

↓

Save to Upload Folder

↓

Store File Path

↓

Create Content Record
```

Unique filenames prevent collisions between uploaded files.

---

# Content Streaming Workflow

```
Client

↓

Request Stream

↓

JWT Authentication

↓

API Key Validation

↓

Load Content

↓

Validate Subscription

↓

Compare Plan Levels

↓

Check File Exists

↓

Return FileResponse
```

---

# Thumbnail Streaming

Thumbnails are protected in the same way as media files.

Unlike public image hosting, thumbnails require

- JWT
- API Key
- Valid Subscription

This ensures only subscribed users can preview premium content.

---

# File Response

After all validations succeed,

FastAPI returns the requested media using

```
FileResponse
```

This allows browsers and media players to stream files directly.

---

# Streaming Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/stream/video/{content_id}` | Stream video |
| GET | `/stream/music/{content_id}` | Stream music |
| GET | `/stream/thumbnail/{content_id}` | Stream thumbnail |

Each endpoint requires

- Valid JWT Token
- Valid API Key
- Active Subscription
- Sufficient Plan Level

---

# Upload Security

Uploaded files are protected using the following measures.

- Unique file names
- UUID-based naming
- Files stored outside public routes
- Server-side validation
- Database path storage
- Subscription validation before access

---

# Error Handling

The streaming module returns appropriate HTTP responses.

| Status Code | Description |
|-------------|-------------|
| 401 | Unauthorized |
| 403 | Subscription Required / Upgrade Required |
| 404 | Content Not Found |
| 404 | Media File Not Found |

These responses provide clear feedback to the frontend while preventing unauthorized media access.

---

---

# Admin Module

The Admin Module is responsible for managing the OTT platform.

Only users with the **ADMIN** role can access these endpoints.

Responsibilities include

- Dashboard Management
- User Management
- Content Upload
- Content Management
- Subscription Plan Management
- Category Management

---

# Admin Authentication

Every admin request follows this flow.

```
Admin Login

↓

JWT Authentication

↓

Current User

↓

Role Validation

↓

ADMIN ?

↓

Execute Request

↓

Return Response
```

If the logged-in user is not an administrator,

the backend returns

```
403 Forbidden
```

---

# Admin Dashboard

The dashboard provides an overview of platform data.

Typical statistics include

- Total Users
- Total Content
- Active Subscriptions
- Total Movies
- Total Series
- Total Music

Workflow

```
Admin Dashboard

↓

Collect Statistics

↓

Repository Queries

↓

Database

↓

Dashboard Response
```

---

# User Management

Administrators can view registered users.

Workflow

```
Admin

↓

Request User List

↓

Repository

↓

Database

↓

Return Users
```

User information includes

- Name
- Email
- Role
- Verification Status
- Registration Date

---

# Content Management

The Content Module allows administrators to manage all streaming content.

Supported operations

- Upload Content
- View Content
- Update Content
- Delete Content
- Enable Content
- Disable Content

---

# Content Upload Flow

```
Admin

↓

Upload Form

↓

Validate Request

↓

Save Thumbnail

↓

Save Media File

↓

Create Database Record

↓

Return Success
```

Both the media file and thumbnail are uploaded together.

---

# Content Creation

When creating content, the backend stores

- Title
- Description
- Content Type
- Category
- Subscription Plan
- Thumbnail Path
- Media Path
- Duration
- Release Year
- Featured Status
- Trending Status

After validation,

the content record is inserted into the database.

---

# Content Update

Administrators can update content information.

Editable fields include

- Title
- Description
- Category
- Subscription Plan
- Duration
- Release Year
- Featured
- Trending

Workflow

```
Admin

↓

Find Content

↓

Update Fields

↓

Save Database

↓

Return Updated Content
```

---

# Content Delete

Deleting content removes

- Database Record
- Media File
- Thumbnail File

Workflow

```
Delete Request

↓

Find Content

↓

Delete Video / Music File

↓

Delete Thumbnail

↓

Delete Database Record

↓

Success
```

This prevents unused files from remaining in storage.

---

# Enable / Disable Content

Instead of deleting content permanently,

administrators can enable or disable it.

Example

```
is_active = true

↓

Visible To Users
```

```
is_active = false

↓

Hidden From Users
```

Disabled content cannot be streamed.

---

# Content Types

The application supports three content types.

- MOVIE
- SERIES
- MUSIC

Each content type is stored using an enumeration.

---

# Category Management

Categories organize content into different genres.

Examples

- Action
- Comedy
- Drama
- Horror
- Romance
- Sci-Fi
- Adventure
- Animation

Each content item belongs to one category.

Relationship

```
Category

↓

Content
```

---

# Category API

The backend provides category endpoints for administrators.

Purpose

- Populate upload form dropdown
- Avoid entering category IDs manually
- Improve upload experience

Workflow

```
Admin Upload Page

↓

GET Categories

↓

Backend

↓

Return Category List

↓

Dropdown Selection
```

---

# Subscription Plan Management

Administrators manage available subscription plans.

Each plan includes

- Name
- Description
- Price
- Duration
- Maximum Devices
- Video Quality
- Download Permission
- Plan Level
- Active Status

---

# Plan Management Flow

```
Admin

↓

View Plans

↓

Create / Update

↓

Database

↓

Return Updated Plans
```

---

# Favorites Module

Users can save content into their favorites list.

Each favorite links

- User
- Content

Relationship

```
User

↓

Favorite

↓

Content
```

Duplicate favorites are prevented using a unique constraint.

```
User ID

+

Content ID

↓

Unique Record
```

---

# Favorite Workflow

```
User

↓

Click Favorite

↓

Add Favorite

↓

Database

↓

Return Success
```

Removing favorites

```
User

↓

Remove Favorite

↓

Delete Record

↓

Updated Favorites
```

---

# Watch History Module

Watch History records every movie, series, or music item played by a user.

Relationship

```
User

↓

Watch History

↓

Content
```

Stored information includes

- User
- Content
- Watch Time
- Completion Status

---

# Watch History Flow

```
Play Content

↓

Streaming Starts

↓

Create History Record

↓

Database

↓

History Available
```

---

# Clear Watch History

Users can remove their watch history.

Workflow

```
User

↓

Clear History

↓

Delete Records

↓

History Empty
```

---

# Profile Management

Each user has a personal profile.

Users can

- View Profile
- Update Name
- Upload Avatar

---

# Avatar Upload

Avatar upload workflow

```
User

↓

Choose Image

↓

Upload

↓

Save File

↓

Update avatar_url

↓

Return Updated Profile
```

Avatar images are stored separately from streaming media.

Folder

```
app/uploads/avatars/
```

---

# Profile Update

Users can edit personal information.

Supported updates

- Full Name
- Avatar

Sensitive information such as email and password are handled separately.

---

# Entity Relationships

```
User

├── UserSubscription

├── APIKey

├── Favorite

├── WatchHistory

└── Profile


Content

├── Category

├── SubscriptionPlan

├── Favorite

└── WatchHistory
```

---

# Admin Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/admin/dashboard` | Dashboard statistics |
| GET | `/admin/users` | List all users |
| GET | `/admin/content` | View all content |
| POST | `/admin/content` | Upload new content |
| PUT | `/admin/content/{id}` | Update content |
| DELETE | `/admin/content/{id}` | Delete content |
| PATCH | `/admin/content/{id}/enable` | Enable content |
| PATCH | `/admin/content/{id}/disable` | Disable content |
| GET | `/admin/plans` | View subscription plans |
| GET | `/categories` | Get available categories |

---

# Design Principles

The Admin Module follows a layered architecture.

```
Router

↓

Service

↓

Repository

↓

Database
```

Business logic remains inside the Service layer, while database operations are isolated inside the Repository layer, making the codebase modular, reusable, and easier to maintain.

---

---

# API Endpoint Summary

## Authentication

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login |
| POST | `/auth/refresh-token` | Refresh access token |
| GET | `/auth/me` | Current logged-in user |
| POST | `/auth/logout` | Logout |
| POST | `/auth/change-password` | Change password |

---

## API Key

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api-keys/generate` | Generate API key |
| GET | `/api-keys/my-key` | View current API key |
| POST | `/api-keys/regenerate` | Generate new API key |
| DELETE | `/api-keys/revoke` | Revoke API key |

---

## Subscription

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/subscriptions/plans` | List subscription plans |
| POST | `/subscriptions/subscribe/{plan_id}` | Subscribe to a plan |
| GET | `/subscriptions/my-subscription` | View active subscription |
| POST | `/subscriptions/renew` | Renew subscription |
| POST | `/subscriptions/cancel` | Cancel subscription |

---

## Content

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/content/` | All content |
| GET | `/content/movies` | Movies |
| GET | `/content/series` | Series |
| GET | `/content/music` | Music |
| GET | `/content/featured` | Featured content |
| GET | `/content/trending` | Trending content |
| GET | `/content/search` | Search content |
| GET | `/content/category/{category_id}` | Category content |
| GET | `/content/{content_id}` | Content details |

---

## Streaming

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/stream/video/{content_id}` | Stream video |
| GET | `/stream/music/{content_id}` | Stream music |
| GET | `/stream/thumbnail/{content_id}` | Stream thumbnail |

---

## Favorites

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/favorites/` | Favorite list |
| POST | `/favorites/{content_id}` | Add favorite |
| DELETE | `/favorites/{content_id}` | Remove favorite |

---

## Watch History

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/history/` | Watch history |
| POST | `/history/record` | Save watch history |
| DELETE | `/history/clear` | Clear history |

---

## Profile

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/profile/` | User profile |
| PUT | `/profile/` | Update profile |
| PUT | `/profile/avatar` | Upload avatar |

---

## Admin

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/admin/dashboard` | Dashboard |
| GET | `/admin/users` | Users |
| GET | `/admin/content` | Content list |
| POST | `/admin/content` | Upload content |
| PUT | `/admin/content/{id}` | Update content |
| DELETE | `/admin/content/{id}` | Delete content |
| PATCH | `/admin/content/{id}/enable` | Enable content |
| PATCH | `/admin/content/{id}/disable` | Disable content |
| GET | `/admin/plans` | Subscription plans |

---

## Categories

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/categories/` | List all categories |

---

# Exception Handling

The application uses a centralized exception handling mechanism.

Custom exception classes provide consistent error responses throughout the application.

Examples include

- UserNotFoundException
- InvalidCredentialsException
- ContentNotFoundException
- SubscriptionRequiredException
- SubscriptionUpgradeRequiredException
- ContentFileNotFoundException
- FavoriteAlreadyExistsException
- FavoriteNotFoundException
- CategoryNotFoundException

Standard HTTP status codes are returned.

| Status | Meaning |
|---------|----------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Resource Not Found |
| 409 | Conflict |
| 422 | Validation Error |
| 500 | Internal Server Error |

---

# Validation

The backend validates every incoming request using Pydantic.

Validation includes

- Required fields
- Email format
- Password length
- Numeric ranges
- Enum values
- File upload validation

Invalid requests never reach the service layer.

---

# Logging

The application logs important events during development.

Examples

- Database connection
- Uploaded files
- Streaming requests
- Authentication failures
- API errors

Logging helps during debugging and troubleshooting.

---

# Folder Structure

```
backend/

│

├── alembic/

├── app/

│   ├── api/

│   ├── constants/

│   ├── core/

│   ├── exceptions/

│   ├── middleware/

│   ├── models/

│   ├── repositories/

│   ├── routers/

│   ├── schemas/

│   ├── services/

│   ├── uploads/

│   │   ├── avatars/

│   │   ├── thumbnails/

│   │   ├── videos/

│   │   └── music/

│   ├── utils/

│   └── main.py

│

├── requirements.txt

├── alembic.ini

├── .env

├── .gitignore

└── README.md
```

---

# Design Patterns Used

The project follows several software design principles.

### Repository Pattern

Separates database operations from business logic.

```
Service

↓

Repository

↓

Database
```

---

### Service Layer Pattern

Business rules are implemented inside service classes.

Benefits

- Reusable
- Easy to test
- Better maintainability

---

### Dependency Injection

FastAPI dependencies are used extensively.

Examples

- Database Session
- Current User
- API Key Validation
- Authentication

---

### Layered Architecture

```
Client

↓

Router

↓

Service

↓

Repository

↓

Database
```

Each layer has a single responsibility.

---

# Security Features

The backend includes multiple security mechanisms.

- JWT Authentication
- OAuth2 Password Flow
- Refresh Tokens
- Password Hashing
- API Key Authentication
- Role-Based Authorization
- Subscription Validation
- Plan-Level Content Gating
- Protected Media Streaming
- Input Validation
- UUID-Based File Names

---

# Performance Optimizations

Several optimizations are included.

- SQLAlchemy ORM Relationships
- Database Indexes
- Lazy Loading
- Reusable Repository Methods
- UUID File Naming
- Efficient Streaming using FileResponse
- Dependency Injection
- Modular Architecture

---

# Future Improvements

Possible enhancements include

- Video transcoding
- Adaptive bitrate streaming (HLS/DASH)
- Payment gateway integration
- Email verification
- Password reset via email
- Multi-language subtitles
- Video recommendations
- Recently watched section
- Admin analytics dashboard
- Cloud storage (AWS S3, Azure Blob)
- CDN integration
- Docker deployment
- Redis caching
- Background task processing
- Unit and integration testing
- CI/CD pipeline

---

# Technologies Used

## Backend

- Python
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- Pydantic
- Uvicorn

## Authentication

- JWT
- OAuth2
- Passlib
- bcrypt

## File Handling

- FileResponse
- UploadFile
- UUID
- pathlib
- shutil

## Database

- PostgreSQL
- SQLAlchemy ORM
- Alembic

---

# Learning Outcomes

This project demonstrates practical experience with

- REST API Development
- Authentication & Authorization
- Role-Based Access Control
- JWT Authentication
- API Key Authentication
- Subscription Management
- Secure Media Streaming
- CRUD Operations
- Repository Pattern
- Service Layer Architecture
- SQLAlchemy ORM
- Alembic Database Migration
- PostgreSQL Integration
- File Upload Management
- Backend Security
- Modular Project Structure

---

# Conclusion

The **OTT Streaming Platform Backend** is a production-oriented REST API built with **FastAPI** and **PostgreSQL**. It provides secure authentication using JWT and API Keys, subscription-based content access with plan-level authorization, protected media streaming, file upload management, profile management, favorites, watch history, and comprehensive admin functionality.

The project follows a layered architecture with Repository and Service patterns, making the codebase modular, maintainable, and scalable. It demonstrates backend engineering practices such as authentication, authorization, database design, API development, file handling, and secure media delivery, making it a strong portfolio project for Python backend development.

---