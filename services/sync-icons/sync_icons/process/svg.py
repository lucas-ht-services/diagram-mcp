import logging
import subprocess
import xml.etree.ElementTree as ET
from typing import TYPE_CHECKING

from ..core.config import MAX_SVG_SIZE


if TYPE_CHECKING:
    from pathlib import Path


logger = logging.getLogger("sync_icons")

# Register common SVG namespaces so ElementTree doesn't add ns0: prefixes
ET.register_namespace("", "http://www.w3.org/2000/svg")
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

# Namespaces to strip (editor metadata that bloats SVGs)
_STRIP_NAMESPACES = {
    "http://www.inkscape.org/namespaces/inkscape",
    "http://sodipodi.sourceforge.net/DTD/sodipodi-0.0.dtd",
    "http://ns.adobe.com/AdobeIllustrator/10.0/",
    "http://ns.adobe.com/AdobeSVGViewerExtensions/3.0/",
    "http://www.bohemiancoding.com/sketch/ns",
    "http://creativecommons.org/ns#",
    "http://purl.org/dc/elements/1.1/",
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
}


def sanitize_svg(svg_bytes: bytes) -> bytes | None:
    try:
        root = ET.fromstring(svg_bytes)
    except ET.ParseError:
        return None

    _remove_elements_by_local_name(root, "script")

    _strip_ns_elements(root)
    _strip_ns_attributes(root)

    return ET.tostring(root, encoding="unicode", xml_declaration=True).encode("utf-8")


def validate_svg(path: Path) -> bool:
    if path.stat().st_size > MAX_SVG_SIZE:
        logger.warning("SVG too large (%d bytes): %s", path.stat().st_size, path.name)
        return False
    try:
        ET.parse(path)
    except ET.ParseError:
        logger.warning("Malformed XML: %s", path.name)
        return False
    return True


def optimize_svgo(path: Path) -> bool:
    try:
        subprocess.run(
            ["svgo", "--quiet", str(path)],
            check=True,
            capture_output=True,
            timeout=30,
        )
    except FileNotFoundError:
        return False
    except subprocess.CalledProcessError, subprocess.TimeoutExpired:
        logger.warning("svgo failed for %s", path.name)
        return False
    return True


def _remove_elements_by_local_name(root: ET.Element, local_name: str) -> None:
    for parent in list(root.iter()):
        for child in list(parent):
            tag = child.tag
            if "}" in tag:
                tag = tag.split("}", 1)[1]
            if tag == local_name:
                parent.remove(child)
            else:
                _remove_elements_by_local_name(child, local_name)


def _strip_ns_elements(root: ET.Element) -> None:
    for parent in list(root.iter()):
        for child in list(parent):
            ns = _element_ns(child)
            if ns in _STRIP_NAMESPACES:
                parent.remove(child)


def _strip_ns_attributes(root: ET.Element) -> None:
    for elem in root.iter():
        to_remove = []
        for attr in elem.attrib:
            if attr.startswith("{"):
                ns = attr.split("}", 1)[0][1:]
                if ns in _STRIP_NAMESPACES:
                    to_remove.append(attr)
        for attr in to_remove:
            del elem.attrib[attr]


def _element_ns(elem: ET.Element) -> str:
    tag = elem.tag
    if tag.startswith("{"):
        return tag.split("}", 1)[0][1:]
    return ""
