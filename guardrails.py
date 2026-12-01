"""Enforced per-run limits and explicit approval for simulated publishing."""
from dataclasses import dataclass, field
from urllib.parse import urlparse
import ipaddress
import socket

ALLOWED_TOOLS = frozenset({'web_search', 'read_public_page', 'local_llm'})
UNIT_COST_USD = {'web_search': 0.0, 'read_public_page': 0.0, 'local_llm': 0.0}

class GuardrailViolation(RuntimeError):
    pass

@dataclass
class RunGuard:
    max_steps: int = 10
    cost_cap_usd: float = 0.50
    steps: int = 0
    cost_usd: float = 0.0
    audit: list = field(default_factory=list)

    def invoke(self, tool, fn, *args, **kwargs):
        if tool not in ALLOWED_TOOLS:
            self.audit.append(f'BLOCKED unapproved tool: {tool}')
            raise GuardrailViolation(f'Tool not allowed: {tool}')
        if self.steps >= self.max_steps:
            self.audit.append('BLOCKED step limit reached')
            raise GuardrailViolation(f'Step limit reached ({self.max_steps})')
        cost = UNIT_COST_USD[tool]
        if self.cost_usd + cost > self.cost_cap_usd:
            self.audit.append('BLOCKED cost cap reached')
            raise GuardrailViolation('Cost cap exceeded')
        self.steps += 1
        self.cost_usd += cost
        self.audit.append(f'ALLOWED step {self.steps}/{self.max_steps}: {tool} (${cost:.2f})')
        return fn(*args, **kwargs)

    def request_publication(self, content, approved=False):
        if not approved:
            self.audit.append('BLOCKED publishing: awaiting human approval')
            raise GuardrailViolation('Human approval required before publishing')
        self.audit.append('APPROVED simulated publication; no external service contacted')
        return 'Approved: simulated publication only. No content was posted.'


def validate_public_url(url):
    """Reject non-HTTPS and non-public destinations, including DNS-resolved private IPs."""
    parsed = urlparse(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise GuardrailViolation('Only public HTTPS URLs are allowed')
    try:
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise GuardrailViolation('Hostname could not be resolved') from exc
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise GuardrailViolation('Private or non-public network addresses are blocked')
    return url
