# Expense Splitter Backend

This is a backend API for an expense-splitting application built with FastAPI, MongoDB, and JWT for authentication. It allows users to create groups, add expenses, track balances, and calculate the minimum set of transactions to settle debts.

## Tech Stack

-   **Framework**: FastAPI
-   **Database**: MongoDB (with Motor for asynchronous access)
-   **Authentication**: JWT (JSON Web Tokens)
-   **Password Hashing**: Bcrypt (via passlib)
-   **Data Validation**: Pydantic

## Features

-   User Registration and Login with JWT
-   Group creation and management
-   Role-Based Access Control (Group Admin/Member)
-   Expense tracking within groups
-   Pagination for expense lists
-   Automatic balance calculation
-   Minimum transaction settlement algorithm

## Project Setup

### 1. Prerequisites

-   Python 3.8+
-   MongoDB instance (running locally or on a cloud service)
-   `pip` for package installation

### 2. Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd expense-splitter
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### 3. Configuration

1.  Create a `.env` file in the root directory of the project.
2.  Copy the contents of the example below and replace the placeholder values.

    ```env
    # .env file
    MONGO_DETAILS="mongodb://localhost:27017"
    SECRET_KEY="a_very_strong_and_long_random_secret_key"
    ALGORITHM="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ```

    **Important**: `SECRET_KEY` should be a long, random, and secret string.

## Running the Application

Use `uvicorn` to run the FastAPI server:

```bash
uvicorn app.main:app --reload
```

-   `--reload`: Enables auto-reloading when code changes are detected.

The server will start, and you can access it at `http://127.0.0.1:8000`.

## API Documentation

Once the server is running, interactive API documentation (powered by Swagger UI) is automatically available at:

-   **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

You can use this interface to test all the API endpoints directly from your browser.