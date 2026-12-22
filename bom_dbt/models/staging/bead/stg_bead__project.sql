with

source as (

    select * from {{ source('bead', 'project') }}
    where list_contains({{ var('target_states') }}, state)

),

renamed as (

    select
    --keys
    state || '|' || project_id                              as project_key,
    state,
    project_id,
    uei                                                     as provider_key,
    -- descriptive
    project_name,
    project_description,
    project_type,
    tribal_consent_name,
    federal_match_source,
    notes,
    --flags: 'Y'/'N' -> boolean; NULL stays NULL (not reported, e.g. Texas)
    priority_broadband_project = 'Y'                        as is_priority_project,
    intersect_tribal = 'Y'                                  as intersect_tribal_land,
    fixed_amount_subaward = 'Y'                             as is_fixed_amount_subaward,           
    -- money (DECIMAL keeps cents exact)
    cast(bead_support as decimal(18, 2))                    as bead_usd,
    cast(subgrantee_match as decimal(18, 2))                as subgrantee_match_usd,
    cast(federal_match as decimal(18, 2))                   as federal_match_usd,
    cast(state_match as decimal(18, 2))                     as state_match_usd,
    cast(other_match as decimal(18,2))                      as other_match_usd,
    cast(
        coalesce(subgrantee_match, 0)
        + coalesce(federal_match, 0)
        + coalesce(state_match, 0)
        + coalesce(other_match, 0)
    as decimal(18, 2))                                      as match_usd,
    -- construction size (main input for crew estimates)
    estimated_miles_aerial_fiber                            as aerial_fiber_mi,
    estimated_miles_buried_fiber                            as buried_fiber_mi,
    estimated_jobs                                          as est_jobs,
    --dates: two source formats -> real DATE
    {{ parse_bead_date('estimated_subaward_date') }}        as subaward_date,
    {{ parse_bead_date('estimated_performance_start') }}    as start_date,
    {{ parse_bead_date('estimated_performance_end') }}      as end_date,
    --lineage
    _source_url,
    _ingested_at,
    _run_folder      
    from source

)

select * from renamed
