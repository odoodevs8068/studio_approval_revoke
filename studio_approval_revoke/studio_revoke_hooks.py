from lxml import etree
from odoo import api, SUPERUSER_ID
import logging
_logger = logging.getLogger(__name__)


def studio_revoke_uninstall_hook(env):
    """ Remove all studio_revoke_approval attributes from Studio customization views. """
    if not isinstance(env, api.Environment):
        env = api.Environment(env, SUPERUSER_ID, {})
    View = env["ir.ui.view"]
    views = View.search([("arch_db", "ilike", "studio_revoke_approval"),])
    parser = etree.XMLParser(remove_blank_text=True)
    for view in views:
        try:
            root = etree.fromstring(view.arch_db.encode(), parser)
            modified = False
            for xpath in root.xpath("//xpath"):
                attrs = xpath.xpath("./attribute[@name='studio_revoke_approval']")
                for attr in attrs:
                    xpath.remove(attr)
                    modified = True
                if (modified and len(xpath) == 0 and len(xpath.attrib) == 2 and xpath.get("expr") and xpath.get("position") ):
                    parent = xpath.getparent()
                    if parent is not None: parent.remove(xpath)
            if modified:
                view.arch_db = etree.tostring(root, encoding="unicode", pretty_print=True)
        except Exception:
            continue

