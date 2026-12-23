"""Bounded CAP exercise conformance, offline after acquiring the official XSD."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from lxml import etree

CAP = 'urn:oasis:names:tc:emergency:cap:1.2'
SCHEMA_SHA256 = 'b7798ef25868b068c97b268bda02d067c7d4ba9373adc5638bf37105804ee723'
MAX_BYTES = 200_000


def schema_from_file(path):
    contents = Path(path).read_bytes()
    if sha256(contents).hexdigest() != SCHEMA_SHA256:
        raise ValueError('Official CAP schema hash mismatch')
    return etree.XMLSchema(etree.fromstring(contents, parser=parser()))


def parser():
    return etree.XMLParser(resolve_entities=False, no_network=True,
                           load_dtd=False, huge_tree=False)


def tag(name):
    return f'{{{CAP}}}{name}'


def time_value(value):
    try:
        dt = datetime.fromisoformat(value)
        return dt if dt.tzinfo else None
    except (ValueError, TypeError):
        return None


def identity(root):
    return tuple(root.findtext(tag(field)) for field in ('sender', 'identifier', 'sent'))


def audit(messages, schema):
    """Separate XML/schema results from bounded exercise lifecycle checks."""
    issues = set()
    seen = set()
    active = set()
    for message in messages:
        data = message.encode('utf-8')
        if len(data) > MAX_BYTES:
            issues.add('input_limit')
            continue
        try:
            root = etree.fromstring(data, parser=parser())
        except etree.XMLSyntaxError:
            issues.add('xml')
            continue
        if root.getroottree().docinfo.doctype:
            issues.add('xml')
            continue
        if not schema.validate(root):
            issues.add('schema')
            continue
        ident = identity(root)
        key = ident[:2]
        if key in seen:
            issues.add('duplicate')
            continue
        seen.add(key)
        kind = root.findtext(tag('msgType'))
        if root.findtext(tag('status')) != 'Exercise':
            issues.add('exercise_status')
            continue
        scope = root.findtext(tag('scope'))
        required = {'Restricted': 'restriction', 'Private': 'addresses'}.get(scope)
        if required and not root.findtext(tag(required)):
            issues.add('scope_metadata')
            continue
        if kind in ('Update', 'Cancel'):
            references = (root.findtext(tag('references')) or '').split()
            refs = [tuple(ref.split(',')) for ref in references]
            sent = time_value(ident[2])
            valid = bool(refs) and sent is not None and all(
                len(ref) == 3 and ref in active and time_value(ref[2]) is not None
                and time_value(ref[2]) < sent for ref in refs
            )
            if not valid:
                issues.add('lifecycle')
                continue
            active.difference_update(refs)
        if kind in ('Alert', 'Update'):
            active.add(ident)
    return sorted(issues)
