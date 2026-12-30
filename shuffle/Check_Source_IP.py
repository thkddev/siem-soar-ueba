import ipaddress

source_ip = "$read_jira_ticket.body.fields.customfield_10060"

try:
    ip = ipaddress.IPv4Address(source_ip)
except ValueError:
    print("skip")
else:
    if ip.is_global and not ip.is_multicast:
        print("lookup")
    else:
        print("skip")
