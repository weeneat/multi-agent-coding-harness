import re

LOCATION = re.compile(r'^\s*(?:File "([^"]+)", line (\d+)|([^:]+):(\d+):)')
DETAIL = re.compile(r"^(?:E\s+|>\s+|[+-] |\w+\s+= |\w*(?:Error|Exception):)")


def summarize(log):
    details, location = [], {}
    for line in log.splitlines():
        match = LOCATION.match(line)
        if match:
            location = dict(file=match[1] or match[3], line=int(match[2] or match[4]))
            if match[3]:
                details.append(line[match.end():].strip())
        elif DETAIL.match(line.strip()):
            details.append(line.strip())
    return dict(**location, message=("\n".join(details) or log.strip())[-1600:])
