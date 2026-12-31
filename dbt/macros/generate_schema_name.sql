{# One dataset per environment: a model's schema setting adds no suffix. #}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ target.schema }}
{%- endmacro %}
