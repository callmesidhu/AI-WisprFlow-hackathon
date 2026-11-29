from .calendar import display_time, local_timestamp
from .language import clinical_lines, translate_text, words


def review(data, locale, mode):
    parts = [data["household_name"] + " · " + data["area"]]
    if data.get("visit_day"):
        when = data["visit_day"] + (
            " " + data["visit_time"][:5] + " IST" if data.get("visit_time") else ""
        )
        parts.append(words(locale, "Visit", "സന്ദർശനം", "मुलाकात") + " · " + when)
    parts.extend(clinical_lines(data, locale, mode))
    if data["kind"] == "complete_followup":
        parts.append(
            words(
                locale,
                "Mark follow-up completed",
                "തുടർസന്ദർശനം പൂർത്തിയായതായി രേഖപ്പെടുത്തുക",
                "अनुवर्ती मुलाकात पूरी चिह्नित करें",
            )
        )
    if data["kind"] == "reschedule_followup":
        parts.append(
            words(locale, "Reschedule from", "മുൻ സമയം", "पिछला समय")
            + " "
            + data["previous_time"]
        )
    if data.get("due_day") and data.get("due_time"):
        parts.append(
            translate_text(
                data.get("reason_en") or "Follow-up household visit", locale, mode
            )
            + " · "
            + display_time(local_timestamp(data["due_day"], data["due_time"]))
        )
    return "\n".join(parts)


def report_text(row, locale):
    when = (
        display_time(row["visit_at"])
        if row.get("visit_time_precision") == "minute"
        else row["visit_day"]
    )
    parts = [row["household_name"] + " · " + row["area"], when]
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
