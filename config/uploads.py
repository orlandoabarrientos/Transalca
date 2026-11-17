EXTENSION_KINDS = {
    'png': 'png',
    'jpg': 'jpeg',
    'jpeg': 'jpeg',
    'jfif': 'jpeg',
    'webp': 'webp',
    'gif': 'gif',
    'bmp': 'bmp',
    'heic': 'heic',
    'heif': 'heic',
    'pdf': 'pdf',
}
HEIF_BRANDS = (b'heic', b'heix', b'hevc', b'hevx', b'heim', b'heis', b'mif1', b'msf1', b'heif')
WEB_IMAGE_KINDS = ('png', 'jpeg', 'webp')
SNIFF_BYTES = 32


def file_extension(filename):
    if not filename or '.' not in filename:
        return ''
    return filename.rsplit('.', 1)[1].lower().strip()


def sniff_kind(header):
    if not header:
        return None
    if header.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    if header.startswith(b'\xff\xd8\xff'):
        return 'jpeg'
    if header[:4] == b'RIFF' and header[8:12] == b'WEBP':
        return 'webp'
    if header[:6] in (b'GIF87a', b'GIF89a'):
        return 'gif'
    if header[:2] == b'BM':
        return 'bmp'
    if header[4:8] == b'ftyp' and header[8:12] in HEIF_BRANDS:
        return 'heic'
    if header.startswith(b'%PDF-'):
        return 'pdf'
    return None


def content_kind(file):
    stream = getattr(file, 'stream', file)
    try:
        position = stream.tell()
    except Exception:
        position = 0
    try:
        stream.seek(0)
        header = stream.read(SNIFF_BYTES)
    finally:
        try:
            stream.seek(position)
        except Exception:
            pass
    return sniff_kind(header)


def has_allowed_content(file, kinds=WEB_IMAGE_KINDS):
    return content_kind(file) in kinds
