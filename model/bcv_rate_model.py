import logging
import os
import re
import socket
import ssl
import tempfile
import urllib.request
from typing import Dict
from urllib.parse import urlparse

import requests
try:
    from bs4 import BeautifulSoup
except ModuleNotFoundError:
    BeautifulSoup = None

BCV_URL = "https://www.bcv.org.ve"
BCV_CA_BUNDLE_ENV = "TRANSALCA_BCV_CA_BUNDLE"
BCV_USER_AGENT = "Mozilla/5.0 (compatible; TasaCambioSync/1.0)"
MAX_ISSUER_CERT_BYTES = 64 * 1024
MAX_PAGE_BYTES = 5 * 1024 * 1024
_CURRENCY_KEYWORDS = {
    "usd": ("dólar", "dolar", "usd", "estados unidos"),
    "eur": ("euro", "eur"),
}

logger = logging.getLogger(__name__)


class ScraperError(RuntimeError):
    pass


def _normalize_number(value: str) -> float:
    match = re.search(r"(\d[\d.,]*)", value)
    if not match:
        raise ValueError(f"No numeric value found in '{value}'")
    normalized = match.group(1).replace(".", "").replace(",", ".")
    return float(normalized)


def _match_currency(container_text: str) -> set:
    text = container_text.lower()
    matches = set()
    for code, keywords in _CURRENCY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            matches.add(code)
    return matches


def _extract_from_dom(soup: BeautifulSoup) -> Dict[str, float]:
    rates = {}
    for container in soup.select("div.centrado"):
        label_text = container.get_text(" ", strip=True)
        if not label_text:
            continue
        value_el = container.find("strong")
        if not value_el:
            continue
        try:
            value = _normalize_number(value_el.get_text(strip=True))
        except ValueError:
            continue
        for code in _match_currency(label_text):
            rates.setdefault(code, value)
    return rates


def _extract_by_currency_code(soup: BeautifulSoup) -> Dict[str, float]:
    rates = {}
    for code in _CURRENCY_KEYWORDS:
        label = code.upper()
        for node in soup.find_all(string=True):
            if not node:
                continue
            if node.strip().upper() != label:
                continue
            parent = node.parent
            strong = parent.find_next("strong") if parent else None
            if not strong:
                continue
            try:
                value = _normalize_number(strong.get_text(strip=True))
            except ValueError:
                continue
            rates.setdefault(code, value)
            break
    return rates


def _fallback_by_index(soup: BeautifulSoup, rates: Dict[str, float]) -> None:
    if all(code in rates for code in _CURRENCY_KEYWORDS):
        return
    strong_nodes = [node for node in soup.select("div.centrado strong")]
    if len(strong_nodes) >= 6:
        try:
            usd_value = _normalize_number(strong_nodes[4].get_text(strip=True))
            rates.setdefault("usd", usd_value)
        except (IndexError, ValueError):
            pass
        try:
            eur_value = _normalize_number(strong_nodes[5].get_text(strip=True))
            rates.setdefault("eur", eur_value)
        except (IndexError, ValueError):
            pass


def _default_verify():
    bundle = (os.getenv(BCV_CA_BUNDLE_ENV) or "").strip()
    if bundle and os.path.isfile(bundle):
        return bundle
    return True


def _decode_certificate(pem):
    handle, path = tempfile.mkstemp(suffix=".pem")
    try:
        with os.fdopen(handle, "w", encoding="ascii") as tmp:
            tmp.write(pem)
        return ssl._ssl._test_decode_cert(path)
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def _issuer_certificate_urls(host, port, timeout):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    with socket.create_connection((host, port), timeout=timeout) as raw:
        with context.wrap_socket(raw, server_hostname=host) as tls:
            leaf_pem = ssl.DER_cert_to_PEM_cert(tls.getpeercert(binary_form=True))
    decoded = _decode_certificate(leaf_pem)
    return [url for url in decoded.get("caIssuers", ()) if str(url).lower().startswith("http")]


def _download_issuer_pem(url, timeout):
    request = urllib.request.Request(url, headers={"User-Agent": BCV_USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = response.read(MAX_ISSUER_CERT_BYTES + 1)
    if not data or len(data) > MAX_ISSUER_CERT_BYTES:
        raise ValueError("Certificado emisor no valido")
    if b"-----BEGIN CERTIFICATE-----" in data:
        pem = data.decode("ascii")
    else:
        pem = ssl.DER_cert_to_PEM_cert(data)
    decoded = _decode_certificate(pem)
    if not decoded.get("issuer") or decoded.get("issuer") == decoded.get("subject"):
        raise ValueError("El certificado emisor no puede ser autofirmado")
    return pem


def _strict_chain_context(extra_pem):
    context = ssl.create_default_context()
    try:
        import certifi
        context.load_verify_locations(cafile=certifi.where())
    except Exception:
        pass
    context.verify_flags &= ~getattr(ssl, "VERIFY_X509_PARTIAL_CHAIN", 0)
    context.load_verify_locations(cadata=extra_pem)
    return context


def _fetch_with_completed_chain(timeout):
    parsed = urlparse(BCV_URL)
    host = parsed.hostname
    port = parsed.port or 443
    issuers = []
    for url in _issuer_certificate_urls(host, port, timeout)[:2]:
        try:
            issuers.append(_download_issuer_pem(url, timeout))
        except Exception as exc:
            logger.warning("No se pudo descargar el certificado emisor del BCV: %s", exc)
    if not issuers:
        raise ScraperError("No se pudo completar la cadena de certificados del BCV")
    context = _strict_chain_context(os.linesep.join(issuers))
    request = urllib.request.Request(BCV_URL, headers={"User-Agent": BCV_USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
        raw = response.read(MAX_PAGE_BYTES)
        charset = response.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def _fetch_bcv_html(timeout, verify):
    try:
        response = requests.get(BCV_URL, timeout=timeout, verify=verify)
        response.raise_for_status()
        return response.text
    except requests.exceptions.SSLError:
        if verify is not True:
            raise
        logger.info("Cadena TLS incompleta en el BCV; se reconstruye con el certificado emisor publicado (AIA).")
        return _fetch_with_completed_chain(timeout)


def get_bcv_rates(targets=None, timeout=10, verify=None) -> Dict[str, float]:
    if BeautifulSoup is None:
        raise ScraperError("Dependencia faltante: instale beautifulsoup4 (bs4)")
    if verify is None or verify is False:
        verify = _default_verify()
    try:
        html = _fetch_bcv_html(timeout, verify)
    except ScraperError:
        raise
    except Exception as exc:
        logger.error("Error fetching BCV homepage: %s", exc)
        raise ScraperError("No se pudo obtener la pagina del BCV") from exc

    soup = BeautifulSoup(html, "html.parser")
    rates = _extract_from_dom(soup)
    rates.update(_extract_by_currency_code(soup))
    _fallback_by_index(soup, rates)

    requested = set(code.lower() for code in (targets or _CURRENCY_KEYWORDS.keys()))
    missing = [code for code in requested if code not in rates]
    if missing:
        raise ScraperError(f"No se encontraron las tasas para: {', '.join(missing)}")

    return {code: rates[code] for code in requested}
