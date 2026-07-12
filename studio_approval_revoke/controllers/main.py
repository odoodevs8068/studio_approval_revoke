import logging
from lxml import etree
from odoo.http import content_disposition, request
from odoo.addons.web_studio.controllers.main import WebStudioController
from odoo.addons.web_studio.controllers.main import OPERATIONS_WHITELIST
_logger = logging.getLogger(__name__)


if "enable_revoke_approval" not in OPERATIONS_WHITELIST:
    OPERATIONS_WHITELIST.append("enable_revoke_approval")


class WebStudioControllerInherit(WebStudioController):

    def _operation_enable_revoke_approval(self, arch, operation, model):
        """Enable/Disable automatic revoke approval on a Studio button."""
        btn_type = operation.get("btn_type")
        btn_name = operation.get("btn_name")
        btn_string = operation.get("btn_string")
        view_id = operation.get("view_id")
        enable = operation.get("enable")

        parser = etree.XMLParser(remove_blank_text=True)
        raw_base_arch = request.env[model].get_view(view_id, "form")["arch"]
        base_arch = etree.fromstring(raw_base_arch, parser=parser)

        is_method = btn_type == "object"
        method = btn_name if is_method else False
        action = not is_method and int(btn_name)

        Revoke_Model = request.env["studio.approval.revoke"]
        rule_domain = Revoke_Model._get_rule_domain(model, method, action)
        rule_domain += [("active", "in", (True, False))]
        existing_rules = Revoke_Model.search(rule_domain, limit=1)

        if enable and not existing_rules: Revoke_Model.create_rule(model, method, action, btn_string)
        if existing_rules: existing_rules.write({"active": enable})

        matching_buttons = base_arch.findall(".//button[@type='%s'][@name='%s']" % (btn_type, btn_name))
        for idx, btn in enumerate(matching_buttons):
            expr = "(//button[@type='%s'][@name='%s'])[%s]" % (btn_type, btn_name, idx + 1 )
            xpath_nodes = [
                node
                for node in arch.findall("xpath")
                if node.get("expr") == expr and node.get("position") == "attributes"
            ]

            if xpath_nodes:
                xpath_node = xpath_nodes[0]
                for duplicate in xpath_nodes[1:]: arch.remove(duplicate)
                attribute_node = xpath_node.find("./attribute[@name='studio_revoke_approval']")
                if attribute_node is None:
                    attribute_node = etree.SubElement(xpath_node, "attribute", name="studio_revoke_approval")
                attribute_node.text = str(enable)
            else:
                xpath_node = etree.SubElement(arch,"xpath", {"expr": expr, "position": "attributes", }, )
                attribute_node = etree.SubElement(xpath_node, "attribute", name="studio_revoke_approval")
                attribute_node.text = str(enable)