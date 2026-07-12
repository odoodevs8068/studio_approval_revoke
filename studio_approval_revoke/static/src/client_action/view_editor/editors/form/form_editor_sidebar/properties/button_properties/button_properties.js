/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { onWillStart, onWillUpdateProps } from "@odoo/owl";
import { ButtonProperties } from "@web_studio/client_action/view_editor/editors/form/form_editor_sidebar/properties/button_properties/button_properties";

patch(ButtonProperties.prototype, {

    setup() {
        super.setup();

        const m2mFields = {
            display_name: { type: "char" },
        };

        const revokeDefinition = {
            studio_approval_rule_ids: {
                type: "many2many",
                relation: "studio.approval.rule",
                related: {
                    activeFields: m2mFields,
                    fields: m2mFields,
                },
            },
        };

        this.revokeRecordProps = {
            resModel: "studio.approval.revoke",
            fields: revokeDefinition,
            activeFields: revokeDefinition,
        };

        onWillStart(() => {
            if (this.isRevokeApprovalEnabled) {
                this.updateRevokeSpec();
            }
        });

        onWillUpdateProps((nextProps) => {
            if (nextProps.node.attrs.studio_revoke_approval === "True") {
                this.updateRevokeSpec(this.getApprovalParams(nextProps.node));
            } else {
                delete this.state.revokeSpec;
            }
        });
    },

    get isRevokeApprovalEnabled() {
        return this.props.node.attrs.studio_revoke_approval === "True";
    },

    onRevokeEnableApproval(enable) {
        this.env.viewEditorModel.doOperation({
            enable,
            type: "enable_revoke_approval",
            btn_name: this.props.node.attrs.name,
            btn_type: this.props.node.attrs.type,
            btn_string: this.props.node.attrs.string,
            model: this.env.viewEditorModel.resModel,
            view_id: this.env.viewEditorModel.view.id,
        });
    },

    async getRevokeSpec(params) {
        const revokeParams = { model: params[0], method: params[1], action_id: params[2]};
        const result = await this.env.services["studio_approval_revoke.get_revoke_spec_batched"]( revokeParams);
        return result[params[0]] || { rules: [] };
    },

    async updateRevokeSpec(params = this.getApprovalParams()) {
        this.state.revokeSpec = await this.getRevokeSpec(params);
    },

    async onChangeRevokeApprovalRecord(record, changes, id) {
        await this.decoratedOrmWrite( "studio.approval.revoke", [id], changes );
        await this.updateRevokeSpec();
    },
});