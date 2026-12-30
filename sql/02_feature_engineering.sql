WITH joined AS (
    SELECT
        l.listing_id,
        loc.city,
        c.brand,
        c.model,
        c.variant,
        c.year,
        c.fuel_type,
        c.transmission,
        c.engine_cc,
        l.mileage_km,
        l.price_pkr
    FROM listings l
    JOIN cars c ON l.car_id = c.car_id
    JOIN locations loc ON l.location_id = loc.location_id
)
SELECT
    *,
    AVG(mileage_km) OVER (PARTITION BY brand) AS brand_avg_mileage_km,
    PERCENT_RANK() OVER (PARTITION BY year ORDER BY mileage_km ASC) AS mileage_pct_rank_in_year
FROM joined;