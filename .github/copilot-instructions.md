<!-- Copilot / AI agent instructions for the Ecommerce-Website repo -->
# Quick repo guide for AI coding agents

This repo is a small MERN-style backend (Express + Mongoose) with a `frontend/` folder. Focus on the `backend/` directory for server behavior and conventions.

- **Entry point & runtime**: Backend entry is `backend/app.js`. The project uses ES modules (`"type": "module"` in `package.json`) so prefer `import` syntax when editing JS.
- **Start / dev commands**: Use `npm run dev` (development) or `npm start` (production). On Windows these scripts set `NODE_ENV` via `SET` in `package.json`. Example:
  - `npm run dev` (runs `SET NODE_ENV=DEVELOPMENT& nodemon backend/app.js`)
  - `npm run seeder` runs the seeder at `backend/seeder/seeder.js`.

- **Environment & config**: Environment file is `backend/config/config.env`. Key variables:
  - `PORT` — server port (default `3000`).
  - `NODE_ENV` — expected values in code are uppercase `DEVELOPMENT` or `PRODUCTION`.
  - `DB_LOCAL_URI` / `DB_URI` — used by `backend/config/dbConnect.js`.

- **Database connection**: `backend/config/dbConnect.js` chooses DB by `NODE_ENV`. Expect local MongoDB URIs in `DB_LOCAL_URI`.

- **Routing & controllers**: Routes are under `backend/routes/` (e.g. `products.js`). Controllers live in `backend/controllers/` and export named handler functions. Routes import controllers and attach them to `app.use('/api/v1', ...)` in `app.js`.

- **Error handling pattern**:
  - Controllers are wrapped with `backend/middlewares/cathAsyncErrors.js` (a Promise wrapper) to forward errors to `next()`.
  - Custom error class is `backend/utils/errorHandler.js` (constructor sets `statusCode`). Use `new ErrorHandler(message, statusCode)` when creating errors.
  - Global error middleware is `backend/middlewares/errors.js`; it handles Mongoose `CastError` and `ValidationError` specially and returns different payloads for `DEVELOPMENT` vs `PRODUCTION`.

- **Common code patterns to follow when making changes**:
  - New route: add handler in `controllers/`, export it, wrap with `cathAsyncErrors`, add route in `routes/`, and register the router in `app.js` under `/api/v1`.
  - When returning errors from controllers, use `next(new ErrorHandler('message', 404))` so the centralized middleware formats responses.

- **Data model notes**: `backend/models/product.js` contains the product schema. Helpful specifics:
  - `category` is an `enum` with allowed values: `Electronics, Cameras, Laptops, Accessories, Headphones, Food, Books, Sports, Outdoor, Home` — send one of these strings.
  - `images` is an array of `{ public_id, url }` objects.

- **Integration points**:
  - Frontend likely calls the API under `/api/v1/*` (e.g. `/api/v1/products`). Verify CORS in front-end if needed (not present in backend by default).
  - Seeder lives at `backend/seeder/seeder.js` and populates `Product` documents.

- **Developer checks & debugging tips**:
  - To run locally on Windows: `npm run dev` (starts nodemon and sets `NODE_ENV=DEVELOPMENT`).
  - Check `backend/config/config.env` for correct DB URI and `NODE_ENV` casing.
  - Use logs printed by `app.js` startup and by `connectDatabase()` to confirm DB connectivity.
  - The app registers `process.on('uncaughtException')` and `process.on('unhandledRejection')` which exit the process — be careful when running snippets that throw uncaught errors.

- **Files to inspect when troubleshooting**:
  - `backend/app.js` — server boot, route registration, process handlers.
  - `backend/config/dbConnect.js` — connection selection logic.
  - `backend/controllers/productControllers.js` — controller patterns and error generation.
  - `backend/middlewares/errors.js` and `backend/utils/errorHandler.js` — error formatting and expected shapes.

- **What not to assume / gotchas discovered**:
  - `NODE_ENV` is compared against uppercase strings (`DEVELOPMENT`/`PRODUCTION`). Ensure you match casing when setting env vars.
  - Scripts in `package.json` are Windows-flavored (`SET ... &`) so on non-Windows CI you may need to use `cross-env` or adjust the command.
  - The seeder file currently uses a direct local connect string; review `backend/seeder/seeder.js` before running in other environments.

If anything above is unclear or you want examples of a specific change (add API, update model, or seed data safely), tell me which task and I will provide a focused checklist and code snippets.
