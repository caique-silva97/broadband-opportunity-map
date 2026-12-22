with

source as (

    select * from {{ source('bead', 'location') }}
    where list_contains({{ var('target_states') }}, state)

),

renamed as (

    select
        -- keys
        location_id,
        state || '|' || project_id                  as project_key,
        state,
        project_id,

        -- technology: FCC code -> readable group
        technology                                  as technology_code,
        case
            when technology = 50 then 'fiber'
            when technology = 40 then 'cable'
            when technology in (70, 71, 72) then 'fixed_wireless'
            when technology in (60, 61) then 'satellite'
            else 'other'
        end                                         as technology_group,

        -- classification: '0'/'1'/'3' -> label; NULL stays NULL (e.g. Texas)
        classification                              as classification_code,
        case classification
            when '0' then 'unserved'
            when '1' then 'underserved'
            when '3' then 'cai'
        end                                         as classification,

        -- service promised
        download_speed_anticipated                  as download_speed_mbps,
        upload_speed_anticipated                    as upload_speed_mbps,
        low_latency = '1'                           as is_low_latency,

        -- lineage
        _source_url,
        _ingested_at,
        _run_folder

    from source

)

select * from renamed