# names A-Z
table_list = [

    {
        'type': 'fact',
         'name': 'acquirer_account_fee_rules',
         'id': 'id',
         'date': 'createdAt'
    },
    {
        'type': 'dim',
        "name": "acquirer_accounts",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "acquirer_rolling_reserves",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "acquirer_settlement_cycles",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "acquirer_settlement_report_attachments",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "acquirer_settlement_reports",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "acquirer_settlements",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "acquirers",
        "id": "id",
        "date": "updatedAt"
    },

    {
        'type': 'dim',
        "name": "audit_logs",
        "id": "id",
        "date": "createdAt"
    },
    {
        'type': 'dim',
        "name": "card_bins",
        "id": "id",
        "date": "createdAt"
    },

    {
        'type': 'dim',
        "name": "chargebackhit_alerts",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "chargebackhit_payloads",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'dim',
        "name": "countries",
        "id": "id",
        "date": "updatedAt"
    },
    {
        'type': 'fact',
        'name': 'daily_purchase_report',
        'id': 'id',
        'date': 'statusUpdatedAt'
    },
    {
        'type': 'fact',
        'name': 'daily_purchase_report_update_log',
        'id': 'id',
        'date': 'start_time'
    },
    {
        'type': 'fact',
        'name': 'merchant_fee_rules',
        'id': 'id',
        'date': 'startsOn'
    },
    {
        'type': 'fact',
        'name': 'merchant_settlement_cycles',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'merchant_settlement_rr',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'merchant_settlements',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'migrations',
        'id': 'id',
        'date': None
    },
    {
        'type': 'fact',
        'name': 'payment_methods',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'rates',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'rolling_reserves_daily',
        'id': None,
        'date': None
    },
    {
        'type': 'fact',
        'name': 'settings',
        'id': 'key',
        'date': None
    },
    {
        'type': 'fact',
        'name': 'shops',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_brand',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_client',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_company',
        'id': 'id',
        'date': None
    },
    {
        'type': 'fact',
        'name': 'spell_currencies',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_error_codes',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_flow',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_purchase_success_rate',
        'id': 'id',
        'date': 'Date'
    },
    {
        'type': 'fact',
        "name": "spell_purchases_enriched",
        "id": "spellId",
        "date": "entityUpdatedAt"
    },
    {
        'type': 'fact',
        'name': 'spell_results',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_statuses',
        'id': 'id',
        'date': 'updatedAt'
    },
    {
        'type': 'fact',
        'name': 'spell_terminals',
        'id': 'id',
        'date': 'updatedAt'
    },
]

table_id_columns = [(t["name"], t["id"]) for t in table_list if t["id"] is not None]
table_names = [t["name"] for t in table_list]
table_date_columns = {t["name"]: t["date"] for t in table_list if t["date"] is not None}