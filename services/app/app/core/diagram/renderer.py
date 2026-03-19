import subprocess


class D2RenderError(RuntimeError):
    pass


def render_d2(
    source: str,
    *,
    theme: int | None = None,
    sketch: bool = False,
    pad: int | None = None,
    output_format: str = "svg",
) -> bytes:
    """
    Render D2 source code to SVG, PNG, or GIF bytes via the D2 CLI.
    """
    cmd: list[str] = ["d2"]

    if theme is not None:
        cmd.append(f"--theme={theme}")
    if sketch:
        cmd.append("--sketch")
    if pad is not None:
        cmd.append(f"--pad={pad}")

    is_binary = output_format in ("png", "gif")
    if is_binary:
        cmd.append(f"--stdout-format={output_format}")

    cmd.extend(["-", "-"])

    result = subprocess.run(
        cmd,
        input=source if not is_binary else source.encode(),
        capture_output=True,
        text=not is_binary,
        check=False,
        timeout=30,
    )

    if result.returncode != 0:
        stderr = (
            result.stderr
            if isinstance(result.stderr, str)
            else result.stderr.decode(errors="replace")
        )
        msg = f"D2 rendering failed: {stderr.strip()}"
        raise D2RenderError(msg)

    if is_binary:
        return result.stdout
    return result.stdout.encode()
