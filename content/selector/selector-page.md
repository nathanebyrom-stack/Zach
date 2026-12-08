| key | text |
|---|---|
| meta_title | Manipulator selector (preview) &#124; AOE Engineering |
| meta_description | Check your load against the published maximum capacity, radius and stroke of ATIS manipulators. A guide only: a specialist still checks your job. |
| h1 | Manipulator selector (beta) |
| intro | Give us the load and the job, and we'll check it against the published maximum capacity, radius and stroke of each ATIS manipulator. The selector is in beta, so we're adding to it as we go. It's a guide, not an answer: a specialist still has to look at your job. |
| preview_banner | Preview for internal review only, not signed off and not for publication. |
| meta_title_release | Manipulator selector (beta) &#124; AOE Engineering |
| manipulators_link_lead | For a first look before we talk, the selector screens your load, radius and travel against ATIS's published maximums. It's a guide, not an answer: a specialist still checks your job. |
| manipulators_link_text | Try the manipulator selector (beta) |
| nojs | This guide needs JavaScript, so if yours is switched off, book a free consultation instead. |
| legend_job | About the load |
| legend_setup | About the set-up |
| load_label | Load weight (kg) |
| load_hint | The weight of the item you're lifting. |
| tooling_label | Tooling weight (kg) |
| tooling_hint | The gripper or tool that holds the load. No tooling? Enter 0. |
| radius_label | Radius (m) |
| radius_hint | How far out the load sits from the manipulator's centre, measured horizontally. |
| travel_label | Vertical travel (m) |
| travel_hint | How far the load has to go up and down. |
| unknown_label | I don't know yet |
| mounting_label | How will it be mounted? |
| mounting_floor | Floor |
| mounting_overhead | Fixed overhead |
| mounting_rail | Travelling rail |
| mounting_mobile | Mobile |
| movement_label | What does the load need to do? |
| movement_lift | Lift |
| movement_rotate | Lift and rotate |
| movement_tilt | Tilt |
| environment_label | Where will it work? |
| environment_standard | Standard |
| environment_atex | Explosive (ATEX) |
| environment_other | Other specialist |
| headroom_label | Is headroom restricted? |
| headroom_yes | Yes |
| headroom_no | No |
| cog_label | Where is the load's centre of gravity? |
| cog_centred | Known, centred |
| cog_off | Off-centre |
| cog_unknown | Unknown |
| submit | Check my job |
| results_heading | What the guide found |
| mass_known | We checked {kg} kg in total, load plus tooling. |
| mass_lower | We checked {kg} kg, the load alone, as we don't know the tooling weight yet. |
| missing_heading | Still to be checked |
| reasons_heading | Why this needs a specialist |
| col_model | Model |
| col_capacity | Published max capacity |
| col_radius | Max radius |
| col_stroke | Vertical stroke |
| show_all | Show all {n} |
| show_fewer | Show fewer |
| figures_note | Figures are ATIS's published maximums for each model. ATIS's own pages: |
| not_held | Not published |
| prefill_button | Take my answers to the consultation form |
| prefill_hint | Your answers go into the message box on the consultation form. Nothing is sent until you press Send there. |
| prefill_intro | My answers from the AOE manipulator selector: |
| prefill_note | Your selector answers are in the message box below. Check them, change anything you like, then add your details and press Send. |
| reset_button | Start again |
| empty_state | Fill in the form, then press "Check my job". Your results will appear here. |
| count_one | One model on the list, screened on published figures only. |
| count_many | {n} models on the list, screened on published figures only. |
| copy_button | Copy a summary |
| copy_done | Copied. Paste it into an email. |
| copy_failed | Your browser blocked copying. Copy the summary from the box below. |
| job_row | Your figures, for comparison |
| job_unknown | Not known yet |
| error_tooling_number | Enter the tooling weight as a number in kg. No tooling? Enter 0. Not sure? Tick "I don't know yet". |
| error_m_number | Enter a number in metres, for example 2.1. Not sure? Tick "I don't know yet". |
| error_m_positive | Enter a number above zero. Not sure? Tick "I don't know yet". |
| conditional_note | The published capacity is a maximum, not the capacity at your radius. |

## Claims

| Claim (key) | Source |
|---|---|
| The guide screens against published maximum capacity, radius and stroke only (intro, meta_description, col_*) | RULES-WS9b.md §3 ("published fields only": `capacity_kg`, radius, stroke); selector-data.json `units_note` |
| It covers ATIS manipulators (intro, meta_description) | selector-data.json `families` (ATISmirus, ATISacer, ATISferax, ATISlinear); content/sources.md E-04 to E-16 |
| It's a guide; a specialist has to check the job (intro, meta_description) | RULES-WS9b.md §1 and §7 (caveat "This is a guide…", CANDIDATES/CONDITIONAL message "A specialist has to check your job before anything is decided") |
| Free consultation (nojs) | RULES-WS9b.md §7 CTA "Book a free consultation" (Edie PASS); not a line in content/sources.md |
| Enter 0 for no tooling (tooling_hint) | RULES-WS9b.md §2 I2 (0 = no tooling) and §7 NEGATIVE_TOOLING |
| Option sets for mounting, movement, environment, headroom, centre of gravity | RULES-WS9b.md §2 I5 to I9 |
| Screening mass = load + tooling; load alone when tooling unknown (mass_known, mass_lower) | RULES-WS9b.md §3 step 1 |
| Units kg and m on the input fields | RULES-WS9b.md §2 (I1 to I4) |
| Figures are ATIS's published maximums per model, with ATIS page links (figures_note) | selector-data.json `source_url` per family; `units_note` ("Max capacity as published"); content/sources.md E-04 to E-16 |
| "Not published" where ATIS gives no figure (not_held) | selector-data.json ATISlinear radius/stroke null; content/pages/manipulators.md line 49 (existing wording) |
| Radius = horizontal distance from the manipulator's centre to the load (radius_hint) | Plain-words description set in the brief for this task; no technical definition added. Not in a source file: Nathan accepted (R6 = A, 7 Dec 2026); Dave may correct |
| Button takes the visitor's answers to the consultation form (prefill_button) | Behaviour of the WS9c prefill (site/js/selector.js, site/js/contact-prefill.js); no factual claim |
| Answers go into the message box on the consultation form; nothing is sent until the visitor presses Send (prefill_hint) | Behaviour of the WS9c prefill (site/js/selector.js, site/js/contact-prefill.js); "Send" is the submit label in site/contact/index.html; no factual claim |
| First line of the copied message, in the visitor's words (prefill_intro) | Behaviour of the WS9c prefill (site/js/selector.js); no factual claim |
| Answers are in the message box below; check, change, add details, press Send (prefill_note) | Behaviour of the WS9c prefill (site/js/contact-prefill.js); the note sits above the enquiry form on site/contact/index.html; no factual claim |
| Button clears every answer and the results (reset_button) | Behaviour of the WS9c selector page (Echo 2 Dec review, V2 spec reset); no factual claim |
| Results appear in the results panel after "Check my job" (empty_state) | Behaviour of the WS9c selector page; "Check my job" is the `submit` key above; no factual claim |
| Count of models on the list, screened on published figures only (count_one, count_many) | Behaviour of the WS9c selector page; "published figures only" per RULES-WS9b.md §3 ("published fields only"); no approval implied, list is for specialist review per RULES §7 labels |
| Copies a plain-text summary of answers and result; fallback text box when the browser blocks copying (copy_button, copy_done, copy_failed) | Behaviour of the WS9c selector page (Echo 2 Dec review); no factual claim |
| Visitor's own figures shown as a first table row; "Not known yet" where "I don't know yet" was ticked (job_row, job_unknown) | Behaviour of the WS9c selector page (Echo 2 Dec review); mirrors RULES-WS9b.md §7 RADIUS_UNKNOWN / TRAVEL_UNKNOWN; no factual claim |
| Field errors for tooling, radius and travel; 0 = no tooling; full-stop decimals with example 2.1; "I don't know yet" option (error_tooling_number, error_m_number, error_m_positive) | RULES-WS9b.md §2 I2 to I4 and §7 errors (NOT_NUMBER, NOT_POSITIVE, NEGATIVE_TOOLING, COMMA "for example 2.1"); `unknown_label` above; no factual claim |
| Published capacity is a maximum, not the capacity at the visitor's radius (conditional_note) | RULES-WS9b.md §7 CANDIDATES message (same sentence, "But" dropped to stand alone); no new claim. Nathan sees it with the selector pack |
