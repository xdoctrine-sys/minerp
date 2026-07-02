# Phase 6 Manual Tests

## Seed Demo Data

Run:

```bash
python manage.py seed_demo_erp
```

Default demo credentials:

- Username: `demo_owner`
- Email: `demo@kherp.me`
- Password: `demo12345`
- Company: `شركة التجربة`

## Manual Verification

1. Login with the demo user.
2. Open the company selector and confirm that `شركة التجربة` is available and active.
3. Open the dashboard and confirm:
   - cash balance is visible
   - latest orders section is populated
   - expenses today/week/month cards show values
4. Open orders and confirm:
   - there are delivered, confirmed, pending and cancelled orders
   - one order is partially paid
   - one order is fully paid by card
5. Open expenses and confirm:
   - approved and pending expenses are visible
   - the cash approved expense appears in treasury
6. Open treasury and confirm:
   - opening deposit is present
   - cash order payments are present
   - cash expense appears as outgoing movement
   - current balance is positive
   - reset balance button is visible

## Responsive Checks

Test at these widths in browser devtools:

- `390px` mobile
- `768px` tablet
- `1280px` desktop

Expected behavior:

- header remains readable in RTL
- bottom navigation is visible on mobile
- cards stack correctly on mobile
- tables scroll horizontally on narrower screens
- forms remain usable without overflow
