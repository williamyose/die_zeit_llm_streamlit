{{ config(
    materialized='incremental',
    unique_key='category'
) }}

WITH base AS (
    SELECT DISTINCT
        category
    FROM {{ ref('stg_articles') }}
    WHERE category IS NOT NULL
)

SELECT
    {{ dbt_utils.generate_surrogate_key(['category']) }} AS category_id,
    category,
    CURRENT_TIMESTAMP AS created_datetime
FROM base

{% if is_incremental() %}
  -- hanya insert kategori baru
  WHERE category NOT IN (
      SELECT category FROM {{ this }}
  )
{% endif %}