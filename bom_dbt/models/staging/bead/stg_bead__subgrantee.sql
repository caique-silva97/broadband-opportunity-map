with

source as (

    select * from {{ source('bead', 'subgrantee') }}
    where list_contains({{ var('target_states') }}, state)

),

renamed as (

    select
        -- keys (grain: one row per provider per state)
        state || '|' || uei                           as provider_state_key,
        state,                                          
        uei                                           as provider_key,

        -- descriptive
        uei_name                                      as provider_name,
        lpad(frn, 10, '0')                            as frn,

        -- lineage
        _source_url,
        _ingested_at,
        _run_folder

    from source

)

select * from renamed