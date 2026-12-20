from frappe import _


def get_data():
    return [
        {
            "module_name": "Sigaret Core",
            "color": "#1E3A5F",
            "icon": "octicon octicon-settings",
            "type": "module",
            "label": _("Sigaret Core"),
        },
        {
            "module_name": "Sigaret Bahan Baku",
            "color": "#6B8E23",
            "icon": "octicon octicon-package",
            "type": "module",
            "label": _("Bahan Baku, Blending & Aging"),
        },
        {
            "module_name": "Sigaret Produksi",
            "color": "#D97706",
            "icon": "octicon octicon-gear",
            "type": "module",
            "label": _("Produksi SKT/SKM, QC & Rework"),
        },
        {
            "module_name": "Sigaret Cukai",
            "color": "#B91C1C",
            "icon": "octicon octicon-verified",
            "type": "module",
            "label": _("Pita Cukai & Bea Cukai"),
        },
        {
            "module_name": "Sigaret Payroll",
            "color": "#0F766E",
            "icon": "octicon octicon-organization",
            "type": "module",
            "label": _("Payroll & Regu Borongan"),
        },
        {
            "module_name": "Sigaret Maintenance",
            "color": "#475569",
            "icon": "octicon octicon-tools",
            "type": "module",
            "label": _("Maintenance Mesin SKM"),
        },
        {
            "module_name": "Sigaret Distribusi",
            "color": "#2563EB",
            "icon": "octicon octicon-truck",
            "type": "module",
            "label": _("Distribusi & Sales Canvas"),
        },
    ]
