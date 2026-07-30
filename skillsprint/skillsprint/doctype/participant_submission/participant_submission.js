// Copyright (c) 2026, Karthikeyan and contributors
// For license information, please see license.txt

frappe.ui.form.on("Participant Submission", {

    refresh(frm) {

        setup_grid(frm);
        set_grid_permissions(frm);
        lock_document(frm);

    },

    challenge(frm) {

        if (!frm.is_new()) {
            return;
        }
        frm.clear_table("answers");
        frm.refresh_field("answers");

        if (!frm.doc.challenge) {
            return;
        }


        frappe.call({

            method:
                "skillsprint.skillsprint.doctype.participant_submission.participant_submission.get_challenge_questions",

            args: {
                challenge: frm.doc.challenge
            },

            freeze: true,
            freeze_message: __("Loading Questions..."),

            callback: function (r) {

                if (!r.message) {
                    return;
                }

                r.message.forEach(function (question) {

                    let row = frm.add_child("answers");
                    row.question = question.question;
                    row.answer = "";
                    row.mark = null;
                    row.maximum_marks = question.mm;

                });

                frm.refresh_field("answers");

            }

        });

    }

});

function setup_grid(frm) {

    const grid = frm.fields_dict.answers.grid;

    grid.cannot_add_rows = true;
    grid.cannot_delete_rows = true;

}

function set_grid_permissions(frm) {

    const grid = frm.fields_dict.answers.grid;

    const is_participant =
        frappe.user.has_role("Participant");

    const is_evaluator =
        frappe.user.has_role("Evaluator");

    const is_manager =
        frappe.user.has_role("System Manager") || frappe.user.has_role("Administrator");


    grid.update_docfield_property(
        "question",
        "read_only",
        1
    );

    grid.update_docfield_property(
        "maximum_marks",
        "read_only",
        1
    );

    if (is_participant) {

        grid.update_docfield_property(
            "answer",
            "read_only",
            0
        );

        grid.update_docfield_property(
            "mark",
            "read_only",
            1
        );

        grid.toggle_display(
            "mark",
            false
        );

    }

    else if (is_evaluator || is_manager) {

        grid.update_docfield_property(
            "answer",
            "read_only",
            1
        );

        grid.update_docfield_property(
            "mark",
            "read_only",
            0
        );

        grid.toggle_display(
            "mark",
            true
        );

    }

    else {

        grid.update_docfield_property(
            "answer",
            "read_only",
            1
        );

        grid.update_docfield_property(
            "mark",
            "read_only",
            1
        );

        grid.toggle_display(
            "mark",
            false
        );

    }

    frm.refresh_field("answers");

}

function lock_document(frm) {

    if (frm.doc.stage === "Released") {

        frm.disable_form();

    }

}