/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ViewButton } from "@web/views/view_button/view_button";

patch(ViewButton.prototype, {
    async onClick(ev) {
        console.log("ViewButton", this)
        if (this.props.attrs?.studio_revoke_approval === "True") {
            const record = this.props.record;

            if (!record.resId) {
                const rec = "resId" in record.model.root ? record.model.root : record;
                await rec.save();
            } else if (record.isDirty) {
                await record.save();
            }

            try {
                if (this.clickParams.type === "action") {
                    await this.env.services.orm.call(
                        "studio.approval.revoke",
                        "revoke_action_entries",
                        [[record.resId], {
                            model: record.resModel,
                            action_id: Number(this.clickParams.name),
                            type: this.clickParams.type,
                        }]
                    );
                } else if (this.clickParams.type === "object") {
                    await this.env.services.orm.call(
                        "studio.approval.revoke",
                        "revoke_action_entries",
                        [[record.resId], {
                            model: record.resModel,
                            method: this.clickParams.name,
                            type: this.clickParams.type,
                        }]
                    );
                }
            }
            catch (error) {
                console.error(
                    "Failed to revoke Studio approval entries:",
                    error
                );
            }

        }
        return super.onClick(ev);
    }
});







//


//
//            if (this.clickParams.type === "action") {
//                await this.env.services.orm.call("studio.approval.revoke", "revoke_action_entries",
//                    [[record.resId], {
//                    model: record.resModel,
//                    action_id: Number(this.clickParams.name),
//                    type: this.clickParams.type
//                }]
//            );
//            }
//            else if (this.clickParams.type === "object") {
//                await this.env.services.orm.call("studio.approval.revoke", "revoke_action_entries",
//                    [[record.resId], {
//                        model: record.resModel,
//                        method: this.clickParams.name,
//                        type: this.clickParams.type
//                    }]
//                );
//            }
//
//

///** @odoo-module **/
//
//import { patch } from "@web/core/utils/patch";
//import { ViewButton } from "@web/views/view_button/view_button";
//
//patch(ViewButton.prototype, {
//    async onClick(ev) {
//        if (
//            this.clickParams.type === "action" &&
//            this.props.attrs?.studio_revoke_approval === "True"
//        ) {
//            const record = this.props.record;
//
//            if (!record.resId) {
//                const rec = "resId" in record.model.root ? record.model.root : record;
//                await rec.save();
//            } else if (record.isDirty) {
//                await record.save();
//            }
//
//            await this.env.services.orm.call(
//                "studio.approval.revoke",
//                "revoke_action_entries",
//                [[record.resId], {
//                    model: record.resModel,
//                    action_id: Number(this.clickParams.name),
//                }]
//            );
//        }
//
//        return super.onClick(ev);
//    },
//});
