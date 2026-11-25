"""All features of the app: one SELECT query per feature, all in this file.

To add a feature, copy a block and change it. Each field becomes a form input and its
value is passed to the query as a :name parameter (never pasted into the SQL text).

Field keys:
  name         parameter name used in the SQL as :name
  label        text shown next to the input
  type         "select" (drop-down filled by options_sql), or an HTML input type:
               "number", "date" (YYYY-MM-DD) or "time" (HH:MM)
  options_sql  for "select": SELECT returning (value, label) rows
  default      value pre-filled in the form (also used by tests/test_queries.py)
"""

APP_NAME = "TableFinder HK"

RESTAURANT_FIELD = {"name": "restaurant_id", "label": "Restaurant", "type": "select", "default": 1,
                    "options_sql": "SELECT restaurant_id, name FROM restaurant ORDER BY name"}

FEATURES = [
    # ---------- Feature 1 (Andrew): basic ----------
    {
        "title": "Restaurants in a district",
        "description": "A diner can find all restaurants in a selected district.",
        "fields": [
            {"name": "district_name", "label": "District", "type": "select", "default": "Central",
             "options_sql": "SELECT name, name FROM district ORDER BY name"},
        ],
        "sql": """
            SELECT r.restaurant_id, r.name AS restaurant_name, r.address, r.price_tier,
                   d.name AS district_name
            FROM restaurant AS r
            JOIN district AS d ON r.district_id = d.district_id
            WHERE d.name = :district_name
            ORDER BY r.name
        """,
    },
    # ---------- Feature 2: JOIN ----------
    {
        "title": "Filter by cuisine, diet and price",
        "description": "A diner can filter restaurants by cuisine, diet and maximum price tier.",
        "fields": [
            {"name": "cuisine_id", "label": "Cuisine", "type": "select", "default": 1,
             "options_sql": "SELECT cuisine_id, name FROM cuisine ORDER BY name"},
            {"name": "diet_id", "label": "Diet", "type": "select", "default": 1,
             "options_sql": "SELECT diet_id, name FROM diet ORDER BY name"},
            {"name": "max_tier", "label": "Max price tier (1-4)", "type": "number", "default": 4},
        ],
        "sql": """
            SELECT r.restaurant_id, r.name AS restaurant_name, r.address, r.price_tier
            FROM restaurant AS r
            JOIN restaurant_cuisine AS rc ON rc.restaurant_id = r.restaurant_id
            JOIN restaurant_diet AS rd ON rd.restaurant_id = r.restaurant_id
            WHERE rc.cuisine_id = :cuisine_id
              AND rd.diet_id = :diet_id
              AND r.price_tier <= :max_tier
            ORDER BY r.price_tier, r.name
        """,
    },
    # ---------- Feature 3 (Andrew): JOIN ----------
    {
        "title": "A customer's reservation history",
        "description": "A customer can see all reservations they have made.",
        "fields": [
            {"name": "customer_id", "label": "Customer", "type": "select", "default": 1,
             "options_sql": "SELECT customer_id, first_name || ' ' || last_name FROM customer "
                            "ORDER BY last_name, first_name"},
        ],
        "sql": """
            SELECT res.reservation_id, rest.name AS restaurant_name, dt.table_number, dt.capacity,
                   res.reservation_date, res.start_time, res.end_time, res.party_size, res.status
            FROM reservation AS res
            JOIN dining_table AS dt ON res.table_id = dt.table_id
            JOIN restaurant AS rest ON dt.restaurant_id = rest.restaurant_id
            WHERE res.customer_id = :customer_id
            ORDER BY res.reservation_date DESC, res.start_time DESC
        """,
    },
    # ---------- Feature 4 (Huang): basic ----------
    {
        "title": "Tables for a party size",
        "description": "A diner can list all tables in a restaurant that seat at least n guests.",
        "fields": [
            RESTAURANT_FIELD,
            {"name": "min_guests", "label": "Guests", "type": "number", "default": 4},
        ],
        "sql": """
            SELECT dt.table_id, dt.table_number, dt.capacity
            FROM dining_table AS dt
            WHERE dt.restaurant_id = :restaurant_id
              AND dt.capacity >= :min_guests
            ORDER BY dt.capacity ASC, dt.table_number ASC
        """,
    },
    # ---------- Feature 5 (Andrew): advanced, JOIN + GROUP BY + HAVING ----------
    {
        "title": "Top-rated restaurants by district",
        "description": "Restaurants with an average rating above 4.5 from at least 5 reviews, "
                       "grouped by district. (JOIN + GROUP BY + HAVING)",
        "fields": [],
        "sql": """
            SELECT d.name AS district_name, rest.restaurant_id, rest.name AS restaurant_name,
                   ROUND(AVG(rv.rating), 2) AS avg_rating, COUNT(rv.review_id) AS review_count
            FROM restaurant AS rest
            JOIN district AS d ON rest.district_id = d.district_id
            JOIN review AS rv ON rv.restaurant_id = rest.restaurant_id
            GROUP BY d.name, rest.restaurant_id, rest.name
            HAVING AVG(rv.rating) > 4.5 AND COUNT(rv.review_id) >= 5
            ORDER BY d.name ASC, avg_rating DESC
        """,
    },
    # ---------- Feature 6 (Huang): advanced, NOT EXISTS subquery ----------
    {
        "title": "Available tables at a date and time",
        "description": "Tables in a restaurant with no active reservation overlapping the chosen "
                       "time slot. (subquery with NOT EXISTS)",
        "fields": [
            RESTAURANT_FIELD,
            {"name": "reservation_date", "label": "Date", "type": "date", "default": "2026-12-05"},
            {"name": "requested_start_time", "label": "From", "type": "time", "default": "19:00"},
            {"name": "requested_end_time", "label": "Until", "type": "time", "default": "21:00"},
        ],
        # Two time ranges overlap when each one starts before the other ends.
        "sql": """
            SELECT dt.table_id, dt.table_number, dt.capacity
            FROM dining_table AS dt
            WHERE dt.restaurant_id = :restaurant_id
              AND NOT EXISTS (
                  SELECT 1
                  FROM reservation AS res
                  WHERE res.table_id = dt.table_id
                    AND res.reservation_date = :reservation_date
                    AND res.status <> 'cancelled'
                    AND res.start_time < :requested_end_time
                    AND res.end_time > :requested_start_time
              )
            ORDER BY dt.capacity ASC, dt.table_number ASC
        """,
    },
    # ---------- Feature 7: advanced, GROUP BY + COUNT ----------
    {
        "title": "Busiest dining hours",
        "description": "Number of reservations (not cancelled) starting in each hour of the day. "
                       "(GROUP BY + COUNT)",
        "fields": [],
        "sql": """
            SELECT substr(res.start_time, 1, 2) || ':00' AS hour,
                   COUNT(res.reservation_id) AS reservations
            FROM reservation AS res
            WHERE res.status <> 'cancelled'
            GROUP BY hour
            ORDER BY reservations DESC, hour ASC
        """,
    },
    # ---------- Feature 8 (Huang): advanced, JOIN + GROUP BY + HAVING ----------
    {
        "title": "VIP diners",
        "description": "Customers with more than 5 completed reservations at partner restaurants. "
                       "(JOIN + GROUP BY + HAVING)",
        "fields": [],
        "sql": """
            SELECT c.customer_id, c.first_name, c.last_name,
                   COUNT(res.reservation_id) AS completed_reservations
            FROM customer AS c
            JOIN reservation AS res ON res.customer_id = c.customer_id
            JOIN dining_table AS dt ON dt.table_id = res.table_id
            JOIN restaurant AS rest ON rest.restaurant_id = dt.restaurant_id
            WHERE res.status = 'completed'
              AND rest.is_partner = 1
            GROUP BY c.customer_id, c.first_name, c.last_name
            HAVING COUNT(res.reservation_id) > 5
            ORDER BY completed_reservations DESC, c.customer_id ASC
        """,
    },
    # ---------- Feature 9: advanced, IN subquery + JOIN + GROUP BY ----------
    {
        "title": "Restaurants where similar customers eat",
        "description": "Other restaurants where customers who completed a visit to the chosen "
                       "restaurant also completed visits. (subquery with IN + JOIN + GROUP BY)",
        "fields": [RESTAURANT_FIELD],
        "sql": """
            SELECT rest.restaurant_id, rest.name AS restaurant_name,
                   COUNT(DISTINCT res.customer_id) AS shared_customers
            FROM reservation AS res
            JOIN dining_table AS dt ON dt.table_id = res.table_id
            JOIN restaurant AS rest ON rest.restaurant_id = dt.restaurant_id
            WHERE res.status = 'completed'
              AND rest.restaurant_id <> :restaurant_id
              AND res.customer_id IN (
                  SELECT r2.customer_id
                  FROM reservation AS r2
                  JOIN dining_table AS dt2 ON dt2.table_id = r2.table_id
                  WHERE dt2.restaurant_id = :restaurant_id
                    AND r2.status = 'completed'
              )
            GROUP BY rest.restaurant_id, rest.name
            ORDER BY shared_customers DESC, rest.name ASC
        """,
    },
]
