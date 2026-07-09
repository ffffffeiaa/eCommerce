limit=50
sql = text(
        f"""
        SELECT
          p.product_id,
          p.name,
          p.category,
          p.price,
          p.description,
          p.brand,
          p.seller_id,
          COALESCE(i.available_stock, p.stock) AS stock,
          p.tags,
          p.score,
          p.image_url
        FROM products p
        LEFT JOIN inventory i ON i.product_id = p.product_id
        WHERE p.is_active = TRUE
        ORDER BY {', '.join(order_parts)}
        LIMIT :limit
        """
    )

