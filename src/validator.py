
import re
import ipaddress
from urllib.parse import urlsplit


def validate_url(url):

    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    if any(c.isspace() or ord(c) < 32 for c in url):
        raise ValueError("Invalid characters in URL.")

    if "\\" in url:
        raise ValueError("Invalid backslash in URL.")

    if "://" not in url:
        url = "https://" + url

    parsed = urlsplit(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Unsupported URL protocol.")

    hostname = parsed.hostname

    if not hostname:
        raise ValueError("Invalid hostname.")

    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Embedded credentials are not supported.")

    # Validate port
    _ = parsed.port

    # Accept valid IP addresses
    try:
        ipaddress.ip_address(hostname)
        return url
    except ValueError:
        pass

    # Validate domain name
    hostname = hostname.encode("idna").decode("ascii")
    hostname = hostname.rstrip(".")

    if len(hostname) > 253:
        raise ValueError("Hostname is too long.")

    labels = hostname.split(".")

    if len(labels) < 2:
        raise ValueError("Enter a valid domain or IP address.")

    for label in labels:

        if not re.fullmatch(
            r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?",
            label
        ):
            raise ValueError("Invalid domain format.")

    if not re.search(r"[a-zA-Z]", labels[-1]):
        raise ValueError("Invalid domain suffix.")

    return url
