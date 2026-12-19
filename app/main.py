
import os
from functools import wraps

import jwt
import psycopg
from flask import Flask, jsonify, request, g
from psycopg.rows import dict_row

app = Flask(__name__)

JWT_ISSUER = "pi-devsecops-lab"
JWT_AUDIENCE = "customer-api"


def get_db_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "customerdb"),
        user=os.getenv("DB_USER", "customer_api"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5,
        row_factory=dict_row
    )


# Authentication middleware
def jwt_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        secret = os.getenv("JWT_SECRET")

        if not secret or len(secret) < 32:
            app.logger.error("JWT secret not configured")
            return jsonify({
                "error": "Service unavailable"
            }), 503

        auth_header = request.headers.get(
            "Authorization", ""
        )

        parts = auth_header.split()

        if (
            len(parts) != 2
            or parts[0].lower() != "bearer"
        ):
            return jsonify({
                "error": "Authentication required"
            }), 401

        try:
            claims = jwt.decode(
                parts[1],
                secret,
                algorithms=["HS256"],
                issuer=JWT_ISSUER,
                audience=JWT_AUDIENCE,
                options={
                    "require": [
                        "sub",
                        "exp",
                        "iat",
                        "iss",
                        "aud"
                    ]
                }
            )

            subject = claims["sub"]

            if not isinstance(subject, str) or not subject.strip():
                raise jwt.InvalidTokenError(
                    "Invalid subject"
                )

            # Available for future authorisation checks
            g.auth_subject = subject

        except jwt.InvalidTokenError:
            return jsonify({
                "error": "Invalid or expired access token"
            }), 401

        return function(*args, **kwargs)

    return wrapper


@app.get("/")
def index():
    return jsonify({
        "message": "DevSecOps Customer API",
        "version": "1.1"
    }), 200


@app.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "customer-api"
    }), 200



@app.get("/customers")
@jwt_required
def get_customers():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, name, email
                    FROM public.customers
                    WHERE owner_subject = %s
                    ORDER BY id
                    """,
                    (g.auth_subject,)
                )

                customers = cursor.fetchall()

        return jsonify(customers), 200

    except psycopg.Error:
        app.logger.exception("Database query failed")
        return jsonify({
            "error": "Database unavailable"
        }), 503


@app.get("/customers/<int:customer_id>")
@jwt_required
def get_customer(customer_id):
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, name, email
                    FROM public.customers
                    WHERE id = %s
                      AND owner_subject = %s
                    """,
                    (customer_id, g.auth_subject)
                )

                customer = cursor.fetchone()

        if customer is None:
            return jsonify({
                "error": "Customer not found"
            }), 404

        return jsonify(customer), 200

    except psycopg.Error:
        app.logger.exception("Database query failed")
        return jsonify({
            "error": "Database unavailable"
        }), 503



if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
