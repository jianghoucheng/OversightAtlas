def editor_caption(raw, draft=False):
    name = " ".join(raw.split()) or "Untitled"
    return ("* " if draft else "") + name


def exported_caption(raw, locale, archived=False):
    name = " ".join(raw.split()) or "Untitled"
    if archived:
        return None
    return {"locale": locale, "label": name}
