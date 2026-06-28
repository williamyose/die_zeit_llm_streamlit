
  
    
    

    create  table
      "die_zeit"."main"."dim_category"
  
    as (
      

WITH base AS (
    SELECT DISTINCT
        category
    FROM "die_zeit"."main"."stg_articles"
    WHERE category IS NOT NULL
)

SELECT
    md5(cast(coalesce(cast(category as TEXT), '_dbt_utils_surrogate_key_null_') as TEXT)) AS category_id,
    category,
    CURRENT_TIMESTAMP AS created_datetime
FROM base


    );
  
  
  