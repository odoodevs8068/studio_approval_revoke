{
    'name': 'Studio Approval Automatic Revoke',
    'version': '1.2',
    'category': 'Extra Tools',
    'author': "JD DEVS",
    'depends': ['base', 'base_setup', 'web', 'web_studio'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
    ],

    'assets': {
        'web.assets_backend': [
            'studio_approval_revoke/static/src/approval/**/*',
            'studio_approval_revoke/static/src/**/*.xml',
        ],
        'web_studio.studio_assets_minimal': [
            'studio_approval_revoke/static/src/client_action/**/*.js',
        ],
    },
    
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'AGPL-3',
    'images': ['static/description/assets/screenshots/banner.png'],
    'icon': "/studio_approval_revoke/static/description/icon.png",
    'uninstall_hook': 'studio_revoke_uninstall_hook',
}

