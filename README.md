# Folder Structure (Your Food Ordering App)


Twiggy_Commerce_Api/
├── main.py                      # App startup, middleware, router mounting
├── core/                        # App-wide config, security, shared utilities
│   ├── config.py                # Env vars (DATABASE_URL, JWT_SECRET)
│   ├── security.py              # Auth dependencies (get_current_user)
│   └── exceptions.py            # Custom HTTP error handlers
├── db/                          # Database setup & shared base
│   ├── session.py               # Engine, SessionLocal, get_db dependency
│   └── base.py                  # Single SQLAlchemy Base + common mixins (id, timestamps)
├── modules/                     # Domain features (the core business logic)
│   ├── restaurants/
│   │   ├── models.py            # SQLAlchemy Restaurant table
│   │   ├── schemas.py           # RestaurantSummaryResponse, RestaurantDetailResponse
│   │   ├── service.py           # Filtering, distance_km & is_open calculations
│   │   └── router.py            # GET /api/restaurants, GET /api/restaurants/{id}
│   ├── dishes/
│   │   ├── models.py            # SQLAlchemy Dish table
│   │   ├── schemas.py           # DishResponse, DishFilterParams
│   │   ├── service.py           # Multi-filter query builder
│   │   └── router.py            # GET /api/dishes, GET /api/restaurants/{id}/dishes
│   ├── carts/
│   │   ├── models.py            # SQLAlchemy Cart & CartItem tables
│   │   ├── schemas.py           # CartResponse, AddToCartRequest
│   │   ├── service.py           # Singleton get-or-create cart, item upsert, totals
│   │   └── router.py            # GET/POST/PATCH/DELETE /api/cart
│   ├── orders/
│   │   ├── models.py            # SQLAlchemy Order, OrderItem, OrderStatus enum
│   │   ├── schemas.py           # OrderResponse, OrderItemResponse
│   │   ├── service.py           # Checkout transaction (cart -> order snapshot), cancel
│   │   └── router.py            # GET/POST /api/orders, PATCH /api/orders/{id}/cancel
│   └── search/                  # Cross-domain feature (imports from restaurants + dishes)
│       ├── schemas.py           # Combined SearchResponse
│       ├── service.py           # Runs restaurant + dish search together
│       └── router.py            # GET /api/search
└── tests/                       # Mirrors modules/ structure
    ├── test_carts.py
    └── test_orders.py
