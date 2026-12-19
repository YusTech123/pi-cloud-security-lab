
-- Initial schema for the DevSecOps Customer API
-- Uses fictional customer data only.

CREATE TABLE IF NOT EXISTS public.customers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    owner_subject VARCHAR(120) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_customers_owner
ON public.customers (owner_subject, id);

INSERT INTO public.customers (
    name,
    email,
    owner_subject
)
VALUES
    (
        'Test Customer One',
        'customer1@example.com',
        'lab-user-1'
    ),
    (
        'Test Customer Two',
        'customer2@example.com',
        'lab-user-2'
    )
ON CONFLICT (email) DO NOTHING;
