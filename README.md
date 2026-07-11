# Logistics System — Backend

Django + DRF backend for managing delivery orders, driver assignment, and 
cash-collection runs through a defined lifecycle workflow.

## Setup

1. `python -m venv venv && venv\Scripts\Activate.ps1`
2. `pip install -r requirements.txt`
3. `python manage.py migrate`
4. `python manage.py createsuperuser`
5. `python manage.py runserver`
6. API docs: `http://127.0.0.1:8000/api/docs/`

## Authentication

JWT via `POST /api/auth/jwt/create/` with `{"username": "...", "password": "..."}`.
Include `Authorization: Bearer <token>` on subsequent requests.

## Roles

Three groups: `Manager`, `Dispatcher`, `Driver` (auto-created via migration).
Assign a user to a group in Django admin. For a Driver-role user, also link 
their `Driver.user` field so stop-ownership checks resolve correctly.

- **Manager**: full access, including Complete Run and Bank Cash.
- **Dispatcher**: create orders, manage drivers, Build Run, Start Run.
- **Driver**: view/update only stops on runs assigned to them.

## Design decisions & assumptions

- `DeliveryStop` snapshots customer_name/address/cash_amount from `Order` at 
  build time, so a run's record reflects state at assignment, not any later 
  order edits.
- `DeliveryRun.driver` uses `PROTECT` on delete (a run without a driver is 
  meaningless); `Order.assigned_driver`/`delivery_run` use `SET_NULL` (an 
  order should survive even if its run/driver is removed).
- Business logic lives in `runs/services.py`, not views — each workflow step 
  is one atomic, transaction-wrapped function.
- `DeliveryRun` disallows direct PUT/PATCH/DELETE (`http_method_names` 
  restricted to get/post) — every state change must go through a named 
  workflow action, so the lifecycle can't be bypassed via generic edits.
- Build Run sets orders/run to "Assigned" immediately (not left in Draft).
- Complete Run and Bank Cash are restricted to Manager only, as the more 
  sensitive/financial steps — not explicitly specified, treated as an 
  assumption.
- Stop ownership for Driver-role users is checked via the parent run's 
  driver (`run.driver.user == request.user`), since stops are only reachable 
  through their run's nested URL.

## Status flow

**Order**: Open → Assigned → En Route → Delivered/Failed → Cash Banked  
**DeliveryRun**: Draft → Assigned → En Route → Completed → Cash Banked  
**DeliveryStop**: Assigned → En Route → Delivered/Failed

## API endpoints

| Action | Endpoint |
|---|---|
| Build run | `POST /api/runs/build/` `{driver_id}` |
| Start run | `POST /api/runs/{id}/start/` |
| Deliver stop | `POST /api/runs/{id}/stops/{stop_id}/deliver/` |
| Fail stop | `POST /api/runs/{id}/stops/{stop_id}/fail/` `{failed_reason}` |
| Complete run | `POST /api/runs/{id}/complete/` |
| Bank cash | `POST /api/runs/{id}/bank-cash/` `{cash_banked_location}` |