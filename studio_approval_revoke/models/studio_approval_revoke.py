import logging
from odoo.exceptions import ValidationError
from odoo import api, fields, models, _
from odoo.osv import expression
from ast import literal_eval

_logger = logging.getLogger(__name__)


class StudioApprovalRevoke(models.Model):
    _name = "studio.approval.revoke"
    _description = "Studio Approval Revoke"
    _rec_name = 'name'

    name = fields.Char(string="Description", index=True)
    model_name = fields.Char(string="Model Name", index=True)
    method = fields.Char(string="Method Name", index=True)
    action_id = fields.Many2one('ir.actions.actions', string="Action", index=True)
    studio_approval_rule_ids = fields.Many2many("studio.approval.rule", required=True)
    active = fields.Boolean(default=True, index=True)

    def _get_rule_domain(self, model, method, action_id):
        action_id = action_id and int(action_id)
        domain = [('model_name', '=', model)]
        if method:
            domain = expression.AND([domain, [('method', '=', method)]])
        if action_id:
            domain = expression.AND([domain, [('action_id', '=', action_id)]])
        return domain

    @api.model
    def create_rule(self, model, method, action_id, rule_string):
        model = self.env['ir.model']._get(model)
        return self.create({
            'model_name': model.model,
            'method': method,
            'action_id': action_id and int(action_id),
            'name': _('%(rule_string)s (%(model_name)s)', rule_string=rule_string, model_name=model.name or model.id),
        })

    @api.model
    def get_revoke_spec(self, args_list, res_id=False):
        result = {}

        for args in args_list:
            model = args.get("model")
            method = args.get("method")
            action_id = args.get("action_id")
            if method and action_id:
                raise ValidationError(_("Approvals Revoke can only be done on a method or an action, not both."))
            Model = self.env[model]
            Model.check_access("read")
            record = False
            if res_id:
                record = Model.browse(res_id).exists()
                record.check_access("read")
            domain = self._get_rule_domain(model, method, action_id)
            rules_data = self.sudo().search_read(
                domain=domain,
                fields=["id", "name", "model_name", "method", "studio_approval_rule_ids", "action_id", "active"],
                order="id asc",
            )
            applicable_rule_ids = []
            for rule in rules_data:
                rule_domain = rule.get("domain") and literal_eval(rule["domain"])
                rule["domain"] = rule_domain or False
                if res_id:
                    if not rule_domain or record.filtered_domain(rule_domain):
                        applicable_rule_ids.append(rule["id"])
                else:
                    applicable_rule_ids.append(rule["id"])
            rules_data = [
                rule for rule in rules_data
                if rule["id"] in applicable_rule_ids
            ]
            result[model] = {
                "rules": rules_data,
            }
        return result

    @api.model
    def revoke_action_entries(self, ids, values):
        model = values["model"]
        type = values['type']
        method = action_id = False
        if type == 'object':
            method = values['method']
        if type == 'action':
            action_id = values["action_id"]

        domain = self._get_rule_domain(model, method, action_id)
        revoke = self.search(expression.AND([domain,[('active','=',True)]]), limit=1)
        if not revoke:
            return True
        entries = (
            self.env["studio.approval.entry"].sudo().search([
                ("rule_id", "in", revoke.studio_approval_rule_ids.ids),
                ("model", "=", model),
                ("res_id", "in", ids),
            ])
        )
        entries.unlink()
        return True
