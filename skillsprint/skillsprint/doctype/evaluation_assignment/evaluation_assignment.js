// Copyright (c) 2026, Karthikeyan and contributors
// For license information, please see license.txt

frappe.ui.form.on("Evaluation Assignment", {

    refresh(frm) {

        if (!frm.is_new()) {
            frm.set_df_property(
                "submission",
                "read_only",
                1
            );

            frm.set_df_property(
                "evaluator",
                "read_only",
                1
            );
        }

    }

});