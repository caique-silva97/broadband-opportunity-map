{% macro parse_bead_date(column_name) -%}
    cast(coalesce(
        try_strptime({{ column_name }}, '%Y-%m-%d'),
        try_strptime({{ column_name }}, '%m/%d/%Y'),
        try_strptime({{ column_name }}, '%d-%b-%y')
    ) as date)
{%- endmacro %}