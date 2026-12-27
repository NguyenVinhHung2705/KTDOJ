#!/bin/sh
# Run only in the disposable, offline web test container. Serve a local file
# in place of the API and lower thresholds so three requests exercise a rule.
set -eu
test ! -e /sys/class/net/eth0
sed -e 's/limit_req_zone \(.*\) rate=[0-9]*r\/s;/limit_req_zone \1 rate=1r\/m;/' \
    -e 's/burst=200 /burst=6 /' -e 's/burst=55 /burst=1 /' -e 's/burst=50 /burst=1 /' \
    -e 's|proxy_pass http://$upstream;|try_files /index.html =404;|' \
    /etc/nginx/conf.d/default.conf > /tmp/limits.conf
printf 'events {}\nhttp { include /tmp/limits.conf; }\n' > /tmp/check.conf
nginx -c /tmp/check.conf
check() {
    printf 'GET %s HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n' "$1" |
        busybox nc -w 2 127.0.0.1 80 > /tmp/response
    head -1 /tmp/response | grep -q " $2 "
    if [ "$2" = 429 ]; then
        grep -qi '^Retry-After: 1' /tmp/response
        grep -qi '^Content-Type: application/json' /tmp/response
        grep -q '"detail"' /tmp/response
    fi
}
check /api/login/ 200
check /admin/login/ 200
check /api/register/ 429
check /api/submit/ 200
check /api/submit/ 200
check /api/submit/ 429
check /api/judge/ 200
check /api/session/ 200
check /api/problems/ 200
check /api/problems/ 429
check /api/health/ 200
check / 200
echo 'PASS global, account and submission limits, 429 JSON with Retry-After and exempt paths'
