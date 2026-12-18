"""Binary layouts of the DB tables this mod uses, taken from the RPFM schema for WH3.

Key: (table name, table version) -> list of (column name, type).
After a game patch, if RPFM says a table is outdated, update it in RPFM, then add the
new version's columns here (from RPFM's schema_wh3.ron) and update the TSV header.
"""

TABLES = {
    ('character_skill_node_sets_tables', 0): [
        ('agent_key', 'OptionalStringU8'),
        ('for_army', 'Boolean'),
        ('faction_key', 'OptionalStringU8'),
        ('key', 'StringU8'),
        ('subculture', 'OptionalStringU8'),
        ('for_navy', 'Boolean'),
        ('campaign_key', 'OptionalStringU8'),
        ('agent_subtype_key', 'OptionalStringU8'),
    ],
    ('effect_bundles_tables', 4): [
        ('key', 'StringU8'),
        ('localised_description', 'StringU8'),
        ('localised_title', 'StringU8'),
        ('bundle_target', 'StringU8'),
        ('priority', 'I32'),
        ('ui_icon', 'StringU8'),
        ('is_global_effect', 'Boolean'),
        ('show_in_3d_space', 'Boolean'),
        ('owner_only', 'Boolean'),
    ],
    ('effect_bundles_to_effects_junctions_tables', 3): [
        ('effect_bundle_key', 'StringU8'),
        ('effect_key', 'StringU8'),
        ('effect_scope', 'StringU8'),
        ('value', 'F32'),
        ('advancement_stage', 'StringU8'),
    ],
    ('faction_agent_permitted_subtypes_tables', 1): [
        ('agent', 'StringU8'),
        ('faction', 'StringU8'),
        ('subtype', 'StringU8'),
        ('mod_disabled', 'Boolean'),
    ],
    ('names_tables', 0): [
        ('id', 'I64'),
        ('names_group', 'StringU8'),
        ('type', 'StringU8'),
        ('gender', 'StringU8'),
        ('frequency', 'I32'),
    ],
    ('teleportation_networks_tables', 0): [
        ('campaign', 'StringU8'),
        ('key', 'StringU8'),
        ('traveller_requirements', 'StringU8'),
        ('permitted_agents', 'StringU8'),
        ('travel_time', 'I32'),
    ],
}
