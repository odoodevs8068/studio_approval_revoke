/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Deferred } from "@web/core/utils/concurrency";


function batched(callback, synchronize = () => Promise.resolve()) {
    const map = new Map();
    let callId = 0;
    return (...args) => {
        if (!map.has(callId)) {
            const argsList = [args];
            const prom = new Deferred();
            map.set(callId, { argsList, prom });
            synchronize().then(() => {
                const currentCallId = callId++;
                Promise.resolve(callback(...argsList))
                    .then(prom.resolve)
                    .catch(prom.reject)
                    .finally(() => map.delete(currentCallId));
            });
            return prom;
        } else {
            const { prom, argsList } = map.get(callId);
            argsList.push(args);
            return prom;
        }
    };
}


export const getRevokeSpecBatchedService = {
    name: "studio_approval_revoke.get_revoke_spec_batched",
    dependencies: ["orm"],

    start(env, { orm }) {
        return batched(async (...argsLists) => {
            console.log("argsLists", argsLists)
            return await orm.silent.call(
                "studio.approval.revoke",
                "get_revoke_spec",
                [argsLists.flat()]
            );
        });
    },
};

registry
    .category("services")
    .add(getRevokeSpecBatchedService.name, getRevokeSpecBatchedService);
