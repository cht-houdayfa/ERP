{
    'name': 'GRB AI Gate',
    'version': '18.0.1.0.0',
    'category': 'Productivity',
    'summary': "Assistant IA (rédaction de texte) désactivé par défaut; actif seulement avec une clé API configurée",
    'license': 'LGPL-3',
    'depends': ['base_setup', 'mail', 'html_editor'],
    'data': ['views/res_config_settings_views.xml'],
    'assets': {
        'web.assets_backend': [
            'grb_ai_gate/static/src/js/ai_gate.js',
            'grb_ai_gate/static/src/xml/ai_gate.xml',
        ],
    },
    'installable': True,
    'application': False,
}
