/*
  Use the custom schema name exactly as written instead of dbt's default
  behaviour of prefixing it with the profile schema ("PUBLIC_STAGING").
  Each layer maps to a real Snowflake schema: STAGING, INTERMEDIATE, MARTS,
  SNAPSHOTS.
*/
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
