"""All features of the app: one SELECT query per feature, all in this file.

To add a feature, copy a block and change it. Each field becomes a form input and its
value is passed to the query as a :name parameter (never pasted into the SQL text).

Field keys:
  name         parameter name used in the SQL as :name
  label        text shown next to the input
  type         "select" (drop-down filled by options_sql), "number" or "datetime"
  options_sql  for "select": SELECT returning (value, label) rows
  default      value pre-filled in the form (also used by tests/test_queries.py)
"""

APP_NAME = "TableFinder HK"

FEATURES = [
    # ---------- Basic features ----------
    {
        "title": "Restaurants in a district",
        "description": "A diner can find all restaurants in a selected district.",
        "fields": [
            {"name": "district_id", "label": "District", "type": "select", "default": 1,
             "options_sql": "SELECT district_id, name FROM districts ORDER BY name"},
        ],
        "sql": """
            SELECT r.name, r.address, r.price_tier
            FROM restaurants AS r
            WHERE r.district_id = :district_id
            ORDER BY r.name
        """,
    },
    {
        "title": "Filter by cuisine, diet and price",
        "description": "A diner can filter restaurants by cuisine type, diet and maximum price tier.",
        "fields": [
            {"name": "cuisine_id", "label": "Cuisine", "type": "select", "default": 1,
             "options_sql": "SELECT cuisine_id, name FROM cuisines ORDER BY name"},
            {"name": "diet_id", "label": "Diet", "type": "select", "default": 1,
             "options_sql": "SELECT diet_id, name FROM diets ORDER BY name"},
            {"name": "max_tier", "label": "Max price tier (1-4)", "type": "number", "default": 4},
        ],
        "sql": """
            SELECT r.name, r.address, r.price_tier
            FROM restaurants AS r
            JOIN restaurant_diets AS rd ON rd.restaurant_id = r.restaurant_id
            WHERE r.cuisine_id = :cuisine_id
              AND rd.diet_id = :diet_id
              AND r.price_tier <= :max_tier
            ORDER BY r.price_tier, r.name
        """,
    },
    {
        "title": "A customer's reservation history",
        "description": "A customer can see all reservations they have made.",
        "fields": [
            {"name": "customer_id", "label": "Customer", "type": "select", "default": 1,
             "options_sql": "SELECT customer_id, name FROM customers ORDER BY name"},
        ],
        "sql": """
            SELECT res.reserved_at, r.name AS restaurant, res.table_no, res.party_size, res.status
            FROM reservations AS res
            JOIN restaurants AS r ON r.restaurant_id = res.restaurant_id
            WHERE res.customer_id = :customer_id
            ORDER BY res.reserved_at DESC
        """,
    },
    {
        "title": "Tables for a party size",
        "description": "A diner can list all tables in a restaurant that seat at least n guests.",
        "fields": [
            {"name": "restaurant_id", "label": "Restaurant", "type": "select", "default": 1,
             "options_sql": "SELECT restaurant_id, name FROM restaurants ORDER BY name"},
            {"name": "guests", "label": "Guests", "type": "number", "default": 4},
        ],
        "sql": """
            SELECT t.table_no, t.seats
            FROM dining_tables AS t
            WHERE t.restaurant_id = :restaurant_id
              AND t.seats >= :guests
            ORDER BY t.seats, t.table_no
        """,
    },
    # ---------- Advanced features ----------
    {
        "title": "Top-rated restaurants by district",
        "description": "Restaurants with an average rating above 4.5 and at least 5 reviews. "
                       "(JOIN + GROUP BY + HAVING)",
        "fields": [],
        "sql": """
            SELECT d.name AS district, r.name AS restaurant,
                   ROUND(AVG(rv.rating), 2) AS avg_rating, COUNT(*) AS reviews
            FROM restaurants AS r
            JOIN districts AS d ON d.district_id = r.district_id
            JOIN reviews AS rv ON rv.restaurant_id = r.restaurant_id
            GROUP BY r.restaurant_id
            HAVING AVG(rv.rating) > 4.5 AND COUNT(*) >= 5
            ORDER BY d.name, avg_rating DESC
        """,
    },
    {
        "title": "Available tables at a time",
        "description": "Tables in a restaurant not booked within 2 hours of the chosen time. "
                       "(subquery with NOT IN)",
        "fields": [
            {"name": "restaurant_id", "label": "Restaurant", "type": "select", "default": 1,
             "options_sql": "SELECT restaurant_id, name FROM restaurants ORDER BY name"},
            {"name": "slot", "label": "Date and time", "type": "datetime", "default": "2026-12-05T19:00"},
        ],
        # A booking lasts about 2 hours, so any booking starting less than 2 hours before
        # or after the chosen time blocks the table. julianday() differences are in days.
        "sql": """
            SELECT t.table_no, t.seats
            FROM dining_tables AS t
            WHERE t.restaurant_id = :restaurant_id
              AND t.table_no NOT IN (
                  SELECT res.table_no
                  FROM reservations AS res
                  WHERE res.restaurant_id = :restaurant_id
                    AND res.status <> 'cancelled'
                    AND ABS(julianday(res.reserved_at) - julianday(:slot)) * 24 < 2
              )
            ORDER BY t.table_no
        """,
    },
    {
        "title": "Busiest dining hours",
        "description": "Number of reservations for each hour of the day. (GROUP BY + COUNT)",
        "fields": [],
        "sql": """
            SELECT strftime('%H:00', res.reserved_at) AS hour, COUNT(*) AS reservations
            FROM reservations AS res
            WHERE res.status <> 'cancelled'
            GROUP BY hour
            ORDER BY reservations DESC, hour
        """,
    },
    {
        "title": "VIP diners",
        "description": "Customers with more than 5 completed reservations. (JOIN + GROUP BY + HAVING)",
        "fields": [],
        "sql": """
            SELECT c.name, COUNT(*) AS completed_reservations
            FROM customers AS c
            JOIN reservations AS res ON res.customer_id = c.customer_id
            WHERE res.status = 'completed'
            GROUP BY c.customer_id
            HAVING COUNT(*) > 5
            ORDER BY completed_reservations DESC
        """,
    },
    {
        "title": "Restaurants where similar customers eat",
        "description": "Other restaurants visited by customers who also completed a visit to the chosen "
                       "restaurant. (subquery with IN + JOIN + GROUP BY)",
        "fields": [
            {"name": "restaurant_id", "label": "Restaurant", "type": "select", "default": 1,
             "options_sql": "SELECT restaurant_id, name FROM restaurants ORDER BY name"},
        ],
        "sql": """
            SELECT r.name AS restaurant, COUNT(DISTINCT res.customer_id) AS shared_customers
            FROM reservations AS res
            JOIN restaurants AS r ON r.restaurant_id = res.restaurant_id
            WHERE res.status = 'completed'
              AND res.restaurant_id <> :restaurant_id
              AND res.customer_id IN (
                  SELECT customer_id FROM reservations
                  WHERE restaurant_id = :restaurant_id AND status = 'completed'
              )
            GROUP BY r.restaurant_id
            ORDER BY shared_customers DESC, r.name
        """,
    },
]
