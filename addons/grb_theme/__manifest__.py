{
    'name': 'GRB Theme',
    'version': '18.0.1.0.0',
    'category': 'Hidden',
    'summary': 'Company-driven professional skin for the whole backend, login and portal',
    'license': 'LGPL-3',
    'depends': ['web', 'base_setup'],
    'data': ['views/layout.xml', 'views/res_company_views.xml'],
    'assets': {
        'web.assets_backend': ['grb_theme/static/src/scss/theme.css'],
        'web.assets_backend_lazy': ['grb_theme/static/src/js/graph_colors.js'],
        'spreadsheet.o_spreadsheet': ['grb_theme/static/src/js/spreadsheet_colors.js'],
        'web.assets_frontend': ['grb_theme/static/src/scss/theme.css'],
    },
    'installable': True,
    'application': False,
}
