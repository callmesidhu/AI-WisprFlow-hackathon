from .calendar import display_time, local_timestamp
from .language import clinical_lines, translate_text, words


def review(data, locale, mode, previous=None):
    previous = previous or {}
    fields = []

    def add(key, value, *draft_keys, previous_value=None):
        changed = any(k in previous and previous[k] != data.get(k) for k in draft_keys)
        fields.append(
            {
                "key": key,
                "value": value,
                "changed": changed,
                "previous": previous_value if changed else None,
            }
        )

    add(
        "household",
        " · ".join(filter(None, [data["household_name"], data["area"]])),
        "household_id",
    )
    if data.get("visit_day"):
        when = data["visit_day"] + (
            " " + data["visit_time"][:5] + " IST" if data.get("visit_time") else ""
        )
        add("visit", when, "visit_day", "visit_time")
    lines = clinical_lines(data, locale, mode)
    if lines:
        add("observations", "\n".join(lines), "observations", "health_centre_visited")
    if data["kind"] == "complete_followup":
        add(
            "action",
            words(
                locale,
                "Mark follow-up completed",
                "തുടർസന്ദർശനം പൂർത്തിയായതായി രേഖപ്പെടുത്തുക",
                "अनुवर्ती मुलाकात पूरी चिह्नित करें",
            ),
        )
    if data["kind"] == "reschedule_followup":
        add(
            "action",
            words(locale, "Reschedule from", "മുൻ സമയം", "पिछला समय")
            + " "
            + data["previous_time"],
        )
    if data.get("due_day") and data.get("due_time"):
        old_schedule = None
        if previous.get("due_day") and previous.get("due_time"):
            old_schedule = display_time(
                local_timestamp(previous["due_day"], previous["due_time"])
            )
        current = display_time(local_timestamp(data["due_day"], data["due_time"]))
        reason = translate_text(
            data.get("reason_en") or "Follow-up household visit", locale, mode
        )
        add(
            "followup",
            current + " · " + reason,
            "due_day",
            "due_time",
            previous_value=old_schedule,
        )
    return fields


def report_text(row, locale):
    when = (
        display_time(row["visit_at"])
        if row.get("visit_time_precision") == "minute"
        else row["visit_day"]
    )
    parts = [" · ".join(filter(None, [row["household_name"], row["area"]])), when]
    parts.extend(clinical_lines(row, locale, row["mode"]))
    if row.get("followup"):
        task = row["followup"]
        parts.append(
            translate_text(task["reason_en"], locale, row["mode"])
            + " · "
            + display_time(task["due_at_utc"])
        )
        parts.append(
            words(locale, "Completed", "പൂർത്തിയായി", "पूरा हुआ")
            if task["status"] == "completed"
            else words(locale, "Scheduled", "നിശ്ചയിച്ചു", "निर्धारित")
        )
    return "\n".join(parts)
