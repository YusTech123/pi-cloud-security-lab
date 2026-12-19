
-- Stage 14: Customer ownership migration
-- Adds ownership information for API authorisation.

BEGIN;

ALTER TABLE public.customers
ADD COLUMN IF NOT EXISTS owner_subject VARCHAR(120);

-- Assign our fictional customers to different users.
UPDATE public.customers
SET owner_subject = 'lab-user-1'
WHERE id = 1
  AND owner_subject IS NULL;

UPDATE public.customers
SET owner_subject = 'lab-user-2'
WHERE id = 2
  AND owner_subject IS NULL;

-- Ensure all records have an assigned owner.
ALTER TABLE public.customers
ALTER COLUMN owner_subject SET NOT NULL;

-- Support customer lookups by authenticated owner.
CREATE INDEX IF NOT EXISTS idx_customers_owner
ON public.customers (owner_subject, id);

COMMIT;
