#!/usr/bin/env python3
"""Đóng gói EPUB 3 bằng thư viện chuẩn.

Cấu trúc zip cố định, thời gian cố định, nên build lặp lại cho ra cùng byte.
Không dùng thư viện ngoài, không dùng datetime.now().
"""
from __future__ import annotations

import html
import posixpath
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

MIMETYPE = b"application/epub+zip"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)
RIGHTS = "CC BY-SA 4.0"

NS_OPF = "http://www.idpf.org/2007/opf"
NS_DC = "http://purl.org/dc/elements/1.1/"
NS_NCX = "http://www.daisy.org/z3986/2005/ncx/"
NS_XHTML = "http://www.w3.org/1999/xhtml"
NS_OPS = "http://www.idpf.org/2007/ops"
NS_CONTAINER = "urn:oasis:names:tc:opendocument:xmlns:container"

XML_DECL = '<?xml version="1.0" encoding="utf-8"?>\n'


def _esc(text: str) -> str:
    """Escape & < > " ' cho nội dung XML."""
    return html.escape(str(text), quote=True)


def _safe_name(chapter_id: str, index: int) -> str:
    name = re.sub(r"[^a-z0-9._-]+", "-", str(chapter_id).strip().lower())
    name = name.strip("-._")
    if not name:
        name = "chuong-%02d" % index
    return name


def _zip_info(name: str, compress_type: int) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
    info.compress_type = compress_type
    info.create_system = 0
    info.external_attr = 0o644 << 16
    return info


def _container_xml() -> str:
    return (
        XML_DECL
        + '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        + "  <rootfiles>\n"
        + '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>\n'
        + "  </rootfiles>\n"
        + "</container>\n"
    )


def _chapter_xhtml(title: str, body_html: str, language: str) -> str:
    return (
        XML_DECL
        + "<!DOCTYPE html>\n"
        + '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="%s" ' % NS_OPS
        + 'xml:lang="%s" lang="%s">\n' % (_esc(language), _esc(language))
        + "<head>\n"
        + '<meta charset="utf-8"/>\n'
        + "<title>%s</title>\n" % _esc(title)
        + '<link rel="stylesheet" type="text/css" href="../style.css"/>\n'
        + "</head>\n"
        + "<body>\n"
        + '<section epub:type="chapter">\n'
        + "<h1>%s</h1>\n" % _esc(title)
        + body_html.rstrip("\n")
        + "\n</section>\n"
        + "</body>\n"
        + "</html>\n"
    )


def _cover_xhtml(title: str, author: str, language: str) -> str:
    return (
        XML_DECL
        + "<!DOCTYPE html>\n"
        + '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="%s" ' % NS_OPS
        + 'xml:lang="%s" lang="%s">\n' % (_esc(language), _esc(language))
        + "<head>\n"
        + '<meta charset="utf-8"/>\n'
        + "<title>%s</title>\n" % _esc(title)
        + '<link rel="stylesheet" type="text/css" href="style.css"/>\n'
        + "</head>\n"
        + '<body epub:type="cover">\n'
        + '<div class="cover">\n'
        + '<img src="images/cover.jpg" alt="Bìa sách %s"/>\n' % _esc(title)
        + "<h1>%s</h1>\n" % _esc(title)
        + "<p>%s</p>\n" % _esc(author)
        + "</div>\n"
        + "</body>\n"
        + "</html>\n"
    )


def _nav_xhtml(title: str, language: str, chapters: list[dict]) -> str:
    items = []
    for chap in chapters:
        items.append(
            '      <li><a href="%s">%s</a></li>\n'
            % (_esc(chap["href"]), _esc(chap["title"]))
        )
    return (
        XML_DECL
        + "<!DOCTYPE html>\n"
        + '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="%s" ' % NS_OPS
        + 'xml:lang="%s" lang="%s">\n' % (_esc(language), _esc(language))
        + "<head>\n"
        + '<meta charset="utf-8"/>\n'
        + "<title>Mục lục</title>\n"
        + '<link rel="stylesheet" type="text/css" href="style.css"/>\n'
        + "</head>\n"
        + "<body>\n"
        + '<nav epub:type="toc" id="toc">\n'
        + "  <h1>Mục lục</h1>\n"
        + "  <ol>\n"
        + "".join(items)
        + "  </ol>\n"
        + "</nav>\n"
        + "</body>\n"
        + "</html>\n"
    )


def _ncx(title: str, author: str, identifier: str, language: str, chapters: list[dict],
         has_cover: bool) -> str:
    points = []
    order = 0
    if has_cover:
        order += 1
        points.append(
            '  <navPoint id="navpoint-%d" playOrder="%d">\n'
            "    <navLabel><text>Bìa</text></navLabel>\n"
            '    <content src="cover.xhtml"/>\n'
            "  </navPoint>\n" % (order, order)
        )
    for i, chap in enumerate(chapters, start=1):
        order += 1
        points.append(
            '  <navPoint id="navpoint-%d" playOrder="%d">\n'
            "    <navLabel><text>%s</text></navLabel>\n"
            '    <content src="%s"/>\n'
            "  </navPoint>\n"
            % (i + (1 if has_cover else 0), order, _esc(chap["title"]), _esc(chap["href"]))
        )
    return (
        XML_DECL
        + '<ncx xmlns="%s" version="2005-1" xml:lang="%s">\n' % (NS_NCX, _esc(language))
        + "<head>\n"
        + '  <meta name="dtb:uid" content="%s"/>\n' % _esc(identifier)
        + '  <meta name="dtb:depth" content="1"/>\n'
        + '  <meta name="dtb:totalPageCount" content="0"/>\n'
        + '  <meta name="dtb:maxPageNumber" content="0"/>\n'
        + "</head>\n"
        + "<docTitle><text>%s</text></docTitle>\n" % _esc(title)
        + "<docAuthor><text>%s</text></docAuthor>\n" % _esc(author)
        + "<navMap>\n"
        + "".join(points)
        + "</navMap>\n"
        + "</ncx>\n"
    )


def _content_opf(*, title: str, author: str, language: str, description: str,
                 identifier: str, modified: str, chapters: list[dict],
                 has_cover: bool) -> str:
    manifest = [
        '    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '    <item id="css" href="style.css" media-type="text/css"/>',
    ]
    spine = []
    if has_cover:
        manifest.append(
            '    <item id="cover-image" href="images/cover.jpg" media-type="image/jpeg" '
            'properties="cover-image"/>'
        )
        manifest.append(
            '    <item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>'
        )
        spine.append('    <itemref idref="cover" linear="yes"/>')
    for chap in chapters:
        manifest.append(
            '    <item id="%s" href="%s" media-type="application/xhtml+xml"/>'
            % (_esc(chap["item_id"]), _esc(chap["href"]))
        )
        spine.append('    <itemref idref="%s"/>' % _esc(chap["item_id"]))

    return (
        XML_DECL
        + '<package xmlns="%s" version="3.0" unique-identifier="pub-id" ' % NS_OPF
        + 'xml:lang="%s">\n' % _esc(language)
        + '  <metadata xmlns:dc="%s">\n' % NS_DC
        + '    <dc:identifier id="pub-id">%s</dc:identifier>\n' % _esc(identifier)
        + "    <dc:title>%s</dc:title>\n" % _esc(title)
        + "    <dc:creator>%s</dc:creator>\n" % _esc(author)
        + "    <dc:language>%s</dc:language>\n" % _esc(language)
        + "    <dc:description>%s</dc:description>\n" % _esc(description)
        + "    <dc:rights>%s</dc:rights>\n" % _esc(RIGHTS)
        + '    <meta property="dcterms:modified">%s</meta>\n' % _esc(modified)
        + ('    <meta name="cover" content="cover-image"/>\n' if has_cover else "")
        + "  </metadata>\n"
        + "  <manifest>\n"
        + "\n".join(manifest)
        + "\n  </manifest>\n"
        + '  <spine toc="ncx">\n'
        + "\n".join(spine)
        + "\n  </spine>\n"
        + "</package>\n"
    )


def build_epub(
    *,
    out_path,
    title: str,
    author: str,
    language: str,
    description: str,
    chapters,
    cover,
    css: str,
    identifier: str,
    modified: str,
) -> None:
    """Ghi một tệp EPUB 3 tại out_path."""
    if not chapters:
        raise ValueError("chapters rỗng: không thể dựng spine")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    has_cover = cover is not None

    entries: list[dict] = []  # {"name", "data": bytes|str, "compress"}
    entries.append({"name": "mimetype", "data": MIMETYPE, "compress": zipfile.ZIP_STORED})
    entries.append({"name": "META-INF/container.xml", "data": _container_xml(),
                    "compress": zipfile.ZIP_DEFLATED})

    prepared: list[dict] = []
    used: set[str] = set()
    for index, raw in enumerate(chapters, start=1):
        safe = _safe_name(raw.get("id", ""), index)
        base = safe
        bump = 2
        while safe in used:
            safe = "%s-%d" % (base, bump)
            bump += 1
        used.add(safe)
        prepared.append({
            "title": str(raw.get("title", "")).strip() or "Chương %d" % index,
            "html": str(raw.get("html", "")),
            "file": "%s.xhtml" % safe,
            "item_id": "chap-%s" % safe,
            "href": "text/%s.xhtml" % safe,
        })

    entries.append({"name": "OEBPS/content.opf",
                    "data": _content_opf(
                        title=title, author=author, language=language,
                        description=description, identifier=identifier,
                        modified=modified, chapters=prepared, has_cover=has_cover),
                    "compress": zipfile.ZIP_DEFLATED})
    entries.append({"name": "OEBPS/nav.xhtml",
                    "data": _nav_xhtml(title, language, prepared),
                    "compress": zipfile.ZIP_DEFLATED})
    entries.append({"name": "OEBPS/toc.ncx",
                    "data": _ncx(title, author, identifier, language, prepared, has_cover),
                    "compress": zipfile.ZIP_DEFLATED})
    entries.append({"name": "OEBPS/style.css", "data": css,
                    "compress": zipfile.ZIP_DEFLATED})

    if has_cover:
        entries.append({"name": "OEBPS/cover.xhtml",
                        "data": _cover_xhtml(title, author, language),
                        "compress": zipfile.ZIP_DEFLATED})
        entries.append({"name": "OEBPS/images/cover.jpg",
                        "data": Path(cover).read_bytes(),
                        "compress": zipfile.ZIP_DEFLATED})

    for chap in prepared:
        entries.append({"name": "OEBPS/%s" % chap["href"],
                        "data": _chapter_xhtml(chap["title"], chap["html"], language),
                        "compress": zipfile.ZIP_DEFLATED})

    tmp_path = out_path.with_name(out_path.name + ".tmp")
    with zipfile.ZipFile(tmp_path, "w") as zf:
        for entry in entries:
            data = entry["data"]
            payload = data.encode("utf-8") if isinstance(data, str) else data
            info = _zip_info(entry["name"], entry["compress"])
            zf.writestr(info, payload)
    tmp_path.replace(out_path)


def check_epub(path) -> list[str]:
    """Trả về danh sách lỗi. Rỗng nghĩa là tệp hợp lệ."""
    errors: list[str] = []
    path = Path(path)
    if not path.exists():
        return ["không tìm thấy tệp: %s" % path]

    try:
        zf = zipfile.ZipFile(path)
    except zipfile.BadZipFile as exc:
        return ["không phải zip hợp lệ: %s" % exc]

    with zf:
        infos = zf.infolist()
        names = zf.namelist()
        if not infos:
            return ["zip rỗng"]

        first = infos[0]
        if first.filename != "mimetype":
            errors.append("entry đầu tiên không phải mimetype: %s" % first.filename)
        else:
            if first.compress_type != zipfile.ZIP_STORED:
                errors.append("mimetype bị nén, phải là ZIP_STORED")
            if first.extra:
                errors.append("mimetype có extra field")
            data = zf.read("mimetype")
            if data != MIMETYPE:
                errors.append("nội dung mimetype sai: %r" % data)

        for required in ("META-INF/container.xml", "OEBPS/content.opf",
                         "OEBPS/nav.xhtml", "OEBPS/toc.ncx"):
            if required not in names:
                errors.append("thiếu tệp bắt buộc: %s" % required)

        bad = zf.testzip()
        if bad is not None:
            errors.append("entry hỏng (CRC): %s" % bad)

        parsed: dict[str, ET.Element] = {}
        for name in names:
            if name.endswith((".xml", ".opf", ".xhtml", ".ncx")):
                try:
                    parsed[name] = ET.fromstring(zf.read(name))
                except ET.ParseError as exc:
                    errors.append("XML không parse được: %s (%s)" % (name, exc))

        opf = parsed.get("OEBPS/content.opf")
        if opf is not None:
            ns = {"opf": NS_OPF}
            manifest = opf.find("opf:manifest", ns)
            items = manifest.findall("opf:item", ns) if manifest is not None else []
            if not items:
                errors.append("manifest rỗng")
            ids = set()
            for item in items:
                item_id = item.get("id")
                if item_id:
                    ids.add(item_id)
                href = item.get("href")
                if not href:
                    errors.append("manifest item thiếu href")
                    continue
                target = posixpath.normpath(posixpath.join("OEBPS", href))
                if target not in names:
                    errors.append("manifest trỏ tới tệp không tồn tại: %s" % href)

            spine = opf.find("opf:spine", ns)
            itemrefs = spine.findall("opf:itemref", ns) if spine is not None else []
            if not itemrefs:
                errors.append("spine rỗng")
            for ref in itemrefs:
                idref = ref.get("idref")
                if not idref or idref not in ids:
                    errors.append("spine trỏ tới idref không có trong manifest: %s" % idref)

        nav = parsed.get("OEBPS/nav.xhtml")
        if nav is not None and nav.find(".//{%s}nav" % NS_XHTML) is None:
            errors.append("nav.xhtml không có phần tử nav")

        container = parsed.get("META-INF/container.xml")
        if container is not None:
            rootfile = container.find(".//{%s}rootfile" % NS_CONTAINER)
            if rootfile is None:
                errors.append("container.xml thiếu rootfile")
            else:
                full = rootfile.get("full-path")
                if full and full not in names:
                    errors.append("container.xml trỏ tới tệp không tồn tại: %s" % full)

    return errors
