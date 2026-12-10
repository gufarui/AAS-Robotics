"""Render the field dictionary as Markdown tables (one per submodel)."""

from . import schema


def render() -> str:
    out = []
    for sm in schema.SUBMODELS.values():
        out.append(f"#### {sm.id_short}\n")
        out.append(f"{sm.description} Origin: {sm.origin}. Attached to the {sm.attached_to} AAS. "
                   f"semanticId `{sm.semantic_id}`.\n")
        out.append("| Field | Kind | Type / unit | Req. | Origin |")
        out.append("| --- | --- | --- | --- | --- |")
        for f in sm.fields:
            path = f.path.split("/", 1)[1]
            t = f.value_type or ""
            if f.unit:
                t += f" ({f.unit})"
            if f.enum:
                t += f", enum {f.enum}"
            origin = "IDTA" if f.origin != "extension" else "ext."
            out.append(f"| `{path}` | {f.kind} | {t} | {'yes' if f.required else ''} | {origin} |")
        out.append("")
    out.append("#### Controlled vocabularies\n")
    for k, v in schema.ENUMS.items():
        out.append(f"- **{k}**: {', '.join(v)}")
    out.append(f"- **Task classes**: {', '.join(schema.TASKS)}")
    return "\n".join(out)


if __name__ == "__main__":
    print(render())
