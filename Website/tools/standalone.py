"""Bundle the trusted static project page into a reproducible offline HTML file."""
from __future__ import annotations

import argparse
import base64
import html
from html.parser import HTMLParser
from pathlib import Path
import re

from files import ROOT, SITE, read, require, sha

DEFAULT = ROOT/"Research/.build/website/TrioAdapt.html"
SCRIPTS = re.compile(r'<script src="((?:data|scripts)/[A-Za-z0-9_-]+\.js)"></script>')
FONT = re.compile(r'url\("(assets/fonts/[a-z0-9-]+\.woff2)"\)')


def embed(path, mime):
    return "data:"+mime+";base64,"+base64.b64encode(read(path)).decode("ascii")


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = self.styles = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag in ("script","style"):
            if tag == "script":
                self.scripts += 1
            else:
                self.styles += 1
        require(not (set(values) & {"src","srcset","poster","action","background"}),
                "Embedded page has a dependent resource")
        if "href" in values:
            url = values["href"]
            local = url.startswith("#") or (tag == "link" and values.get("rel") == "icon" and
                                             url.startswith("data:image/svg+xml;base64,"))
            outside = tag == "a" and url.startswith("https://github.com/MacHackr/TrioAdapt/")
            require(local or outside, "Unexpected link")


def safe_source(data, tag):
    text = data.decode("utf-8")
    require("</"+tag not in text.lower(), f"Embedded {tag} terminator")
    return text


def build():
    source = read(SITE/"index.html").decode("utf-8")
    style = safe_source(read(SITE/"styles.css"),"style")
    paths = SCRIPTS.findall(source)
    fonts = FONT.findall(style)
    require(len(paths) == len(set(paths)) and
            set(paths) == {p.relative_to(SITE).as_posix() for folder in ("scripts","data")
                           for p in (SITE/folder).glob("*.js")}, "Not all local scripts are used exactly once")
    require(len(fonts) == 2 and len(set(fonts)) == 2, "Unexpected font manifest")
    css = FONT.sub(lambda m: 'url("'+embed(SITE/m[1],"font/woff2")+'")',style)
    require(css.count("url(") == len(fonts) and "@import" not in css, "Unresolved CSS resource")
    source = source.replace('<link rel="icon" href="assets/mark.svg">',
                            '<link rel="icon" href="'+embed(SITE/"assets/mark.svg","image/svg+xml")+'">')
    source = source.replace('<link rel="stylesheet" href="styles.css">',"<style>\n"+css+"\n</style>")
    source = SCRIPTS.sub(lambda m: '<script data-source="'+m[1]+'">\n'+safe_source(read(SITE/m[1]),"script")+
                        "\n</script>",source)
    licenses = sorted((SITE/"assets/fonts").glob("*-OFL.txt"))
    require(len(licenses) == 2, "Expected both local font licenses")
    notes = []
    for path in licenses:
        license_text = read(path).decode("utf-8")
        require("SIL OPEN FONT LICENSE" in license_text.upper(), "Missing OFL text")
        notes.append("<h2>"+path.stem+"</h2><pre>"+html.escape(license_text)+"</pre>")
    source = source.replace("</body>",'<section hidden id="font-licenses">'+"\n".join(notes)+"</section>\n</body>")
    page = Audit()
    page.feed(source)
    page.close()
    require(page.scripts == len(paths) and page.styles == 1, "Missing inline asset")
    return source.encode("utf-8")


def export(path, verify=False):
    require(not path.is_symlink() and path.suffix.lower() == ".html" and not path.resolve().is_relative_to(SITE),
            "Use a separate .html output outside Website")
    data = build()
    if not verify:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    require(read(path) == data, "Offline HTML differs from the static project")
    print(path, len(data), sha(data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=DEFAULT)
    parser.add_argument("--verify",action="store_true",help="Compare the existing export, never write")
    args = parser.parse_args()
    export(args.output,args.verify)
