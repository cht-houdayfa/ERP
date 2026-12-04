{
    'name': 'GRB Business Profile (ERP)',
    'version': '18.0.1.0.0',
    'category': 'Hidden',
    'summary': "Profil ERP entreprise générique: masque restauration / caisse (POS) et combos, sans rien désinstaller",
    'license': 'LGPL-3',
    'depends': ['sale', 'point_of_sale', 'pos_restaurant', 'spreadsheet_dashboard_pos_restaurant',
                'spreadsheet_dashboard_pos_hr'],
    'data': ['data/hide.xml', 'views/hide_views.xml'],
    'installable': True,
    'application': False,
}
