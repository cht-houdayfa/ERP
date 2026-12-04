/** Hide every AI entry point unless the backend says the assistant is configured. */
import { session } from "@web/session";
import { patch } from "@web/core/utils/patch";
import { MAIN_PLUGINS, EXTRA_PLUGINS } from "@html_editor/plugin_sets";
import { ChatGPTPlugin } from "@html_editor/main/chatgpt/chatgpt_plugin";
import { MailComposerChatGPT } from "@mail/core/web/mail_composer_chatgpt";

if (!session.grb_ai_enabled) {
    for (const list of [MAIN_PLUGINS, EXTRA_PLUGINS]) {
        const i = list.indexOf(ChatGPTPlugin);
        if (i !== -1) {
            list.splice(i, 1);
        }
    }
}

patch(MailComposerChatGPT.prototype, {
    get grbAiEnabled() {
        return Boolean(session.grb_ai_enabled);
    },
});
